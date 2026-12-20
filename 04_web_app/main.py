"""사주 만세력 + AI 심층 풀이 로컬 웹 애플리케이션 백엔드 (FastAPI).

- 1단계: POST /api/manseryeok  -> 01_engine/python_src 기반 전통 만세력 즉시 반환
- 2단계: POST /api/interpret   -> saju_matcher.py + book_01_merged.json + Gemini(gemini-2.5-flash) 심층 풀이 반환
"""

from __future__ import annotations

import datetime
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Any, Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, PlainTextResponse
from pydantic import BaseModel, Field

# 프로젝트 루트 및 01_engine을 sys.path에 추가
ROOT_DIR = Path(__file__).resolve().parent.parent
ENGINE_DIR = ROOT_DIR / "01_engine"
for p in (str(ROOT_DIR), str(ENGINE_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from python_src import calculate_saju, get_sipsung, getlunarfirst  # noqa: E402
from python_src.saju_calc import get_jijanggan, get_sinsal12, get_un12  # noqa: E402
from python_src.data import (  # noqa: E402
    GAN,
    GAN_KR,
    GAN_OH,
    HAP_CHUNG_PA_HYUNG_HAE,
    JI,
    JI_KR,
    JI_OH,
)
from saju_matcher import (  # noqa: E402
    SajuKnowledgeBase,
    extract_keys_from_saju,
    format_cards_for_prompt,
    format_case_studies_for_prompt,
)
from saju_features import (  # noqa: E402
    analyze_luck_interaction,
    compute_auspicious_dates,
    compute_compatibility,
    compute_daeun_detail_list,
    compute_daeun_timeline,
    compute_fortune_calendar,
    compute_monthly_fortune,
    compute_period_fortunes,
    compute_today_fortune,
    compute_yearly_fortune,
    score_daeun_halves,
)

APP_DIR = Path(__file__).resolve().parent
INDEX_HTML_PATH = APP_DIR / "index.html"
KB_PATH = ROOT_DIR / "02_knowledge_base" / "structured" / "book_01_merged.json"
KB = SajuKnowledgeBase(KB_PATH)

# 풀이 프롬프트에서 제외할 공식·명식작성법 전용 파일/키
EXCLUDED_SOURCE_FILES = {
    "02_第一部_명식작성법.json",
}
EXCLUDED_TARGET_KEYS = {
    "명식",
    "연주",
    "월주",
    "일주",
    "시주",
    "소운",
    "명궁",
    "태원",
}

app = FastAPI(
    title="만세력 사주 명식 & AI 심층 풀이",
    description="VB6 정통 만세력 엔진(Python 3 포팅) + 사주 지식 카드 DB + Gemini 2.5 Flash",
    version="2.0.0",
)


# ---------------------------------------------------------------------------
# Request Schemas
# ---------------------------------------------------------------------------
class SajuRequest(BaseModel):
    name: str = Field(default="", max_length=50, description="이름(선택)")
    gender: Literal["남", "여", "M", "F"] = Field(default="남", description="성별")
    calendar_type: Literal["solar", "lunar", "lunar_leap"] = Field(
        default="solar", description="양력 / 음력 / 음력 윤달"
    )
    year: int = Field(..., ge=1800, le=2200, description="출생 연도")
    month: int = Field(..., ge=1, le=12, description="출생 월")
    day: int = Field(..., ge=1, le=31, description="출생 일")
    hour: int | None = Field(default=12, ge=0, le=23, description="출생 시")
    minute: int | None = Field(default=0, ge=0, le=59, description="출생 분")
    unknown_time: bool = Field(default=False, description="시간 모름 여부")
    daeun_count: int = Field(default=8, ge=5, le=12, description="대운 개수 (기본 8구간=80년)")
    use_yajasi: bool = Field(default=True, description="야자시 적용 여부 (기본 True: 자정 경계)")
    apply_dst: bool = Field(default=True, description="서머타임 자동 보정(-1시간) 적용 여부")
    birth_city: str = Field(default="", max_length=30, description="출생 지역(시/군, 진태양시 경도 보정)")
    apply_eot: bool = Field(default=False, description="균시차(Equation of Time) 정밀 보정 적용 여부")
    calendar_mode: Literal["computer", "traditional"] = Field(
        default="computer", description="만세력 기준: computer(자연시/진태양시 보정) vs traditional(전통 정시 경계)"
    )


class InterpretRequest(BaseModel):
    saju_data: dict[str, Any] = Field(..., description="/api/manseryeok 반환 JSON 전체")
    tone: Literal["modern", "expert"] = Field(
        default="modern",
        description="풀이 톤: modern(쉬운 현대 라이프코칭) / expert(정통 명리 원리 해설)",
    )
    engine_mode: Literal["local", "gemini"] = Field(
        default="local",
        description="풀이 엔진: local(18권 로컬 지식 DB 즉시 정밀 풀이) / gemini(Gemini AI 심층 서술)",
    )


class TodayMonthlyRequest(BaseModel):
    saju_data: dict[str, Any]
    year: int | None = Field(default=None, ge=1900, le=2100)


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    saju_data: dict[str, Any]
    message: str = Field(..., min_length=1, max_length=1000)
    history: list[ChatMessage] = Field(default_factory=list)
    tone: Literal["modern", "expert"] = Field(default="modern")


class CompatibilityRequest(BaseModel):
    person_a: SajuRequest
    person_b: SajuRequest
    relation_type: Literal["romance", "business"] = Field(default="romance")


class AuspiciousRequest(BaseModel):
    saju_data: dict[str, Any]
    start_date: str | None = Field(default=None, description="YYYY-MM-DD (미입력 시 오늘)")
    days: int = Field(default=30, ge=7, le=90)
    purpose: str = Field(default="계약/비즈니스")


# ---------------------------------------------------------------------------
# Helpers: Environment & Manseryeok Enrichment
# ---------------------------------------------------------------------------
def _get_gemini_api_key() -> str:
    """환경변수 GEMINI_API_KEY 또는 프로젝트 루트 config.env / .env에서 키를 조회."""
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if key:
        return key
    for env_name in ("config.env", ".env"):
        env_file = ROOT_DIR / env_name
        if not env_file.exists():
            continue
        for line in env_file.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            if k.strip() == "GEMINI_API_KEY":
                val = v.strip().strip('"').strip("'")
                if val:
                    return val
    return ""


def _attach_daeun_oh(result: dict[str, Any]) -> None:
    """대운 각 항목에 천간/지지 오행 정보를 보강."""
    for item in result["daeun"]["pillars"]:
        g_idx = GAN.index(item["gan"])
        j_idx = JI.index(item["ji"])
        g_el, g_pol = GAN_OH[g_idx]
        j_el, j_pol = JI_OH[j_idx]
        item["oh"] = {
            "gan": {"element": g_el, "polarity": g_pol, "label": f"{g_el} {g_pol}"},
            "ji": {"element": j_el, "polarity": j_pol, "label": f"{j_el} {j_pol}"},
        }


def _compute_hcp_relations(result: dict[str, Any], unknown_time: bool) -> dict[str, Any]:
    """원국 4주 지지 간 합·충·파·형·해 성립 여부 계산."""
    pillar_keys = ["year", "month", "day"] if unknown_time else ["year", "month", "day", "hour"]
    pillar_labels = {"year": "년", "month": "월", "day": "일", "hour": "시"}
    rels = ("합", "충", "파", "형", "해")

    active_by_pillar: dict[str, dict[str, bool]] = {
        k: {r: False for r in rels} for k in ("year", "month", "day", "hour")
    }
    matches: list[dict[str, Any]] = []

    for i in range(len(pillar_keys)):
        k1 = pillar_keys[i]
        ji1 = result["pillars"][k1]["ji_idx"]
        mapping1 = HAP_CHUNG_PA_HYUNG_HAE[ji1]
        for j in range(i + 1, len(pillar_keys)):
            k2 = pillar_keys[j]
            ji2 = result["pillars"][k2]["ji_idx"]
            for rel in rels:
                if mapping1[rel] == ji2:
                    active_by_pillar[k1][rel] = True
                    active_by_pillar[k2][rel] = True
                    label = f"{pillar_labels[k1]}·{pillar_labels[k2]} {rel}({JI[ji1]}{JI[ji2]})"
                    if rel == "충":
                        g1_oh = _OH_TO_KR.get(result["pillars"][k1]["oh"]["gan"]["element"], "")
                        g2_oh = _OH_TO_KR.get(result["pillars"][k2]["oh"]["gan"]["element"], "")
                        if g1_oh and g2_oh and (_KE_SOURCE.get(g1_oh) == g2_oh or _KE_SOURCE.get(g2_oh) == g1_oh):
                            gj1, gj2 = result["pillars"][k1]["ganji"], result["pillars"][k2]["ganji"]
                            label = f"{pillar_labels[k1]}·{pillar_labels[k2]} 천극지충({gj1}↔{gj2})"
                    matches.append(
                        {
                            "relation": rel,
                            "pillars": [k1, k2],
                            "label": label,
                        }
                    )

    return {
        "active_by_pillar": active_by_pillar,
        "matches": matches,
    }


CHEONGAN_HAP_RULES: dict[frozenset[int], tuple[str, str, str]] = {
    frozenset({0, 5}): ("갑기합", "甲己合化土", "토"),  # 甲己 -> 土
    frozenset({1, 6}): ("을경합", "乙庚合化金", "금"),  # 乙庚 -> 金
    frozenset({2, 7}): ("병신합", "丙辛合化水", "수"),  # 丙辛 -> 水
    frozenset({3, 8}): ("정임합", "丁壬合化木", "목"),  # 丁壬 -> 木
    frozenset({4, 9}): ("무계합", "戊癸合化火", "화"),  # 戊癸 -> 火
}
_OH_TO_KR = {"木": "목", "火": "화", "土": "토", "金": "금", "金": "금", "水": "수"}
_SHENG_SOURCE = {"목": "수", "화": "목", "토": "화", "금": "토", "수": "금"}  # X를 생하는 오행
_KE_SOURCE = {"목": "금", "화": "수", "토": "목", "금": "화", "수": "토"}      # X를 극하는 오행


def _compute_cheongan_hap(result: dict[str, Any], unknown_time: bool) -> dict[str, Any]:
    """04장(干合) 원리 기반 원국 인접 천간합·합화·방해 조건 정밀 판정."""
    pillar_order = ["year", "month", "day"] if unknown_time else ["year", "month", "day", "hour"]
    pillar_labels = {"year": "년", "month": "월", "day": "일", "hour": "시"}
    pillars = result["pillars"]

    matches: list[dict[str, Any]] = []
    active_conditions: list[str] = []

    for i in range(len(pillar_order) - 1):
        k1, k2 = pillar_order[i], pillar_order[i + 1]
        g1, g2 = pillars[k1].get("gan_idx"), pillars[k2].get("gan_idx")
        if g1 is None or g2 is None:
            continue
        rule = CHEONGAN_HAP_RULES.get(frozenset({g1, g2}))
        if not rule:
            continue

        hap_key, hap_hanja, target_oh = rule
        includes_ilgan = "day" in (k1, k2)
        cond_type = "일간이 포함된 합" if includes_ilgan else "일간을 제외한 합"
        if cond_type not in active_conditions:
            active_conditions.append(cond_type)

        # 앉은 자리 지지 화기 지원 여부 판정
        b1_oh = _OH_TO_KR.get(pillars[k1]["oh"]["ji"]["element"], "")
        b2_oh = _OH_TO_KR.get(pillars[k2]["oh"]["ji"]["element"], "")
        g1_oh = _OH_TO_KR.get(pillars[k1]["oh"]["gan"]["element"], "")
        g2_oh = _OH_TO_KR.get(pillars[k2]["oh"]["gan"]["element"], "")
        supporters = {target_oh, _SHENG_SOURCE[target_oh]}

        if includes_ilgan:
            # 일간합: 전체 지지에 일간 뿌리가 없고 화기 오행이 우세할 때만 예외적 합화
            ilgan_oh = _OH_TO_KR.get(pillars["day"]["oh"]["gan"]["element"], "")
            all_ji_oh = [_OH_TO_KR.get(pillars[pk]["oh"]["ji"]["element"], "") for pk in pillar_order]
            has_ilgan_root = any(oh in {ilgan_oh, _SHENG_SOURCE[ilgan_oh]} for oh in all_ji_oh)
            support_cnt = sum(1 for oh in all_ji_oh if oh in supporters)
            if not has_ilgan_root and support_cnt >= 2:
                hwa_status = "예외적 합화 가능"
            else:
                hwa_status = "합불화(일간 뿌리 유지 · 원칙 무효)"
                if "합은 되었으나 화하지 못할 때 (화 반대 조건)" not in active_conditions:
                    active_conditions.append("합은 되었으나 화하지 못할 때 (화 반대 조건)")
        else:
            # 일간 제외 합: 두 글자의 앉은 자리 지지 여건 중심 판정
            sup_hits = sum(1 for oh in (b1_oh, b2_oh) if oh in supporters)
            opp_hits = sum(1 for oh in (b1_oh, b2_oh) if oh == _KE_SOURCE[target_oh])
            own_roots = (b1_oh in {g1_oh, _SHENG_SOURCE[g1_oh]}) and (b2_oh in {g2_oh, _SHENG_SOURCE[g2_oh]})
            if sup_hits == 2 and opp_hits == 0:
                hwa_status = "합화 우세"
            elif sup_hits >= 1 and opp_hits == 0 and not own_roots:
                hwa_status = "부분 화기"
            else:
                hwa_status = "합불화(지지 반대/각자 뿌리)"
                if "합은 되었으나 화하지 못할 때 (화 반대 조건)" not in active_conditions:
                    active_conditions.append("합은 되었으나 화하지 못할 때 (화 반대 조건)")

        # 뒤에서 합하는 글자를 극하는 방해 조건 확인
        blocked_notes: list[str] = []
        for adj_idx, target_g_oh, target_label in ((i - 1, g1_oh, pillars[k1]["gan"]), (i + 2, g2_oh, pillars[k2]["gan"])):
            if 0 <= adj_idx < len(pillar_order):
                adj_k = pillar_order[adj_idx]
                adj_oh = _OH_TO_KR.get(pillars[adj_k]["oh"]["gan"]["element"], "")
                if adj_oh == _KE_SOURCE[target_g_oh]:
                    blocked_notes.append(f"{pillar_labels[adj_k]}간 {pillars[adj_k]['gan']}이 {target_label} 극")
        if blocked_notes and "합을 방해하는 조건이 있을 때" not in active_conditions:
            active_conditions.append("합을 방해하는 조건이 있을 때")

        summary_parts = [
            f"{pillar_labels[k1]}·{pillar_labels[k2]} {hap_hanja}",
            "일간포함" if includes_ilgan else "일간제외",
            hwa_status,
        ]
        if blocked_notes:
            summary_parts.append(f"방해({', '.join(blocked_notes)})")

        matches.append({
            "key": hap_key,
            "pillars": [k1, k2],
            "hanja": hap_hanja,
            "target_oh": target_oh,
            "includes_ilgan": includes_ilgan,
            "hwa_status": hwa_status,
            "blocked_notes": blocked_notes,
            "label": " · ".join(summary_parts),
        })

    return {
        "matches": matches,
        "active_conditions": active_conditions,
    }



_SAMHAP_RULES: tuple[tuple[int, int, int, str, str, str], ...] = (
    (11, 3, 7, "해묘미삼합", "亥卯未 木局", "목"),
    (2, 6, 10, "인오술삼합", "寅午戌 火局", "화"),
    (5, 9, 1, "사유축삼합", "巳酉丑 金局", "금"),
    (8, 0, 4, "신자진삼합", "申子辰 水局", "수"),
)
_TO_GUK_INDICES = {1, 4, 7, 10}  # 丑辰未戌


def _compute_samhap(result: dict[str, Any], unknown_time: bool) -> dict[str, Any]:
    """05장(三合) 원리 기반 원국 삼합(전합)·유효 반합(왕지 포함)·진술축미 토국 판정."""
    pillar_order = ["year", "month", "day"] if unknown_time else ["year", "month", "day", "hour"]
    pillars = result["pillars"]
    ji_indices = [pillars[k]["ji_idx"] for k in pillar_order if pillars[k].get("ji_idx") is not None]
    ji_set = set(ji_indices)
    stem_ohs = {_OH_TO_KR.get(pillars[k]["oh"]["gan"]["element"], "") for k in pillar_order if pillars[k].get("gan_idx") is not None}

    matches: list[dict[str, Any]] = []
    active_conditions: list[str] = []

    for saeng, wang, go, key, hanja_guk, target_oh in _SAMHAP_RULES:
        has_s, has_w, has_g = (saeng in ji_set), (wang in ji_set), (go in ji_set)
        tuchul = target_oh in stem_ohs
        tuchul_txt = "천간 투출(천복지재)" if tuchul else "천간 미투출"

        if has_s and has_w and has_g:
            matches.append({
                "key": key,
                "type": "전합",
                "target_oh": target_oh,
                "label": f"삼합 전합({hanja_guk} · {tuchul_txt})",
            })
            if "원국 배치·월령·천간에 따른 성립 조건 (천복지재와 천배지반)" not in active_conditions:
                active_conditions.append("원국 배치·월령·천간에 따른 성립 조건 (천복지재와 천배지반)")
        elif has_w and (has_s or has_g):
            pair_chars = (JI[saeng] + JI[wang]) if has_s else (JI[wang] + JI[go])
            sub_type = "생지+왕지 반합" if has_s else "왕지+고지 반합"
            matches.append({
                "key": key,
                "type": sub_type,
                "target_oh": target_oh,
                "label": f"{sub_type}({pair_chars} · {hanja_guk} · {tuchul_txt})",
            })
            if "생지·왕지·고지 중 두 글자만 있을 때 (반합 여부)" not in active_conditions:
                active_conditions.append("생지·왕지·고지 중 두 글자만 있을 때 (반합 여부)")

    to_hits = _TO_GUK_INDICES & ji_set
    if len(to_hits) >= 3:
        chars = "".join(JI[idx] for idx in sorted(to_hits))
        matches.append({
            "key": "진술축미토국",
            "type": "토국",
            "target_oh": "토",
            "label": f"진술축미 토국({chars} · 토 세력 집중)",
        })

    return {
        "matches": matches,
        "active_conditions": active_conditions,
    }



_AMHAP_GANJI_INFO: dict[str, str] = {
    "戊子": "무자(戊+子중癸)",
    "丁亥": "정해(丁+亥중壬)",
    "壬午": "임오(壬+午중丁)",
    "辛巳": "신사(辛+巳중丙)",
}
_AMHAP_JI_PAIRS: dict[frozenset[int], str] = {
    frozenset({0, 10}): "자술(子戌)",
    frozenset({1, 2}):  "축인(丑寅)",
    frozenset({3, 8}):  "묘신(卯申)",
    frozenset({6, 11}): "오해(午亥)",
    frozenset({2, 7}):  "인미(寅未)",
}


def _compute_amhap(result: dict[str, Any], unknown_time: bool) -> dict[str, Any]:
    """08장(暗合) 원리 기반 원국 간지 암합 4종 및 지지 암합 5종 판정."""
    pillar_order = ["year", "month", "day"] if unknown_time else ["year", "month", "day", "hour"]
    pillar_labels = {"year": "년", "month": "월", "day": "일", "hour": "시"}
    pillars = result["pillars"]

    matches: list[dict[str, Any]] = []
    active_conditions: list[str] = []
    rel_sipsung_hit = False

    # 1) 간지 암합 (무자·정해·임오·신사)
    for k in pillar_order:
        gj = pillars[k].get("ganji", "")
        if gj in _AMHAP_GANJI_INFO:
            ss_g = pillars[k].get("sipsung", {}).get("gan", "")
            ss_j = pillars[k].get("sipsung", {}).get("ji", "")
            if any(x in ("정재", "편재", "정관", "편관") for x in (ss_g, ss_j)):
                rel_sipsung_hit = True
            matches.append({
                "type": "간지암합",
                "pillars": [k],
                "label": f"{pillar_labels[k]}주 간지암합({_AMHAP_GANJI_INFO[gj]} · {ss_g}/{ss_j})",
            })
            if "천간과 지지의 암합 (무자·정해·임오·신사)" not in active_conditions:
                active_conditions.append("천간과 지지의 암합 (무자·정해·임오·신사)")

    # 2) 지지 암합 (자술·축인·묘신·오해·인미)
    for i in range(len(pillar_order)):
        for j in range(i + 1, len(pillar_order)):
            k1, k2 = pillar_order[i], pillar_order[j]
            j1, j2 = pillars[k1].get("ji_idx"), pillars[k2].get("ji_idx")
            if j1 is None or j2 is None:
                continue
            pair_name = _AMHAP_JI_PAIRS.get(frozenset({j1, j2}))
            if pair_name:
                ss1 = pillars[k1].get("sipsung", {}).get("ji", "")
                ss2 = pillars[k2].get("sipsung", {}).get("ji", "")
                if any(x in ("정재", "편재", "정관", "편관") for x in (ss1, ss2)):
                    rel_sipsung_hit = True
                matches.append({
                    "type": "지지암합",
                    "pillars": [k1, k2],
                    "label": f"{pillar_labels[k1]}·{pillar_labels[k2]}지 지지암합({pair_name} · {ss1}/{ss2})",
                })
                if "지지 간의 암합 (자술·축인·묘신·오해·인미)" not in active_conditions:
                    active_conditions.append("지지 간의 암합 (자술·축인·묘신·오해·인미)")

    if matches and rel_sipsung_hit:
        active_conditions.append("십성(재성·이성)과 결합한 암합")

    return {
        "matches": matches,
        "active_conditions": active_conditions,
    }


def _compute_special_adjacency(result: dict[str, Any], unknown_time: bool) -> dict[str, Any]:
    """11장(선전·상순·복음) 원리 기반 인접 좌우 기둥의 특수 배열 판정."""
    pillar_order = ["year", "month", "day"] if unknown_time else ["year", "month", "day", "hour"]
    pillar_labels = {"year": "년", "month": "월", "day": "일", "hour": "시"}
    pillars = result["pillars"]

    matches: list[dict[str, Any]] = []
    for i in range(len(pillar_order) - 1):
        k1, k2 = pillar_order[i], pillar_order[i + 1]
        p1, p2 = pillars[k1], pillars[k2]
        g1, j1 = p1.get("gan_idx"), p1.get("ji_idx")
        g2, j2 = p2.get("gan_idx"), p2.get("ji_idx")
        if None in (g1, j1, g2, j2):
            continue

        pair_lbl = f"{pillar_labels[k1]}·{pillar_labels[k2]}주"
        gj_pair = f"{p1['ganji']}↔{p2['ganji']}"

        if g1 == g2 and j1 == j2:
            matches.append({
                "key": "복음",
                "grade": 0,
                "pillars": [k1, k2],
                "label": f"{pair_lbl} 복음({gj_pair})",
            })
            continue

        dg = (g2 - g1) % 10
        if dg > 5:
            dg -= 10
        dj = (j2 - j1) % 12
        if dj > 6:
            dj -= 12

        if dg == -dj and 1 <= abs(dg) <= 4:
            grade = abs(dg)
            note = " · 주의 관찰" if (grade <= 2 and "day" in (k1, k2)) else ""
            matches.append({
                "key": "선전",
                "grade": grade,
                "pillars": [k1, k2],
                "label": f"{pair_lbl} {grade}급 선전({gj_pair}{note})",
            })
        elif dg == dj and 1 <= abs(dg) <= 5:
            grade = abs(dg)
            matches.append({
                "key": "상순",
                "grade": grade,
                "pillars": [k1, k2],
                "label": f"{pair_lbl} {grade}급 상순({gj_pair})",
            })

    return {"matches": matches}


# 12장(通根의 原理) 30점 만점 지장간 비중 테이블 (지지 인덱스 0=子..11=亥)
_JJG_30_WEIGHTS: tuple[tuple[tuple[str, int], ...], ...] = (
    (("수", 10), ("수", 20)),                       # 0 子 (壬10, 癸20)
    (("수", 9),  ("금", 3),  ("토", 18)),           # 1 丑 (癸9, 辛3, 己18)
    (("토", 7),  ("화", 7),  ("목", 16)),           # 2 寅 (戊7, 丙7, 甲16)
    (("목", 10), ("목", 20)),                       # 3 卯 (甲10, 乙20)
    (("목", 9),  ("수", 3),  ("토", 18)),           # 4 辰 (乙9, 癸3, 戊18)
    (("토", 7),  ("금", 7),  ("화", 16)),           # 5 巳 (戊7, 庚7, 丙16)
    (("화", 10), ("토", 9),  ("화", 11)),           # 6 午 (丙10, 己9, 丁11)
    (("화", 9),  ("목", 3),  ("토", 18)),           # 7 未 (丁9, 乙3, 己18)
    (("토", 7),  ("수", 7),  ("금", 16)),           # 8 申 (戊7, 壬7, 庚16)
    (("금", 10), ("금", 20)),                       # 9 酉 (庚10, 辛20)
    (("금", 9),  ("화", 3),  ("토", 18)),           # 10 戌 (辛9, 丁3, 戊18)
    (("토", 7),  ("목", 7),  ("수", 16)),           # 11 亥 (戊7, 甲7, 壬16)
)
_GOGEUN_BRANCH = {"목": 7, "화": 10, "금": 1, "수": 4}  # 각 오행의 고(庫) 지지


def _score_branch_tonggeun(stem_oh: str, ji_idx: int) -> int:
    """특정 천간 오행이 주어진 지지에서 얻는 30점 만점 통근력 (+ 고근 5점)."""
    support_oh = _SHENG_SOURCE[stem_oh]
    same_pts = sum(w for oh, w in _JJG_30_WEIGHTS[ji_idx] if oh == stem_oh)
    sheng_pts = sum(w for oh, w in _JJG_30_WEIGHTS[ji_idx] if oh == support_oh)
    total = same_pts + sheng_pts
    if same_pts > 0 and _GOGEUN_BRANCH.get(stem_oh) == ji_idx:
        total += 5
    return min(30, total)


def _compute_tonggeun(result: dict[str, Any], unknown_time: bool) -> dict[str, Any]:
    """12장 원리 기반 일간 자좌통근 등급 및 원국 전체 통근력(신강·중화·신약) 판정."""
    pillars = result["pillars"]
    ilgan_oh = _OH_TO_KR.get(pillars["day"]["oh"]["gan"]["element"], "")
    day_ji = pillars["day"]["ji_idx"]
    day_gj = pillars["day"]["ganji"]

    self_score = _score_branch_tonggeun(ilgan_oh, day_ji)
    if self_score >= 21:
        self_grade = "강한 통근 (1~4급, 21~30점)"
        self_short = "1~4급(강)"
    elif self_score >= 14:
        self_grade = "중간 통근 (5~7급, 14~18점)"
        self_short = "5~7급(중)"
    elif self_score > 0:
        self_grade = "약하거나 무력한 통근 (8~10급, 7~12점)"
        self_short = "8~10급(약)"
    else:
        self_grade = "통근이 되지 않는 간지 (무통근)"
        self_short = "무통근"

    # 원국 4지지 가중 통근력 (월지 1.5, 일지 1.2, 시지 0.8, 년지 0.5)
    weights = [("year", 0.5), ("month", 1.5), ("day", 1.2)] + ([] if unknown_time else [("hour", 0.8)])
    per_pillar: dict[str, int] = {}
    weighted_sum = 0.0
    for pk, w in weights:
        ji_idx = pillars[pk].get("ji_idx")
        if ji_idx is None:
            continue
        sc = _score_branch_tonggeun(ilgan_oh, ji_idx)
        per_pillar[pk] = sc
        weighted_sum += sc * w
    weighted_score = round(weighted_sum, 1)

    if weighted_score >= 45.0:
        strength = "신강"
        strength_cond = "일간의 뿌리가 지지에 튼튼할 때"
    elif weighted_score >= 25.0:
        strength = "중화"
        strength_cond = "일간의 뿌리가 지지에 튼튼할 때" if self_score >= 14 else "일간이 허약하거나 통근이 약할 때"
    else:
        strength = "신약"
        strength_cond = "일간이 허약하거나 통근이 약할 때"

    # 13장(계절의 통근) 월지 기준 4계절·조후 판정
    month_ji = pillars["month"]["ji_idx"]
    month_ji_char = pillars["month"]["ji"]
    if month_ji in (2, 3, 4):
        season_cond = "봄철 (인·묘·진월)일 때"
        season_label = f"봄철({month_ji_char}월 · 목왕/금쇠)"
    elif month_ji in (5, 6, 7):
        season_cond = "여름철 (사·오·미월)일 때"
        season_label = f"여름철({month_ji_char}월 · 화왕/조후 수 중요)"
    elif month_ji in (8, 9, 10):
        season_cond = "가을철 (신·유·술월)일 때"
        season_label = f"가을철({month_ji_char}월 · 금왕/목화쇠)"
    else:
        season_cond = "겨울철 (해·자·축월)일 때"
        season_label = f"겨울철({month_ji_char}월 · 수왕/조후 화 중요)"

    seasonal_conditions = [season_cond]
    if weighted_score < 20.0:
        seasonal_conditions.append("지지에 뿌리가 없어 천간에 의지할 때")
    if weighted_score >= 65.0:
        seasonal_conditions.append("뿌리가 과도하거나 필요한 오행을 해칠 때")

    active_conditions = [strength_cond, self_grade] + seasonal_conditions
    if (
        result.get("cheongan_hap_summary", {}).get("matches")
        or result.get("samhap_summary", {}).get("matches")
        or result.get("hap_chung_pa_hyung_hae_summary", {}).get("matches")
    ):
        active_conditions.append("주변 간지의 합충 변수가 작용할 때")

    return {
        "ilgan_oh": ilgan_oh,
        "day_ganji": day_gj,
        "self_score": self_score,
        "self_grade": self_grade,
        "self_short": self_short,
        "per_pillar_scores": per_pillar,
        "weighted_score": weighted_score,
        "strength": strength,
        "season_label": season_label,
        "active_conditions": active_conditions,
        "label": f"일간 {strength} (전체 통근 {weighted_score}점 · 자좌 {day_gj} {self_score}점/{self_short}) · {season_label}",
    }


def _compute_tuchul(result: dict[str, Any], unknown_time: bool) -> dict[str, Any]:
    """14장(透出) 원리 기반 월령투출(본기→중기→여기 우선순위) 및 타 지지 투출 판정."""
    pillars = result["pillars"]
    pillar_labels = {"year": "년", "month": "월", "day": "일", "hour": "시"}
    # 투출 대상 천간: 일간을 제외한 년간·월간·시간
    target_stem_keys = ["year", "month"] + ([] if unknown_time else ["hour"])
    stems_map: dict[str, list[str]] = {}
    for pk in target_stem_keys:
        g = pillars[pk].get("gan")
        if g and g != "?":
            stems_map.setdefault(g, []).append(f"{pillar_labels[pk]}간")

    # 월령 지장간: stems = [여기(0), 중기(1), 본기(2)] -> 우선순위는 본기(2) → 중기(1) → 여기(0)
    month_stems = pillars["month"].get("jijanggan", {}).get("stems", [])
    day_gan_idx = pillars["day"]["gan_idx"]
    month_tuchul: list[dict[str, Any]] = []

    for idx, stage_name in ((2, "본기"), (1, "중기"), (0, "여기")):
        if idx >= len(month_stems):
            continue
        st = month_stems[idx]
        if not st or st == "-":
            continue
        if st in stems_map:
            ss = get_sipsung(day_gan_idx, GAN.index(st))
            month_tuchul.append({
                "stem": st,
                "stage": stage_name,
                "sipsung": ss,
                "positions": stems_map[st],
                "label": f"월령 {stage_name} {st}({ss}) {'·'.join(stems_map[st])} 투출",
            })

    # 타 지지 투출 (년·일·시지 본기 기준)
    other_branch_keys = ["year", "day"] + ([] if unknown_time else ["hour"])
    other_tuchul: list[str] = []
    for bk in other_branch_keys:
        b_stems = pillars[bk].get("jijanggan", {}).get("stems", [])
        if len(b_stems) >= 3:
            main_st = b_stems[2]
            if main_st in stems_map and all(m["stem"] != main_st for m in month_tuchul):
                ss = get_sipsung(day_gan_idx, GAN.index(main_st))
                other_tuchul.append(f"{pillar_labels[bk]}지 본기 {main_st}({ss}) {'·'.join(stems_map[main_st])} 투출")

    active_conditions: list[str] = []
    if month_tuchul:
        active_conditions.append("월령(월지)에서 투출할 때")
        label = " / ".join(m["label"] for m in month_tuchul)
    else:
        active_conditions.append("월령 지장간과 음양이 다르거나 타 지지에서 투출할 때")
        label = (
            f"월령 미투출 · {', '.join(other_tuchul[:2])}"
            if other_tuchul
            else "월령 미투출 (월지 본기 중심 해석)"
        )

    return {
        "month_tuchul": month_tuchul,
        "other_tuchul": other_tuchul,
        "active_conditions": active_conditions,
        "label": label,
    }


_SIPSUNG_GROUP_MAP: dict[str, str] = {
    "비견": "비겁",
    "겁재": "비겁",
    "비겁": "비겁",
    "식신": "식상",
    "상관": "식상",
    "편재": "재성",
    "정재": "재성",
    "편관": "관성",
    "정관": "관성",
    "편인": "인성",
    "정인": "인성",
}


def _norm_sipsung(name: str | None) -> str:
    """엔진의 '비겁' 표기를 카드 매칭용 '겁재'로 정규화."""
    if not name or name in ("-", "일간", "일주", "본인"):
        return ""
    return "겁재" if name == "비겁" else name


def _compute_sipsung_and_yukchin_profile(result: dict[str, Any], unknown_time: bool) -> dict[str, Any]:
    """제5부(15~26장) 십성 분포·주도 십성·17장 육친궁·16장 성별 육친 매핑 계산."""
    pillars = result.get("pillars", {})
    gender = str(result.get("input", {}).get("gender", "남"))
    is_female = gender in ("여", "F", "f", "female")

    # 1) 7개 원국 자리(일간 제외: 년간·월간·시간 + 4지지 본기) 십성 집계 & 가중치 계산
    slots = [
        ("year", "gan", 1.2),
        ("year", "ji", 1.0),
        ("month", "gan", 2.0),
        ("month", "ji", 3.0),
        ("day", "ji", 2.0),
    ]
    if not unknown_time:
        slots.extend([("hour", "gan", 1.2), ("hour", "ji", 1.0)])

    counts_10: dict[str, int] = {}
    weights_10: dict[str, float] = {}
    group_counts: dict[str, int] = {"비겁": 0, "식상": 0, "재성": 0, "관성": 0, "인성": 0}

    for p_key, part, w in slots:
        raw_ss = (pillars.get(p_key, {}).get("sipsung") or {}).get(part)
        ss = _norm_sipsung(raw_ss)
        if not ss:
            continue
        counts_10[ss] = counts_10.get(ss, 0) + 1
        weights_10[ss] = weights_10.get(ss, 0.0) + w
        grp = _SIPSUNG_GROUP_MAP.get(ss)
        if grp:
            group_counts[grp] += 1

    # 월령 투출 십성에 가산점 부여 (격국·적성 주도 십성 반영)
    for mt in result.get("tuchul_summary", {}).get("month_tuchul", []):
        ss = _norm_sipsung(mt.get("sipsung"))
        if ss:
            weights_10[ss] = weights_10.get(ss, 0.0) + 1.5

    dominant_sipsung = [
        k for k, _ in sorted(weights_10.items(), key=lambda kv: (-kv[1], -counts_10.get(kv[0], 0)))
    ][:3]

    # 2) 17장 육친궁(六親宮) 매핑 (전통 궁성 + 박주현 신궁성이론)
    def _p_ss(p_key: str, part: str) -> str:
        val = (pillars.get(p_key, {}).get("sipsung") or {}).get(part) or "-"
        return "겁재" if val == "비겁" else val

    yukchin_palaces = {
        "year": {
            "palace": "년주궁 (조상·사회궁)",
            "new_theory": "년간 편재궁 · 년지 정인궁",
            "actual": f"년간 {_p_ss('year', 'gan')} / 년지 {_p_ss('year', 'ji')}",
        },
        "month": {
            "palace": "월주궁 (부모·직업궁)",
            "new_theory": "월간 식신궁(표현) · 월지 정관궁(직장·남편)",
            "actual": f"월간 {_p_ss('month', 'gan')} / 월지 {_p_ss('month', 'ji')}",
        },
        "day": {
            "palace": "일주궁 (본인·배우자궁)",
            "new_theory": "일간 주체궁 · 일지 정재/정관궁(배우자·신체)",
            "actual": f"일간 나(日主) / 일지 {_p_ss('day', 'ji')}",
        },
        "hour": {
            "palace": "시주궁 (자식·말년궁)",
            "new_theory": "시간 편인궁(종교) · 시지 상관궁(자식)",
            "actual": "시간 미상" if unknown_time else f"시간 {_p_ss('hour', 'gan')} / 시지 {_p_ss('hour', 'ji')}",
        },
    }

    # 3) 16장 성별 기준 육친 매핑
    present_set = set(counts_10.keys())
    if is_female:
        gender_map = [
            ("남편·배우자", ["정관"]),
            ("이성·애인", ["편관"]),
            ("자식", ["식신", "상관"]),
            ("어머니", ["정인"]),
            ("아버지·시어머니", ["편재"]),
            ("형제·동업자", ["비견", "겁재"]),
        ]
    else:
        gender_map = [
            ("처·배우자", ["정재"]),
            ("아버지·애인", ["편재"]),
            ("자식·직장", ["정관", "편관"]),
            ("어머니", ["정인"]),
            ("장모", ["식신"]),
            ("형제·동업자", ["비견", "겁재"]),
        ]

    gender_yukchin = [
        {
            "role": role,
            "sipsung": "·".join(ss_list),
            "present": any(s in present_set for s in ss_list),
        }
        for role, ss_list in gender_map
    ]

    group_summary = " · ".join(f"{g}{cnt}" for g, cnt in group_counts.items())
    dom_text = ", ".join(dominant_sipsung) if dominant_sipsung else "-"
    return {
        "dominant_sipsung": dominant_sipsung,
        "counts_10": counts_10,
        "group_counts": group_counts,
        "group_summary": group_summary,
        "yukchin_palaces": yukchin_palaces,
        "gender_yukchin": gender_yukchin,
        "label": f"주도 십성: {dom_text} ({group_summary})",
        "palace_label": (
            f"년({yukchin_palaces['year']['actual']}) · "
            f"월({yukchin_palaces['month']['actual']}) · "
            f"일지({_p_ss('day', 'ji')}=배우자궁)"
        ),
    }


_OHENG_ORGAN_MAP: dict[str, dict[str, str]] = {
    "木": {"kr": "목(木)", "organ": "간장·담낭", "trait": "의욕·추진력·스트레스 민감", "care": "과로·분노 조절 및 녹색 채소·스트레칭"},
    "火": {"kr": "화(火)", "organ": "심장·소장", "trait": "사고력·열정·혈압/수면", "care": "심열·카페인 조절 및 충분한 수면·수분"},
    "土": {"kr": "토(土)", "organ": "위장·비장", "trait": "소화력·안정감·습기", "care": "규칙적 식사·과식 주의 및 복부 보온"},
    "金": {"kr": "금(金)", "organ": "폐장·대장", "trait": "호흡기·피부·감성/분위기", "care": "유산소 호흡 운동·건조 방지 및 기분 전환"},
    "水": {"kr": "수(水)", "organ": "신장·방광", "trait": "회복력·수분·냉기/체온", "care": "하체 보온·수분 섭취 및 야간 휴식 확보"},
}


def _compute_constitution_health_profile(result: dict[str, Any], unknown_time: bool) -> dict[str, Any]:
    """2권 제1장(02~07) 오행-오장(五臟) 장기 매핑 + 계절/출생시간 한열 체질 + 대운·세운 건강 조후 분석."""
    oh_raw = result.get("oh_summary", {})
    oh_counts = {
        "木": int(oh_raw.get("木", 0)),
        "火": int(oh_raw.get("火", 0)),
        "土": int(oh_raw.get("土", 0)),
        "金": int(oh_raw.get("金", oh_raw.get("金", 0))),
        "水": int(oh_raw.get("水", 0)),
    }

    # 1) 오행 과다(>=3) / 부족(0) → 인체 오장 취약·주의 포인트 매핑
    organ_alerts: list[dict[str, str]] = []
    lacking_els: list[str] = []
    excess_els: list[str] = []
    for el, cnt in oh_counts.items():
        meta = _OHENG_ORGAN_MAP[el]
        if cnt == 0:
            lacking_els.append(el)
            organ_alerts.append({
                "element": el,
                "status": "부족(0)",
                "organ": meta["organ"],
                "note": f"{meta['kr']} 부족 → {meta['organ']} 보완 필요 ({meta['care']})",
            })
        elif cnt >= 3:
            excess_els.append(el)
            organ_alerts.append({
                "element": el,
                "status": f"과다({cnt})",
                "organ": meta["organ"],
                "note": f"{meta['kr']} 과다({cnt}) → {meta['organ']} 과부하 주의 ({meta['care']})",
            })

    # 2) 출생 계절(월지) × 출생 시간대(시지) + 2권 44장 8글자 정량 열조(熱燥)·한습(寒濕) 조후 분석
    pillars = result.get("pillars", {})
    month_ji = pillars.get("month", {}).get("ji", "")
    hour_ji = "" if unknown_time else pillars.get("hour", {}).get("ji", "")
    day_ganji_kr = pillars.get("day", {}).get("ganji_kr", "")

    warm_stems = {"甲", "乙", "丙", "丁", "戊"}
    cool_stems = {"己", "庚", "辛", "壬", "癸"}
    warm_branches = {"寅", "卯", "巳", "午", "未", "戌"}
    cool_branches = {"申", "酉", "亥", "子", "丑", "辰"}
    p_keys = ("year", "month", "day") if unknown_time else ("year", "month", "day", "hour")
    warm_cnt = 0
    cool_cnt = 0
    for pk in p_keys:
        g_ch = pillars.get(pk, {}).get("gan", "")
        j_ch = pillars.get(pk, {}).get("ji", "")
        if g_ch in warm_stems:
            warm_cnt += 1
        elif g_ch in cool_stems:
            cool_cnt += 1
        if j_ch in warm_branches:
            warm_cnt += 1
        elif j_ch in cool_branches:
            cool_cnt += 1

    if warm_cnt - cool_cnt >= 2:
        johu_balance = f"열조 편중(열조{warm_cnt}:한습{cool_cnt})"
    elif cool_cnt - warm_cnt >= 2:
        johu_balance = f"한습 편중(열조{warm_cnt}:한습{cool_cnt})"
    else:
        johu_balance = f"한난 균형(열조{warm_cnt}:한습{cool_cnt})"

    season_map = {
        "寅": "봄(온기)", "卯": "봄(온기)", "辰": "봄(환절)",
        "巳": "여름(열기)", "午": "여름(열기)", "未": "여름(조열)",
        "申": "가을(서늘)", "酉": "가을(서늘)", "戌": "가을(건조)",
        "亥": "겨울(한랭)", "子": "겨울(한랭)", "丑": "겨울(한습)",
    }
    season_label = season_map.get(month_ji, "계절")
    is_summer = month_ji in ("巳", "午", "未")
    is_winter = month_ji in ("亥", "子", "丑")
    is_autumn = month_ji in ("申", "酉", "戌")
    is_midday = hour_ji in ("巳", "午", "未")
    is_midnight = hour_ji in ("亥", "子", "丑")
    is_chuksi = hour_ji == "丑"

    active_conditions: list[str] = [
        "인체 오장(五臟)의 발달과 성격 발현",
        "10년~12년 주기의 운세 순환",
        "사주 원국과 대운(행운)의 관계",
        "인체 내 수(水)와 화(火)의 균형",
    ]
    if day_ganji_kr == "무오":
        active_conditions.append("무오 일주 출생자")

    thermal_notes: list[str] = []
    if is_summer and is_midday:
        thermal_type = "열성(여름 한낮)"
        thermal_notes.append("한여름 한낮 출생으로 열기가 강해 수(水·신장) 수분 보충·열기 분산 필수")
        active_conditions.extend(["한여름(음력 오뉴월) 한낮 출생", "한여름·대낮에 태어나 사주가 뜨거운 경우"])
    elif is_winter and is_midnight:
        thermal_type = "한랭(겨울 한밤중)"
        thermal_notes.append("한겨울 한밤중 출생으로 냉기가 강해 화(火·심장) 온기 보온·순환 관리 필수")
        active_conditions.extend(["겨울 한밤중 출생", "추운 겨울·한밤중에 태어나 사주가 찬 경우", "가을·겨울·밤에 태어난 사주가 대운을 만날 때"])
    elif is_summer:
        thermal_type = "온열 우세(여름생)"
        thermal_notes.append("여름 계절의 열기가 우세해 수(水) 기운으로 심열·갈증을 식히는 조후가 유리")
        if warm_cnt - cool_cnt >= 2:
            active_conditions.append("한여름·대낮에 태어나 사주가 뜨거운 경우")
    elif is_winter:
        thermal_type = "한습 우세(겨울생)"
        thermal_notes.append("겨울 계절의 냉기가 우세해 화(火)·목(木) 온기로 혈액순환·체온을 높이는 조후가 유리")
        active_conditions.extend(["추운 겨울·한밤중에 태어나 사주가 찬 경우", "가을·겨울·밤에 태어난 사주가 대운을 만날 때"])
    else:
        thermal_type = f"중화({season_label})"
        thermal_notes.append(f"{season_label} 출생 · 원국 조후 {johu_balance} 기준으로 과다·부족 오장 중심 관리 권장")
        if is_autumn or is_midnight:
            active_conditions.append("가을·겨울·밤에 태어난 사주가 대운을 만날 때")

    if is_chuksi:
        thermal_notes.append("축시(새벽 1~3시) 출생: 하루 중 체온 최저·수기 극성 시간대로 충분한 숙면·보온 중요")
        active_conditions.append("축시(새벽 1~3시) 출생")

    # 3) 현재 대운 · 올해 세운 오행과 원국 오장/한열·8글자 조후 대조
    timing = _find_current_daeun_and_saeun(result)
    luck_health_notes: list[str] = []
    for layer_name, layer_key in (("현재 대운", "current_daeun"), ("올해 세운", "current_saeun")):
        layer = timing.get(layer_key) or {}
        if not layer:
            continue
        gj = layer.get("ganji", "")
        oh_g = layer.get("oh_gan", "")
        oh_j = layer.get("oh_ji", "")
        if not oh_g and len(gj) >= 1 and gj[0] in GAN:
            oh_g = GAN_OH[GAN.index(gj[0])][0]
        if not oh_j and len(gj) >= 2 and gj[1] in JI:
            oh_j = JI_OH[JI.index(gj[1])][0]
        if oh_g == "金":
            oh_g = "金"
        if oh_j == "金":
            oh_j = "金"
        els = [e for e in (oh_g, oh_j) if e in _OHENG_ORGAN_MAP]
        for el in dict.fromkeys(els):
            meta = _OHENG_ORGAN_MAP[el]
            if el in lacking_els:
                luck_health_notes.append(f"{layer_name}({gj})의 {meta['kr']}이 원국 부족 장기({meta['organ']})를 보완")
            elif el in excess_els:
                luck_health_notes.append(f"{layer_name}({gj})의 {meta['kr']}이 과다 오행과 중첩 → {meta['organ']} 과로·컨디션 주의")
        # 2권 44장 기준 대운·세운 지지 열조/한습 조후 판정
        l_ji = gj[1] if len(gj) >= 2 else ""
        if "한습 편중" in johu_balance and l_ji in warm_branches:
            luck_health_notes.append(f"{layer_name}({gj}) 열조 지지 유입 → 한습 원국 조후 대길·활력 상승")
        elif "열조 편중" in johu_balance and l_ji in cool_branches:
            luck_health_notes.append(f"{layer_name}({gj}) 한습 지지 유입 → 열조 원국 열기 완화·균형 회복")
        elif ("열성" in thermal_type or "온열" in thermal_type) and "火" in els:
            luck_health_notes.append(f"{layer_name}({gj}) 화(火) 열기 가중 → 수분·수면·심열 관리 강화")
        elif ("한랭" in thermal_type or "한습" in thermal_type) and "水" in els:
            luck_health_notes.append(f"{layer_name}({gj}) 수(水) 냉기 가중 → 보온·온열 운동으로 순환 유지")

    organ_short = ", ".join(f"{a['organ']}({a['status']})" for a in organ_alerts[:3]) if organ_alerts else "오행 오장 고른 분포"
    label = f"{thermal_type} · {johu_balance} · 관리 장기: {organ_short}"

    return {
        "thermal_type": thermal_type,
        "warm_count": warm_cnt,
        "cool_count": cool_cnt,
        "johu_balance": johu_balance,
        "thermal_notes": thermal_notes,
        "organ_alerts": organ_alerts,
        "luck_health_notes": luck_health_notes[:4],
        "active_conditions": active_conditions,
        "label": label,
    }


def _compute_extended_shinsal(result: dict[str, Any], unknown_time: bool) -> dict[str, Any]:
    """11권(명리신론)·13권(사주정설) 기준 만세력 보강 신살 19종 (길신 10종 + 실전 특수살 9종) 정밀 산출."""
    pillars = result.get("pillars", {})
    p_keys = ("year", "month", "day") if unknown_time else ("year", "month", "day", "hour")
    pos_kr = {"year": "년", "month": "월", "day": "일", "hour": "시"}

    stems = {k: pillars.get(k, {}).get("gan", "") for k in p_keys}
    branches = {k: pillars.get(k, {}).get("ji", "") for k in p_keys}
    ganjis = {k: pillars.get(k, {}).get("ganji", "") for k in p_keys}
    all_stems = set(stems.values())
    all_branches = set(branches.values())
    all_chars = all_stems | all_branches

    dg = stems.get("day", "")
    dj = branches.get("day", "")
    mj = branches.get("month", "")
    yj = branches.get("year", "")
    day_gj = ganjis.get("day", "")

    gilsin: list[dict[str, str]] = []
    special_sal: list[dict[str, str]] = []
    matched_keys: list[str] = []
    by_pillar: dict[str, dict[str, list[str]]] = {
        k: {"gilsin": [], "special": []} for k in ("year", "month", "day", "hour")
    }

    def _add_pillar_tag(p_key: str, bucket: str, name: str) -> None:
        if p_key in by_pillar and name not in by_pillar[p_key][bucket]:
            by_pillar[p_key][bucket].append(name)

    def _add(target_list: list[dict[str, str]], key: str, label: str, where: str) -> None:
        target_list.append({"key": key, "label": label, "where": where})
        if key not in matched_keys:
            matched_keys.append(key)

    def _find_branch_keys(targets: tuple[str, ...] | set[str] | str) -> list[str]:
        tset = {targets} if isinstance(targets, str) else set(targets)
        return [k for k in p_keys if branches.get(k) in tset]

    def _find_branch_pos(targets: tuple[str, ...] | set[str] | str) -> list[str]:
        return [pos_kr[k] for k in _find_branch_keys(targets)]

    # --- 길신 9종 ---
    # 1) 천을귀인 (일간 기준 사지)
    cheon_eul = {
        "甲": ("丑", "未"), "戊": ("丑", "未"), "庚": ("丑", "未"),
        "乙": ("子", "申"), "己": ("子", "申"),
        "丙": ("亥", "酉"), "丁": ("亥", "酉"),
        "辛": ("午", "寅"), "壬": ("巳", "卯"), "癸": ("巳", "卯"),
    }
    if pos := _find_branch_keys(cheon_eul.get(dg, ())):
        _add(gilsin, "천을귀인", f"천을귀인({','.join(pos_kr[k] for k in pos)}지)", ",".join(pos_kr[k] for k in pos))
        for k in pos:
            _add_pillar_tag(k, "gilsin", "천을귀인")

    # 2) 월덕귀인 (월지 기준 천간)
    woldeok = {
        "亥": "甲", "卯": "甲", "未": "甲",
        "寅": "丙", "午": "丙", "戌": "丙",
        "巳": "庚", "酉": "庚", "丑": "庚",
        "申": "壬", "子": "壬", "辰": "壬",
    }
    wd_t = woldeok.get(mj, "")
    if wd_t and (wkeys := [k for k in p_keys if stems.get(k) == wd_t]):
        wpos = [pos_kr[k] for k in wkeys]
        _add(gilsin, "월덕귀인", f"월덕귀인({','.join(wpos)}간)", ",".join(wpos))
        for k in wkeys:
            _add_pillar_tag(k, "gilsin", "월덕귀인")

    # 3) 천덕귀인 (월지 기준 천간·지지)
    cheondeok = {
        "寅": "丁", "卯": "申", "辰": "壬", "巳": "辛", "午": "亥", "未": "甲",
        "申": "癸", "酉": "寅", "戌": "丙", "亥": "乙", "子": "巳", "丑": "庚",
    }
    cd_t = cheondeok.get(mj, "")
    if cd_t and cd_t in all_chars:
        _add(gilsin, "천덕귀인", f"천덕귀인({cd_t})", cd_t)
        for k in p_keys:
            if stems.get(k) == cd_t or branches.get(k) == cd_t:
                _add_pillar_tag(k, "gilsin", "천덕귀인")

    # 4) 문창귀인 (일간 기준 사지)
    munchang = {"甲": "巳", "乙": "午", "丙": "申", "戊": "申", "丁": "酉", "己": "酉", "庚": "亥", "辛": "子", "壬": "寅", "癸": "卯"}
    if pos := _find_branch_keys(munchang.get(dg, "")):
        _add(gilsin, "문창귀인", f"문창귀인({','.join(pos_kr[k] for k in pos)}지)", ",".join(pos_kr[k] for k in pos))
        for k in pos:
            _add_pillar_tag(k, "gilsin", "문창귀인")

    # 5) 금여 (일간 기준 사지)
    geumyeo = {"甲": "辰", "乙": "巳", "丙": "未", "戊": "未", "丁": "申", "己": "申", "庚": "戌", "辛": "亥", "壬": "丑", "癸": "寅"}
    if pos := _find_branch_keys(geumyeo.get(dg, "")):
        _add(gilsin, "금여", f"금여록({','.join(pos_kr[k] for k in pos)}지)", ",".join(pos_kr[k] for k in pos))
        for k in pos:
            _add_pillar_tag(k, "gilsin", "금여록")

    # 6) 건록 (일간 기준 임관지)
    geonrok = {"甲": "寅", "乙": "卯", "丙": "巳", "戊": "巳", "丁": "午", "己": "午", "庚": "申", "辛": "酉", "壬": "亥", "癸": "子"}
    if pos := _find_branch_keys(geonrok.get(dg, "")):
        _add(gilsin, "건록", f"건록({','.join(pos_kr[k] for k in pos)}지)", ",".join(pos_kr[k] for k in pos))
        for k in pos:
            _add_pillar_tag(k, "gilsin", "건록")

    # 7) 삼기귀인 (천간 3자 정순 배열: 천상 甲戊庚 / 인중 辛壬癸 / 지하 乙丙丁)
    stem_seq = [stems.get(k, "") for k in p_keys]
    for s_name, triple in (("천상삼기", ("甲", "戊", "庚")), ("인중삼기", ("辛", "壬", "癸")), ("지하삼기", ("乙", "丙", "丁"))):
        for i in range(len(stem_seq) - 2):
            if tuple(stem_seq[i : i + 3]) == triple:
                _add(gilsin, "삼기귀인", f"삼기귀인({s_name})", s_name)
                for j_idx in range(i, i + 3):
                    _add_pillar_tag(p_keys[j_idx], "gilsin", "삼기귀인")
                break

    # 8) 천사일 (월지 계절 기준 일주)
    cheonsa = {
        "寅": "戊寅", "卯": "戊寅", "辰": "戊寅",
        "巳": "甲午", "午": "甲午", "未": "甲午",
        "申": "戊申", "酉": "戊申", "戌": "戊申",
        "亥": "甲子", "子": "甲子", "丑": "甲子",
    }
    if day_gj and cheonsa.get(mj) == day_gj:
        _add(gilsin, "천사일", f"천사일({day_gj})", "일주")
        _add_pillar_tag("day", "gilsin", "천사일")

    # 9) 천의성 (월지 바로 앞 지지)
    cheoneui = {
        "寅": "丑", "卯": "寅", "辰": "卯", "巳": "辰", "午": "巳", "未": "午",
        "申": "未", "酉": "申", "戌": "酉", "亥": "戌", "子": "亥", "丑": "子",
    }
    if pos := _find_branch_keys(cheoneui.get(mj, "")):
        _add(gilsin, "천의성", f"천의성({','.join(pos_kr[k] for k in pos)}지)", ",".join(pos_kr[k] for k in pos))
        for k in pos:
            _add_pillar_tag(k, "gilsin", "천의성")

    # 10) 암록(暗祿): 일간 건록(임관지)과 육합하는 지지 (13권 사주정설 · 보이지 않는 재복·귀인 조력)
    amrok = {"甲": "亥", "乙": "戌", "丙": "申", "戊": "申", "丁": "未", "己": "未", "庚": "巳", "辛": "辰", "壬": "寅", "癸": "丑"}
    if pos := _find_branch_keys(amrok.get(dg, "")):
        _add(gilsin, "암록", f"암록({','.join(pos_kr[k] for k in pos)}지)", ",".join(pos_kr[k] for k in pos))
        for k in pos:
            _add_pillar_tag(k, "gilsin", "암록")

    # 11) 태극귀인 (일간 기준 사지)
    taegeuk = {
        "甲": ("子", "午"), "乙": ("子", "午"),
        "丙": ("卯", "酉"), "丁": ("卯", "酉"),
        "戊": ("辰", "戌", "丑", "未"), "己": ("辰", "戌", "丑", "未"),
        "庚": ("寅", "亥"), "辛": ("寅", "亥"),
        "壬": ("巳", "申"), "癸": ("巳", "申"),
    }
    if pos := _find_branch_keys(taegeuk.get(dg, ())):
        _add(gilsin, "태극귀인", f"태극귀인({','.join(pos_kr[k] for k in pos)}지)", ",".join(pos_kr[k] for k in pos))
        for k in pos:
            _add_pillar_tag(k, "gilsin", "태극귀인")

    # 12) 학당귀인 (일간 기준 사지)
    hakdang = {"甲": "亥", "乙": "午", "丙": "寅", "丁": "酉", "戊": "寅", "己": "酉", "庚": "巳", "辛": "子", "壬": "申", "癸": "卯"}
    if pos := _find_branch_keys(hakdang.get(dg, "")):
        _add(gilsin, "학당귀인", f"학당귀인({','.join(pos_kr[k] for k in pos)}지)", ",".join(pos_kr[k] for k in pos))
        for k in pos:
            _add_pillar_tag(k, "gilsin", "학당귀인")

    # 13) 문곡귀인 (일간 기준 사지)
    mungok = {"甲": "亥", "乙": "子", "丙": "寅", "丁": "卯", "戊": "寅", "己": "卯", "庚": "巳", "辛": "午", "壬": "申", "癸": "酉"}
    if pos := _find_branch_keys(mungok.get(dg, "")):
        _add(gilsin, "문곡귀인", f"문곡귀인({','.join(pos_kr[k] for k in pos)}지)", ",".join(pos_kr[k] for k in pos))
        for k in pos:
            _add_pillar_tag(k, "gilsin", "문곡귀인")

    # 14) 천주귀인 (일간 기준 사지 · 식복/재복)
    cheonju = {"甲": "巳", "乙": "午", "丙": "巳", "丁": "午", "戊": "申", "己": "酉", "庚": "亥", "辛": "子", "壬": "寅", "癸": "卯"}
    if pos := _find_branch_keys(cheonju.get(dg, "")):
        _add(gilsin, "천주귀인", f"천주귀인({','.join(pos_kr[k] for k in pos)}지)", ",".join(pos_kr[k] for k in pos))
        for k in pos:
            _add_pillar_tag(k, "gilsin", "천주귀인")

    # 15) 복성귀인 (일간 기준 사지 · 수복/평안)
    bokseong = {"甲": "寅", "乙": "丑", "丙": "子", "丁": "酉", "戊": "申", "己": "未", "庚": "午", "辛": "巳", "壬": "辰", "癸": "卯"}
    if pos := _find_branch_keys(bokseong.get(dg, "")):
        _add(gilsin, "복성귀인", f"복성귀인({','.join(pos_kr[k] for k in pos)}지)", ",".join(pos_kr[k] for k in pos))
        for k in pos:
            _add_pillar_tag(k, "gilsin", "복성귀인")

    # --- 실전 특수살 9종 ---
    # 10) 백호대살 (7개 간지)
    baekho_set = {"甲辰", "乙未", "丙戌", "丁丑", "戊辰", "壬戌", "癸丑"}
    if bkeys := [k for k in p_keys if ganjis.get(k) in baekho_set]:
        bpos = [pos_kr[k] for k in bkeys]
        _add(special_sal, "백호대살", f"백호대살({','.join(bpos)}주)", ",".join(bpos))
        for k in bkeys:
            _add_pillar_tag(k, "special", "백호대살")

    # 11) 괴강살 (5개 간지)
    goegang_set = {"庚辰", "庚戌", "壬辰", "壬戌", "戊戌"}
    if gkeys := [k for k in p_keys if ganjis.get(k) in goegang_set]:
        gpos = [pos_kr[k] for k in gkeys]
        _add(special_sal, "괴강살", f"괴강살({','.join(gpos)}주)", ",".join(gpos))
        for k in gkeys:
            _add_pillar_tag(k, "special", "괴강살")

    # 12) 귀문관살 (6쌍 조합)
    guimun_pairs = ({"子", "酉"}, {"丑", "午"}, {"寅", "未"}, {"卯", "申"}, {"辰", "亥"}, {"巳", "戌"})
    gm_hits = ["".join(sorted(pair)) for pair in guimun_pairs if pair.issubset(all_branches)]
    if gm_hits:
        _add(special_sal, "귀문관살", f"귀문관살({','.join(gm_hits)})", ",".join(gm_hits))
        for pair in guimun_pairs:
            if pair.issubset(all_branches):
                for k in p_keys:
                    if branches.get(k) in pair:
                        _add_pillar_tag(k, "special", "귀문관살")

    # 13) 홍염살 (일간 기준 사지)
    hongyeom = {"甲": "午", "乙": "午", "丙": "寅", "丁": "未", "戊": "辰", "己": "辰", "庚": "戌", "辛": "酉", "壬": "子", "癸": "申"}
    if pos := _find_branch_keys(hongyeom.get(dg, "")):
        _add(special_sal, "홍염살", f"홍염살({','.join(pos_kr[k] for k in pos)}지)", ",".join(pos_kr[k] for k in pos))
        for k in pos:
            _add_pillar_tag(k, "special", "홍염살")

    # 14) 현침살 (甲·申·卯·午·辛 2자 이상 포함 시 표시)
    hc_chars = [ch for ch in (list(stems.values()) + list(branches.values())) if ch in ("甲", "申", "卯", "午", "辛")]
    if len(hc_chars) >= 2:
        _add(special_sal, "현침살", f"현침살({''.join(hc_chars)})", "".join(hc_chars))
        for k in p_keys:
            if stems.get(k) in ("甲", "辛") or branches.get(k) in ("申", "卯", "午"):
                _add_pillar_tag(k, "special", "현침살")

    # 15) 고진과숙 (년지·일지 모두 기준 사지)
    gojin_map = {
        "寅": ("巳", "丑"), "卯": ("巳", "丑"), "辰": ("巳", "丑"),
        "巳": ("申", "辰"), "午": ("申", "辰"), "未": ("申", "辰"),
        "申": ("亥", "未"), "酉": ("亥", "未"), "戌": ("亥", "未"),
        "亥": ("寅", "戌"), "子": ("寅", "戌"), "丑": ("寅", "戌"),
    }
    gj_hits: list[str] = []
    for base_lbl, base_b in (("년", yj), ("일", dj)):
        gj_t, gs_t = gojin_map.get(base_b, ("", ""))
        if gj_t and gj_t in all_branches and f"고진({gj_t})" not in gj_hits:
            gj_hits.append(f"고진({gj_t})")
            for k in _find_branch_keys(gj_t):
                _add_pillar_tag(k, "special", "고진살")
        if gs_t and gs_t in all_branches and f"과숙({gs_t})" not in gj_hits:
            gj_hits.append(f"과숙({gs_t})")
            for k in _find_branch_keys(gs_t):
                _add_pillar_tag(k, "special", "과숙살")
    if gj_hits:
        _add(special_sal, "고진과숙", f"고진과숙({','.join(gj_hits)})", ",".join(gj_hits))

    # 16) 음착양차 (일주 기준)
    eumchak = {"丁未", "丁丑", "辛卯", "辛酉", "癸巳", "癸亥"}
    yangcha = {"丙子", "丙午", "戊寅", "戊申", "壬辰", "壬戌"}
    if day_gj in eumchak:
        _add(special_sal, "음착양차", f"음착살({day_gj}일)", "일주")
        _add_pillar_tag("day", "special", "음착살")
    elif day_gj in yangcha:
        _add(special_sal, "음착양차", f"양차살({day_gj}일)", "일주")
        _add_pillar_tag("day", "special", "양차살")

    # 17) 천라지망 (戌亥 천라 / 辰巳 지망)
    cj_hits = []
    if {"戌", "亥"}.issubset(all_branches):
        cj_hits.append("천라(戌亥)")
        for k in _find_branch_keys(("戌", "亥")):
            _add_pillar_tag(k, "special", "천라지망")
    if {"辰", "巳"}.issubset(all_branches):
        cj_hits.append("지망(辰巳)")
        for k in _find_branch_keys(("辰", "巳")):
            _add_pillar_tag(k, "special", "천라지망")
    if cj_hits:
        _add(special_sal, "천라지망", f"천라지망({','.join(cj_hits)})", ",".join(cj_hits))

    # 18) 탕화살 (일지 기준 사지: 寅→寅巳申, 午→辰午丑, 丑→午戌未)
    tanghwa = {"寅": {"寅", "巳", "申"}, "午": {"辰", "午", "丑"}, "丑": {"午", "戌", "未"}}
    if dj in tanghwa:
        other_b = {branches[k] for k in p_keys if k != "day"}
        th_hit = tanghwa[dj] & other_b
        if th_hit:
            _add(special_sal, "탕화살", f"탕화살({dj}일·{''.join(sorted(th_hit))})", "".join(sorted(th_hit)))
            for k in p_keys:
                if k != "day" and branches.get(k) in th_hit:
                    _add_pillar_tag(k, "special", "탕화살")

    # 19~21) 원국 실제 발현 양인살 · 원진살 · 공망 (extra 참조 지지 중 실제 4주에 존재하는 경우 특수살 배지 표시)
    extra = result.get("extra", {}) or {}
    yi_b = extra.get("yangin")
    if yi_b and (pos := _find_branch_keys(yi_b)):
        _add(special_sal, "양인살", f"양인살({','.join(pos_kr[k] for k in pos)}지·{yi_b})", ",".join(pos_kr[k] for k in pos))
        for k in pos:
            _add_pillar_tag(k, "special", "양인살")
    wj_b = extra.get("wonjin")
    if wj_b and (pos := _find_branch_keys(wj_b)):
        _add(special_sal, "원진살", f"원진살({','.join(pos_kr[k] for k in pos)}지·{wj_b})", ",".join(pos_kr[k] for k in pos))
        for k in pos:
            _add_pillar_tag(k, "special", "원진살")
    gm_list = extra.get("gongmang") or []
    if gm_list and (pos := [k for k in p_keys if k != "day" and branches.get(k) in gm_list]):
        _add(special_sal, "공망", f"공망({','.join(pos_kr[k] for k in pos)}지)", ",".join(pos_kr[k] for k in pos))
        for k in pos:
            _add_pillar_tag(k, "special", "공망")

    return {
        "gilsin": gilsin,
        "special_sal": special_sal,
        "keys": matched_keys,
        "gilsin_labels": [x["label"] for x in gilsin],
        "special_labels": [x["label"] for x in special_sal],
        "by_pillar": by_pillar,
    }


def _enrich_pillars_for_table(result: dict[str, Any], unknown_time: bool) -> None:
    """원국표 고도화용 데이터 보강: 지장간 각 글자 십성, 자좌 12운성, 공망 지지 십성."""
    pillars = result.get("pillars", {})
    day_gan_idx = pillars.get("day", {}).get("gan_idx")
    if day_gan_idx is None:
        return

    stage_labels = ("초", "중", "정")
    p_keys = ("year", "month", "day") if unknown_time else ("year", "month", "day", "hour")
    for k in p_keys:
        p = pillars.get(k)
        if not p or p.get("unknown"):
            continue
        jjg = p.get("jijanggan") or {}
        stems = jjg.get("stems") or []
        dom_idx = jjg.get("dominant_index")
        items = []
        for idx, st in enumerate(stems):
            if not st or st == "-" or st not in GAN:
                continue
            g_idx = GAN.index(st)
            raw_ss = get_sipsung(day_gan_idx, g_idx)
            ss = "겁재" if raw_ss == "비겁" else raw_ss
            oh_raw = GAN_OH[g_idx]
            oh_el = oh_raw[0] if isinstance(oh_raw, (tuple, list)) else str(oh_raw)
            items.append({
                "stem": st,
                "kr": GAN_KR[g_idx],
                "oh": oh_el,
                "sipsung": ss,
                "stage": stage_labels[idx] if idx < len(stage_labels) else "",
                "dominant": (k == "month" and idx == dom_idx),
            })
        jjg["items"] = items
        p["jijanggan"] = jjg

        # 자좌 12운성 (해당 기둥 천간 기준 해당 지지 12운성)
        g_i = p.get("gan_idx")
        j_i = p.get("ji_idx")
        if g_i is not None and j_i is not None:
            p["un12_self"] = get_un12(g_i, j_i)
        else:
            p["un12_self"] = "-"

    # 공망 지지별 한글·오행·십성
    extra = result.get("extra") or {}
    gm_detail = []
    for b in extra.get("gongmang") or []:
        if b in JI:
            ji_idx = JI.index(b)
            main_st = (get_jijanggan(ji_idx, 15).get("stems") or [""])[-1]
            raw_ss = get_sipsung(day_gan_idx, GAN.index(main_st)) if main_st in GAN else "-"
            ss = "겁재" if raw_ss == "비겁" else raw_ss
            ji_oh_raw = JI_OH[ji_idx]
            ji_oh_el = ji_oh_raw[0] if isinstance(ji_oh_raw, (tuple, list)) else str(ji_oh_raw)
            gm_detail.append({
                "ji": b,
                "kr": JI_KR[ji_idx],
                "oh": ji_oh_el,
                "sipsung": ss,
            })
    extra["gongmang_detail"] = gm_detail
    result["extra"] = extra


def _compute_gyeokguk_profile(result: dict[str, Any], unknown_time: bool) -> dict[str, Any]:
    """12권(자평진전) 정법: 월령 본기·투출 기반 정팔격(8격) + 순용/역용 + 격국별 취운(대운) 키 자동 판정."""
    pillars = result.get("pillars", {})
    dg = pillars.get("day", {}).get("gan", "")
    mj = pillars.get("month", {}).get("ji", "")
    m_ji_ss = _norm_sipsung((pillars.get("month", {}).get("sipsung") or {}).get("ji"))

    # 1) 양인격 (양간 일간이 월지 제왕지: 甲卯·丙午·戊午·庚酉·壬子) / 건록월겁격 (월지 본기가 비견·겁재)
    yangin_month = {("甲", "卯"), ("丙", "午"), ("戊", "午"), ("庚", "酉"), ("壬", "子")}
    ss_to_gyeok = {
        "정관": ("정관격", "정관격_취운", "4길신(순용)"),
        "편관": ("편관격", "편관격_취운", "4흉신(역용)"),
        "정재": ("재격", "재격_취운", "4길신(순용)"),
        "편재": ("재격", "재격_취운", "4길신(순용)"),
        "정인": ("인수격", "인수격_취운", "4길신(순용)"),
        "편인": ("인수격", "인수격_취운", "4길신(순용)"),
        "식신": ("식신격", "식신격_취운", "4길신(순용)"),
        "상관": ("상관격", "상관격_취운", "4흉신(역용)"),
    }

    gyeok_key = ""
    daeun_key = ""
    use_mode = ""
    basis = ""

    if (dg, mj) in yangin_month:
        gyeok_key, daeun_key, use_mode = "양인격", "양인격_취운", "4흉신(역용)"
        basis = f"양간({dg}) 월지 제왕지({mj})"
    elif m_ji_ss in ("비견", "겁재"):
        gyeok_key, daeun_key, use_mode = "건록월겁격", "건록월겁격_취운", "4흉신(역용)"
        basis = f"월지({mj}) 본기 {m_ji_ss}"
    else:
        # 2) 월령 투출(본기→중기→여기 우선) 중 비견·겁재 외 정격 십성 우선 채택
        month_tuchul = result.get("tuchul_summary", {}).get("month_tuchul", [])
        picked_mt = None
        for mt in month_tuchul:
            ss = _norm_sipsung(mt.get("sipsung"))
            if ss in ss_to_gyeok:
                picked_mt = (ss, mt)
                break
        if picked_mt:
            ss, mt = picked_mt
            gyeok_key, daeun_key, use_mode = ss_to_gyeok[ss]
            basis = f"월령 {mt.get('stage', '')} {mt.get('stem', '')}({ss}) 투출"
        elif m_ji_ss in ss_to_gyeok:
            gyeok_key, daeun_key, use_mode = ss_to_gyeok[m_ji_ss]
            basis = f"월령({mj}) 미투출 → 본기 {m_ji_ss} 기준"
        else:
            gyeok_key, daeun_key, use_mode = "건록월겁격", "건록월겁격_취운", "4흉신(역용)"
            basis = f"월지({mj}) 기준"

    return {
        "gyeok_key": gyeok_key,
        "gyeok_name": gyeok_key,
        "daeun_key": daeun_key,
        "use_mode": use_mode,
        "basis": basis,
        "keys": [gyeok_key, daeun_key],
        "label": f"{gyeok_key} · {use_mode} ({basis})",
    }


def _compute_saeun_detail(
    result: dict[str, Any],
    g: int,
    j: int,
    daeun_gan_idx: int | None = None,
    daeun_ji_idx: int | None = None,
) -> dict[str, Any]:
    """특정 세운 간지(g, j)에 대한 합·충·형·파·해, 삼형살·금목상전·유일뿌리충파, 대운+세운 이중중첩(시계바늘 일렬), 위험도 경보 상세 판정."""
    pillars = result["pillars"]
    dg = pillars["day"]["gan"]
    dj = pillars["day"]["ji"]
    mj = pillars["month"]["ji"]
    yj = pillars["year"]["ji"]
    day_gan_idx = pillars["day"]["gan_idx"]
    day_ji_idx = pillars["day"]["ji_idx"]
    year_ji_idx = pillars["year"]["ji_idx"]
    p_keys = [k for k in ("year", "month", "day", "hour") if pillars.get(k, {}).get("ji_idx") is not None]
    natal_branches = {pillars[k]["ji"] for k in p_keys}

    g_ch = GAN[g]
    j_ch = JI[j]
    gj = g_ch + j_ch

    # 1) 지지 본기 십성, 12운성, 12신살(년·일지 기준)
    jjg = get_jijanggan(j, 15)
    main_st = (jjg.get("stems") or [""])[-1]
    sipsung_ji = _norm_sipsung(get_sipsung(day_gan_idx, GAN.index(main_st))) if main_st in GAN else "-"
    un12 = get_un12(day_gan_idx, j)
    s12_year = get_sinsal12(year_ji_idx, j)
    s12_day = get_sinsal12(day_ji_idx, j)

    # 2) 원국 대조 합·충·형·파·해 + 삼합·방합·암합·천간합
    inter = analyze_luck_interaction(result, g, j)

    # 3) 세운 길신(귀인·록) 판정
    gilsin: list[str] = []
    cheon_eul = {"甲": ("丑", "未"), "戊": ("丑", "未"), "庚": ("丑", "未"), "乙": ("子", "申"), "己": ("子", "申"), "丙": ("亥", "酉"), "丁": ("亥", "酉"), "辛": ("午", "寅"), "壬": ("巳", "卯"), "癸": ("巳", "卯")}
    if j_ch in cheon_eul.get(dg, ()):
        gilsin.append("천을귀인")
    woldeok = {"亥": "甲", "卯": "甲", "未": "甲", "寅": "丙", "午": "丙", "戌": "丙", "巳": "庚", "酉": "庚", "丑": "庚", "申": "壬", "子": "壬", "辰": "壬"}
    if g_ch == woldeok.get(mj, ""):
        gilsin.append("월덕귀인")
    cheondeok = {"寅": "丁", "卯": "申", "辰": "壬", "巳": "辛", "午": "亥", "未": "甲", "申": "癸", "酉": "寅", "戌": "丙", "亥": "乙", "子": "巳", "丑": "庚"}
    if cheondeok.get(mj, "") in (g_ch, j_ch):
        gilsin.append("천덕귀인")
    for name, tbl in (
        ("문창귀인", {"甲": "巳", "乙": "午", "丙": "申", "戊": "申", "丁": "酉", "己": "酉", "庚": "亥", "辛": "子", "壬": "寅", "癸": "卯"}),
        ("금여록", {"甲": "辰", "乙": "巳", "丙": "未", "戊": "未", "丁": "申", "己": "申", "庚": "戌", "辛": "亥", "壬": "丑", "癸": "寅"}),
        ("건록", {"甲": "寅", "乙": "卯", "丙": "巳", "戊": "巳", "丁": "午", "己": "午", "庚": "申", "辛": "酉", "壬": "亥", "癸": "子"}),
        ("암록", {"甲": "亥", "乙": "戌", "丙": "申", "戊": "申", "丁": "未", "己": "未", "庚": "巳", "辛": "辰", "壬": "寅", "癸": "丑"}),
        ("학당귀인", {"甲": "亥", "乙": "午", "丙": "寅", "丁": "酉", "戊": "寅", "己": "酉", "庚": "巳", "辛": "子", "壬": "申", "癸": "卯"}),
        ("문곡귀인", {"甲": "亥", "乙": "子", "丙": "寅", "丁": "卯", "戊": "寅", "己": "卯", "庚": "巳", "辛": "午", "壬": "申", "癸": "酉"}),
        ("천주귀인", {"甲": "巳", "乙": "午", "丙": "巳", "丁": "午", "戊": "申", "己": "酉", "庚": "亥", "辛": "子", "壬": "寅", "癸": "卯"}),
        ("복성귀인", {"甲": "寅", "乙": "丑", "丙": "子", "丁": "酉", "戊": "申", "己": "未", "庚": "午", "辛": "巳", "壬": "辰", "癸": "卯"}),
    ):
        if j_ch == tbl.get(dg, ""):
            gilsin.append(name)
    taegeuk = {"甲": ("子", "午"), "乙": ("子", "午"), "丙": ("卯", "酉"), "丁": ("卯", "酉"), "戊": ("辰", "戌", "丑", "未"), "己": ("辰", "戌", "丑", "未"), "庚": ("寅", "亥"), "辛": ("寅", "亥"), "壬": ("巳", "申"), "癸": ("巳", "申")}
    if j_ch in taegeuk.get(dg, ()):
        gilsin.append("태극귀인")
    cheoneui = {"寅": "丑", "卯": "寅", "辰": "卯", "巳": "辰", "午": "巳", "未": "午", "申": "未", "酉": "申", "戌": "酉", "亥": "戌", "子": "亥", "丑": "子"}
    if j_ch == cheoneui.get(mj, ""):
        gilsin.append("천의성")

    # 4) 세운 특수살(흉살·변동살) 판정
    special_sal: list[str] = []
    if gj in {"甲辰", "乙未", "丙戌", "丁丑", "戊辰", "壬戌", "癸丑"}:
        special_sal.append("백호대살")
    if gj in {"庚辰", "庚戌", "壬辰", "壬戌", "戊戌"}:
        special_sal.append("괴강살")
    hongyeom = {"甲": "午", "乙": "午", "丙": "寅", "丁": "未", "戊": "辰", "己": "辰", "庚": "戌", "辛": "酉", "壬": "子", "癸": "申"}
    if j_ch == hongyeom.get(dg, ""):
        special_sal.append("홍염살")
    if gj in {"丁未", "丁丑", "辛卯", "辛酉", "癸巳", "癸亥"}:
        special_sal.append("음착살")
    elif gj in {"丙子", "丙午", "戊寅", "戊申", "壬辰", "壬戌"}:
        special_sal.append("양차살")
    gojin_map = {"寅": ("巳", "丑"), "卯": ("巳", "丑"), "辰": ("巳", "丑"), "巳": ("申", "辰"), "午": ("申", "辰"), "未": ("申", "辰"), "申": ("亥", "未"), "酉": ("亥", "未"), "戌": ("亥", "未"), "亥": ("寅", "戌"), "子": ("寅", "戌"), "丑": ("寅", "戌")}
    for base_b in (yj, dj):
        gj_t, gs_t = gojin_map.get(base_b, ("", ""))
        if j_ch == gj_t and "고진살" not in special_sal:
            special_sal.append("고진살")
        if j_ch == gs_t and "과숙살" not in special_sal:
            special_sal.append("과숙살")
    if (j_ch == "戌" and "亥" in natal_branches) or (j_ch == "亥" and "戌" in natal_branches):
        special_sal.append("천라(戌亥)")
    if (j_ch == "辰" and "巳" in natal_branches) or (j_ch == "巳" and "辰" in natal_branches):
        special_sal.append("지망(辰巳)")
    tanghwa = {"寅": {"寅", "巳", "申"}, "午": {"辰", "午", "丑"}, "丑": {"午", "戌", "未"}}
    if dj in tanghwa and j_ch in tanghwa[dj]:
        special_sal.append("탕화살")
    samjae_map = {
        "申": ("寅", "卯", "辰"), "子": ("寅", "卯", "辰"), "辰": ("寅", "卯", "辰"),
        "寅": ("申", "酉", "戌"), "午": ("申", "酉", "戌"), "戌": ("申", "酉", "戌"),
        "巳": ("亥", "子", "丑"), "酉": ("亥", "子", "丑"), "丑": ("亥", "子", "丑"),
        "亥": ("巳", "午", "未"), "卯": ("巳", "午", "未"), "未": ("巳", "午", "未"),
    }
    sj_tuple = samjae_map.get(yj, ())
    if j_ch in sj_tuple:
        sj_stage = ("들삼재", "눌삼재", "날삼재")[sj_tuple.index(j_ch)]
        special_sal.append(f"삼재({sj_stage})")
    for ev in inter["shinsal"]:
        if "귀문관" in ev:
            special_sal.append(ev)

    # 4-b) 20건 실전 블라인드 대조 보강: 삼형살(寅巳申·丑戌未) 3자 완성 · 금목상전 · 유일 통근 뿌리 충파 · 대운+세운 이중중첩(시계바늘 일렬)
    crisis_signals: list[str] = []
    double_events: list[str] = []
    d_ji_ch = JI[daeun_ji_idx] if daeun_ji_idx is not None else None
    d_gan_ch = GAN[daeun_gan_idx] if daeun_gan_idx is not None else None
    combined_branches = set(natal_branches) | {j_ch} | ({d_ji_ch} if d_ji_ch else set())

    for sh_set, sh_name in (({"寅", "巳", "申"}, "인사신(寅巳申)"), ({"丑", "戌", "未"}, "축술미(丑戌未)")):
        if sh_set.issubset(combined_branches) and not sh_set.issubset(natal_branches):
            if j_ch in sh_set or (d_ji_ch and d_ji_ch in sh_set):
                tag = f"삼형살 완성({sh_name})"
                special_sal.append(tag)
                crisis_signals.append(tag)
                if d_ji_ch and d_ji_ch in sh_set and j_ch in sh_set and not (sh_set - {j_ch}).issubset(natal_branches):
                    double_events.append(f"대운({d_ji_ch})·세운({j_ch}) 시계바늘 일렬 {sh_name} 삼형 완성")

    # 금목상전(金木相戰) 감지 (14권 사고·근골격 시그널)
    natal_stems = {pillars[k]["gan"] for k in p_keys}
    if (
        (g_ch in ("庚", "辛") and (natal_stems & {"甲", "乙"}) and j_ch in ("申", "酉", "寅", "卯"))
        or (g_ch in ("甲", "乙") and (natal_stems & {"庚", "辛"}) and j_ch in ("申", "酉", "寅", "卯"))
        or (j_ch in ("申", "酉") and (natal_branches & {"寅", "卯"}) and any("충" in h for h in inter["hcp"]))
        or (j_ch in ("寅", "卯") and (natal_branches & {"申", "酉"}) and any("충" in h for h in inter["hcp"]))
    ):
        crisis_signals.append("금목상전(교통·근골격·급변 주의)")

    # 일간 유일 통근 뿌리(1개뿐인 근지) 충파 감지
    dg_oh_ch = GAN_OH[day_gan_idx][0]
    root_branches = [pillars[k]["ji"] for k in p_keys if JI_OH[pillars[k]["ji_idx"]][0] == dg_oh_ch]
    if len(root_branches) == 1:
        sole_ji_idx = JI.index(root_branches[0])
        if HAP_CHUNG_PA_HYUNG_HAE[j]["충"] == sole_ji_idx:
            crisis_signals.append(f"유일 뿌리({root_branches[0]}) 충파(기반·건강 중대 주의)")

    # 대운 + 세운 이중 중첩(시계바늘 일렬 · 복음 · 쌍충)
    if gj == pillars["day"]["ganji"]:
        double_events.append(f"일주 복음({gj} 동일): 인생·가정 중대 전환")
    if d_gan_ch and d_ji_ch:
        if (d_gan_ch + d_ji_ch) == gj:
            double_events.append(f"대운·세운 병림 복음({gj} 중첩)")
        elif d_ji_ch == j_ch:
            double_events.append(f"대운·세운 지지 복음({j_ch} 중첩)")
        # 대운 vs 세운 자체 천간충(甲庚·乙辛·丙壬·丁癸) 및 지지충
        cg_chung_pairs = {frozenset({"甲", "庚"}), frozenset({"乙", "辛"}), frozenset({"丙", "壬"}), frozenset({"丁", "癸"})}
        is_ds_cg_chung = frozenset({d_gan_ch, g_ch}) in cg_chung_pairs
        is_ds_ji_chung = HAP_CHUNG_PA_HYUNG_HAE[j]["충"] == daeun_ji_idx
        if is_ds_cg_chung and is_ds_ji_chung:
            double_events.append(f"대운·세운 천극지충({d_gan_ch}{d_ji_ch}↔{gj})")
        elif is_ds_cg_chung:
            double_events.append(f"대운·세운 천간충({d_gan_ch}{g_ch} 충돌)")
        elif is_ds_ji_chung:
            double_events.append(f"대운·세운 지지충({d_ji_ch}{j_ch} 충돌)")
        d_inter = analyze_luck_interaction(result, daeun_gan_idx, daeun_ji_idx)
        d_chung_targets = {h.split(" ")[0] for h in d_inter["hcp"] if "충" in h}
        s_chung_targets = {h.split(" ")[0] for h in inter["hcp"] if "충" in h}
        both_chung = d_chung_targets & s_chung_targets
        if both_chung:
            double_events.append(f"대운·세운 쌍충({','.join(sorted(both_chung))} 이중 타격)")

    # 5) 공망 · 양인 · 원진 · 명궁 · 태원 해당 여부
    extra = result.get("extra", {}) or {}
    is_gongmang = j_ch in (extra.get("gongmang") or [])
    is_yangin = bool(extra.get("yangin") and j_ch == extra.get("yangin"))
    is_wonjin = bool(extra.get("wonjin") and j_ch == extra.get("wonjin"))

    # 6) 종합 위험도 점수 & 경보 등급 (안정·순조 / 주의·점검 / 중대 위기 경보)
    risk_score = 0
    if any("천극지충" in h for h in inter["hcp"]):
        risk_score += 32
        crisis_signals.append("천극지충(직접 충돌·급변)")
    if any("일지 충" in h or "월지 충" in h for h in inter["hcp"]):
        risk_score += 18
    elif any("충(" in h for h in inter["hcp"]):
        risk_score += 10
    if any("삼형살" in c for c in crisis_signals):
        risk_score += 28
    if any("유일 뿌리" in c for c in crisis_signals):
        risk_score += 26
    if any("금목상전" in c for c in crisis_signals):
        risk_score += 14
    if double_events:
        risk_score += 22
    for s_tag in special_sal:
        if any(k in s_tag for k in ("백호", "괴강", "탕화", "삼재", "음착", "양차")):
            risk_score += 8
    if is_gongmang:
        risk_score += 8
    if is_yangin:
        risk_score += 10
    if is_wonjin:
        risk_score += 8
    # 원국 자체 취약성(극단 한습/열조 또는 신약 무근) 가중
    c_lbl = str((result.get("constitution_summary") or {}).get("label", ""))
    if any(tok in c_lbl for tok in ("열조1:", "한습1)", "열조2:", "한습2)", "한랭(겨울")):
        if risk_score >= 16:
            risk_score += 10

    if risk_score >= 44:
        risk_level = "중대 위기 경보"
        risk_summary = "건강 정밀검진·안전 관리·대형 계약/투자 보류가 최우선인 고비 시기입니다."
    elif risk_score >= 22:
        risk_level = "주의·점검 시기"
        risk_summary = "인간관계·재정·컨디션에 변동 변수가 있으므로 무리한 확장보다 점검이 유리합니다."
    else:
        risk_level = "안정·순조"
        risk_summary = "큰 돌발 악재 없이 본래 계획대로 추진하기 무난한 시기입니다."

    def _palace_rel(palace_gj: str | None) -> str:
        if not palace_gj or len(palace_gj) < 2 or palace_gj[1] not in JI:
            return "해당 없음"
        p_ji = JI.index(palace_gj[1])
        rels: list[str] = []
        if gj == palace_gj:
            rels.append(f"복음({palace_gj} 동일)")
        elif j == p_ji:
            rels.append(f"지지 동일({palace_gj})")
        emap = HAP_CHUNG_PA_HYUNG_HAE[j]
        if emap["합"] == p_ji:
            rels.append(f"육합({j_ch}{palace_gj[1]})")
        if emap["충"] == p_ji:
            rels.append(f"충({j_ch}{palace_gj[1]})")
        if emap["형"] == p_ji and j != p_ji:
            rels.append(f"형({j_ch}{palace_gj[1]})")
        if emap["파"] == p_ji:
            rels.append(f"파({j_ch}{palace_gj[1]})")
        if emap["해"] == p_ji:
            rels.append(f"해({j_ch}{palace_gj[1]})")
        return ", ".join(rels) if rels else "해당 없음"

    return {
        "sipsung_ji": sipsung_ji,
        "un12": un12,
        "sinsal12_year": s12_year,
        "sinsal12_day": s12_day,
        "cheongan_hap": inter["cheongan_hap"],
        "samhap": inter["samhap"],
        "banghap": inter["banghap"],
        "amhap": inter["amhap"],
        "hcp": inter["hcp"],
        "gilsin": gilsin,
        "special_sal": special_sal,
        "gongmang": f"해당 ({j_ch} 공망)" if is_gongmang else "해당 없음",
        "is_gongmang": is_gongmang,
        "yangin": f"해당 ({j_ch} 양인)" if is_yangin else "해당 없음",
        "is_yangin": is_yangin,
        "wonjin": f"해당 ({j_ch} 원진)" if is_wonjin else "해당 없음",
        "is_wonjin": is_wonjin,
        "myunggung": _palace_rel(extra.get("muyng_goong")),
        "myunggung_gj": extra.get("muyng_goong") or "-",
        "taewon": _palace_rel(extra.get("taewon")),
        "taewon_gj": extra.get("taewon") or "-",
        "crisis_signals": list(dict.fromkeys(crisis_signals)),
        "double_events": list(dict.fromkeys(double_events)),
        "risk_score": risk_score,
        "risk_level": risk_level,
        "risk_summary": risk_summary,
    }


def _compute_saeun_80(result: dict[str, Any]) -> dict[str, Any]:
    """1대운(대운수 세)부터 시작하는 8대운 × 10년 = 80년 세운 매트릭스 (십성·12운성·12신살·대운중첩·위험도 경보 포함)."""
    start_age: int = result["daeun"]["start_age"]
    birth_year: int = result["input"]["solar"]["year"]
    year_gan: int = result["pillars"]["year"]["gan_idx"]
    year_ji: int = result["pillars"]["year"]["ji_idx"]
    day_gan: int = result["pillars"]["day"]["gan_idx"]
    daeun_pillars = result["daeun"].get("pillars", [])

    # 세로축 나이 끝자리 10개 (1대운 시작 나이의 일의 자리부터 순환)
    age_digits: list[int] = [(start_age + r) % 10 for r in range(10)]

    # 1대운 시작 연도 = 출생년 + (대운수 - 1) (한국 나이 기준)
    offset = start_age - 1
    i_gan = (year_gan + offset) % 10
    i_ji = (year_ji + offset) % 12
    start_solar_year = birth_year + offset

    columns: list[list[dict[str, Any]]] = []
    for col in range(8):
        col_items: list[dict[str, Any]] = []
        d_item = daeun_pillars[col] if col < len(daeun_pillars) else None
        d_g = GAN.index(d_item["gan"]) if d_item and d_item.get("gan") in GAN else None
        d_j = JI.index(d_item["ji"]) if d_item and d_item.get("ji") in JI else None
        for row in range(10):
            idx = col * 10 + row
            g = (i_gan + idx) % 10
            j = (i_ji + idx) % 12
            cal_year = start_solar_year + idx
            korean_age = cal_year - birth_year + 1
            detail = _compute_saeun_detail(result, g, j, daeun_gan_idx=d_g, daeun_ji_idx=d_j)
            col_items.append(
                {
                    "index": idx,
                    "solar_year": cal_year,
                    "korean_age": korean_age,
                    "is_before_birth": cal_year < birth_year,
                    "ganji": GAN[g] + JI[j],
                    "ganji_kr": GAN_KR[g] + JI_KR[j],
                    "gan": GAN[g],
                    "ji": JI[j],
                    "sipsung": _norm_sipsung(get_sipsung(day_gan, g)),
                    "sipsung_ji": detail["sipsung_ji"],
                    "un12": detail["un12"],
                    "sinsal12_year": detail["sinsal12_year"],
                    "sinsal12_day": detail["sinsal12_day"],
                    "oh_gan": GAN_OH[g][0],
                    "oh_ji": JI_OH[j][0],
                    "detail": detail,
                }
            )
        columns.append(col_items)

    return {
        "age_digits": age_digits,
        "columns": columns,
    }


def _select_interpretation_cards(saju_data: dict[str, Any]) -> tuple[list[str], list[dict[str, Any]]]:
    """공식/명식작성법 카드를 제외하고 실전 해석에 쓸 지식 카드를 선별."""
    keys = extract_keys_from_saju(saju_data)
    all_matched = KB.match_cards(keys, condition_filter=None)

    filtered = [
        c for c in all_matched
        if c.get("source_file") not in EXCLUDED_SOURCE_FILES
        and c.get("target_key") not in EXCLUDED_TARGET_KEYS
    ]

    # 기본 카드(condition == "없음") + 천간합·삼합 조건부 카드 + 직업/학과/인간/정신/물질/육친궁 조건 카드 선별
    base_cards = [c for c in filtered if c.get("condition") == "없음"]
    cheongan_conds = set(saju_data.get("cheongan_hap_summary", {}).get("active_conditions", []))
    samhap_conds = set(saju_data.get("samhap_summary", {}).get("active_conditions", []))
    amhap_conds = set(saju_data.get("amhap_summary", {}).get("active_conditions", []))
    tonggeun_conds = set(saju_data.get("tonggeun_summary", {}).get("active_conditions", []))
    tuchul_conds = set(saju_data.get("tuchul_summary", {}).get("active_conditions", []))
    const_conds = set(saju_data.get("constitution_summary", {}).get("active_conditions", []))
    yukchung_conds: set[str] = set()
    hapchung_conds: set[str] = set()

    if "진술충" in keys or "축미충" in keys:
        yukchung_conds.add("고지(진술축미)가 충을 받거나 토가 뿌리 역할을 할 때")
    if "합충관계" in keys:
        hapchung_conds.add("원국에 합과 충이 함께 엉켜 있을 때")

    timing_now = _find_current_daeun_and_saeun(saju_data)
    has_luck_cgc = False
    has_luck_chung_or_hap = False
    for layer_key in ("current_daeun", "current_saeun", "current_wolun", "current_ilun"):
        layer = timing_now.get(layer_key) or {}
        inter = layer.get("interactions") or {}
        if inter.get("samhap"):
            samhap_conds.add("행운(대운·세운)에 의한 삼합 성립 및 파괴")
        for ev in inter.get("hcp", []):
            if "천극지충" in ev:
                has_luck_cgc = True
            if "충(" in ev or "육합(" in ev:
                has_luck_chung_or_hap = True
            if any(x in ev for x in ("辰戌", "戌辰", "丑未", "未丑")):
                yukchung_conds.add("고지(진술축미)가 충을 받거나 토가 뿌리 역할을 할 때")

    if has_luck_chung_or_hap and (
        saju_data.get("cheongan_hap_summary", {}).get("matches")
        or saju_data.get("samhap_summary", {}).get("matches")
        or saju_data.get("hap_chung_pa_hyung_hae_summary", {}).get("matches")
    ):
        hapchung_conds.add("충이 합을 해소하거나 합이 충을 해소할 때")

    if has_luck_cgc and "천극지충" not in keys:
        keys.append("천극지충")
        all_matched = KB.match_cards(keys, condition_filter=None)
        filtered = [
            c for c in all_matched
            if c.get("source_file") not in EXCLUDED_SOURCE_FILES
            and c.get("target_key") not in EXCLUDED_TARGET_KEYS
        ]
        base_cards = [c for c in filtered if c.get("condition") == "없음"]

    if hapchung_conds and "합충관계" not in keys:
        keys.append("합충관계")
        all_matched = KB.match_cards(keys, condition_filter=None)
        filtered = [
            c for c in all_matched
            if c.get("source_file") not in EXCLUDED_SOURCE_FILES
            and c.get("target_key") not in EXCLUDED_TARGET_KEYS
        ]

    interaction_cond_cards = [
        c for c in filtered
        if (c.get("target_key") == "천간합" and c.get("condition") in cheongan_conds)
        or (c.get("target_key") == "삼합" and c.get("condition") in samhap_conds)
        or (c.get("target_key") == "암합" and c.get("condition") in amhap_conds)
        or (c.get("target_key") == "육충" and c.get("condition") in yukchung_conds)
        or (c.get("target_key") == "합충관계" and c.get("condition") in hapchung_conds)
        or (c.get("target_key") in ("통근", "자좌통근", "계절통근") and c.get("condition") in tonggeun_conds)
        or (c.get("target_key") == "투출" and c.get("condition") in tuchul_conds)
        or (c.get("target_key") in ("오행", "대운", "무오", "축토", "화", "수", "조후", "수화") and c.get("condition") in const_conds)
    ]

    # 제5부(16~22장) 주도 십성·성별 기반 사항별 풀이 카드 전용 슬롯 보장
    sp_profile = saju_data.get("sipsung_profile") or _compute_sipsung_and_yukchin_profile(
        saju_data, bool(saju_data.get("input", {}).get("unknown_time", False))
    )
    dominant_ss = sp_profile.get("dominant_sipsung") or []
    gender = str(saju_data.get("input", {}).get("gender", "남"))
    is_female = gender in ("여", "F", "f", "female")
    gender_prefix = "여자의 " if is_female else "남자의 "
    opposite_prefix = "남자의 " if is_female else "여자의 "

    def _pick_domain(chapter_substr: str, limit: int, *, prefer_dominant: bool = True, filter_gender: bool = False) -> list[dict[str, Any]]:
        pool = [
            c for c in filtered
            if chapter_substr in str(c.get("chapter", ""))
            and c.get("condition") != "없음"
        ]
        if filter_gender:
            pool = [c for c in pool if opposite_prefix not in str(c.get("condition", ""))]
            pool.sort(key=lambda c: (0 if gender_prefix in str(c.get("condition", "")) else 1))
        if prefer_dominant and dominant_ss:
            dom_rank = {ss: idx for idx, ss in enumerate(dominant_ss)}
            pool.sort(key=lambda c: (dom_rank.get(c.get("target_key", ""), 99), 0 if gender_prefix in str(c.get("condition", "")) else 1))
        return pool[:limit]

    part5_domain_cards: list[dict[str, Any]] = []
    part5_domain_cards.extend(_pick_domain("2. 인간 주변의 十星", 3, prefer_dominant=False, filter_gender=True))
    part5_domain_cards.extend(_pick_domain("3. 육친궁(六親宮)의 대입", 3, prefer_dominant=False))
    part5_domain_cards.extend(_pick_domain("6. 精神 주변의 十星", 2, prefer_dominant=True))
    part5_domain_cards.extend(_pick_domain("7. 학과(學科) 주변의 十星", 2, prefer_dominant=True))
    part5_domain_cards.extend(_pick_domain("8. 직업 주변의 十星", 2, prefer_dominant=True))
    part5_domain_cards.extend(_pick_domain("5. 物質주변의 十星", 1, prefer_dominant=True))

    # 2권 제2장(09~23) 보강 전용 슬롯: 1권에 없는 10천간 성정·양인/괴강/백호/12신살·세부 형살/천간충/간여지동·개별 12운성
    b2_ch2_enrichment: list[dict[str, Any]] = []
    b2_ilgan = [c for c in filtered if str(c.get("id", "")).startswith("book02_") and c.get("category") == "ilgan"]
    b2_shinsal = [
        c for c in filtered
        if str(c.get("id", "")).startswith("book02_")
        and c.get("target_key") in ("양인살", "괴강살", "백호대살", "도화살", "연살", "역마살", "화개살")
    ]
    b2_special = [
        c for c in filtered
        if str(c.get("id", "")).startswith("book02_")
        and c.get("target_key") in ("인사신삼형", "축술미삼형", "자묘형", "자형살", "천간충", "간여지동", "오행과다반극")
    ]
    b2_unsung = [
        c for c in filtered
        if str(c.get("id", "")).startswith("book02_")
        and c.get("category") == "unsung"
        and c.get("target_key") in ("절", "태", "양", "목욕", "관대", "제왕", "쇠")
    ]
    b2_ch2_enrichment.extend(b2_ilgan[:2])
    b2_ch2_enrichment.extend(b2_shinsal[:2])
    b2_ch2_enrichment.extend(b2_special[:2])
    b2_ch2_enrichment.extend(b2_unsung[:2])

    # 3권~6권 균형 보강 전용 슬롯 (3권 심리·부부 3장 / 4권 용신·격국·신살 3장 / 5권 오행변화론 2장 / 6권 천간·지지 각론 3장)
    dom_rank_all = {ss: idx for idx, ss in enumerate(dominant_ss)}

    def _pick_book_slots(book_prefix: str, limit: int, prefer_keys: set[str] | None = None) -> list[dict[str, Any]]:
        pool = [c for c in filtered if str(c.get("id", "")).startswith(book_prefix)]
        pool.sort(key=lambda c: (
            0 if (prefer_keys and c.get("target_key") in prefer_keys) else 1,
            dom_rank_all.get(c.get("target_key", ""), 99),
            0 if c.get("condition") == "없음" else 1,
        ))
        return pool[:limit]

    b3_to_b6_enrichment: list[dict[str, Any]] = []
    spouse_key = "남편성" if is_female else "처성"
    b3_to_b6_enrichment.extend(_pick_book_slots("book03_", 3, prefer_keys={spouse_key, *dominant_ss}))
    b3_to_b6_enrichment.extend(_pick_book_slots("book04_", 3, prefer_keys={"천을귀인", "용신", "억부용신", "조후용신", *dominant_ss}))
    b3_to_b6_enrichment.extend(_pick_book_slots("book05_", 2, prefer_keys={"오행과다반극", "목_과다", "화_과다", "토_과다", "금_과다", "수_과다"}))
    b6_ilgan = [c for c in filtered if str(c.get("id", "")).startswith("book06_") and c.get("category") == "ilgan"][:2]
    b6_branch = [c for c in filtered if str(c.get("id", "")).startswith("book06_") and c.get("category") == "oheng"][:2]
    b3_to_b6_enrichment.extend(b6_ilgan + b6_branch)
    # 7권(용신분석·21대 용신격 3장) · 8권(입문편 1장) · 9권(녹현사주 2장) · 10권(녹현실례 2장) 보강 슬롯
    b3_to_b6_enrichment.extend(_pick_book_slots("book07_", 3, prefer_keys={"용신", "억부용신", "조후용신", "병약용신", "통관용신", "개운법", *dominant_ss}))
    b3_to_b6_enrichment.extend(_pick_book_slots("book08_", 1, prefer_keys=set(dominant_ss)))

    # 9권(녹현방정식)·10권(녹현실례)는 복합 개념 target_key를 사용하므로 원국 핵심 키 부분 매칭으로 정밀 선별
    match_tokens = set(dominant_ss) | {
        k for k in keys if k in ("관살", "식상", "비겁", "재성", "인성", "조후", "대운", "천간합", "육충", "백호살")
    }
    if sp_profile.get("group_counts", {}).get("관성", 0) == 0:
        match_tokens.add("무관")
    if is_female:
        match_tokens.add("여성")

    def _pick_compound_book(book_prefix: str, limit: int) -> list[dict[str, Any]]:
        scored: list[tuple[int, dict[str, Any]]] = []
        for c in KB.cards:
            if not str(c.get("id", "")).startswith(book_prefix):
                continue
            hay = f"{c.get('target_key', '')} {c.get('condition', '')}"
            score = sum(2 if tok in c.get("target_key", "") else 1 for tok in match_tokens if tok in hay)
            if score > 0:
                scored.append((score, c))
        scored.sort(key=lambda x: -x[0])
        return [c for _, c in scored[:limit]]

    b3_to_b6_enrichment.extend(_pick_compound_book("book09_", 2))
    b3_to_b6_enrichment.extend(_pick_compound_book("book10_", 2))
    # 11권(명리신론-홍정: 33대 신살·정통 격국·오행총론 4장) 보강 슬롯
    ext_shinsal_keys = set(saju_data.get("extended_shinsal", {}).get("keys", []))
    b3_to_b6_enrichment.extend(_pick_book_slots("book11_", 4, prefer_keys=ext_shinsal_keys | set(dominant_ss)))

    # 12권(자평진전: 월령 정팔격 + 격국별 취운(대운) + 성패/구응 3장) 전용 슬롯
    gyeok_keys = set(saju_data.get("gyeokguk_summary", {}).get("keys", []))
    b12_exact = [c for c in KB.cards if str(c.get("id", "")).startswith("book12_") and c.get("target_key") in gyeok_keys]
    b12_sub = [
        c for c in KB.cards
        if str(c.get("id", "")).startswith("book12_")
        and c not in b12_exact
        and any(gk.replace("_취운", "") in str(c.get("target_key", "")) for gk in gyeok_keys)
    ]
    b3_to_b6_enrichment.extend((b12_exact + b12_sub)[:3])

    # 13권(사주정설: 암록·비인·격각·대운 7:3·실전 조후·격국 총론 2장) 보강 슬롯
    b13_exact = [c for c in KB.cards if str(c.get("id", "")).startswith("book13_") and c.get("target_key") in (ext_shinsal_keys | set(keys))]
    b13_comp = [c for c in _pick_compound_book("book13_", 3) if c not in b13_exact]
    b3_to_b6_enrichment.extend((b13_exact + b13_comp)[:2])

    # 14권(명리학교실-홍정: 십간 물상·궁합3조·사건예지·직업/질병 실전 2장) 보강 슬롯
    b14_exact = [c for c in KB.cards if str(c.get("id", "")).startswith("book14_") and any(tok in str(c.get("target_key", "")) for tok in (set(keys) | set(dominant_ss)))]
    b14_comp = [c for c in _pick_compound_book("book14_", 3) if c not in b14_exact]
    b3_to_b6_enrichment.extend((b14_exact + b14_comp)[:2])

    # 15권(술술 통달 사주학: 5신 체계·가종격·진술축미 토 대운·시계바늘 일렬·지장간 육친 2장) 보강 슬롯
    b15_exact = [c for c in KB.cards if str(c.get("id", "")).startswith("book15_") and any(tok in str(c.get("target_key", "")) for tok in (set(keys) | set(dominant_ss)))]
    b15_comp = [c for c in _pick_compound_book("book15_", 3) if c not in b15_exact]
    b3_to_b6_enrichment.extend((b15_exact + b15_comp)[:2])

    # 16권(보강팩: 내 60갑자 일주 체질 1장 + 내 띠별 성질 1장 + 부족 오행 5미 음식요법 1장 = 3장 1:1 확정 매칭)
    p_day_gj = saju_data.get("pillars", {}).get("day", {}).get("ganji", "")
    p_year_ji = saju_data.get("pillars", {}).get("year", {}).get("ji", "")
    oh_norm_map = {"木": "목", "火": "화", "土": "토", "金": "금", "金": "금", "水": "수"}
    oh_cnts = {"목": 0, "화": 0, "토": 0, "금": 0, "수": 0}
    for ok, ov in (saju_data.get("oh_summary") or {}).items():
        nk = oh_norm_map.get(ok)
        if nk:
            oh_cnts[nk] += int(ov)
    weakest_oh = min(oh_cnts, key=lambda x: oh_cnts[x])
    b16_targets = {f"{p_day_gj}_체질", f"{p_year_ji}_띠별성질", f"{weakest_oh}_음식요법"}
    b16_exact = [c for c in KB.cards if str(c.get("id", "")).startswith("book16_") and c.get("target_key") in b16_targets]
    b3_to_b6_enrichment.extend(b16_exact[:3])

    # 17권(해람강의록: 일지·월지 12지지 정밀 상호작용 2장 확정 매칭)
    p_day_ji = saju_data.get("pillars", {}).get("day", {}).get("ji", "")
    p_mon_ji = saju_data.get("pillars", {}).get("month", {}).get("ji", "")
    b17_targets = {f"{p_day_ji}_지지상호작용", f"{p_mon_ji}_지지상호작용"}
    b17_exact = [c for c in KB.cards if str(c.get("id", "")).startswith("book17_") and c.get("target_key") in b17_targets]
    b3_to_b6_enrichment.extend(b17_exact[:2])

    # 18권(특성사주연구: 5군 육신 중 3자 이상 편중된 그룹 자동 감지 → 해당 편중 카드 확정 매칭)
    grp_cnts = sp_profile.get("group_counts") or {}
    grp_key_map = {"비겁": "비겁_편중", "식상": "식상_편중", "재성": "재성_편중", "관성": "관살_편중", "인성": "인성_편중"}
    b18_targets = {grp_key_map[g] for g, cnt in grp_cnts.items() if int(cnt) >= 3 and g in grp_key_map}
    if b18_targets:
        b18_exact = [
            c for c in KB.cards
            if str(c.get("id", "")).startswith("book18_")
            and (c.get("target_key") in b18_targets or any(t in str(c.get("target_key", "")) for t in b18_targets))
        ]
        b3_to_b6_enrichment.extend(b18_exact[:2])

    # 핵심 조건부 카드 + 2~18권 균형 보강 카드 + 제5부 사항별 카드 + 기본 카드 순으로 병합 (중복 제거, 75장 상한)
    merged: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for c in interaction_cond_cards + b2_ch2_enrichment + b3_to_b6_enrichment + part5_domain_cards + base_cards:
        cid = c.get("id") or f"{c.get('target_key')}_{c.get('condition')}"
        if cid not in seen_ids:
            seen_ids.add(cid)
            merged.append(c)

    selected = merged[:75]
    return keys, selected


_CHAT_PART5_TOPIC_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("2. 인간 주변의 十星", ("가족", "부모", "어머니", "엄마", "아버지", "아빠", "연애", "결혼", "배우자", "남편", "아내", "와이프", "처", "애인", "남자친구", "여자친구", "자식", "아들", "딸", "동업", "상사", "부하", "친구", "형제", "시어머니", "시누이", "장모", "인간관계", "대인관계")),
    ("3. 육친궁(六親宮)의 대입", ("궁성", "육친궁", "년주", "월주", "일주", "시주", "배우자궁", "직업궁", "자식궁", "부모궁", "조상", "말년")),
    ("4. 自然에서의 十星", ("자연", "여행", "풍경", "음식", "과일", "고기", "동물", "식물", "산", "바다", "힐링", "환경")),
    ("5. 物質주변의 十星", ("물질", "재물", "돈", "쇼핑", "물건", "운동기구", "레포츠", "건강식품", "병원", "약", "기계", "도구", "발명", "오락")),
    ("6. 精神 주변의 十星", ("정신", "성격", "심리", "기질", "가치관", "사상", "스트레스", "멘탈", "내면", "마음", "성향")),
    ("7. 학과(學科) 주변의 十星", ("학과", "전공", "대학", "진학", "공부", "시험", "자격증", "유학", "학업", "입시")),
    ("8. 직업 주변의 十星", ("직업", "진로", "취업", "이직", "창업", "사업", "적성", "직장", "업종", "부업", "프리랜서", "커리어", "일")),
    ("9. 서적의 십성분류", ("책", "서적", "독서", "도서", "출판", "장르")),
    ("10. 그림의 십성분류", ("그림", "미술", "예술", "디자인", "인테리어", "화풍", "전시")),
    ("11. 영화의 십성분류", ("영화", "드라마", "영상", "콘텐츠", "넷플릭스", "유튜브", "미디어")),
    ("12. 컴퓨터의 십성분류", ("컴퓨터", "it", "IT", "개발", "코딩", "프로그래밍", "AI", "인공지능", "게임", "소프트웨어", "앱", "디지털")),
]


def _select_chat_domain_cards(saju_data: dict[str, Any], message: str) -> tuple[list[str], list[dict[str, Any]]]:
    """1:1 AI 상담 질문 키워드를 감지해 제5부(16~26장) 해당 상황의 내 십성 카드를 동적으로 추출."""
    msg = (message or "").strip()
    matched_chapters: list[str] = []
    for ch_substr, kw_tuple in _CHAT_PART5_TOPIC_RULES:
        if any(kw in msg for kw in kw_tuple):
            matched_chapters.append(ch_substr)

    if not matched_chapters:
        return [], []

    keys = extract_keys_from_saju(saju_data)
    all_matched = KB.match_cards(keys, condition_filter=None)
    sp_profile = saju_data.get("sipsung_profile") or _compute_sipsung_and_yukchin_profile(
        saju_data, bool(saju_data.get("input", {}).get("unknown_time", False))
    )
    dominant_ss = sp_profile.get("dominant_sipsung") or []
    dom_rank = {ss: idx for idx, ss in enumerate(dominant_ss)}
    gender = str(saju_data.get("input", {}).get("gender", "남"))
    is_female = gender in ("여", "F", "f", "female")
    opposite_prefix = "남자의 " if is_female else "여자의 "
    gender_prefix = "여자의 " if is_female else "남자의 "

    picked: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for ch_substr in matched_chapters:
        pool = [
            c for c in all_matched
            if ch_substr in str(c.get("chapter", ""))
            and c.get("source_file") not in EXCLUDED_SOURCE_FILES
            and c.get("target_key") not in EXCLUDED_TARGET_KEYS
        ]
        if "2. 인간 주변의 十星" in ch_substr:
            pool = [c for c in pool if opposite_prefix not in str(c.get("condition", ""))]
            pool.sort(key=lambda c: (0 if gender_prefix in str(c.get("condition", "")) else 1, dom_rank.get(c.get("target_key", ""), 99)))
        else:
            pool.sort(key=lambda c: (dom_rank.get(c.get("target_key", ""), 99), 0 if c.get("condition") != "없음" else 1))

        for c in pool[:4]:
            cid = c.get("id") or f"{c.get('target_key')}_{c.get('condition')}"
            if cid not in seen_ids:
                seen_ids.add(cid)
                picked.append(c)

    return matched_chapters, picked[:10]


def _select_compatibility_cards(saju_a: dict[str, Any], saju_b: dict[str, Any], relation_type: str) -> list[dict[str, Any]]:
    """궁합(연애·배우자 / 직장·동업) 분석용 제5부 16장(인간)·17장(육친궁) 카드 선별."""
    keys_a = extract_keys_from_saju(saju_a)
    keys_b = extract_keys_from_saju(saju_b)
    combined_keys = list(dict.fromkeys(keys_a + keys_b))
    all_matched = KB.match_cards(combined_keys, condition_filter=None)

    picked: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for c in all_matched:
        ch = str(c.get("chapter", ""))
        cond = str(c.get("condition", ""))
        tk = str(c.get("target_key", ""))
        take = False
        if relation_type == "business":
            if "2. 인간 주변의 十星" in ch and "사회·직장 관계" in cond:
                take = True
            elif "3. 육친궁(六親宮)의 대입" in ch and tk in ("월주궁", "육친궁"):
                take = True
        else:
            if "2. 인간 주변의 十星" in ch and any(x in cond for x in ("배우자", "남편", "애인", "여자친구")):
                take = True
            elif "3. 육친궁(六親宮)의 대입" in ch and tk in ("일주궁", "육친궁"):
                take = True
        if take:
            cid = c.get("id") or f"{tk}_{cond}"
            if cid not in seen_ids:
                seen_ids.add(cid)
                picked.append(c)
    return picked[:8]


def _find_current_daeun_and_saeun(saju_data: dict[str, Any]) -> dict[str, Any]:
    """현재 시점 기준 4중 행운(현재 대운 · 올해 년운 · 이번달 월운 · 오늘 일운)과 원국 상호작용 산출."""
    today = datetime.date.today()
    today_year = today.year
    birth_year = saju_data.get("input", {}).get("solar", {}).get("year")
    korean_age = (today_year - birth_year + 1) if birth_year else None

    current_daeun = None
    for item in saju_data.get("daeun", {}).get("pillars", []):
        if korean_age is not None and item.get("start_age", -1) <= korean_age <= item.get("end_age", -1):
            g_idx = GAN.index(item["gan"])
            j_idx = JI.index(item["ji"])
            s_age = item.get("start_age", 0)
            e_age = item.get("end_age", s_age + 9)
            offset = max(0, korean_age - s_age)
            is_first_half = offset < 5
            halves = score_daeun_halves(saju_data, g_idx, j_idx)
            current_daeun = {
                "age_range": item.get("age_range"),
                "start_age": s_age,
                "end_age": e_age,
                "first_half_age_range": f"{s_age}~{s_age + 4}",
                "second_half_age_range": f"{s_age + 5}~{e_age}",
                "year_in_daeun": offset + 1,
                "phase": "상반기" if is_first_half else "하반기",
                "phase_label": (
                    f"10년 중 {offset + 1}년 차 · 상반기 5년(천간 70% · 지지 30% 주도)"
                    if is_first_half
                    else f"10년 중 {offset + 1}년 차 · 하반기 5년(천간 30% · 지지 70% 주도)"
                ),
                "stem_weight": 0.7 if is_first_half else 0.3,
                "branch_weight": 0.3 if is_first_half else 0.7,
                "ganji": item.get("ganji"),
                "ganji_kr": f"{item.get('gan_kr', '')}{item.get('ji_kr', '')}",
                "sipsung": item.get("sipsung") or "초운",
                "branch_sipsung": halves["branch_sipsung"],
                "un12": item.get("un12") or "-",
                "half_analysis": halves,
                "interactions": analyze_luck_interaction(saju_data, g_idx, j_idx),
            }
            break

    # 오늘 날짜 만세력으로 올해 년운(세운)·이번달 월운·오늘 일운(일진) 동시 산출
    now_chart = calculate_saju(
        year=today.year,
        month=today.month,
        day=today.day,
        hour=12,
        minute=0,
        gender="남",
        daeun_count=5,
    )
    np = now_chart["pillars"]
    yr_inter = analyze_luck_interaction(saju_data, np["year"]["gan_idx"], np["year"]["ji_idx"])
    mo_inter = analyze_luck_interaction(saju_data, np["month"]["gan_idx"], np["month"]["ji_idx"])
    dy_inter = analyze_luck_interaction(saju_data, np["day"]["gan_idx"], np["day"]["ji_idx"])

    current_saeun = {
        "year": today_year,
        "korean_age": korean_age,
        "ganji": np["year"]["ganji"],
        "ganji_kr": np["year"]["ganji_kr"],
        "sipsung": yr_inter["sipsung"],
        "interactions": yr_inter,
    }
    current_wolun = {
        "year": today.year,
        "month": today.month,
        "ganji": np["month"]["ganji"],
        "ganji_kr": np["month"]["ganji_kr"],
        "sipsung": mo_inter["sipsung"],
        "interactions": mo_inter,
    }
    current_ilun = {
        "date": today.isoformat(),
        "ganji": np["day"]["ganji"],
        "ganji_kr": np["day"]["ganji_kr"],
        "sipsung": dy_inter["sipsung"],
        "interactions": dy_inter,
    }

    return {
        "current_year": today_year,
        "current_date": today.isoformat(),
        "korean_age": korean_age,
        "current_daeun": current_daeun,
        "current_saeun": current_saeun,
        "current_wolun": current_wolun,
        "current_ilun": current_ilun,
    }


_ILGAN_BODY_MAP: dict[str, dict[str, str]] = {
    "甲": {"title": "갑목(甲木 · 곧게 뻗는 큰 나무)", "symbol": "땅을 뚫고 하늘로 곧게 뻗어 오르는 큰 나무의 기운입니다. 시작하는 힘과 자존심, 독립심, 개척정신이 강합니다.", "body": "머리, 두뇌, 간(肝), 담(膽), 신경계, 모발", "disease": "두통, 간 피로, 신경성 스트레스, 근육 경직"},
    "乙": {"title": "을목(乙木 · 유연한 화초·덩굴)", "symbol": "바람에 흔들려도 꺾이지 않고 어디서든 뿌리를 내리는 화초와 덩굴의 기운입니다. 유연한 적응력과 끈기, 섬세한 감각이 돋보입니다.", "body": "간, 목, 어깨, 손발가락, 말초신경", "disease": "어깨 결림, 신경 피로, 간 기능 저하, 알레르기"},
    "丙": {"title": "병화(丙火 · 세상을 비추는 태양)", "symbol": "모든 것을 환하게 비추는 태양의 기운입니다. 열정과 공정함, 시원한 표현력이 크고 뒤끝 없이 주변을 밝힙니다.", "body": "심장, 소장, 눈, 어깨, 혈액순환", "disease": "심혈관 피로, 혈압 상승, 시력 저하, 불면"},
    "丁": {"title": "정화(丁火 · 어둠을 밝히는 촛불과 용광로)", "symbol": "강해지면 쇠를 녹이는 용광로 같고, 약해지면 밤하늘의 별과 촛불 같은 불의 기운입니다. 인자함과 잔정이 많지만 변화를 맞으면 불같이 일어나는 잠자는 사자의 기상이 있습니다.", "body": "피, 눈(시력), 심장, 혀, 정신·신경", "disease": "심장 부담, 고혈압, 시력 저하, 신경성 피로"},
    "戊": {"title": "무토(戊土 · 듬직한 큰 산)", "symbol": "흔들리지 않고 중심을 잡는 큰 산과 대지의 기운입니다. 포용력과 신용이 깊고 한 번 결심하면 끝까지 버텨냅니다.", "body": "위장, 비장, 복부, 피부, 근육", "disease": "소화불량, 위염, 복부 팽만, 체중·대사 변동"},
    "己": {"title": "기토(己土 · 만물을 기르는 비옥한 밭)", "symbol": "씨앗을 품어 키워내는 비옥한 대지의 기운입니다. 실속 있고 꼼꼼하며 사람과 일을 차분히 길러내는 현실 감각이 뛰어납니다.", "body": "비장, 위장, 소화기, 피부, 복부", "disease": "위장 장애, 식체, 피부 트러블, 만성 피로"},
    "庚": {"title": "경금(庚金 · 단단한 원석과 강철)", "symbol": "단단하게 제련된 강철과 바위의 기운입니다. 옳고 그름이 분명하고 의리와 결단력, 위기 돌파력이 뛰어납니다.", "body": "대장, 폐, 뼈, 치아, 관절, 호흡기", "disease": "호흡기·기관지 약화, 대장 민감, 관절·골절 주의"},
    "辛": {"title": "신금(辛金 · 정교하게 세공된 보석)", "symbol": "날카롭고 맑게 빛나는 보석과 칼날의 기운입니다. 섬세한 안목과 자존심, 깔끔한 완성도를 중시합니다.", "body": "폐, 기관지, 피부, 호흡기, 치아", "disease": "호흡기 알레르기, 피부 건조·예민, 신경 과민"},
    "壬": {"title": "임수(壬水 · 넓게 흐르는 큰 바다)", "symbol": "모든 강물을 받아들이는 큰 바다와 강물의 기운입니다. 스케일이 크고 지혜로우며 변화에 유연하게 대처합니다.", "body": "방광, 신장, 혈액, 순환기, 하체", "disease": "신장·방광 피로, 부종, 하체 냉증, 혈액순환 저하"},
    "癸": {"title": "계수(癸水 · 대지에 스며드는 단비)", "symbol": "조용히 스며들어 생명을 깨우는 단비와 샘물의 기운입니다. 맑은 직관력과 섬세한 공감 능력, 깊은 지혜를 지녔습니다.", "body": "신장, 비뇨기, 생식기, 귀(청각), 체액", "disease": "신장 피로, 수족냉증, 이명·청각 피로, 수면 장애"},
}

_OH_LACK_DETAIL: dict[str, dict[str, str]] = {
    "목": {"label": "목(木)", "body": "간, 담낭, 눈, 근육, 신경, 사지", "issue": "피로 누적, 눈 침침함, 근육 뭉침, 스트레스성 긴장"},
    "화": {"label": "화(火)", "body": "심장, 소장, 혈압, 시력, 혈액순환", "issue": "혈액순환 저하, 가슴 답답함, 수면 불규칙, 기력 저하"},
    "토": {"label": "토(土)", "body": "위장, 비장, 소화기, 피부, 복부", "issue": "소화불량, 위염, 식습관 불균형, 피부 민감"},
    "금": {"label": "금(金)", "body": "폐, 대장, 기관지, 피부, 치아", "issue": "기관지·호흡기 약화, 장 트러블, 피부 건조·알레르기"},
    "수": {"label": "수(水)", "body": "신장, 방광, 비뇨기, 귀(청각), 하체", "issue": "신장·방광 피로, 하체 냉증, 부종, 귀·청각 피로"},
}

_GROUP_LACK_EXPLAIN: dict[str, dict[str, Any]] = {
    "관성": {
        "name": "관성(官星)",
        "roles": [
            "남녀 공히 직업과 직장, 사회적 규율·명예를 관장하는 기운입니다.",
            "여성에게는 남자 혹은 배우자를 의미하기도 합니다.",
            "남성에게는 자식(자녀)을 의미하기도 합니다.",
            "남녀 공히 시험이나 진학, 승진 문제를 의미합니다.",
        ],
        "impact": (
            "사주 여덟 글자 안에 관성이 없거나 매우 약하면 틀에 박힌 직장 생활에서 답답함을 크게 느껴 이직이나 독립을 자주 고민하기 쉽고, "
            "여성은 배우자 인연이 늦거나 까다롭게 자리 잡는 경향이 있습니다. 다만 대운이나 세운에서 관성 기운이 들어오거나 "
            "관성을 돕는 재성 운이 오면 자연스럽게 자리가 잡히고 결혼·취업·승진의 문이 열립니다."
        ),
    },
    "재성": {
        "name": "재성(財星)",
        "roles": [
            "남녀 공히 재물과 현실적인 돈 관리 능력을 관장하는 기운입니다.",
            "남녀 공히 부친(아버지)을 의미합니다.",
            "남녀 공히 현실 생활력과 건강·체력 바탕을 의미합니다.",
            "남성에게는 여자 혹은 배우자를 의미합니다.",
        ],
        "impact": (
            "사주에 재성이 없거나 매우 약하면 부친과의 인연이 박하게 나타나기 쉽습니다. 어려서 아버지와 떨어져 살거나 함께 살더라도 정서적 거리감이 크고, "
            "경우에 따라 아버지의 건강·사업 부진이나 이른 이별을 겪는 경우도 있습니다. 재성 자체가 없다고 부자가 될 수 없는 것은 아니지만, "
            "재물에 대한 악착같은 추구심이 덜해 돈이 모여도 쉽게 빠져나가기 쉬우므로 대운·세운에서 재성 운이 들어올 때 철저히 자산을 묶어두는 전략이 중요합니다."
        ),
    },
    "인성": {
        "name": "인성(印星)",
        "roles": [
            "남녀 공히 모친(어머니)과 윗사람의 보살핌·후원을 의미합니다.",
            "학업, 자격증, 문서·부동산 계약 운을 관장합니다.",
            "어려울 때 마음을 쉬고 회복하는 내면의 보호막 역할을 합니다.",
            "깊은 사색과 지식 축적, 지혜를 의미합니다.",
        ],
        "impact": (
            "사주에 인성이 없거나 약하면 어머니의 세심한 돌봄이나 주변의 든든한 뒷받침에 기대기보다, 어린 나이부터 스스로 판단하고 "
            "현장에서 부딪히며 자립해 온 경우가 많습니다. 문서·계약이나 자격 취득은 대운·세운에서 인성 기운이 들어오는 해에 맞춰 추진하면 결실이 큽니다."
        ),
    },
    "식상": {
        "name": "식상(食傷)",
        "roles": [
            "남녀 공히 말솜씨, 표현력, 재능과 아이디어 발산을 의미합니다.",
            "재물을 만들어내는 생산 능력과 의식주 복을 관장합니다.",
            "여성에게는 자식(자녀)과의 인연을 의미합니다.",
            "새로운 일에 도전하고 판을 여는 추진력을 뜻합니다.",
        ],
        "impact": (
            "사주에 식상이 없거나 약하면 속마음을 겉으로 잘 표현하지 못해 가까운 사람에게 오해를 사거나, 좋은 생각이 있어도 "
            "실행으로 옮기기까지 시간이 오래 걸리기 쉽습니다. 대운·세운에서 식상 운이 들어오는 시기에 표현력과 수익 창출 기회가 크게 트입니다."
        ),
    },
    "비겁": {
        "name": "비겁(比劫)",
        "roles": [
            "남녀 공히 형제·자매·친구·동료와의 인연을 의미합니다.",
            "스스로 버티는 독립심, 자존감, 주체적인 추진력을 뜻합니다.",
            "경쟁 구도에서 밀리지 않고 내 몫을 지켜내는 힘입니다.",
            "동업이나 협업 파트너와의 호흡을 관장합니다.",
        ],
        "impact": (
            "사주에 비겁이 없거나 약하면 주변 환경이나 타인의 시선에 쉽게 흔들리고, 혼자 모든 부담을 떠안아 기력이 빨리 소진되기 쉽습니다. "
            "대운·세운에서 비겁 기운이 들어올 때 자신감과 든든한 동료·협력자가 붙으며 추진력이 살아납니다."
        ),
    },
}

_GYEOKGUK_BASIC_BULLETS: dict[str, list[str]] = {
    "겁재격": [
        "일간과 같은 기운이 태어난 달에 자리해 자기중심이 강하고 주변에 쉽게 휘둘리지 않는 심지가 굳은 유형이 많습니다.",
        "친화력이 뛰어나 주변에 사람을 모으는 재주가 있지만, 나와 다른 생각을 가진 사람에게는 강압적으로 비칠 수 있어 완급 조절이 필요합니다.",
        "사람을 한 번 믿으면 끝까지 믿으려는 성향이 있어 배신에 취약하며, 금전 대여나 보증·문서 문제를 명확히 하지 않아 궁지에 몰리는 일을 각별히 경계해야 합니다.",
        "재물을 앞에 두고 형제·동료와 다투는 구도(군겁쟁재)가 생기기 쉬우니, 가까운 사이일수록 돈과 이해관계는 철저히 분리해야 합니다.",
        "사주에 재성이 매우 약하면 부친과의 인연이 박하거나 어려서 떨어져 지내는 경우가 많고, 비겁만 강하면 지나친 자의식으로 이성 교제에 굴곡이 생기기 쉽습니다.",
        "이 격이 크게 성공하고 자산을 쌓으려면 감정이 아닌 현실적 재물·직업 기준을 단단히 세울 때 큰 성취로 이어집니다.",
    ],
    "건록격": [
        "스스로 자립해 자기 힘으로 인생을 개척하는 자수성가 기운이 매우 강합니다.",
        "주관이 뚜렷하고 책임감이 높아 어떤 일을 맡아도 끝까지 밀고 나가는 추진력이 돋보입니다.",
        "누군가에게 기대기보다 독립적인 무대나 전문 분야에서 실력을 쌓을수록 빠른 성장을 이룹니다.",
        "자존심이 강해 타협이 쉽지 않으므로, 가까운 가족·동료와의 관계에서는 한 걸음 양보하는 여유가 큰 복이 됩니다.",
        "돈이 들어와도 의리나 지인 부탁으로 빠져나가기 쉬우니 보증·공동 투자는 반드시 피해야 합니다.",
        "재물과 명예 기운이 대운·세운에서 함께 뒷받침되는 시기에 가장 큰 사회적 도약이 이루어집니다.",
    ],
    "양인격": [
        "위기 상황에서 남들보다 몇 배 강한 결단력과 돌파력을 발휘하는 카리스마형 구조입니다.",
        "승부욕과 독립심이 매우 강해 조직의 핵심 리더, 전문직, 사업가, 현장 총괄 분야에서 두각을 나타냅니다.",
        "감정과 기세가 한 번에 달아오르기 쉬워 중요한 계약이나 관계에서는 한 박자 쉬어가는 절제가 필수입니다.",
        "지인·형제와 금전이 얽히면 큰 손실이나 갈등으로 번지기 쉬우니 재정 관리는 본인 명의로 철저히 지켜야 합니다.",
        "평소 강해 보여도 무리가 쌓이는 해에는 갑작스러운 수술·낙상·사고 같은 변수를 특히 경계해야 합니다.",
        "강한 에너지를 규율과 전문성으로 다듬을수록 남들이 쉽게 오르지 못하는 큰 지위에 도달합니다.",
    ],
    "정관격": [
        "원칙과 신용, 책임감을 중시해 조직과 사회에서 두터운 신뢰를 쌓는 바른 품격의 구조입니다.",
        "무리한 도박이나 편법보다 정공법으로 단계를 밟아 올라갈 때 승진·합격·명예 운이 안정적으로 열립니다.",
        "주변의 기대를 저버리지 않으려 애쓰다 보니 스스로에게 지나치게 엄격해지고 스트레스를 안으로 쌓기 쉽습니다.",
        "문서·자격·공적 조직·대기업·전문 관리 분야에서 가장 안정적이고 오래가는 성과를 냅니다.",
        "대인관계에서 체면과 예의를 중시하며, 믿음을 준 사람과는 평생 가는 인연을 이어갑니다.",
        "불필요한 구설이나 원칙에 어긋나는 제안만 피하면 중년 이후 확고한 사회적 기반을 다지게 됩니다.",
    ],
    "편관격": [
        "어려운 난관을 정면으로 돌파하는 강한 책임감과 위기 관리 능력, 카리스마를 지닌 구조입니다.",
        "평범하고 느슨한 환경보다 도전 과제가 분명한 현장·리더십·전문 기술·경영 분야에서 진가가 드러납니다.",
        "혼자 너무 무거운 짐을 떠안으려는 성향이 강해 과로와 스트레스성 건강 저하를 항상 경계해야 합니다.",
        "사람을 다루는 눈치가 빠르고 결단이 빠르지만, 지나치게 날카로운 표현이 주변의 반발을 부르지 않도록 부드러운 소통이 중요합니다.",
        "배움·자격이나 든든한 조력자(멘토)가 뒷받침될 때 강한 압박이 오히려 큰 권위와 성공으로 전환됩니다.",
        "인생의 큰 고비를 넘길 때마다 한 단계 더 단단해지며 대기만성형 성취를 이루기 좋습니다.",
    ],
    "재격": [
        "현실 감각이 뛰어나고 돈의 흐름과 실속을 정확히 꿰뚫어 보는 실용적인 구조입니다.",
        "말보다 결과를 중시하며, 성실한 관리와 신용을 바탕으로 자산을 차곡차곡 키워내는 힘이 강합니다.",
        "사업·유통·금융·부동산·영업·재무 관리처럼 성과가 숫자로 드러나는 분야에서 재능이 빛납니다.",
        "일과 재물에 집중하다 보면 체력이 먼저 소진되거나 가까운 가족·배우자와의 정서적 대화가 부족해지기 쉽습니다.",
        "본인의 체력과 기반이 튼튼할수록 큰 재물을 무리 없이 품을 수 있으므로, 욕심을 내기 전에 건강과 안전망부터 챙겨야 합니다.",
        "문서와 계약 조건을 꼼꼼히 따지는 습관이 평생의 자산을 지켜주는 가장 강력한 무기가 됩니다.",
    ],
    "식신격": [
        "온화한 성품과 꾸준한 연구·제작 능력, 타고난 의식주 복록을 지닌 여유로운 구조입니다.",
        "한 분야를 깊고 성실하게 파고들어 남들이 인정하는 전문 기술이나 독보적인 실력을 쌓아갑니다.",
        "급하게 서두르기보다 자기만의 리듬으로 꾸준히 결과를 만들어내며, 실력이 곧 안정적인 재물로 이어집니다.",
        "먹을 복과 생활 복이 따르지만, 지나치게 안주하거나 체중·소화기 관리를 소홀히 하지 않도록 주의해야 합니다.",
        "사람들에게 편안한 신뢰감을 주어 교육·연구·요식·콘텐츠·전문직·서비스 분야에서 오래 사랑받습니다.",
        "생각만 키우기보다 작은 실행을 꾸준히 이어갈 때 중년 이후 풍요롭고 평안한 기반이 완성됩니다.",
    ],
    "상관격": [
        "번뜩이는 아이디어, 뛰어난 언변, 기존 틀을 깨는 혁신적인 감각을 지닌 재능형 구조입니다.",
        "남들과 똑같은 방식을 답답해하며 기획·예술·방송·IT·컨설팅·창업처럼 자유로운 무대에서 두각을 나타냅니다.",
        "솔직하고 예리한 말솜씨가 큰 매력인 동시에, 윗사람이나 가까운 사람에게 직설적으로 비쳐 구설이나 오해를 부를 수 있으니 말의 완급 조절이 핵심입니다.",
        "재능이 곧바로 수익과 명예로 이어지는 폭발력이 있어, 전문 분야를 하나 확실히 잡으면 빠르게 정상권에 오릅니다.",
        "감정 기복이 커질 때 충동적인 이직이나 관계 정리를 피하고 한 템포 쉬어가는 습관이 큰 손실을 막아줍니다.",
        "뛰어난 표현력에 성실한 마무리와 배움(자격·문서)을 더하면 누구도 대체할 수 없는 전문가로 자리 잡습니다.",
    ],
    "인수격": [
        "깊은 사고력, 뛰어난 이해력, 배움과 자격·문서 운이 탄탄하게 받쳐주는 지혜형 구조입니다.",
        "윗사람이나 주변의 도움과 후원을 받기 좋으며, 학문·교육·연구·기획·전문 자격·부동산 문서 분야에서 강점을 발휘합니다.",
        "생각이 깊고 신중한 만큼, 머릿속 고민이 길어져 정작 중요한 실행 타이밍을 놓치지 않도록 주의해야 합니다.",
        "가족·어머니와의 인연이 깊거나 집안의 영향력이 크게 작용하는 편이므로, 성인 이후에는 주체적인 독립 기준을 세우는 것이 중요합니다.",
        "어려운 고비가 와도 지혜와 주변의 조력으로 크게 다치지 않고 넘어가는 든든한 보호막이 있습니다.",
        "쌓아둔 지식과 자격을 현실적인 실행과 수익 구조로 연결할 때 평생 흔들리지 않는 안정된 기반을 얻습니다.",
    ],
}


def _build_traditional_basic_reading(
    saju_data: dict[str, Any],
    cards: list[dict[str, Any]],
    timing: dict[str, Any],
    gender: str,
) -> dict[str, Any]:
    """8za.me '풀어서 보는 사주' 스타일의 정통 6단계 기본 풀이 생성:
    ① 일간(성격·신체·질병) ② 일주(60갑자) ③ 부족한 오행·십성 신상 영향
    ④ 격국 심층 특징 6선 ⑤ 대운수·현재 대운 ⑥ 내 사주 속 재물(재성) 위치와 조건."""
    pillars = saju_data.get("pillars") or {}
    day_p = pillars.get("day") or {}
    mon_p = pillars.get("month") or {}
    day_gan = day_p.get("gan", "甲")
    day_gj = day_p.get("ganji", "")
    day_gj_kr = day_p.get("ganji_kr", "")
    mon_ji = mon_p.get("ji", "")
    day_oh_raw = (day_p.get("oh") or {}).get("gan", {}).get("element", "木")

    # 1) 일간(日干)으로 본 본질 + 신체·질병
    ig = _ILGAN_BODY_MAP.get(day_gan, _ILGAN_BODY_MAP["甲"])
    ig_prof = _ILGAN_MASTER_PROFILE.get(day_gan, _ILGAN_MASTER_PROFILE["甲"])
    step1_ilgan = {
        "title": f"① 일간(日干)으로 본 당신의 운명 — {ig['title']}",
        "symbol": ig["symbol"],
        "personality": ig_prof["core"] + " " + ig_prof["personality"],
        "body": ig["body"],
        "disease": ig["disease"],
    }

    # 2) 일주(日柱)로 본 운명 (60갑자 일주 카드 활용)
    card_ilju = next((c for c in cards if c.get("target_key") == f"{day_gj}_체질"), None)
    ilju_lines: list[str] = []
    if card_ilju:
        if card_ilju.get("core_meaning"):
            ilju_lines.append(_polish_tone_text(str(card_ilju["core_meaning"])))
        for st in (card_ilju.get("strengths") or [])[:1]:
            ilju_lines.append(_polish_tone_text(str(st)))
        for ca in (card_ilju.get("cautions") or [])[:1]:
            ilju_lines.append(_polish_tone_text(str(ca)))
    if not ilju_lines:
        ilju_lines = [
            f"{day_gj}({day_gj_kr}) 일주는 {ig_prof['core']}",
            ig_prof["love"],
        ]
    ilju_lines = [_filter_gender_sentences(x, gender) for x in ilju_lines if _filter_gender_sentences(x, gender)]
    step2_ilju = {
        "title": f"② 일주(日柱)로 본 당신의 운명 — {day_gj}({day_gj_kr}) 일주",
        "summary": " ".join(ilju_lines),
    }

    # 3) 부족한 오행과 신상 영향 (오행 0개 항목별 건강 + 해당 십성 4가지 역할 + 현실 영향)
    oh_raw = saju_data.get("oh_summary") or {}
    oh_cnt = {
        "목": int(oh_raw.get("木", 0)),
        "화": int(oh_raw.get("火", 0)),
        "토": int(oh_raw.get("土", 0)),
        "금": int(oh_raw.get("金", oh_raw.get("金", 0))),
        "수": int(oh_raw.get("水", 0)),
    }
    oh_order = ["목", "화", "토", "금", "수"]
    day_oh_kr = {"木": "목", "火": "화", "土": "토", "金": "금", "金": "금", "水": "수"}.get(day_oh_raw, "목")
    day_oh_idx = oh_order.index(day_oh_kr)
    group_by_offset = ["비겁", "식상", "재성", "관성", "인성"]

    lacking_list = [k for k in oh_order if oh_cnt[k] == 0]
    lacking_items: list[dict[str, Any]] = []
    for lk in lacking_list:
        lk_idx = oh_order.index(lk)
        grp_name = group_by_offset[(lk_idx - day_oh_idx + 5) % 5]
        oh_d = _OH_LACK_DETAIL[lk]
        grp_d = _GROUP_LACK_EXPLAIN[grp_name]
        lacking_items.append({
            "oh_label": oh_d["label"],
            "body": oh_d["body"],
            "issue": oh_d["issue"],
            "group_name": grp_d["name"],
            "roles": grp_d["roles"],
            "impact": grp_d["impact"],
        })

    step3_lacking = {
        "title": "③ 내 사주에 부족한 오행과 신상 영향",
        "is_complete": len(lacking_list) == 0,
        "lacking_labels": [_OH_LACK_DETAIL[k]["label"] for k in lacking_list],
        "items": lacking_items,
        "complete_note": (
            "사주 여덟 글자에 목·화·토·금·수 다섯 오행이 빠짐없이 모두 자리한 오행구족(五行具足) 구조입니다. "
            "타고난 균형감이 좋은 편이며, 다만 가장 숫자가 적은 오행과 가장 강한 오행의 세력 차이를 대운·세운에서 조율해 주면 더욱 안정됩니다."
        ) if not lacking_list else "",
    }

    # 4) 내 사주는 어떤 격(格)일까?
    gk = saju_data.get("gyeokguk_summary") or {}
    gk_name = str(gk.get("gyeok_name") or "").strip()
    mon_ji_ss = _norm_sipsung((mon_p.get("sipsung") or {}).get("ji"))
    if not gk_name:
        if mon_ji_ss == "겁재":
            gk_name = "겁재격"
        elif mon_ji_ss == "비견":
            gk_name = "건록격"
        elif mon_ji_ss in ("정재", "편재"):
            gk_name = "재격"
        elif mon_ji_ss in ("정인", "편인"):
            gk_name = "인수격"
        elif mon_ji_ss:
            gk_name = f"{mon_ji_ss}격"
        else:
            gk_name = "건록격"
    if "월겁" in gk_name or "겁재" in gk_name:
        bullet_key = "겁재격"
    elif "양인" in gk_name:
        bullet_key = "양인격"
    elif "건록" in gk_name:
        bullet_key = "건록격"
    elif "정관" in gk_name:
        bullet_key = "정관격"
    elif "편관" in gk_name or "칠살" in gk_name:
        bullet_key = "편관격"
    elif "재" in gk_name:
        bullet_key = "재격"
    elif "식신" in gk_name:
        bullet_key = "식신격"
    elif "상관" in gk_name:
        bullet_key = "상관격"
    else:
        bullet_key = "인수격"

    step4_gyeokguk = {
        "title": f"④ 내 사주는 어떤 격(格)일까? — [{day_gan}]일간 [{mon_ji}]월생 · {gk_name}",
        "gyeok_name": gk_name,
        "intro": f"일간 [{day_gan}]이 태어난 달 [{mon_ji}]의 기운을 만나 형성된 [{gk_name}]은 당신 사주의 큰 뼈대이자 인생을 살아가는 대표 방식입니다.",
        "bullets": _GYEOKGUK_BASIC_BULLETS.get(bullet_key, _GYEOKGUK_BASIC_BULLETS["건록격"]),
    }

    # 5) 나의 대운(大運)과 대운수
    daeun = saju_data.get("daeun") or {}
    d_start = daeun.get("start_age", "-")
    d_pillars = daeun.get("pillars") or []
    age_seq = [f"{p.get('start_age')}세" for p in d_pillars[:8] if p.get("start_age") is not None]
    cd = timing.get("current_daeun") or {}
    cur_d_start = cd.get("start_age", "-")
    step5_daeun = {
        "title": f"⑤ 나의 대운(大運)과 대운수 — 대운수 {d_start}",
        "start_age": d_start,
        "age_sequence": " · ".join(age_seq),
        "current_daeun_text": (
            f"현재 당신은 [{cur_d_start}]대운({cd.get('age_range', '')}세 · {cd.get('ganji', '')} {cd.get('ganji_kr', '')}) 시기를 지나고 있습니다."
            if cd else f"대운수 {d_start} 기준으로 10년마다 운의 큰 도로가 바뀝니다."
        ),
        "metaphor": (
            "사주팔자와 대운의 관계는 흔히 자동차(사주 원국)와 도로(대운)에 비유합니다. "
            "자동차가 아무리 좋아도 비포장 자갈길(불리한 대운)을 만나면 흔들리고, 사주가 다소 약해도 고속도로(좋은 대운)를 만나면 시원하게 뻗어 나갑니다. "
            "다만 대운이 아무리 좋아도 사주 본명의 바탕이 중요하므로, 좋은 대운일 때 실력을 쌓고 자산을 단단히 묶어두어야 운이 바뀔 때도 흔들리지 않습니다."
        ),
    }

    # 6) 내 돈, 재물(財物)은 어디에 있나?
    jaeseong_positions: list[str] = []
    pos_names = {"year": "년", "month": "월", "day": "일", "hour": "시"}
    for pk in ("year", "month", "day", "hour"):
        p_obj = pillars.get(pk) or {}
        if p_obj.get("unknown"):
            continue
        ss_g = _norm_sipsung((p_obj.get("sipsung") or {}).get("gan"))
        ss_j = _norm_sipsung((p_obj.get("sipsung") or {}).get("ji"))
        if pk != "day" and ss_g in ("정재", "편재"):
            jaeseong_positions.append(f"{pos_names[pk]}간 {p_obj.get('gan', '')}({ss_g})")
        if ss_j in ("정재", "편재"):
            jaeseong_positions.append(f"{pos_names[pk]}지 {p_obj.get('ji', '')}({ss_j})")

    grp_cnts = (saju_data.get("sipsung_profile") or {}).get("group_counts") or {}
    tg_lbl = str((saju_data.get("tonggeun_summary") or {}).get("label", ""))
    is_strong = "신강" in tg_lbl
    has_siksang = int(grp_cnts.get("식상", 0)) >= 1

    if not jaeseong_positions:
        wealth_status = "사주 여덟 글자 표면에서 재성(정재·편재)이 뚜렷하게 드러나지 않는 구조(무재 사주)입니다."
        wealth_explain = (
            "재성이 없다고 해서 결코 부자가 될 수 없는 것은 아닙니다. 다만 재성이 약하거나 없는 사주는 "
            "돈에 대한 악착같은 집착이 덜하고, 부친과의 인연이 박하거나 스스로 발로 뛰어 자수성가해야 하는 흐름이 강합니다. "
            "이 경우 재물 그 자체를 쫓기보다 본인의 전문 기술·자격·명예·아이디어를 키우고, 대운과 세운에서 재성 기운이 들어오는 해에 "
            "집중적으로 자산을 묶어두는 방식이 가장 확실한 부의 공식이 됩니다."
        )
    else:
        pos_txt = ", ".join(jaeseong_positions)
        wealth_status = f"당신의 사주에서는 [{pos_txt}] 자리에 재물 기운(재성)이 분명하게 자리하고 있습니다."
        if is_strong and has_siksang:
            wealth_explain = (
                "일간도 튼튼하고 재물을 만들어내는 재능(식상)과 재성까지 함께 갖추어(신강재강·식신생재), "
                "아이디어와 실력을 곧바로 큰 자산으로 연결할 수 있는 매우 유리한 재물 구조입니다."
            )
        elif is_strong:
            wealth_explain = (
                "일간이 튼튼해 들어온 재물을 스스로 감당하고 지킬 수 있는 힘(신강재강)이 있습니다. "
                "계획적인 투자와 사업·직업 확장을 통해 중년 이후 큰 자산을 축적하기 좋은 바탕입니다."
            )
        else:
            wealth_explain = (
                "재물 기회 자체는 분명히 들어오지만 일간의 체력과 기반을 먼저 단단히 다져야 큰 돈을 온전히 내 것으로 지킬 수 있습니다. "
                "무리한 레버리지나 과욕을 줄이고, 현금흐름과 신뢰할 수 있는 조력자·시스템을 함께 구축할 때 자산이 안정적으로 불어납니다."
            )

    step6_wealth_where = {
        "title": "⑥ 내 돈, 재물(財物)은 어디에 있나?",
        "positions": jaeseong_positions,
        "status": wealth_status,
        "explain": wealth_explain,
    }

    return {
        "step1_ilgan": step1_ilgan,
        "step2_ilju": step2_ilju,
        "step3_lacking": step3_lacking,
        "step4_gyeokguk": step4_gyeokguk,
        "step5_daeun": step5_daeun,
        "step6_wealth_where": step6_wealth_where,
    }


def _build_life_events_facts(
    saju_data: dict[str, Any],
    timing: dict[str, Any],
    gender: str,
) -> dict[str, Any]:
    """과거 3년 + 올해 + 향후 5년 세운과 원국 구조를 정밀 대조해
    구체적 사건·경사(승진·합격·문서·목돈·결혼/집안 경사)·어려움(손재·관재·이별·수술/사고/우환) 팩트를 산출."""
    today = datetime.date.today()
    cur_year = today.year
    birth_year = int((saju_data.get("input") or {}).get("solar", {}).get("year") or (cur_year - 30))
    day_gan_idx = (saju_data.get("pillars") or {}).get("day", {}).get("gan_idx")
    if day_gan_idx is None:
        day_gan_idx = 0
    is_male = gender in ("남", "M", "m", "male")
    is_female = gender in ("여", "F", "f", "female")

    # 9년치(과거 3년 ~ 향후 5년) 세운 간지 & 원국 상호작용 전수 스캔
    years_eval: list[dict[str, Any]] = []
    for yr in range(cur_year - 3, cur_year + 6):
        g_idx = (yr - 4) % 10
        j_idx = (yr - 4) % 12
        age = yr - birth_year + 1
        inter = analyze_luck_interaction(saju_data, g_idx, j_idx)
        ss = _norm_sipsung(get_sipsung(day_gan_idx, g_idx))
        sc = int(inter.get("score", 72))
        has_hap = bool(inter.get("has_hap"))
        has_chung = bool(inter.get("has_chung"))
        has_hyung = bool(inter.get("has_hyung"))
        has_pa_hae = bool(inter.get("has_pa") or inter.get("has_hae"))
        years_eval.append({
            "year": yr,
            "age": age,
            "label": f"{yr}년({age}세)",
            "ganji": f"{GAN[g_idx]}{JI[j_idx]}",
            "sipsung": ss,
            "score": sc,
            "has_hap": has_hap,
            "has_chung": has_chung,
            "has_hyung": has_hyung,
            "has_pa_hae": has_pa_hae,
        })

    past_yrs = [y for y in years_eval if y["year"] < cur_year]
    future_yrs = [y for y in years_eval if y["year"] >= cur_year]
    next_yrs = [y for y in years_eval if y["year"] > cur_year]

    def _event_meaning_good(ss: str) -> str:
        m = {
            "정재": "안정적인 목돈 유입, 내 집·부동산·정기 수입 기반 마련 같은 재물 경사",
            "편재": "예상 밖의 큰 매출·투자 수익·사업 확장이나 귀한 인연이 들어오는 경사",
            "정관": "승진·합격·좋은 직장 이직·사회적 명예가 올라가는 뚜렷한 경사",
            "편관": "중요한 직책을 맡거나 난관을 뚫고 큰 성과·입지를 거머쥐는 전환",
            "정인": "집·땅·매매 계약서 도장을 찍거나 시험 합격·자격 취득·윗사람 후원 같은 문서 경사",
            "편인": "특수 자격·전문 계약 성사나 숨어 있던 해법이 열리는 반전 경사",
            "식신": "새로운 사업·프로젝트가 결실을 맺고 집안에 기쁜 소식과 풍요가 따르는 경사",
            "상관": "막혔던 일이 시원하게 뚫리고 재능·기획이 큰 인정과 수익으로 이어지는 경사",
            "비견": "뜻이 맞는 든든한 동업자·조력자를 만나 독립 기반을 세우는 좋은 흐름",
            "겁재": "경쟁을 뚫고 주도권을 되찾으며 큰 판을 새로 여는 도약의 흐름",
        }
        return m.get(ss, "문서·재물·인간관계에서 손에 잡히는 좋은 경사")

    def _event_meaning_hard(y: dict[str, Any]) -> str:
        ss = y["sipsung"]
        if y["has_chung"] or y["has_hyung"]:
            if ss in ("비견", "겁재"):
                return "지인·동업자·가족 문제로 목돈이 깨지거나 보증·투자 손실, 큰 다툼이 생기기 쉬운 사건"
            if ss in ("편관", "정관"):
                return "직장 내 마찰·퇴사 압박, 관재·구설(계약 시비·법적 분쟁), 혹은 과로로 인한 급성 건강 저하"
            if ss in ("정재", "편재"):
                return "무리한 투자·지출로 재정이 흔들리거나 아버지·배우자와의 갈등, 집안 우환이 겹치기 쉬운 고비"
            return "거주지·직장 급변, 가까운 사람과의 이별·갈등, 혹은 갑작스러운 수술·낙상·교통사고 같은 큰 변수"
        if ss in ("비견", "겁재"):
            return "경쟁 과열과 예상치 못한 지출로 돈이 모이지 않고 마음이 크게 소모되는 시기"
        if ss in ("편관", "상관"):
            return "말실수·오해로 인한 구설이나 직장·관계에서 참고 있던 갈등이 터지기 쉬운 시기"
        return "계획한 일이 뜻대로 풀리지 않아 자금·진로·심리적 압박이 겹치는 고비"

    # 1) 과거 3년 중 가장 큰 어려움/사건이 있었을 해
    past_hard = min(past_yrs, key=lambda x: (x["score"] - (12 if x["has_chung"] else 0) - (8 if x["has_hyung"] else 0))) if past_yrs else None
    # 2) 향후(올해~5년) 중 가장 큰 경사·좋은 일이 들어오는 해
    future_best = max(future_yrs, key=lambda x: (x["score"] + (10 if x["has_hap"] else 0) - (10 if x["has_chung"] else 0))) if future_yrs else None
    # 3) 향후(내년~5년) 중 가장 조심해야 할 사건·어려움의 해
    future_hard = min(next_yrs, key=lambda x: (x["score"] - (12 if x["has_chung"] else 0) - (8 if x["has_hyung"] else 0))) if next_yrs else None

    # 4) 분야별 핵심 경사/주의 연도
    wealth_best = max(future_yrs, key=lambda x: x["score"] + (14 if x["sipsung"] in ("정재", "편재", "식신") else 0) - (10 if x["has_chung"] else 0)) if future_yrs else future_best
    wealth_hard = min(future_yrs, key=lambda x: x["score"] - (14 if x["sipsung"] in ("겁재", "비견") else 0) - (10 if x["has_chung"] else 0)) if future_yrs else future_hard
    career_best = max(future_yrs, key=lambda x: x["score"] + (14 if x["sipsung"] in ("정관", "정인", "편관") else 0) - (10 if x["has_chung"] else 0)) if future_yrs else future_best
    love_best = max(
        future_yrs,
        key=lambda x: x["score"]
        + (14 if (is_male and x["sipsung"] in ("정재", "편재")) or (is_female and x["sipsung"] in ("정관", "편관")) else 0)
        + (10 if x["has_hap"] else 0)
        - (10 if x["has_chung"] else 0),
    ) if future_yrs else future_best
    health_hard = min(future_yrs, key=lambda x: x["score"] - (15 if x["has_chung"] else 0) - (12 if x["has_hyung"] else 0)) if future_yrs else future_hard

    cards_list: list[dict[str, str]] = []
    if past_hard:
        cards_list.append({
            "kind": "past_hard",
            "badge": "지나온 고비 · 과거사",
            "when": past_hard["label"],
            "title": "마음고생·변동이 컸던 시기",
            "detail": f"지나온 {past_hard['label']} 무렵에는 {_josa(_event_meaning_hard(past_hard), '을/를')} 겪으며 심적으로 크게 흔들렸을 가능성이 높습니다.",
        })
    if future_best:
        cards_list.append({
            "kind": "future_best",
            "badge": "가장 큰 경사 · 좋은 일",
            "when": future_best["label"],
            "title": "문서·재물·기회가 열리는 해",
            "detail": f"{future_best['label']}은 {_josa(_event_meaning_good(future_best['sipsung']), '이/가')} 들어오기 가장 좋은 해입니다. 중요한 계약·승부·결정은 이 시기에 맞추세요.",
        })
    if future_hard:
        cards_list.append({
            "kind": "future_hard",
            "badge": "반드시 대비할 사건 · 고비",
            "when": future_hard["label"],
            "title": "손재·구설·건강 변수 주의",
            "detail": f"{future_hard['label']}에는 {_josa(_event_meaning_hard(future_hard), '이/가')} 생기기 쉬우니, 보증·무리한 투자·감정적 다툼을 피하고 건강과 계약서를 철저히 챙겨야 합니다.",
        })

    # 섹션 본문 주입용 구체적 사건·경사 문장
    section_facts = {
        "summary": (
            f"실제 연도별 사건 흐름을 짚어보면, 지나온 {past_hard['label']} 무렵에 적지 않은 변동과 마음고생을 겪었을 가능성이 높으며, "
            f"앞으로는 {future_best['label']}에 {_josa(_event_meaning_good(future_best['sipsung']), '이/가')} 크게 열립니다."
            if (past_hard and future_best) else ""
        ),
        "wealth": (
            f"돈과 관련된 구체적 시기를 보면 {wealth_best['label']}에 {_josa(_event_meaning_good(wealth_best['sipsung']), '이/가')} 가장 강하게 들어오며, "
            f"반대로 {wealth_hard['label']}에는 손재·지인 보증·무리한 투자로 목돈이 깨지기 쉬우니 반드시 현금을 지켜야 합니다."
            if (wealth_best and wealth_hard) else ""
        ),
        "career": (
            f"커리어에서는 {career_best['label']}에 승진·합격·유리한 이직이나 큰 거래 성사 같은 실질적인 경사가 따르기 좋습니다. "
            f"반면 {future_hard['label']} 무렵에는 직장 내 마찰이나 관재·구설(계약 시비)을 특히 조심해야 자리를 지킬 수 있습니다."
            if (career_best and future_hard) else ""
        ),
        "love": (
            f"연애·가정 운에서는 {love_best['label']}에 좋은 인연이 깊어지거나 결혼·화합·집안의 기쁜 경사가 들어오기 가장 좋은 흐름입니다. "
            f"다만 {future_hard['label']}에는 사소한 오해가 큰 다툼이나 거리감으로 번지기 쉬우니 미리 대화를 부드럽게 챙기세요."
            if (love_best and future_hard) else ""
        ),
        "health": (
            f"연도별 안전·건강 고비로는 {health_hard['label']}에 과로 누적이나 갑작스러운 수술·낙상·교통사고·집안 우환 같은 변수가 생기기 쉬우니 "
            "그해에는 정기 검진과 운전·일상 안전을 평소보다 두 배로 챙겨야 합니다."
            if health_hard else ""
        ),
    }

    return {
        "cards": cards_list,
        "section_facts": section_facts,
    }


def _build_domain_event_timelines(
    saju_data: dict[str, Any],
    timing: dict[str, Any],
    gender: str,
) -> dict[str, dict[str, Any]]:
    """평생(20~76세) 세운·대운을 정통 억부·조후 용신 + 전체 합·충·형·파·해 + 삼형·자형 +
    대운↔세운 직접 상호작용(천극지충·충·복음·반음·합) + 특수 길신·흉살·삼재 + 12운성·12신살까지
    종합 반영하여 분야별 길·흉·화·복 구체 연도·나이 이벤트를 산출."""
    today = datetime.date.today()
    cur_year = today.year
    birth_year = int(
        (saju_data.get("input") or {}).get("solar", {}).get("year")
        or (saju_data.get("solar") or {}).get("year")
        or (cur_year - 30)
    )
    cur_age = max(1, cur_year - birth_year + 1)
    pillars = saju_data.get("pillars") or {}
    day_gan_idx = pillars.get("day", {}).get("gan_idx")
    if day_gan_idx is None:
        day_gan_idx = 0
    month_ji_ch = pillars.get("month", {}).get("ji", "")
    is_male = gender in ("남", "M", "m", "male")
    is_female = gender in ("여", "F", "f", "female")
    unknown_time = bool((saju_data.get("input") or {}).get("unknown_time"))

    # 1) 정확한 오행 분포 읽기 (top-level oh_summary 및 counts 모두 호환)
    oh_src = saju_data.get("oh_summary") or {}
    oh_raw = oh_src.get("counts") if isinstance(oh_src.get("counts"), dict) else oh_src
    oh_cnt = {
        "목": int(oh_raw.get("목", oh_raw.get("木", 0))),
        "화": int(oh_raw.get("화", oh_raw.get("火", 0))),
        "토": int(oh_raw.get("토", oh_raw.get("土", 0))),
        "금": int(oh_raw.get("금", oh_raw.get("金", oh_raw.get("金", 0)))),
        "수": int(oh_raw.get("수", oh_raw.get("水", 0))),
    }
    oh_map_kr = {"木": "목", "火": "화", "土": "토", "金": "금", "金": "금", "水": "수"}
    day_oh = oh_map_kr.get(GAN_OH[day_gan_idx][0], "목")

    # 일간 오행 기준 오행 상생·상극 관계 매핑
    oh_cycle = ["목", "화", "토", "금", "수"]
    d_pos = oh_cycle.index(day_oh)
    oh_bigeop = oh_cycle[d_pos]            # 비겁 (나와 같은 오행)
    oh_siksang = oh_cycle[(d_pos + 1) % 5] # 식상 (내가 생하는 오행)
    oh_jaesung = oh_cycle[(d_pos + 2) % 5] # 재성 (내가 극하는 오행)
    oh_gwan = oh_cycle[(d_pos + 3) % 5]    # 관성 (나를 극하는 오행)
    oh_insung = oh_cycle[(d_pos + 4) % 5]  # 인성 (나를 생하는 오행)

    # 2) 정통 억부(신강/신약) + 조후(여름 水 / 겨울 火) 희용신·기신 판정
    tg = _compute_tonggeun(saju_data, unknown_time)
    tg_lbl = str(tg.get("label", ""))
    my_side_cnt = oh_cnt[oh_bigeop] + oh_cnt[oh_insung]
    other_side_cnt = oh_cnt[oh_siksang] + oh_cnt[oh_jaesung] + oh_cnt[oh_gwan]
    is_weak = ("신약" in tg_lbl) or (my_side_cnt <= 2 and other_side_cnt >= 4)
    is_strong = (not is_weak) and (("신강" in tg_lbl) or my_side_cnt >= 4)

    johu_oh = ""
    if month_ji_ch in ("巳", "午", "未"):
        johu_oh = "수"
    elif month_ji_ch in ("亥", "子", "丑"):
        johu_oh = "화"

    if is_weak:
        fav_ohs = {oh_insung, oh_bigeop}
        unfav_ohs = {oh_gwan, oh_jaesung, oh_siksang}
    elif is_strong:
        fav_ohs = {oh_siksang, oh_jaesung, oh_gwan}
        unfav_ohs = {oh_bigeop, oh_insung}
    else:
        min_v = min(oh_cnt.values()) if oh_cnt else 0
        fav_ohs = {k for k, v in oh_cnt.items() if v == min_v or v == 0}
        unfav_ohs = {k for k, v in oh_cnt.items() if v >= 3}

    if johu_oh:
        fav_ohs.add(johu_oh)
        unfav_ohs.discard(johu_oh)

    # 3) 10년 대운 전수 채점 (억부·조후 + 합·충·천극지충·삼형·자형·공망·원진)
    daeun_pillars = (saju_data.get("daeun") or {}).get("pillars") or []
    daeun_age_meta: dict[int, dict[str, Any]] = {}
    daeun_evals: list[dict[str, Any]] = []
    oh_ke_pairs = {frozenset({"목", "토"}), frozenset({"토", "수"}), frozenset({"수", "화"}), frozenset({"화", "금"}), frozenset({"금", "목"})}

    for dp in daeun_pillars:
        st_age = int(dp.get("start_age") or dp.get("age") or 0)
        d_g = dp.get("gan_idx")
        d_j = dp.get("ji_idx")
        if d_g is None and dp.get("gan") in GAN:
            d_g = GAN.index(dp["gan"])
        if d_j is None and dp.get("ji") in JI:
            d_j = JI.index(dp["ji"])
        if d_g is None or d_j is None:
            continue
        d_inter = analyze_luck_interaction(saju_data, d_g, d_j)
        d_hcp = d_inter.get("hcp") or []
        d_shinsal = d_inter.get("shinsal") or []
        d_has_hap = bool(d_inter.get("cheongan_hap") or d_inter.get("samhap") or d_inter.get("banghap") or any("육합" in x for x in d_hcp))
        d_has_cgc = any("천극지충" in x for x in d_hcp)
        d_has_samhyung = any("삼형 완성" in x for x in d_hcp)
        d_has_chung = any("충(" in x or "천극지충" in x for x in d_hcp)
        d_has_hyung = any("형(" in x or "자형(" in x for x in d_hcp)
        d_has_pa_hae = any("파(" in x or "해(" in x for x in d_hcp)
        d_has_gongmang = any(x.startswith("공망") for x in d_shinsal)
        d_has_wonjin = any("원진" in x or "귀문관" in x for x in d_shinsal)

        d_g_oh = oh_map_kr.get(GAN_OH[d_g][0], "")
        d_j_oh = oh_map_kr.get(JI_OH[d_j][0], "")
        d_sd = _compute_saeun_detail(saju_data, d_g, d_j)
        d_gilsin = d_sd.get("gilsin") or []
        d_gilsin_pts = (10 if "천을귀인" in d_gilsin else 0) + (8 if any(k in d_gilsin for k in ("암록", "금여록", "건록", "천주귀인", "복성귀인")) else 0)

        # 13권 대운 7:3 배분 원리: 전반 5년(천간 70% · 지지 30%) vs 후반 5년(천간 30% · 지지 70%)
        g_fav = (14 if d_g_oh in fav_ohs else 0) + (6 if johu_oh and d_g_oh == johu_oh else 0)
        j_fav = (18 if d_j_oh in fav_ohs else 0) + (8 if johu_oh and d_j_oh == johu_oh else 0) + d_gilsin_pts
        g_unfav = 12 if d_g_oh in unfav_ohs else 0
        j_unfav = 16 if d_j_oh in unfav_ohs else 0

        fav_pts = (8 if d_g_oh in fav_ohs else 0) + (14 if d_j_oh in fav_ohs else 0) + (8 if johu_oh and johu_oh in (d_g_oh, d_j_oh) else 0) + (d_gilsin_pts // 2)
        unfav_pts = (7 if d_g_oh in unfav_ohs else 0) + (13 if d_j_oh in unfav_ohs else 0)

        clash_pen = (
            (24 if d_has_cgc else (16 if d_has_chung else 0))
            + (20 if d_has_samhyung else (8 if d_has_hyung else 0))
            + (6 if d_has_pa_hae else 0)
            + (12 if d_has_gongmang else 0)
            + (8 if d_has_wonjin else 0)
        )
        d_good_score = fav_pts - unfav_pts + (10 if d_has_hap else 0) - clash_pen
        d_bad_score = unfav_pts - (fav_pts // 2) + clash_pen
        # 전반 5년 vs 후반 5년 차등 점수 (후반 5년은 지지 희신·길신·반합이 70% 비중으로 살아남)
        fh_good = int(g_fav * 0.7 + j_fav * 0.3) - int(g_unfav * 0.7 + j_unfav * 0.3) + (6 if d_has_hap else 0) - clash_pen
        sh_good = int(g_fav * 0.3 + j_fav * 0.7) - int(g_unfav * 0.3 + j_unfav * 0.7) + (14 if d_has_hap else 0) - int(clash_pen * (0.55 if (d_j_oh in fav_ohs and d_gilsin_pts >= 10) else 0.9))

        age_rng_lbl = dp.get("age_range") or f"{st_age} ~ {st_age + 9}"
        d_info = {
            "start_age": st_age,
            "age_range": age_rng_lbl,
            "label": f"{age_rng_lbl}세 대운",
            "gan_idx": d_g,
            "ji_idx": d_j,
            "good_score": d_good_score,
            "fh_good": fh_good,
            "sh_good": sh_good,
            "bad_score": d_bad_score,
            "d_gilsin": d_gilsin,
            "has_major_clash": d_has_cgc or d_has_samhyung or d_has_chung,
        }
        if 20 <= st_age <= 65:
            daeun_evals.append(d_info)
        for a in range(st_age, st_age + 10):
            daeun_age_meta[a] = d_info

    # 20~65세 대운 중 진짜 최고 대운(충·삼형 없는 순수 호운 우선) & 최악 고비 대운 선정
    best_daeun_lbl = ""
    hard_daeun_lbl = ""
    if daeun_evals:
        best_d = max(daeun_evals, key=lambda x: x["good_score"])
        if best_d["good_score"] >= 8 and not best_d["has_major_clash"]:
            best_daeun_lbl = best_d["label"]
        hard_list = sorted([x for x in daeun_evals if x["bad_score"] >= 14], key=lambda x: -x["bad_score"])
        if hard_list:
            top_hards = sorted(hard_list[:2], key=lambda x: x["start_age"])
            hard_daeun_lbl = " · ".join(x["label"] for x in top_hards)

    # 4) saeun_80에 이미 계산된 정밀 세운 상세(특수 길신·흉살·삼재·12운성·12신살·삼형·이중중첩) 인덱싱
    saeun_detail_by_year: dict[int, dict[str, Any]] = {}
    for col in (saju_data.get("saeun_80") or {}).get("columns") or []:
        for cell in col:
            sy = cell.get("solar_year")
            if sy is not None and cell.get("detail"):
                saeun_detail_by_year[int(sy)] = cell["detail"]

    # 5) 15~80세 평생 세운 전수 스캔 (초년·중년·말년 + 6대 분야 모두 커버)
    min_age = 15
    max_age = 80
    rows: list[dict[str, Any]] = []
    for age in range(min_age, max_age + 1):
        yr = birth_year + age - 1
        g_idx = (yr - 4) % 10
        j_idx = (yr - 4) % 12
        d_meta = daeun_age_meta.get(age)
        d_g = d_meta["gan_idx"] if d_meta else None
        d_j = d_meta["ji_idx"] if d_meta else None

        # 정밀 세운 상세(특수 길신·흉살·삼재·12운성·12신살·삼형) 재사용 또는 즉석 계산
        sd = saeun_detail_by_year.get(yr)
        if sd is None:
            sd = _compute_saeun_detail(saju_data, g_idx, j_idx, daeun_gan_idx=d_g, daeun_ji_idx=d_j)

        inter = analyze_luck_interaction(saju_data, g_idx, j_idx)
        ss = _norm_sipsung(get_sipsung(day_gan_idx, g_idx))
        jjg = get_jijanggan(j_idx, 15)
        main_st = (jjg.get("stems") or [""])[-1]
        bss = _norm_sipsung(get_sipsung(day_gan_idx, GAN.index(main_st))) if main_st in GAN else ss

        tags = inter.get("all_tags") or []
        hcp = inter.get("hcp") or []
        shinsal = inter.get("shinsal") or []
        gilsin_list = sd.get("gilsin") or []
        special_sal = sd.get("special_sal") or []
        un12 = sd.get("un12", "")
        s12_day = sd.get("sinsal12_day", "")
        crisis_signals = sd.get("crisis_signals") or []
        double_events = sd.get("double_events") or []

        has_hap = bool(inter.get("cheongan_hap") or inter.get("samhap") or inter.get("banghap") or any("육합" in x for x in hcp))
        has_day_hap = any(("일지 육합" in x or ("일지" in x and "합" in x)) for x in tags)
        has_hour_hap = any(("시지 육합" in x or ("시지" in x and "합" in x)) for x in tags)
        has_day_chung = any(("일지 충" in x or "일주 천극지충" in x) for x in hcp)
        has_month_chung = any(("월지 충" in x or "월주 천극지충" in x) for x in hcp)
        has_hour_chung = any(("시지 충" in x or "시주 천극지충" in x) for x in hcp)
        has_hour_clash = has_hour_chung or any(("시지 형" in x or "시지 파" in x or "시지 해" in x) for x in hcp)
        has_cgc = any("천극지충" in x for x in hcp)
        has_samhyung = any("삼형 완성" in x for x in hcp) or any("삼형살 완성" in x for x in special_sal)
        has_chung = any("충(" in x or "천극지충" in x for x in hcp)
        has_hyung = any("형(" in x or "자형(" in x for x in hcp)
        has_pa_hae = any("파(" in x or "해(" in x for x in hcp)
        has_gongmang = bool(sd.get("is_gongmang")) or any(x.startswith("공망") for x in shinsal)
        has_wonjin = bool(sd.get("is_wonjin")) or any(("원진" in x or "귀문관" in x) for x in shinsal)
        has_yangin = bool(sd.get("is_yangin"))

        # 대운 ↔ 세운 직접 상호작용 (천극지충 · 충/반음 · 복음 · 천간합 · 육합)
        ds_good = 0
        ds_bad = 0
        if d_g is not None and d_j is not None:
            ds_map = HAP_CHUNG_PA_HYUNG_HAE[j_idx]
            if d_g == g_idx and d_j == j_idx:
                ds_bad += 12  # 세운-대운 복음(伏吟)
            if ds_map["충"] == d_j:
                g1_oh = oh_map_kr.get(GAN_OH[g_idx][0], "")
                g2_oh = oh_map_kr.get(GAN_OH[d_g][0], "")
                if frozenset({g1_oh, g2_oh}) in oh_ke_pairs:
                    ds_bad += 24  # 대운-세운 천극지충(반음)
                else:
                    ds_bad += 15  # 대운-세운 지지충
            if ds_map["합"] == d_j:
                ds_good += 8
            if abs(g_idx - d_g) == 5:
                ds_good += 8

        # 세운 오행 억부·조후 가중치
        g_oh = oh_map_kr.get(GAN_OH[g_idx][0], "")
        j_oh = oh_map_kr.get(JI_OH[j_idx][0], "")
        yr_fav = (8 if g_oh in fav_ohs else 0) + (14 if j_oh in fav_ohs else 0) + (8 if johu_oh and johu_oh in (g_oh, j_oh) else 0)
        yr_unfav = (7 if g_oh in unfav_ohs else 0) + (12 if j_oh in unfav_ohs else 0)

        # 특수 길신 · 흉살 · 삼재 · 12운성 · 12신살 가중치
        gilsin_wealth = (
            (14 if any(k in gilsin_list for k in ("암록", "금여록", "천주귀인", "건록")) else 0)
            + (8 if "천을귀인" in gilsin_list else 0)
        )
        # 대운 지지 재성(편재·정재) + 천을귀인 + 세운 건록·암록·천주·천간합·역마 호응 시 재물 폭발 시너지
        d_ji_oh = oh_map_kr.get(JI_OH[d_j][0], "") if d_j is not None else ""
        d_has_cheoneul = bool(d_meta and "천을귀인" in (d_meta.get("d_gilsin") or []))
        is_daeun_second_half = bool(d_meta and age >= d_meta["start_age"] + 5)
        daeun_wealth_synergy = 0
        if d_ji_oh == oh_jaesung:
            if gilsin_wealth >= 14 or inter.get("cheongan_hap") or s12_day == "역마살":
                daeun_wealth_synergy += 18 if is_daeun_second_half else 10
            if d_has_cheoneul and is_daeun_second_half:
                daeun_wealth_synergy += 10
        gilsin_career = 8 if any(k in gilsin_list for k in ("천을귀인", "문창귀인", "학당귀인", "월덕귀인", "천덕귀인")) else 0
        gilsin_rel = 10 if any(k in gilsin_list for k in ("천을귀인", "월덕귀인", "천덕귀인", "복성귀인")) else 0
        sal_health_risk = (
            (14 if "백호대살" in special_sal else 0)
            + (10 if "탕화살" in special_sal else 0)
            + (10 if has_yangin else 0)
            + (8 if any("삼재" in s for s in special_sal) else 0)
            + (12 if crisis_signals else 0)
            + (10 if double_events else 0)
        )
        sal_love_risk = (
            (12 if any(k in special_sal for k in ("음착살", "양차살")) else 0)
            + (10 if any(k in special_sal for k in ("고진살", "과숙살")) else 0)
        )
        sal_love_good = (10 if "홍염살" in special_sal else 0) + (10 if s12_day == "도화살" else 0)
        un12_good = 8 if un12 in ("건록", "제왕", "장생", "관대") else 0
        un12_weak = 8 if un12 in ("병", "사", "묘", "절") else 0
        s12_risk = 8 if s12_day in ("겁살", "재살") else 0

        # 대운(전반 5년 vs 후반 5년 7:3 배분 반영) + 세운(30% + 이벤트성) 결합 점수
        d_good = (
            (d_meta["sh_good"] if (d_meta and age >= d_meta["start_age"] + 5) else d_meta["fh_good"])
            if d_meta else 0
        )
        d_bad = (d_meta["bad_score"] if d_meta else 0)

        # 억부(신강/신약)에 따른 재물·직업 십성 극성 반영
        if is_weak:
            w_ss_good = (14 if ss in ("정인", "비견") else (8 if ss == "정재" and j_oh in fav_ohs else 0)) + (10 if bss in ("정인", "비견") else 0)
            w_ss_bad = (14 if ss in ("편관", "편재", "겁재") else 0) + (10 if bss in ("편관", "재성", "겁재") else 0)
            c_ss_good = (16 if ss in ("정인", "비견", "정관") else 0) + (10 if bss in ("정인", "비견") else 0)
            c_ss_bad = (16 if ss in ("편관", "상관") else 0)
        else:
            w_ss_good = (16 if ss in ("정재", "편재", "식신") else 0) + (12 if bss in ("정재", "편재", "식신") else 0)
            w_ss_bad = (18 if ss in ("겁재", "비견") else (10 if ss == "편인" else 0)) + (10 if bss in ("겁재", "비견") else 0)
            c_ss_good = (16 if ss in ("정관", "식신", "정재") else (12 if ss in ("편관", "정인") else 0)) + (10 if bss in ("정관", "식신", "정재") else 0)
            c_ss_bad = (16 if ss in ("상관", "겁재", "편관") else 0)

        w_good = (
            d_good + yr_fav - yr_unfav + w_ss_good + ds_good + gilsin_wealth + daeun_wealth_synergy + un12_good
            + (8 if has_hap else 0)
            - (18 if has_cgc else (14 if has_chung else 0))
            - (16 if has_samhyung else 0)
            - (12 if has_gongmang else 0)
            - ds_bad
        )
        w_bad = (
            d_bad + yr_unfav - (yr_fav // 2) + w_ss_bad + ds_bad + s12_risk
            + (18 if has_cgc else (12 if has_chung else 0))
            + (16 if has_samhyung else (8 if has_hyung else 0))
            + (10 if has_gongmang else 0)
            + (6 if has_pa_hae else 0)
            + (8 if any("삼재" in s for s in special_sal) else 0)
        )

        c_good = (
            d_good + yr_fav - yr_unfav + c_ss_good + ds_good + gilsin_career + un12_good
            + (8 if has_hap else 0)
            - (16 if has_month_chung else (10 if has_chung else 0))
            - (16 if has_samhyung else 0)
            - ds_bad
        )
        c_bad = (
            d_bad + yr_unfav + c_ss_bad + ds_bad + s12_risk
            + (18 if has_month_chung else (12 if has_chung else 0))
            + (16 if has_samhyung else (10 if has_hyung else 0))
            + (10 if has_gongmang else 0)
            + (10 if has_cgc else 0)
        )

        spouse_ss = ("정재", "편재") if is_male else (("정관", "편관") if is_female else ("정재", "정관"))
        rival_ss = ("겁재", "비견") if is_male else (("상관", "겁재") if is_female else ("겁재", "상관"))
        l_good = (
            (d_good // 2) + (yr_fav // 2) + sal_love_good + gilsin_rel + ds_good
            + (18 if ss in spouse_ss else 0) + (12 if bss in spouse_ss else 0)
            + (16 if has_day_hap else (8 if has_hap else 0))
            - (20 if has_day_chung else (10 if has_chung else 0))
            - sal_love_risk
        )
        l_bad = (
            (d_bad // 2) + sal_love_risk + ds_bad
            + (24 if has_day_chung else (10 if has_chung else 0))
            + (14 if ss in rival_ss else 0)
            + (12 if has_wonjin else 0)
            + (14 if has_samhyung else (8 if has_hyung or has_pa_hae else 0))
            + (12 if has_cgc else 0)
        )

        r_good = (
            (d_good // 2) + (yr_fav // 2) + gilsin_rel + ds_good
            + (14 if ss in ("정인", "정관", "식신") else 0)
            + (14 if has_hap else 0)
            - (14 if has_wonjin else 0)
            - (10 if has_chung else 0)
        )
        r_bad = (
            (d_bad // 2) + ds_bad + s12_risk
            + (18 if has_wonjin else 0)
            + (16 if has_samhyung else (12 if has_hyung or has_pa_hae else 0))
            + (12 if ss in ("겁재", "상관") else 0)
            + (12 if has_chung else 0)
        )

        h_bad = (
            d_bad + yr_unfav + ds_bad + sal_health_risk + un12_weak
            + (22 if has_cgc else 0)
            + (18 if has_samhyung else 0)
            + (16 if has_day_chung or has_month_chung else (10 if has_chung else 0))
            + (12 if has_hyung else 0)
            + (10 if ss == "편관" else 0)
        )

        # 자식운(자녀운): 남성=관성(정관·편관), 여성=식상(식신·상관), 시지 합·충 + 학업/귀인 길신 반영
        child_ss = ("정관", "편관") if is_male else (("식신", "상관") if is_female else ("식신", "정관"))
        ch_good = (
            (d_good // 2) + (yr_fav // 2) + gilsin_career + ds_good
            + (18 if ss in child_ss else 0) + (12 if bss in child_ss else 0)
            + (16 if has_hour_hap else (8 if has_hap else 0))
            - (18 if has_hour_chung else (8 if has_chung else 0))
        )
        ch_bad = (
            (d_bad // 2) + ds_bad
            + (22 if has_hour_chung else (12 if has_hour_clash else (8 if has_chung else 0)))
            + (14 if has_samhyung else (8 if has_hyung else 0))
            + (10 if has_gongmang or has_wonjin else 0)
        )

        rows.append({
            "year": yr,
            "age": age,
            "label": f"{age}세({yr}년)",
            "ganji": f"{GAN[g_idx]}{JI[j_idx]}",
            "sipsung": ss,
            "is_future": yr >= cur_year,
            "w_good": w_good, "w_bad": w_bad,
            "c_good": c_good, "c_bad": c_bad,
            "l_good": l_good, "l_bad": l_bad,
            "r_good": r_good, "r_bad": r_bad,
            "h_bad": h_bad,
            "ch_good": ch_good, "ch_bad": ch_bad,
            "overall_good": (w_good + c_good + r_good) // 3,
            "overall_bad": (w_bad + c_bad + h_bad) // 3,
        })

    def _pick_distinct(score_key: str, count: int = 3, prefer_future_first: bool = True, age_min: int | None = None, age_max: int | None = None) -> list[dict[str, Any]]:
        pool = [r for r in rows if (age_min is None or r["age"] >= age_min) and (age_max is None or r["age"] <= age_max)]
        if not pool:
            pool = rows
        picked: list[dict[str, Any]] = []
        if prefer_future_first:
            fut_pool = sorted([r for r in pool if r["is_future"] and r["year"] <= cur_year + 18], key=lambda x: (-x[score_key], x["age"]))
            for cand in fut_pool:
                if len(picked) >= min(2, count):
                    break
                if all(abs(cand["age"] - p["age"]) >= 3 for p in picked):
                    picked.append(cand)
        all_sorted = sorted(pool, key=lambda x: (-x[score_key], x["age"]))
        for cand in all_sorted:
            if len(picked) >= count:
                break
            if all(abs(cand["age"] - p["age"]) >= 3 for p in picked):
                picked.append(cand)
        return sorted(picked, key=lambda x: x["age"])

    def _fmt_labels(items: list[dict[str, Any]]) -> str:
        return ", ".join(x["label"] for x in items)

    adult_min = max(20, min(22, cur_age - 6))
    adult_max = min(76, max(68, cur_age + 18))
    w_good_yrs = _pick_distinct("w_good", 4 if cur_age >= 38 else 3, prefer_future_first=True, age_min=adult_min, age_max=adult_max)
    w_bad_yrs = _pick_distinct("w_bad", 2, prefer_future_first=True, age_min=adult_min, age_max=adult_max)
    c_good_yrs = _pick_distinct("c_good", 3, prefer_future_first=True, age_min=adult_min, age_max=adult_max)
    c_bad_yrs = _pick_distinct("c_bad", 2, prefer_future_first=True, age_min=adult_min, age_max=adult_max)
    love_min = 24 if cur_age <= 52 else max(24, cur_age - 8)
    love_max = 56 if cur_age <= 52 else cur_age + 15
    l_good_yrs = _pick_distinct("l_good", 3, prefer_future_first=True, age_min=love_min, age_max=love_max)
    l_bad_yrs = _pick_distinct("l_bad", 2, prefer_future_first=True, age_min=love_min, age_max=love_max)
    r_good_yrs = _pick_distinct("r_good", 2, prefer_future_first=True, age_min=adult_min, age_max=adult_max)
    r_bad_yrs = _pick_distinct("r_bad", 2, prefer_future_first=True, age_min=adult_min, age_max=adult_max)
    h_bad_yrs = _pick_distinct("h_bad", 3, prefer_future_first=True, age_min=adult_min, age_max=adult_max)
    ch_min = max(25, cur_age - 8)
    ch_max = min(74, max(62, cur_age + 18))
    ch_good_yrs = _pick_distinct("ch_good", 3, prefer_future_first=True, age_min=ch_min, age_max=ch_max)
    ch_bad_yrs = _pick_distinct("ch_bad", 2, prefer_future_first=True, age_min=ch_min, age_max=ch_max)

    # 초년(15~30세) · 중년(31~60세) · 말년(61~80세) 시기별 종합 길흉 이벤트 산출
    early_good = _pick_distinct("overall_good", 2, prefer_future_first=(cur_age < 30), age_min=15, age_max=30)
    early_bad = _pick_distinct("overall_bad", 2, prefer_future_first=(cur_age < 30), age_min=15, age_max=30)
    mid_good = _pick_distinct("overall_good", 3, prefer_future_first=(cur_age < 60), age_min=31, age_max=60)
    mid_bad = _pick_distinct("overall_bad", 2, prefer_future_first=(cur_age < 60), age_min=31, age_max=60)
    late_good = _pick_distinct("overall_good", 2, prefer_future_first=True, age_min=61, age_max=80)
    late_bad = _pick_distinct("overall_bad", 2, prefer_future_first=True, age_min=61, age_max=80)

    stages_events = {
        "early": {
            "good_years": early_good,
            "bad_years": early_bad,
            "good_text": (
                f"초년기 가운데 가장 밝게 길이 열렸던 시기는 {_fmt_labels(early_good)} 무렵으로, 학업 성취·시험 합격·첫 취업이나 좋은 인연 등 자립의 발판이 마련되던 흐름입니다."
                if cur_age > 30 else
                f"초년기 가운데 가장 밝게 길이 열리는 시기는 {_fmt_labels(early_good)} 무렵으로, 학업 성취·자격 취득·취업이나 진로 결정에서 뚜렷한 성과가 따르기 좋습니다."
            ),
            "bad_text": (
                f"반면 초년기 고비로는 {_fmt_labels(early_bad)} 무렵에 가정 환경 변화·진로 방황·대인 갈등이나 체력 소모를 겪었더라도, 그 경험이 훗날 삶의 균형을 잡는 데 큰 도움이 됩니다."
                if cur_age > 30 else
                f"반면 초년기 고비로는 {_fmt_labels(early_bad)} 무렵에 진로 흔들림·성급한 선택·대인 마찰이 생기기 쉬우니, 중요한 결정을 앞두고 미리 점검하면 충분히 무난하게 넘길 수 있습니다."
            ),
        },
        "middle": {
            "good_years": mid_good,
            "bad_years": mid_bad,
            "good_text": (
                f"중년기 핵심 도약과 성취가 집중되는 시기는 {_fmt_labels(mid_good)} 무렵으로, 승진·사업 확장·부동산이나 목돈 마련처럼 사회적 입지와 자산이 한 단계 올라서는 전환점이 됩니다."
            ),
            "bad_text": (
                f"중년기 반드시 대비할 큰 고비는 {_fmt_labels(mid_bad)} 무렵으로, 무리한 확장·보증·동업 갈등이나 과로가 겹치기 쉬우므로 현금 비중과 정기 검진을 미리 관리하면 큰 손실을 줄일 수 있습니다."
            ),
        },
        "late": {
            "good_years": late_good,
            "bad_years": late_bad,
            "good_text": (
                f"말년기 복록과 안정이 가장 두드러지는 시기는 {_fmt_labels(late_good)} 무렵으로, 평생 쌓아온 자산·문서의 결실과 자녀·가족의 경사, 마음의 평안을 두루 누리기 좋은 흐름입니다."
            ),
            "bad_text": (
                f"말년기 주의할 시기는 {_fmt_labels(late_bad)} 무렵으로, 체력 저하·낙상이나 지인·가족 관련 보증 유출을 미리 예방하고 규칙적인 휴식 습관을 챙기면 편안한 노후를 지킬 수 있습니다."
            ),
        },
    }

    def _first_future_label(items: list[dict[str, Any]], fallback: str) -> str:
        fut = [x for x in items if x["is_future"]]
        return fut[0]["label"] if fut else (items[-1]["label"] if items else fallback)

    next_good_lbl = _first_future_label(w_good_yrs, "다가오는 상승기")
    next_bad_lbl = _first_future_label(w_bad_yrs, "다가오는 변동 시기")
    next_health_lbl = _first_future_label(h_bad_yrs, "다가오는 환절기")
    next_love_lbl = _first_future_label(l_good_yrs, "다가오는 인연 상승기")
    if next_bad_lbl == next_health_lbl:
        bad_pair_phrase = f"재물 손재와 건강 변수가 함께 겹치는 {next_bad_lbl}"
    else:
        bad_pair_phrase = f"손재·변동이 예고된 {next_bad_lbl}과 건강 고비인 {next_health_lbl}"
    if next_good_lbl == next_love_lbl:
        good_pair_phrase = f"재물과 인연의 복이 동시에 열리는 {next_good_lbl}"
    else:
        good_pair_phrase = f"재물 기회가 열리는 {next_good_lbl}과 인연·경사가 따르는 {next_love_lbl}"

    daeun_good_note = f"큰 대운에서는 {best_daeun_lbl}이 자산 기반을 키우기 가장 유리한 구간이 되며, " if best_daeun_lbl else ""
    daeun_hard_note = f"특히 {hard_daeun_lbl} 구간은 원국과의 충돌·변동이 겹쳐 재정적 흔들림을 겪기 쉬운 고비이므로 더욱 보수적으로 지켜야 하며, " if hard_daeun_lbl else ""

    return {
        "wealth": {
            "good_years": w_good_yrs,
            "bad_years": w_bad_yrs,
            "good_text": (
                f"금전 흐름에서 목돈과 수익이 크게 들어오는 재물 전성기는 {_fmt_labels(w_good_yrs)} 무렵입니다. "
                + daeun_good_note
                + "이 해들에는 매출 급증·부동산이나 장기 자산 마련 같은 눈에 띄는 금전 경사가 따르기 좋습니다."
            ),
            "bad_text": (
                f"반대로 {_fmt_labels(w_bad_yrs)} 무렵에는 지인 보증·동업 갈등·무리한 투자나 예상치 못한 큰 지출로 손재가 생기기 쉬운 고비입니다. "
                + daeun_hard_note
                + "이 시기에는 수익을 욕심내기보다 현금 비중을 높이고 계약서와 보증 요청을 단호히 거절해야 모은 돈을 지킬 수 있습니다."
            ),
        },
        "career": {
            "good_years": c_good_yrs,
            "bad_years": c_bad_yrs,
            "good_text": (
                f"직장·사업에서 승진·합격·독립 창업의 문이 활짝 열리는 시기는 {_fmt_labels(c_good_yrs)} 무렵입니다. "
                "이 해들에는 조건 좋은 이직·대형 계약 성사·직책 상승처럼 사회적 지위와 실적이 한 단계 뛰어오르는 이벤트가 따르기 좋습니다."
            ),
            "bad_text": (
                f"반면 {_fmt_labels(c_bad_yrs)} 무렵에는 상사·동료와의 마찰, 업무 과부하, 계약 시비나 관재·구설로 퇴사·이직 충동이 커지기 쉬운 고비입니다. "
                "감정적으로 자리를 박차고 나오기보다 증빙과 실적을 문서로 챙기며 다음 대안을 확보한 뒤 움직이는 편이 안전합니다."
            ),
        },
        "love": {
            "good_years": l_good_yrs,
            "bad_years": l_bad_yrs,
            "good_text": (
                f"배우자 인연과 결혼운이 뚜렷하게 찾아오는 시기는 {_fmt_labels(l_good_yrs)} 무렵입니다. "
                "미혼이라면 평생 함께할 진중한 인연이나 결혼·약혼으로 이어질 확률이 높고, 기혼이라면 부부 화합이나 집안에 기쁜 경사가 찾아오기 좋은 흐름입니다."
            ),
            "bad_text": (
                f"애정 관계에서 주의해야 할 시기는 {_fmt_labels(l_bad_yrs)} 무렵으로, 사소한 오해나 환경 변화가 겹치며 권태·배우자 갈등·이별 위기로 번지기 쉬운 고비입니다. "
                "이 시기에는 감정이 올라온 상태에서 결론을 내리지 말고 대화 간격을 조절하며 서로의 입장 차이를 먼저 확인해 주세요."
            ),
        },
        "relationships": {
            "good_years": r_good_yrs,
            "bad_years": r_bad_yrs,
            "good_text": (
                f"결정적인 귀인과 후원자 인맥이 연결되는 시기는 {_fmt_labels(r_good_yrs)} 무렵입니다. "
                "막혔던 일의 해결책을 쥐고 있는 멘토·윗사람·든든한 동업자를 만나 협업 시너지와 소개 기회가 활발하게 이어집니다."
            ),
            "bad_text": (
                f"인간관계에서 조심할 시기는 {_fmt_labels(r_bad_yrs)} 무렵으로, 가까운 지인과의 금전·말실수 갈등이나 오해로 인한 구설·단절이 생기기 쉽습니다. "
                "돈거래와 비밀 이야기는 아무리 친한 사이여도 선을 긋고, 중요한 약속은 반드시 문자나 메모로 남겨 두세요."
            ),
        },
        "health": {
            "bad_years": h_bad_yrs,
            "bad_text": (
                f"연도별 건강·안전 고비로는 {_fmt_labels(h_bad_yrs)} 무렵에 체력 급감·과로 누적·갑작스러운 수술·낙상·교통사고나 집안 우환 같은 변수가 겹치기 쉽습니다. "
                "해당 연도에는 무리한 야근과 과음을 줄이고 상반기 안에 종합 건강검진과 운전·일상 안전 점검을 미리 챙겨 두어야 큰 탈을 막을 수 있습니다."
            ),
        },
        "children": {
            "good_years": ch_good_yrs,
            "bad_years": ch_bad_yrs,
            "good_text": (
                f"자녀와 관련된 기쁜 소식과 인연 복이 크게 열리는 시기는 {_fmt_labels(ch_good_yrs)} 무렵입니다. "
                "이 해들에는 자녀를 얻는 경사나 자녀의 학업·합격·취업·결혼 같은 성장의 보람이 따르며, 부모와 자녀 사이의 유대가 한층 깊어지기 좋습니다."
            ),
            "bad_text": (
                f"반면 {_fmt_labels(ch_bad_yrs)} 무렵에는 자녀의 진로 변동·이른 독립·유학이나 세대 차이로 인한 의사소통 갈등이 생기기 쉬우니, "
                "지나치게 통제하려 하기보다 한 걸음 물러서서 믿고 응원해 주면 관계를 편안하게 지킬 수 있습니다."
            ),
        },
        "advice": {
            "next_good": next_good_lbl,
            "next_bad": next_bad_lbl,
            "next_health_bad": next_health_lbl,
            "next_love_good": next_love_lbl,
            "bad_pair_phrase": bad_pair_phrase,
            "good_pair_phrase": good_pair_phrase,
        },
        "stages": stages_events,
    }


def _build_resolution_forecast(
    saju_data: dict[str, Any],
    timing: dict[str, Any],
) -> dict[str, Any]:
    """'지금 답답한 이유 · 언제쯤 풀리는지(월/년/나이) · 앞으로 어떻게 진행될지' 현안 해소 타임라인 생성."""
    today = datetime.date.today()
    cur_year = today.year
    cur_month = today.month
    korean_age = int(timing.get("korean_age") or 0)

    # 1) 향후 12개월 월운 점수 조회 (올해 + 내년)
    upcoming: list[dict[str, Any]] = []
    try:
        m_this = compute_monthly_fortune(saju_data, year=cur_year).get("months") or []
        m_next = compute_monthly_fortune(saju_data, year=cur_year + 1).get("months") or []
        for m in m_this:
            if int(m.get("month", 0)) >= cur_month:
                upcoming.append({"year": cur_year, **m})
        for m in m_next:
            if len(upcoming) < 13:
                upcoming.append({"year": cur_year + 1, **m})
    except Exception:
        upcoming = []

    cur_m_item = upcoming[0] if upcoming else {"year": cur_year, "month": cur_month, "score": 70, "grade": "무난"}
    future_months = upcoming[1:13] if len(upcoming) > 1 else []

    # 가장 먼저 숨통이 트이는 달 (향후 1~5개월 중 76점 이상 첫 달, 없으면 최고점 달)
    near_window = future_months[:5]
    first_relief = next((m for m in near_window if int(m.get("score", 0)) >= 76), None)
    if not first_relief and near_window:
        first_relief = max(near_window, key=lambda x: int(x.get("score", 0)))

    # 향후 1년 중 가장 크게 풀리는 달 (최고점)
    peak_month = max(future_months, key=lambda x: int(x.get("score", 0))) if future_months else None
    # 향후 6개월 중 잠시 속도를 줄여야 할 주의 달 (최저점)
    caution_month = min(future_months[:6], key=lambda x: int(x.get("score", 100))) if future_months else None

    first_relief_lbl = f"{first_relief['year']}년 {first_relief['month']}월" if first_relief else f"{cur_year + 1}년 초"
    peak_month_lbl = f"{peak_month['year']}년 {peak_month['month']}월" if peak_month else f"{cur_year + 1}년 상반기"
    caution_month_lbl = f"{caution_month['year']}년 {caution_month['month']}월" if caution_month else "가까운 환절기"

    # 2) 향후 5년 세운 흐름 분석 (원국 부족 오행 보완 + 합/충 점수)
    oh_raw = saju_data.get("oh_summary") or {}
    oh_counts = {
        "木": int(oh_raw.get("木", 0)),
        "火": int(oh_raw.get("火", 0)),
        "土": int(oh_raw.get("土", 0)),
        "金": int(oh_raw.get("金", oh_raw.get("金", 0))),
        "水": int(oh_raw.get("水", 0)),
    }
    weakest_oh = min(oh_counts, key=lambda k: oh_counts[k])
    saeun_raw = saju_data.get("saeun_80") or {}
    saeun_items: list[dict[str, Any]] = []
    if isinstance(saeun_raw, dict):
        for col in saeun_raw.get("columns") or []:
            if isinstance(col, list):
                saeun_items.extend(it for it in col if isinstance(it, dict))
    elif isinstance(saeun_raw, list):
        saeun_items = [it for it in saeun_raw if isinstance(it, dict)]

    next5_years: list[dict[str, Any]] = []
    for item in saeun_items:
        yr = int(item.get("solar_year") or item.get("year") or 0)
        if cur_year <= yr <= cur_year + 4:
            gj = str(item.get("ganji") or "")
            g_ch = gj[0] if len(gj) >= 1 else ""
            j_ch = gj[1] if len(gj) >= 2 else ""
            g_idx = GAN.index(g_ch) if g_ch in GAN else 0
            j_idx = JI.index(j_ch) if j_ch in JI else 0
            inter = analyze_luck_interaction(saju_data, g_idx, j_idx)
            sc = int(inter.get("score", 70))
            g_oh = GAN_OH[g_idx][0] if isinstance(GAN_OH[g_idx], (tuple, list)) else str(GAN_OH[g_idx])
            j_oh = JI_OH[j_idx][0] if isinstance(JI_OH[j_idx], (tuple, list)) else str(JI_OH[j_idx])
            has_weak = (g_oh == weakest_oh or j_oh == weakest_oh)
            if has_weak:
                sc += 8
            next5_years.append({
                "year": yr,
                "ganji": gj,
                "score": sc,
                "has_weak": has_weak,
                "has_chung": bool(inter.get("has_chung") or inter.get("has_hyung")),
                "has_hap": bool(inter.get("has_hap")),
                "sipsung": str(item.get("sipsung") or ""),
            })

    cur_yr_info = next((y for y in next5_years if y["year"] == cur_year), None)
    future_yrs = [y for y in next5_years if y["year"] > cur_year]
    best_yr = max(future_yrs, key=lambda x: (x["score"], 1 if x["has_weak"] else 0)) if future_yrs else None
    best_yr_lbl = f"{best_yr['year']}년" if best_yr else f"{cur_year + 1}년"

    # 3) 현재 대운 단계 & 다음 대운 전환 시점
    cd = timing.get("current_daeun") or {}
    next_turn_lbl = ""
    if cd:
        yr_in = int(cd.get("year_in_daeun") or 1)
        start_age = int(cd.get("start_age") or 0)
        if yr_in <= 5 and start_age:
            mid_age = start_age + 5
            next_turn_lbl = f"{mid_age}세(현재 10년 흐름 후반부 진입)"
        elif start_age:
            next_age = start_age + 10
            next_turn_lbl = f"{next_age}세(새 10년 대운 교체)"
    if not next_turn_lbl and korean_age:
        next_turn_lbl = f"{korean_age + 2}세 무렵"

    # 4) 현재 답답함의 구조적 원인 진단
    cur_yr_blocked = bool(cur_yr_info and (cur_yr_info["has_chung"] or cur_yr_info["score"] < 72))
    cur_m_low = int(cur_m_item.get("score", 72)) < 72
    if cur_yr_blocked:
        base_why = (
            f"올해({cur_year}년)는 기존 틀과 부딪히며 변화 압력이 커지는 구간이어서, "
            "계획한 일이 한 번에 매끄럽게 넘어가지 않고 막히거나 지체되는 체감이 크게 들기 쉽습니다."
        )
    elif cur_m_low:
        base_why = (
            f"큰 흐름이 완전히 막힌 것은 아니지만, 지금 지나고 있는 {cur_year}년 {cur_month}월 전후로 "
            "기운이 잠시 숨을 고르며 주변 변수가 겹쳐 평소보다 답답하게 느껴지는 구간입니다."
        )
    else:
        base_why = (
            f"지금({cur_year}년 {cur_month}월)은 겉으로 보기엔 버티고 있어도 내부적으로는 다음 단계로 넘어가기 위한 "
            "정리와 선택의 압박이 쌓여 있어 마음이 무겁고 답답하게 느껴지기 쉬운 시기입니다."
        )

    base_when = (
        f"가장 먼저 숨통이 트이기 시작하는 시점은 {first_relief_lbl}이며, "
        f"향후 1년 중 일이 가장 매끄럽게 풀리는 결정적 시기는 {peak_month_lbl}입니다. "
        f"연도 단위로는 {best_yr_lbl}에 막혀 있던 흐름이 본격적으로 열리고, {next_turn_lbl}에 판 자체가 한 단계 바뀝니다."
    )

    topics = [
        {
            "key": "overall",
            "label": "전체 흐름",
            "why_stuck": base_why,
            "when_resolves": base_when,
            "steps": [
                {"stage": f"1단계 · 지금 ~ {first_relief_lbl}", "text": f"무리하게 밀어붙이기보다 꼬인 일의 우선순위를 정리하는 구간입니다. 특히 {caution_month_lbl} 전후에는 즉흥 결정이나 다툼을 피하세요."},
                {"stage": f"2단계 · {first_relief_lbl} ~ {peak_month_lbl}", "text": f"막혀 있던 연락·승인·협력이 하나씩 풀리며 숨통이 트입니다. 미뤄둔 중요한 제안이나 결정은 {peak_month_lbl}에 맞춰 움직이면 성과가 가장 큽니다."},
                {"stage": f"3단계 · {best_yr_lbl} 이후", "text": f"불안정하던 기반이 자리를 잡으며 새로운 기회와 조력자가 연결됩니다. {next_turn_lbl}을 기점으로 지금 고민하던 문제가 완전히 다른 국면으로 정리됩니다."},
            ],
        },
        {
            "key": "wealth",
            "label": "💰 돈 · 사업",
            "why_stuck": (
                f"{base_why} 특히 금전·사업 면에서는 들어올 돈이 늦어지거나 예상 밖의 지출·정산 문제로 현금흐름이 빠듯하게 느껴지기 쉬운 시기입니다."
            ),
            "when_resolves": (
                f"자금 압박의 첫 숨통은 {first_relief_lbl}에 트이기 시작하고, 실질적인 매출·계약·정산 회복은 {peak_month_lbl}에 탄력이 붙습니다. "
                f"본격적인 자산 반등과 수익 구조 안정은 {best_yr_lbl}에 자리 잡습니다."
            ),
            "steps": [
                {"stage": f"1단계 · 지금 ~ {first_relief_lbl}", "text": f"새 투자나 확장보다 고정 지출 점검과 미수금 회수에 집중하세요. {caution_month_lbl}에는 보증·공동 투자·무리한 대출을 절대 피하는 것이 안전합니다."},
                {"stage": f"2단계 · {first_relief_lbl} ~ {peak_month_lbl}", "text": f"막혔던 거래처나 수익 통로에서 실질적인 해법이 나옵니다. 조건 재협상이나 신규 계약은 {peak_month_lbl}에 추진할수록 유리합니다."},
                {"stage": f"3단계 · {best_yr_lbl} 이후", "text": "현금흐름이 안정권에 들어가며 장기 수익 기반을 다시 키울 수 있는 흐름으로 전환됩니다."},
            ],
        },
        {
            "key": "career",
            "label": "💼 직장 · 이직",
            "why_stuck": (
                f"{base_why} 직장·진로에서는 노력에 비해 인정이 더디거나, 현재 자리에 계속 있어야 할지 옮겨야 할지 확신이 서지 않아 피로감이 쌓이기 쉬운 흐름입니다."
            ),
            "when_resolves": (
                f"이직·부서 이동·새 역할의 첫 실마리는 {first_relief_lbl}에 나타나고, 면접·승진·프로젝트 성사 운은 {peak_month_lbl}에 가장 강하게 열립니다. "
                f"커리어의 확실한 자리매김은 {best_yr_lbl}에 이루어집니다."
            ),
            "steps": [
                {"stage": f"1단계 · 지금 ~ {first_relief_lbl}", "text": f"감정적인 퇴사보다 이력서·포트폴리오·자격 요건을 조용히 정비하세요. {caution_month_lbl}에는 직장 내 갈등에 휘말리지 않도록 한 발 물러서는 편이 좋습니다."},
                {"stage": f"2단계 · {first_relief_lbl} ~ {peak_month_lbl}", "text": f"외부 제안이나 내부 평가에서 반전이 생깁니다. 이직 지원·연봉 협상·창업 준비는 {peak_month_lbl}을 목표로 실행해 보세요."},
                {"stage": f"3단계 · {best_yr_lbl} 이후", "text": "본인의 전문성이 주도권을 잡는 안정된 무대로 안착하며 장기 성장 궤도에 올라탑니다."},
            ],
        },
        {
            "key": "love",
            "label": "💞 연애 · 가정",
            "why_stuck": (
                f"{base_why} 연애·부부·가족 관계에서는 서로의 기대치나 말투 차이로 서운함이 쌓이거나, 대화가 겉돌아 마음의 거리가 느껴지기 쉬운 시기입니다."
            ),
            "when_resolves": (
                f"감정의 냉기가 풀리고 대화가 부드러워지는 시점은 {first_relief_lbl}이며, "
                f"관계 회복이나 새로운 좋은 인연이 깊어지는 시기는 {peak_month_lbl}입니다. 가정·관계의 큰 안정은 {best_yr_lbl}에 찾아옵니다."
            ),
            "steps": [
                {"stage": f"1단계 · 지금 ~ {first_relief_lbl}", "text": f"결론을 서둘러 내리거나 과거 서운함을 한꺼번에 쏟아내지 마세요. {caution_month_lbl}에는 감정적 다툼이 길어지기 쉬우니 하루 정도 숨을 고른 뒤 대화하세요."},
                {"stage": f"2단계 · {first_relief_lbl} ~ {peak_month_lbl}", "text": f"오해가 풀리고 서로의 입장을 이해하는 계기가 생깁니다. 중요한 약속·만남·관계 정리나 진전은 {peak_month_lbl}에 진행하면 순조롭습니다."},
                {"stage": f"3단계 · {best_yr_lbl} 이후", "text": "불안하던 관계 구도가 정리되어 마음이 편안한 동반자 흐름으로 안착합니다."},
            ],
        },
        {
            "key": "health",
            "label": "🩺 건강 · 마음",
            "why_stuck": (
                f"{base_why} 체력과 마음 면에서는 겉으로 버티고 있어도 수면의 질이 떨어지거나 만성 피로·무기력이 쌓여 의욕이 꺾이기 쉬운 구간입니다."
            ),
            "when_resolves": (
                f"컨디션과 기력이 서서히 회복되기 시작하는 시점은 {first_relief_lbl}이고, "
                f"몸과 마음의 활력이 뚜렷하게 올라오는 시기는 {peak_month_lbl}입니다. 전반적인 체력 밸런스는 {best_yr_lbl}에 안정됩니다."
            ),
            "steps": [
                {"stage": f"1단계 · 지금 ~ {first_relief_lbl}", "text": f"지금은 성과를 더 짜내기보다 잠·식사·검진으로 바닥난 체력을 먼저 채워야 합니다. {caution_month_lbl}에는 무리한 야근과 음주·과로를 특히 피하세요."},
                {"stage": f"2단계 · {first_relief_lbl} ~ {peak_month_lbl}", "text": "막혔던 생활 리듬이 돌아오며 기분과 집중력이 눈에 띄게 가벼워집니다. 규칙적인 운동이나 치료·관리 효과가 가장 잘 나타나는 시기입니다."},
                {"stage": f"3단계 · {best_yr_lbl} 이후", "text": "스트레스에 흔들리지 않는 안정된 컨디션 루틴이 자리 잡으며 일상의 여유를 되찾습니다."},
            ],
        },
    ]

    return {
        "headline": f"첫 숨통 {first_relief_lbl} · 본격 해소 {peak_month_lbl} · 큰 전환 {best_yr_lbl}",
        "milestones": {
            "first_relief": first_relief_lbl,
            "peak_month": peak_month_lbl,
            "caution_month": caution_month_lbl,
            "best_year": best_yr_lbl,
            "next_turn": next_turn_lbl,
        },
        "topics": topics,
    }


def _build_concrete_life_readings(
    saju_data: dict[str, Any],
    timing: dict[str, Any],
    gender: str,
) -> dict[str, str]:
    """원국의 구조적 결핍·편중·충극·대운 고비 구간을 바탕으로
    실제 과거사·가족 인연·재물 굴곡·건강/변고 등 현실적인 사주 감명 문장을 생성."""
    sipsung_prof = saju_data.get("sipsung_profile") or {}
    grp_cnts = sipsung_prof.get("group_counts") or {}
    tg_label = str((saju_data.get("tonggeun_summary") or {}).get("label", ""))
    is_weak = "신약" in tg_label
    is_male = gender in ("남", "M", "m", "male")
    is_female = gender in ("여", "F", "f", "female")

    jaeseong_cnt = int(grp_cnts.get("재성", 0))
    inseong_cnt = int(grp_cnts.get("인성", 0))
    gwanseong_cnt = int(grp_cnts.get("관성", 0))
    bigeop_cnt = int(grp_cnts.get("비겁", 0))
    siksang_cnt = int(grp_cnts.get("식상", 0))

    oh_raw = saju_data.get("oh_summary") or {}
    oh_vals = [
        int(oh_raw.get("木", 0)),
        int(oh_raw.get("火", 0)),
        int(oh_raw.get("土", 0)),
        int(oh_raw.get("金", oh_raw.get("金", 0))),
        int(oh_raw.get("水", 0)),
    ]
    extreme_oh = (min(oh_vals) == 0 and max(oh_vals) >= 4)

    ext_sal = saju_data.get("extended_shinsal") or {}
    sal_keys = set(ext_sal.get("keys") or [])
    hcp = saju_data.get("hap_chung_pa_hyung_hae_summary") or {}
    day_hcp = (hcp.get("active_by_pillar") or {}).get("day") or {}
    has_any_chung = any((v or {}).get("충") for v in (hcp.get("active_by_pillar") or {}).values())
    has_any_hyung = any((v or {}).get("형") for v in (hcp.get("active_by_pillar") or {}).values())

    # 실제 대운 중 일지·월지와 충하는 고비 연령대 탐색
    chung_pair = {
        "子": "午", "午": "子", "丑": "未", "未": "丑", "寅": "申", "申": "寅",
        "卯": "酉", "酉": "卯", "辰": "戌", "戌": "辰", "巳": "亥", "亥": "巳",
    }
    pillars = saju_data.get("pillars") or {}
    day_ji = (pillars.get("day") or {}).get("ji", "")
    mon_ji = (pillars.get("month") or {}).get("ji", "")
    korean_age = int(timing.get("korean_age") or 0)
    daeun_pillars = (saju_data.get("daeun") or {}).get("pillars") or []
    clash_daeun_note = ""
    for dp in daeun_pillars:
        d_ji = dp.get("ji", "")
        if d_ji and (d_ji == chung_pair.get(day_ji) or d_ji == chung_pair.get(mon_ji)):
            age_range = dp.get("age_range") or ""
            s_age = int(dp.get("start_age") or 0)
            e_age = int(dp.get("end_age") or (s_age + 9))
            if korean_age and e_age < korean_age:
                clash_daeun_note = (
                    f"특히 지나온 {age_range}세 무렵에는 가정·직장·건강 중 한 곳에서 "
                    "큰 흔들림이나 예상치 못한 변고를 겪었을 가능성이 높습니다."
                )
            elif korean_age and s_age <= korean_age <= e_age:
                clash_daeun_note = (
                    f"특히 지금 지나고 있는 {age_range}세 구간은 환경 급변과 건강·안전 변수가 "
                    "크게 작동하는 고비 시기이므로, 무리한 확장보다 몸과 기반을 지키는 데 최우선으로 신경 써야 합니다."
                )
            elif age_range:
                clash_daeun_note = (
                    f"앞으로 다가올 {age_range}세 무렵에는 건강이나 주변 환경에 큰 변화가 겹치기 쉬운 고비가 예상되니, "
                    "미리 정기 검진과 재정 안전망을 단단히 챙겨 두시는 것이 좋습니다."
                )
            break

    out: dict[str, str] = {}

    # 1) 재물 · 부친 인연 (wealth)
    wealth_notes: list[str] = []
    if jaeseong_cnt == 0:
        wealth_notes.append(
            "타고난 구조에서 아버지와 재물의 자리가 매우 약하게 잡혀 있어, 어린 시절부터 아버지와 떨어져 지내거나 "
            "함께 살더라도 정서적 거리감이 컸을 가능성이 높습니다. 경우에 따라 아버지의 건강이나 사업 부진, 혹은 이른 이별 등으로 "
            "든든한 울타리 역할을 기대하기 어려웠을 수 있으며, 재물 역시 저절로 들어오기보다 본인이 발로 뛰어 직접 만들어야 "
            "손에 쥐는 흐름이어서 초반에는 돈이 모여도 쉽게 빠져나가는 시행착오를 겪기 쉽습니다."
        )
    elif bigeop_cnt >= 3 and jaeseong_cnt <= 1:
        wealth_notes.append(
            "가까운 형제·지인·동료와 돈이 얽히면 본인이 손해를 떠안거나, 애써 모은 자금이 가족이나 주변 문제로 "
            "한꺼번에 빠져나가는 일을 겪기 쉽습니다. 보증·동업·무리한 대출은 인생의 큰 굴곡이 될 수 있으니 반드시 선을 그어야 합니다."
        )
    elif jaeseong_cnt >= 3 and is_weak:
        wealth_notes.append(
            "눈앞에 돈과 사업 기회는 자주 지나가지만 정작 본인이 다 떠안으려다 체력과 자금이 먼저 소진되는 패턴을 겪기 쉽습니다. "
            "큰돈을 한 번에 쥐려다 오히려 빚이나 건강 부담으로 돌아온 경험이 있을 수 있어, 규모를 줄이고 현금흐름부터 지키는 전략이 필수입니다."
        )
    if wealth_notes:
        out["wealth"] = " ".join(wealth_notes)

    # 2) 성장 배경 · 모친 인연 (relationships / early)
    family_notes: list[str] = []
    if inseong_cnt == 0:
        family_notes.append(
            "어머니의 세심한 보살핌이나 주변의 든든한 뒷받침을 온전히 누리기보다, 어린 나이부터 스스로 판단하고 "
            "앞길을 헤쳐 와야 했던 흐름이 강합니다. 학업이나 자격 과정에서도 남들보다 한 번 더 돌아가거나 현장에서 몸으로 부딪히며 실력을 다진 경우가 많습니다."
        )
    elif inseong_cnt >= 3:
        family_notes.append(
            "어머니나 집안의 기대와 간섭이 커서 스스로 결정을 내리기까지 오랜 고민을 거쳤을 가능성이 큽니다. "
            "머릿속 생각과 걱정이 많아 정작 중요한 실행 타이밍을 놓치거나 독립이 다소 늦어지는 흐름을 겪기 쉽습니다."
        )
    if siksang_cnt == 0:
        family_notes.append(
            "속마음을 밖으로 잘 드러내지 못해 가까운 사람에게 오해를 사거나, 해야 할 말을 삼키다 뒤늦게 답답함이 터지는 일이 잦았을 수 있습니다."
        )
    if family_notes:
        out["relationships"] = " ".join(family_notes)

    # 3) 직업 · 외부 압박 (career)
    career_notes: list[str] = []
    if gwanseong_cnt == 0:
        career_notes.append(
            "틀에 박힌 조직 생활이나 누군가의 지시를 받는 환경에서는 답답함을 크게 느껴, "
            "일찍 직장을 옮기거나 스스로 일하는 독립·전문 분야로 방향을 틀었을 가능성이 높습니다."
        )
    elif gwanseong_cnt >= 3:
        career_notes.append(
            "삶의 굵직한 시기마다 혼자 감당하기 벅찬 책임이나 외부 압박이 한꺼번에 몰려오는 경험을 했을 가능성이 큽니다. "
            "지나친 스트레스와 과로가 누적되면 갑작스러운 건강 저하나 직장·가정의 급변으로 이어지기 쉬우니 모든 짐을 혼자 떠안지 않는 것이 중요합니다."
        )
    if career_notes:
        out["career"] = " ".join(career_notes)

    # 4) 연애 · 배우자 굴곡 (love)
    love_notes: list[str] = []
    if day_hcp.get("충") or day_hcp.get("형") or ({"귀문관살", "원진살", "음착양차"} & sal_keys):
        love_notes.append(
            "가까운 연인이나 배우자와 깊은 정이 들어도 사소한 계기로 감정이 크게 어긋나거나, "
            "한동안 떨어져 지내는 주말부부·장거리·이별과 재회 같은 굴곡을 겪기 쉬운 구조입니다."
        )
    if is_male and jaeseong_cnt == 0:
        love_notes.append(
            "이성 인연이 쉽게 이어지지 않거나, 만남이 시작되어도 생활 방식과 현실 감각 차이로 오래 유지하는 데 남다른 노력이 필요했을 수 있습니다."
        )
    elif is_female and gwanseong_cnt == 0:
        love_notes.append(
            "마음에 드는 든든한 상대를 만나기까지 시간이 걸리거나, 연애를 하더라도 상대에게 기대기보다 본인이 관계를 이끌고 책임지는 역할을 맡아 지치기 쉬운 흐름이 있습니다."
        )
    if love_notes:
        out["love"] = " ".join(love_notes)

    # 5) 건강 · 급변 · 사고 · 큰 고비 시기 (health + summary)
    crisis_notes: list[str] = []
    if ({"백호대살", "양인살", "괴강살", "탕화살"} & sal_keys) or has_any_chung or has_any_hyung:
        crisis_notes.append(
            "타고난 기운의 부딪힘이 강한 편이어서, 평온하게 흘러가다가도 특정 시기에 갑작스러운 수술·낙상·교통사고·급성 질환이나 "
            "가정·직장의 예기치 못한 급변처럼 굵직한 사건을 겪을 가능성이 일반보다 높습니다."
        )
    if extreme_oh:
        crisis_notes.append(
            "다섯 기운의 균형이 한쪽으로 크게 쏠려 있어, 겉으로는 강해 보여도 무리가 누적되는 특정 시기에 "
            "체력과 건강이 한꺼번에 무너지기 쉬운 취약점이 있습니다."
        )
    if clash_daeun_note:
        crisis_notes.append(clash_daeun_note)
    if crisis_notes:
        out["health"] = " ".join(crisis_notes)

    # 총평(summary)에 가장 핵심적인 현실 단서 1개 요약 반영
    summary_pick = ""
    if jaeseong_cnt == 0:
        summary_pick = (
            "현실적인 흐름을 보면 어린 시절 아버지와의 인연이 다소 옅거나 재물을 스스로 일궈야 하는 자수성가형 굴곡이 보입니다."
        )
    elif gwanseong_cnt >= 3:
        summary_pick = (
            "현실적인 흐름을 보면 남보다 무거운 책임과 외부 압박을 홀로 감당해야 하는 시기가 잦았던 구조입니다."
        )
    elif inseong_cnt == 0:
        summary_pick = (
            "현실적인 흐름을 보면 주변의 보살핌에 기대기보다 일찍부터 스스로 판단하고 길을 개척해 온 자립형 구조입니다."
        )
    elif clash_daeun_note:
        summary_pick = clash_daeun_note
    if summary_pick:
        out["summary"] = summary_pick

    return out


_ILGAN_MASTER_PROFILE: dict[str, dict[str, str]] = {
    "甲": {
        "core": "곧게 뻗어 오르는 큰 나무처럼 스스로 방향을 세우고 앞장서서 길을 여는 기질입니다. 눈치를 보며 타협하기보다 옳다고 믿는 기준을 끝까지 밀고 나갈 때 가장 큰 신뢰를 얻습니다.",
        "personality": "겉으로는 당당하고 시원시원해 보이지만 속으로는 자존심이 강해 작은 무시나 억울함에도 쉽게 상처를 받습니다. 스트레스가 쌓이면 남에게 기대기보다 혼자 결단을 내리고 판을 바꾸려는 성향이 강하게 나타납니다.",
        "wealth": "잔재주로 소소하게 모으기보다 큰 그림을 설계하고 본인의 이름값과 전문성을 키워 수입 단위를 올리는 방식이 잘 맞습니다. 다만 자존심이나 체면 때문에 무리한 지출·보증을 떠안지 않도록 주의해야 합니다.",
        "career": "남의 지시를 기계적으로 따르는 자리보다 기획·총괄·리더십·신사업 개척처럼 주도권을 쥘 수 있는 무대에서 실력이 두 배로 빛납니다.",
        "love": "마음이 열리면 아낌없이 챙기고 책임지려는 직진형 애정을 보이지만, 내 방식을 강요하지 않고 상대의 속도를 존중할 때 관계가 오래갑니다.",
        "relation": "솔직하고 의리가 있어 주변에 든든한 지지자가 생기기 쉽습니다. 다만 직설적인 표현이 상대에게 부담이 될 수 있으니, 중요한 조언일수록 한 템포 부드럽게 건네는 편이 좋습니다.",
    },
    "乙": {
        "core": "바람에 휘어져도 결코 꺾이지 않는 유연한 화초처럼 환경 변화에 빠르게 적응하며 끝내 뿌리를 내리는 기질입니다. 부드러운 외면 속에 남다른 끈기와 현실 감각을 품고 있습니다.",
        "personality": "겉으로는 다정하고 배려심이 깊어 보이지만 속마음은 쉽게 내보이지 않고 상황을 치밀하게 계산하는 면이 있습니다. 부담이 커지면 정면충돌보다 조용히 거리를 두며 스스로 회복할 시간을 찾습니다.",
        "wealth": "한 번에 큰 승부를 걸기보다 사람과 정보, 꾸준한 실속을 엮어 안정적인 수익 파이프라인을 여러 개 만드는 방식에 강합니다. 주변 분위기에 휩쓸린 충동 투자만 경계하면 자산이 차곡차곡 쌓입니다.",
        "career": "조율·협상·디자인·교육·상담·마케팅처럼 섬세한 감각과 대인 유연성이 필요한 분야에서 뛰어난 경쟁력을 발휘합니다.",
        "love": "상대의 기분을 세심하게 살피고 따뜻하게 맞춰 주는 편이지만, 서운함을 속으로만 삭이다 어느 날 갑자기 마음을 닫지 않도록 솔직한 표현이 중요합니다.",
        "relation": "어느 모임에서나 자연스럽게 녹아들며 사람 사이를 연결하는 윤활유 역할을 잘합니다. 지나치게 남의 부탁을 다 들어주다 지치지 않도록 건강한 선 긋기가 필요합니다.",
    },
    "丙": {
        "core": "세상을 환하게 비추는 태양처럼 숨김없는 열정과 시원한 표현력으로 주변 분위기를 이끄는 기질입니다. 뒤끝이 없고 공정함을 중시해 사람들의 시선이 자연스럽게 모입니다.",
        "personality": "감정과 생각이 얼굴에 그대로 드러나는 솔직한 편이며, 흥미가 생기면 폭발적인 추진력을 보여 줍니다. 반대로 억압받거나 무시당하는 환경에서는 의욕이 빠르게 식고 답답함을 크게 느낍니다.",
        "wealth": "활발한 대외 활동과 브랜딩, 대중을 상대하는 비즈니스에서 돈이 크게 들어오는 구조입니다. 기분이 좋을 때 통 크게 쓰는 소비 습관만 관리하면 자산 성장 속도가 빠릅니다.",
        "career": "방송·강의·영업·홍보·경영·콘텐츠처럼 무대 중심에서 사람들에게 영향력을 전하는 역할과 최고의 궁합을 이룹니다.",
        "love": "사랑할 때 아낌없이 표현하고 뜨겁게 몰입하는 스타일입니다. 초반 열정이 식은 뒤에도 일상의 작은 배려를 꾸준히 이어가면 오래도록 든든한 관계가 됩니다.",
        "relation": "먼저 다가가 분위기를 밝히는 힘 덕분에 인맥이 넓게 형성됩니다. 말이 앞서 오해를 사지 않도록 중요한 약속은 차분히 확인하고 마무리하는 습관이 큰 자산이 됩니다.",
    },
    "丁": {
        "core": "어둠 속을 은은하게 밝히는 촛불처럼 섬세한 감수성과 한 가지에 깊이 파고드는 집중력을 지닌 기질입니다. 겉은 차분해 보여도 속에는 쉽게 꺼지지 않는 단단한 열정을 품고 있습니다.",
        "personality": "남들이 지나치는 미세한 표정과 분위기까지 읽어내는 눈치가 빠릅니다. 겉으로 티를 내지 않아도 속으로 고민을 오래 곱씹는 편이라, 마음이 지칠 때는 혼자만의 조용한 휴식이 꼭 필요합니다.",
        "wealth": "유행을 쫓기보다 남들이 쉽게 흉내 낼 수 없는 전문 기술·지식·콘텐츠를 깊게 갈고닦아 고부가가치 수입을 만드는 방식이 잘 맞습니다.",
        "career": "연구·기획·IT·디자인·의료·상담·예술처럼 정교한 완성도와 깊은 몰입이 요구되는 전문 분야에서 독보적인 실력을 발휘합니다.",
        "love": "쉽게 마음을 열지 않지만 한 번 믿음을 주면 깊고 헌신적으로 사랑합니다. 상대가 내 진심을 알아주지 못한다고 느낄 때 서운함이 크게 쌓이므로 기대치를 말로 부드럽게 전하는 것이 좋습니다.",
        "relation": "넓고 얕은 인맥보다 마음이 통하는 소수의 깊은 인연을 소중히 여깁니다. 가까운 사람일수록 지나친 완벽주의나 예민함을 조금 내려놓으면 관계가 훨씬 편안해집니다.",
    },
    "戊": {
        "core": "묵직하게 자리를 지키는 큰 산처럼 흔들리지 않는 신뢰감과 넓은 포용력을 지닌 기질입니다. 쉽게 움직이지 않지만 한 번 결심하면 끝까지 책임지고 버텨내는 저력이 있습니다.",
        "personality": "겉으로는 느긋하고 듬직해 보이지만 속에는 자기만의 확고한 기준과 고집이 자리하고 있습니다. 급격한 변화나 가벼운 약속을 싫어하며, 믿었던 사람에게 실망하면 관계를 오래 닫아두는 편입니다.",
        "wealth": "단기 시세 차익보다 부동산·장기 적립·안정적인 사업 기반처럼 시간이 지날수록 가치가 단단해지는 자산 운용에 강점이 있습니다.",
        "career": "관리·운영·중재·금융·건설·공공·경영처럼 조직의 중심을 잡고 신뢰를 바탕으로 큰 판을 유지하는 역할에서 두각을 나타냅니다.",
        "love": "화려한 이벤트보다 묵묵히 곁을 지키며 행동으로 진심을 보여 주는 스타일입니다. 다만 무뚝뚝함이 무관심으로 오해받지 않도록 따뜻한 말 한마디를 자주 건네는 것이 좋습니다.",
        "relation": "주변 사람들이 고민을 털어놓고 기대고 싶어 하는 든든한 버팀목 역할을 자주 맡습니다. 남의 짐까지 다 떠안아 스스로 지치지 않도록 적절한 거리 조절이 필요합니다.",
    },
    "己": {
        "core": "만물을 길러내는 비옥한 대지처럼 실속 있고 꼼꼼하며, 사람과 일을 차분히 키워내는 현실적인 기질입니다. 겉으로 요란하지 않아도 실질적인 결과를 만들어내는 힘이 강합니다.",
        "personality": "상황 파악이 빠르고 세밀한 부분까지 챙기는 꼼꼼함이 강점입니다. 다만 걱정이 앞서 결정이 늦어지거나, 가까운 사람에게 헌신하다 정작 본인의 욕구를 뒤로 미루는 경향이 있습니다.",
        "wealth": "새는 돈을 막고 알뜰하게 종잣돈을 불려 실속 있는 자산을 쌓는 데 탁월합니다. 작은 수익을 꾸준히 누적하다 결정적인 기회에 안정적으로 자산을 키우는 흐름이 잘 맞습니다.",
        "career": "회계·재무·교육·인사·운영·서비스·실무 기획처럼 꼼꼼한 관리 능력과 사람을 보살피는 감각이 필요한 분야에서 높은 평가를 받습니다.",
        "love": "세심하게 챙기고 일상을 함께 가꾸는 따뜻한 파트너십을 지향합니다. 상대에게 맞추기만 하다 서운함이 쌓이지 않도록 내가 원하는 바도 분명하게 표현하세요.",
        "relation": "배려심이 깊고 실무적으로 도움을 주는 편이라 주변의 신망이 두텁습니다. 지나치게 모든 사람의 기분을 맞추려 애쓰기보다 핵심 인연에 집중하는 편이 훨씬 편합니다.",
    },
    "庚": {
        "core": "단단하게 제련된 강철처럼 옳고 그름이 분명하고, 어려운 과제를 정면으로 돌파하는 결단력과 의리를 지닌 기질입니다. 위기 상황일수록 흔들리지 않고 중심을 잡는 힘이 돋보입니다.",
        "personality": "겉으로는 강단 있고 단호해 보이지만 속으로는 정이 많고 자기 사람에게는 끝까지 책임을 다합니다. 다만 불합리하거나 애매한 상황을 참지 못해 스트레스가 쌓이면 말이 직설적으로 나가기 쉽습니다.",
        "wealth": "명확한 성과와 실력으로 승부해 단단한 수입을 만드는 구조입니다. 원칙 없이 지인 말만 듣고 투자하거나 의리 때문에 금전 부탁을 들어주는 일만 피하면 자산이 흔들리지 않습니다.",
        "career": "법조·금융·엔지니어링·의료·경영·현장 총괄·전문 기술처럼 정확한 판단력과 추진력, 위기 해결 능력이 필요한 무대에서 크게 인정받습니다.",
        "love": "겉표현은 다소 투박해도 한 번 내 사람이라 여기면 듬직하게 지켜주는 스타일입니다. 논리적으로 따지기보다 상대의 감정을 먼저 공감해 줄 때 관계가 훨씬 부드러워집니다.",
        "relation": "약속을 칼같이 지키고 의리가 있어 오래가는 신뢰 관계를 맺습니다. 지나치게 흑백을 가리기보다 상대의 입장을 한 번 더 헤아리면 주변의 귀인 복이 배로 커집니다.",
    },
    "辛": {
        "core": "정교하게 세공된 보석처럼 깔끔한 안목과 예리한 분별력, 높은 완성도를 추구하는 기질입니다. 겉은 부드럽고 세련되어 보여도 내면에는 결코 타협하지 않는 단단한 자존심이 있습니다.",
        "personality": "디테일을 놓치지 않는 예리함과 미적 감각이 뛰어납니다. 작은 실수나 무례함에도 예민하게 반응하는 편이라, 완벽을 추구하다 스스로를 과도하게 몰아붙이지 않도록 여유가 필요합니다.",
        "wealth": "몸을 혹사하는 박리다매보다 전문 자격·브랜드 가치·정교한 분석력을 바탕으로 깔끔하고 수익성 높은 영역을 공략할 때 재물이 잘 모입니다.",
        "career": "컨설팅·분석·디자인·뷰티·의료·법무·IT·품질 관리처럼 정밀함과 품격, 전문적 안목이 빛나는 분야에서 뛰어난 성과를 냅니다.",
        "love": "취향과 기준이 분명해 아무에게나 마음을 주지 않지만, 존중받는 느낌을 받으면 깊이 헌신합니다. 상대의 작은 단점을 지적하기보다 장점을 자주 표현해 줄 때 사랑이 깊어집니다.",
        "relation": "예의와 선을 지키는 깔끔한 인간관계를 선호합니다. 첫인상이나 작은 실수로 사람을 너무 빨리 단정 짓지 않고 여지를 남겨 두면 뜻밖의 든든한 조력자를 얻게 됩니다.",
    },
    "壬": {
        "core": "넓게 흐르는 큰 바다처럼 스케일이 크고 지혜로우며, 변화를 두려워하지 않는 포용력과 통찰을 지닌 기질입니다. 한곳에 갇히기보다 큰 흐름을 읽고 움직일 때 진가가 드러납니다.",
        "personality": "생각이 깊고 임기응변이 뛰어나 어떤 상황에서도 해법을 찾아내는 유연함이 있습니다. 다만 속내를 잘 드러내지 않아 주변에서 속을 알기 어렵다는 말을 듣기도 하며, 흥미가 떨어지면 집중력이 흐트러지기 쉽습니다.",
        "wealth": "유통·무역·플랫폼·투자·지식 비즈니스처럼 자금과 정보가 크게 흐르는 무대에서 기회를 포착하는 감각이 뛰어납니다. 큰 흐름을 보되 작은 계약 조건과 현금흐름 점검을 놓치지 마세요.",
        "career": "전략 기획·글로벌 비즈니스·IT·컨설팅·교육·미디어처럼 넓은 시야와 빠른 정보 해석력이 필요한 분야에서 크게 성장합니다.",
        "love": "상대를 넓게 포용하고 유머와 지혜로 대화를 이끄는 매력이 있습니다. 자유로운 성향이 무심함으로 비치지 않도록 중요한 순간에는 확실한 신뢰와 약속을 보여 주는 것이 좋습니다.",
        "relation": "다양한 부류의 사람과 두루 어울리며 폭넓은 인맥을 형성합니다. 관계를 넓히는 것 못지않게 핵심 귀인 몇 명과 꾸준히 신뢰를 쌓아두면 인생의 큰 전환점마다 도움을 받습니다.",
    },
    "癸": {
        "core": "대지에 조용히 스며드는 단비처럼 맑은 직관력과 섬세한 공감 능력, 유연한 지혜를 지닌 기질입니다. 강한 힘으로 밀어붙이기보다 부드럽게 상황을 파악해 핵심을 꿰뚫는 힘이 뛰어납니다.",
        "personality": "관찰력과 상상력이 풍부하고 상대의 속마음을 빠르게 읽어냅니다. 감수성이 예민해 주변 분위기에 영향을 많이 받으므로, 마음이 복잡할 때는 생각을 글로 정리하며 감정을 가라앉히는 습관이 큰 도움이 됩니다.",
        "wealth": "아이디어·지식·콘텐츠·상담·틈새시장 공략처럼 머리와 감각을 쓰는 영역에서 알짜 수입을 만들어냅니다. 수익이 들쭉날쭉하지 않도록 고정 수입원과 비상자금 구조를 먼저 잡아두세요.",
        "career": "기획·창작·심리·교육·연구·데이터·서비스 기획처럼 섬세한 통찰력과 창의적 문제 해결 능력이 필요한 분야에서 빛을 발합니다.",
        "love": "상대의 감정에 깊이 공감하고 다정하게 챙기는 로맨틱한 면이 있습니다. 혼자 상처받고 상상을 키우기보다 궁금하거나 서운한 점을 부드럽게 바로 물어보는 소통이 관계를 지켜 줍니다.",
        "relation": "부드러운 태도와 경청하는 힘 덕분에 사람들이 마음을 편히 열고 다가옵니다. 타인의 감정까지 떠안아 지치지 않도록 내 마음의 경계를 지키는 연습이 필요합니다.",
    },
}


def _build_local_fallback_interpretation(
    saju_data: dict[str, Any],
    cards: list[dict[str, Any]],
    notice: str | None = None,
    tone: str = "modern",
) -> dict[str, Any]:
    """18권(1,490장 지식 카드 + 197건 임상 사례) 기반 무료·즉시 프리미엄 로컬 정밀 풀이 엔진."""
    p = saju_data.get("pillars", {})
    inp = saju_data.get("input", {})
    raw_name = str(inp.get("name") or "").strip()
    has_real_name = bool(raw_name and raw_name not in ("나", "본인", "의뢰인", "테스트"))
    name = f"{raw_name}님" if has_real_name else "당신"
    name_subj = f"{raw_name}님은" if has_real_name else "당신은"
    name_poss = f"{raw_name}님의" if has_real_name else "당신의"
    gender = inp.get("gender", "남")
    oh = saju_data.get("oh_summary", {})
    timing = _find_current_daeun_and_saeun(saju_data)

    day_gj = p.get("day", {}).get("ganji", "")
    day_gj_kr = p.get("day", {}).get("ganji_kr", "")
    day_ji = p.get("day", {}).get("ji", "")
    mon_ji = p.get("month", {}).get("ji", "")
    year_ji = p.get("year", {}).get("ji", "")
    pillars_str = (
        f"{p.get('year', {}).get('ganji', '')}년 "
        f"{p.get('month', {}).get('ganji', '')}월 "
        f"{day_gj}일 "
        f"{p.get('hour', {}).get('ganji', '')}시"
    )

    oh_norm = {"木": "목", "火": "화", "土": "토", "金": "금", "金": "금", "水": "수"}
    oh_cnt = {"목": 0, "화": 0, "토": 0, "금": 0, "수": 0}
    for ok, ov in oh.items():
        nk = oh_norm.get(ok)
        if nk:
            oh_cnt[nk] += int(ov)
    weakest_oh = min(oh_cnt, key=lambda x: oh_cnt[x])
    strongest_oh = max(oh_cnt, key=lambda x: oh_cnt[x])
    oh_spread = oh_cnt[strongest_oh] - oh_cnt[weakest_oh]

    oh_lucky_meta = {
        "목": ("포레스트 그린 · 청록", "동쪽 방향 · 식물/우드 인테리어 · 숲 산책", "신맛 음식(사과·오미자·부추·보리) & 아침 스트레칭"),
        "화": ("버건디 · 코랄 · 웜오렌지", "남쪽 방향 · 따뜻한 조명 · 활기찬 소통 공간", "쓴맛 음식(쑥·더덕·도라지·해바라기씨) & 유산소 운동"),
        "토": ("샌드 베이지 · 머스타드 · 테라코타", "정돈된 중심 공간 · 도자기/자연 소재", "단맛 음식(단호박·대추·고구마·양배추) & 규칙적 식사"),
        "금": ("화이트 · 실버 · 라이트그레이", "서쪽 방향 · 미니멀한 책상 · 메탈 포인트", "매운맛 음식(현미·마늘·양파·배·무) & 호흡 명상"),
        "수": ("딥 네이비 · 차콜 · 블랙", "북쪽 방향 · 조용한 서재 · 물가 산책", "짠맛 음식(검은콩·미역·다시마·메밀) & 충분한 수분·수면"),
    }
    l_color, l_space, l_diet = oh_lucky_meta[weakest_oh]

    tg = saju_data.get("tonggeun_summary") or {}
    tc = saju_data.get("tuchul_summary") or {}
    gk = saju_data.get("gyeokguk_summary") or {}
    sp = saju_data.get("sipsung_profile") or {}
    const = saju_data.get("constitution_summary") or {}
    ext_ss = saju_data.get("extended_shinsal") or {}
    gilsin_labels = ext_ss.get("gilsin_labels") or []
    special_labels = ext_ss.get("special_labels") or []
    grp_cnts = sp.get("group_counts") or {}
    dom_ss = sp.get("dominant_sipsung") or []
    gender_yc = sp.get("gender_yukchin") or []
    cg_matches = [m["label"] for m in (saju_data.get("cheongan_hap_summary") or {}).get("matches", [])]
    sh_matches = [m["label"] for m in (saju_data.get("samhap_summary") or {}).get("matches", [])]
    am_matches = [m["label"] for m in (saju_data.get("amhap_summary") or {}).get("matches", [])]
    hcp_matches = [m["label"] for m in (saju_data.get("hap_chung_pa_hyung_hae_summary") or {}).get("matches", [])]

    card_ilju = next((c for c in cards if c.get("target_key") == f"{day_gj}_체질"), None)
    card_tti = next((c for c in cards if c.get("target_key") == f"{year_ji}_띠별성질"), None)
    card_diet = next((c for c in cards if c.get("target_key") == f"{weakest_oh}_음식요법"), None)
    cards_haeram = [c for c in cards if str(c.get("id", "")).startswith("book17_")]
    cards_bias = [c for c in cards if str(c.get("id", "")).startswith("book18_")]
    matched_cases = KB.match_case_studies(extract_keys_from_saju(saju_data), limit=2)

    _THEORY_ONLY_KEYS = {
        "천간합", "지지충", "지지형", "지지파", "지지해", "삼합", "방합", "육합",
        "통근", "투출", "오행상생", "오행상극", "합충정리", "선전",
    }

    def _is_textbook_theory_card(card: dict[str, Any]) -> bool:
        tk = str(card.get("target_key", "")).strip()
        cm = str(card.get("core_meaning", "")).strip()
        if tk in _THEORY_ONLY_KEYS:
            return True
        if card.get("category") == "interaction" and any(cm.startswith(p) for p in ("천간합", "지지충", "삼합은", "육합은", "형충은", "합충은")):
            return True
        return False

    def _pick(domain: str, limit: int = 3) -> list[dict[str, Any]]:
        matched = [
            c for c in cards
            if domain in c.get("domains", [])
            and not (tone != "expert" and _is_textbook_theory_card(c))
            and not (domain in ("직업", "재물") and str(c.get("target_key", "")).endswith("_체질"))
        ]
        return matched[:limit]

    pers = _pick("성격", 3)
    wealth = _pick("재물", 3)
    career = _pick("직업", 3)
    love = _pick("연애", 3)
    rel = _pick("대인관계", 3)
    health = _pick("건강", 3)
    advice = _pick("개운법", 4)

    cd = timing.get("current_daeun")
    cs = timing.get("current_saeun")

    this_yr_detail = None
    for col in (saju_data.get("saeun_80") or {}).get("columns", []):
        for it in col:
            if it.get("solar_year") == timing.get("current_year"):
                this_yr_detail = it
                break

    def _clamp(v: int) -> int:
        return max(38, min(95, v))

    has_chung = any("충" in x for x in hcp_matches)
    has_hap = bool(cg_matches or sh_matches or any("육합" in x for x in hcp_matches))
    tg_lbl = str(tg.get("label", ""))
    c_lbl = str(const.get("label", ""))
    is_weak = "신약" in tg_lbl
    is_rootless = "0점" in tg_lbl or ("자좌" in tg_lbl and " 0" in tg_lbl)
    jaeda_sinyak = is_weak and grp_cnts.get("재성", 0) >= 3
    extreme_thermal = any(tok in c_lbl for tok in ("열조1:", "한습1)", "열조2:", "한습2)", "열조6:", "한습6)", "한랭(겨울"))
    baekho_label = next((s for s in special_labels if "백호" in s), "")
    baekho_multi = "," in baekho_label

    sc_pers = _clamp(
        74 + min(10, len(gilsin_labels) * 2)
        + (5 if grp_cnts.get("비겁", 0) >= 2 else 0)
        + (4 if grp_cnts.get("식상", 0) >= 1 else 0)
        - (6 if is_weak and is_rootless else 0)
        - (5 if len(cards_bias) >= 2 else 0)
    )
    sc_wealth = _clamp(
        72 + min(12, grp_cnts.get("재성", 0) * 4)
        + (5 if grp_cnts.get("식상", 0) >= 1 and grp_cnts.get("재성", 0) >= 1 else 0)
        + (5 if any(k in "".join(gilsin_labels) for k in ("암록", "금여", "천주")) else 0)
        - (18 if jaeda_sinyak else 0)
        - (10 if is_weak and is_rootless else 0)
        - (6 if grp_cnts.get("재성", 0) >= 4 else 0)
        - (6 if any("공망" in s for s in special_labels) else 0)
    )
    sc_career = _clamp(
        74 + (6 if gk.get("gyeok_name") else 0)
        + min(9, (grp_cnts.get("관성", 0) + grp_cnts.get("인성", 0)) * 3)
        + (5 if any(k in "".join(gilsin_labels) for k in ("천을", "문창", "학당", "문곡")) else 0)
        - (10 if is_weak and grp_cnts.get("관성", 0) >= 3 else 0)
        - (6 if is_weak and is_rootless else 0)
    )
    sc_love = _clamp(
        74 + (5 if has_hap else 0)
        - (8 if has_chung else 0)
        + (4 if any(g.get("present") for g in gender_yc[:1]) else -5)
        - (6 if any("고진" in s or "과숙" in s for s in special_labels) else 0)
        - (7 if any("음착" in s or "양차" in s for s in special_labels) else 0)
        - (5 if any("원진" in s for s in special_labels) else 0)
    )
    sc_rel = _clamp(
        74 + min(10, len(gilsin_labels) * 2)
        + (4 if has_hap else 0)
        - (6 if any("원진" in s or "귀문" in s for s in special_labels) else 0)
        - (5 if has_chung else 0)
    )
    sc_health = _clamp(
        82 - oh_spread * 4
        - (12 if extreme_thermal else 0)
        - (10 if is_weak and is_rootless else 0)
        - (12 if baekho_multi else (7 if baekho_label else 0))
        - (6 if any("탕화" in s for s in special_labels) else 0)
        - (6 if has_chung else 0)
        + (4 if any("천의성" in g or "복성" in g for g in gilsin_labels) else 0)
    )

    all_strengths: list[str] = []
    all_cautions: list[str] = []
    for c in ([card_ilju, card_tti] + cards_bias + pers + career):
        if not c:
            continue
        for s in c.get("strengths", []):
            if s and s not in all_strengths:
                all_strengths.append(s)
        for ca in c.get("cautions", []):
            if ca and ca not in all_cautions:
                all_cautions.append(ca)

    power_modes = {
        "high_spec": {
            "title": f"{day_gj}({day_gj_kr}) 일주 고사양 모드",
            "trigger": f"주도 십성({', '.join(dom_ss[:2]) or '일간'})의 강점이 살아나고 부족 오행({weakest_oh})이 보완되는 환경",
            "traits": (all_strengths[:3] or ["주도적 실행력과 집중력 극대화", "핵심 전문 분야에서 높은 신뢰 확보", "길신 조력으로 귀인·기회 연결"]),
        },
        "low_spec": {
            "title": "에너지 방전 · 저사양 주의 모드",
            "trigger": (
                f"과다 오행({strongest_oh} {oh_cnt[strongest_oh]}자)"
                + (f" 및 {', '.join(c['target_key'] for c in cards_bias)}" if cards_bias else "")
                + " 에너지가 과열되거나 원국 충·스트레스가 겹칠 때"
            ),
            "traits": (all_cautions[:2] + ["리셋 해법: 10분 산책과 깊은 호흡으로 과열된 긴장을 먼저 식혀 주세요."])[:3],
        },
    }

    bias_note = (
        " 특히 " + ", ".join(f"{c['target_key']}({c['core_meaning'][:75]})" for c in cards_bias[:2])
        if cards_bias else ""
    )
    case_note = (
        f" [유사 임상 사례 학습: {matched_cases[0]['title']}] {matched_cases[0].get('ai_learning_rule', '')}"
        if matched_cases else ""
    )

    # 일반인용(modern) 자연어 번역 사전 — 본문에서 한자·명리 용어(인오 반합, 일지, 파, 양차살 등) 완전 제거
    sipsung_plain = {
        "비견": "스스로 중심을 잡고 밀고 나가는 독립적인 기운",
        "겁재": "나를 도와주는 든든한 동료 기운과 동시에 미묘한 경쟁 구도",
        "식신": "꾸준한 집중력과 아이디어를 현실로 만들어내는 실행력",
        "상관": "재치 있는 표현력과 기존 틀을 깨는 돌파력",
        "편재": "활동 반경이 넓어지며 새로운 사업·재정 기회가 열리는 흐름",
        "정재": "성실한 노력만큼 안정적인 수입과 실속이 쌓이는 흐름",
        "편관": "강한 책임감과 어려운 과제를 정면 돌파하는 추진력",
        "정관": "신뢰와 원칙을 바탕으로 사회적 지위와 평판이 높아지는 흐름",
        "편인": "깊은 통찰력과 남다른 직관이 빛나는 사색의 기운",
        "정인": "주변의 따뜻한 도움과 배움의 기회가 자연스럽게 들어오는 흐름",
    }
    un12_plain = {
        "장생": "새로운 시작과 성장의 활력이 돋아나는 시기",
        "목욕": "매력과 변화가 커지며 새로운 환경에 눈을 뜨는 시기",
        "관대": "자신감이 붙고 사회적으로 존재감을 드러내는 시기",
        "건록": "체력과 실행력이 탄탄하게 자리 잡아 자력으로 성과를 내는 시기",
        "제왕": "에너지와 주도권이 정점에 올라 크게 도약하는 시기",
        "쇠": "무리한 확장보다 지금까지 이룬 것을 안정적으로 다지는 시기",
        "병": "감수성과 배려심이 깊어지며 컨디션 관리가 중요한 시기",
        "사": "외부 활동보다 내면 정리와 전문성 심화에 집중하기 좋은 시기",
        "묘": "실속을 차분히 모아두고 다음 도약을 준비하는 축적의 시기",
        "절": "이전의 낡은 흐름을 정리하고 새로운 전환점을 맞이하는 시기",
        "태": "새로운 구상과 씨앗이 조용히 잉태되는 준비기",
        "양": "차근차근 힘을 기르며 안정적인 기반을 다지는 시기",
    }
    gilsin_plain_map = {
        "천을귀인": "어려울 때 결정적인 도움을 주는 귀인",
        "월덕귀인": "갈등을 부드럽게 풀어주고 덕망을 높여주는 기운",
        "천덕귀인": "예상치 못한 위기를 무사히 넘기게 돕는 보호의 기운",
        "문창귀인": "글·기획·시험·자격 분야에서 두각을 나타내는 총명함",
        "금여록": "안정적인 생활 기반과 배우자·가정의 복을 돕는 기운",
        "건록": "스스로의 실력으로 탄탄한 자리를 잡는 자립의 복",
        "암록": "겉으로 드러나지 않아도 결정적 순간에 채워지는 숨은 재복과 조력",
        "태극귀인": "어려운 일을 끝까지 마무리하고 전환시키는 복",
        "학당귀인": "배움과 연구, 전문 지식을 쌓는 데 유리한 기운",
        "문곡귀인": "언어·예술·표현 감각이 돋보이는 재능",
        "천주귀인": "먹을 복과 실질적인 재정적 도움을 주는 귀인",
        "복성귀인": "마음의 평안과 무난한 순조로움을 돕는 복",
        "천의성": "건강 회복과 타인을 돌보고 치유하는 감각",
    }
    special_plain_map = {
        "백호대살": "급한 성격이나 과로로 인한 돌발 사고·무리수를 조심해야 하는 흐름",
        "괴강살": "강한 카리스마만큼 고집이 세져 주변과 부딪힐 수 있는 흐름",
        "홍염살": "매력이 돋보이는 만큼 감정 기복이나 이성 관계의 경계 관리가 필요한 흐름",
        "귀문관": "생각이 너무 깊어져 예민해지거나 사소한 일에 집착하기 쉬운 흐름",
        "고진살": "가까운 사람과 있어도 문득 외로움을 느끼며 혼자 해결하려는 성향",
        "과숙살": "마음을 쉽게 열지 못해 가까운 관계에서 거리감이 생기기 쉬운 흐름",
        "음착살": "가까운 가족·배우자 사이에 사소한 오해로 마음이 엇갈리기 쉬운 흐름",
        "양차살": "서로의 입장 차이와 표현 방식 차이로 가까운 관계가 어긋나기 쉬운 흐름",
        "천라": "생각이 복잡해져 결정이 늦어지고 답답함을 느끼기 쉬운 흐름",
        "지망": "주변 상황 때문에 발이 묶인 듯한 답답함을 느끼기 쉬운 흐름",
        "탕화살": "순간적인 화나 조급함 때문에 후회할 선택을 하기 쉬운 흐름",
        "삼재": "크게 벌이기보다 건강·계약·인간관계를 한 번 더 점검하며 지키는 것이 유리한 흐름",
    }

    def _explain_inter_plain(tags: list[str]) -> tuple[list[str], list[str]]:
        """원국 대조 합·충·파·형·해 태그를 명리 용어 없는 자연어 긍정/주의 문장으로 번역."""
        pos_notes: list[str] = []
        caut_notes: list[str] = []
        palace_who = {"년": "윗사람·사회적 환경", "월": "직장·부모·주된 활동 무대", "일": "배우자나 가장 가까운 파트너", "시": "자식이나 아랫사람·미래 계획"}
        for t in tags:
            who = next((v for k, v in palace_who.items() if t.startswith(k)), "주변 환경")
            if "삼합" in t or "반합" in t or "방합" in t:
                pos_notes.append("주변의 힘과 뜻이 하나로 크게 모이며 추진력이 배가되는 흐름")
            elif "천간합" in t or "육합" in t:
                pos_notes.append(f"{_josa(who, '과/와')} 마음이 잘 맞아 협력과 계약이 순조롭게 이어지는 흐름")
            elif "천극지충" in t or "충(" in t:
                caut_notes.append(f"{_josa(who, '과/와')}의 관계나 생활 환경에 예상치 못한 변화와 부딪힘이 생길 수 있는 흐름")
            elif "파(" in t:
                caut_notes.append(f"{_josa(who, '과/와')}의 관계에서 사소한 오해나 약속 어긋남으로 작은 균열이 생길 수 있는 흐름")
            elif "형(" in t or "해(" in t:
                caut_notes.append(f"{_josa(who, '과/와')}의 사이에서 말실수나 서운함이 쌓여 갈등으로 번지지 않도록 조율이 필요한 흐름")
        return list(dict.fromkeys(pos_notes)), list(dict.fromkeys(caut_notes))

    is_modern = (tone != "expert")

    # ⑦ 대운 내용 구성 (쉬운 현대어 모드 vs 전문가 모드 분리)
    if cd and cd.get("half_analysis"):
        ha = cd["half_analysis"]
        cd_pos, cd_caut = _explain_inter_plain(cd.get("interactions", {}).get("all_tags", []))
        if is_modern:
            phase_plain = "앞 5년(상반기)" if cd["phase"] == "상반기" else "뒤 5년(하반기)"
            lead_plain = sipsung_plain.get(cd["sipsung"], "새로운 변화의 기운") if cd["phase"] == "상반기" else sipsung_plain.get(cd.get("branch_sipsung", ""), "현실 기반을 다지는 기운")
            trend_plain = (
                "초반에 기반을 다질수록 후반으로 갈수록 성과가 크게 살아나는 흐름" if ha["score_diff"] >= 8
                else "초반에 추진력과 성과가 빠르게 올라오니, 후반부 변동에 대비해 미리 실속을 챙겨두는 것이 좋은 흐름" if ha["score_diff"] <= -8
                else "10년 전반에 걸쳐 큰 기복 없이 안정적으로 이어지는 흐름"
            )
            daeun_content = (
                f"현재 {timing.get('korean_age', '-')}세는 10년 주기의 큰 흐름({cd['age_range']}세) 중 {cd['year_in_daeun']}년 차인 {phase_plain}에 들어와 있습니다. "
                f"지금 시기는 {_josa(lead_plain, '이/가')} 중심이 되며, 전체 10년은 {trend_plain}입니다. "
                + (f"특히 {_josa(cd_pos[0], '이/가')} 함께 열려 있어 기회를 잡기 좋습니다. " if cd_pos else "")
                + (f"다만 {cd_caut[0]}에는 미리 대비해 두는 편이 안전합니다." if cd_caut else "큰 충돌 없이 차분하게 계획을 실행하기 좋은 환경입니다.")
            )
            daeun_highlights = [
                f"앞 5년 흐름({cd['first_half_age_range']}세 · {ha['first_half_score']}점): {sipsung_plain.get(cd['sipsung'], '대외 활동과 명분을 세우는 시기')}",
                f"뒤 5년 흐름({cd['second_half_age_range']}세 · {ha['second_half_score']}점): {sipsung_plain.get(cd.get('branch_sipsung', ''), '현실 기반과 실속을 다지는 시기')}",
                f"현재 컨디션: {un12_plain.get(cd['un12'], '차분히 힘을 모으는 시기')}",
            ]
        else:
            daeun_content = (
                f"현재 {timing.get('korean_age', '-')}세는 {cd['age_range']}세 {cd['ganji']}({cd['ganji_kr']}) 대운의 {cd['phase_label']}에 해당합니다. "
                f"13권(사주정설) 상·하반기 7:3 배분 원리 기준, 앞 5년({cd['first_half_age_range']}세 · 천간 {cd['sipsung']} 주도)은 {ha['first_half_score']}점, "
                f"뒤 5년({cd['second_half_age_range']}세 · 지지 {cd['branch_sipsung']} 주도)은 {ha['second_half_score']}점으로 '{ha['trend_label']}' 흐름을 보입니다. "
                + (f"원국과의 주요 상호작용: {', '.join(cd['interactions'].get('all_tags', [])[:4])}." if cd.get("interactions", {}).get("all_tags") else "원국과의 큰 충돌 없이 안정적으로 대운 기운을 흡수하는 구간입니다.")
            )
            daeun_highlights = [
                f"상반기({cd['first_half_age_range']}세, 천간7:지지3): {ha['first_half_score']}점 — {', '.join(ha.get('stem_reasons') or ['천간 ' + cd['sipsung'] + ' 기운 주도'])}",
                f"하반기({cd['second_half_age_range']}세, 천간3:지지7): {ha['second_half_score']}점 — {', '.join(ha.get('branch_reasons') or ['지지 ' + cd['branch_sipsung'] + ' 환경 변화'])}",
                f"대운 방향: {saju_data.get('daeun', {}).get('direction', '-')} (대운수 {saju_data.get('daeun', {}).get('start_age', '-')}) · 12운성 {cd['un12']}",
            ]
    else:
        daeun_content = "10년 단위로 삶의 무대가 바뀌는 큰 흐름입니다. 앞 5년은 대외 활동과 기획, 뒤 5년은 현실 기반과 실속 중심으로 전략을 나누어 세우십시오."
        daeun_highlights = [f"대운 방향: {saju_data.get('daeun', {}).get('direction', '-')} / 대운수: {saju_data.get('daeun', {}).get('start_age', '-')}"]

    # ⑧ 올해 세운 내용 구성 (쉬운 현대어 모드 vs 전문가 모드 분리)
    if this_yr_detail and this_yr_detail.get("detail"):
        sd = this_yr_detail["detail"]
        sd_inter = sd.get("cheongan_hap", []) + sd.get("samhap", []) + sd.get("banghap", []) + sd.get("hcp", [])
        if is_modern:
            sd_pos, sd_caut = _explain_inter_plain(sd_inter)
            g_plain = [v for k, v in gilsin_plain_map.items() if any(k in g for g in (sd.get("gilsin") or []))][:2]
            s_plain = [v for k, v in special_plain_map.items() if any(k in s for s in (sd.get("special_sal") or []))][:2]
            stem_p = sipsung_plain.get(this_yr_detail["sipsung"], "새로운 변화의 기운")
            ji_p = sipsung_plain.get(sd.get("sipsung_ji", ""), "현실 기반을 다지는 기운")
            u12_p = un12_plain.get(sd.get("un12", ""), "꾸준히 실행력을 발휘하는 시기")
            no_major_risk = (not sd.get("is_gongmang")) and (not sd.get("is_yangin")) and (not sd.get("is_wonjin")) and (sd.get("myunggung") == "해당 없음")
            risk_parts = []
            if sd.get("is_gongmang"):
                risk_parts.append("문서·계약이 허무하게 지연될 수 있는 시기")
            if sd.get("is_yangin"):
                risk_parts.append("승부욕과 추진력이 지나치게 강해져 무리하기 쉬운 시기")
            if sd.get("is_wonjin"):
                risk_parts.append("가까운 사람과 이유 없이 감정이 예민해지기 쉬운 시기")
            if sd.get("myunggung") and sd.get("myunggung") != "해당 없음":
                risk_parts.append("삶의 큰 방향과 거취에 중요한 변화가 들어오는 시기")

            saeun_content = (
                f"올해 {this_yr_detail['solar_year']}년({this_yr_detail['korean_age']}세)은 {u12_p}로, "
                f"{_josa(stem_p, '과/와')} {_josa(ji_p, '이/가')} 함께 작용하는 해입니다. "
                + (f"{_josa(sd_pos[0], '이/가')} 더해져 미뤄두었던 일을 힘 있게 밀어붙이기 좋습니다. " if sd_pos else "")
                + (f"특히 {_josa(', '.join(g_plain), '이/가')} 뒤를 받쳐주어 노력한 만큼 실질적인 보상이 따르기 쉽습니다. " if g_plain else "")
                + (f"다만 {', '.join(sd_caut[:2])}에 더해, " if sd_caut else "다만 ")
                + (f"{_josa(', '.join(s_plain), '이/가')} 겹칠 수 있으니 " if s_plain else ("큰 충돌은 없으나 " if not sd_caut else ""))
                + ("가까운 사람과의 대화에서 한 템포 여유를 두고 중요한 결정은 사전에 충분히 합의하는 것이 좋습니다." if (sd_caut or s_plain) else "차분히 계획을 실행해 나가면 안정적인 성과를 거둘 수 있습니다.")
            )
            saeun_highlights = [
                f"올해의 강점: {u12_p}" + (f" · {g_plain[0]}" if g_plain else ""),
                f"관계·실행 주의점: {(sd_caut[0] if sd_caut else (s_plain[0] if s_plain else '큰 갈등 변수 없이 무난한 흐름'))}",
                "전반적 안정도: " + ("돌발 악재나 큰 흔들림이 적어 스스로의 페이스를 지키기 좋은 해입니다." if no_major_risk else " · ".join(risk_parts)),
            ]
        else:
            saeun_content = (
                f"올해 {this_yr_detail['solar_year']}년({this_yr_detail['korean_age']}세)은 {this_yr_detail['ganji']}({this_yr_detail['ganji_kr']})년으로 "
                f"천간 {this_yr_detail['sipsung']} · 지지 {sd.get('sipsung_ji', '-')} 기운이 들어오며, 12운성 {sd.get('un12', '-')}, 12신살(년/일) {sd.get('sinsal12_year', '-')}/{sd.get('sinsal12_day', '-')}에 해당합니다. "
                + (f"원국 대조 작용으로 {', '.join(sd_inter[:4])}이(가) 활성화됩니다. " if sd_inter else "원국과 큰 충극 없이 차분히 실행할 수 있는 해입니다. ")
                + (f"세운 길신: {', '.join(sd['gilsin'])}. " if sd.get("gilsin") else "")
                + (f"주의 신살: {', '.join(sd['special_sal'])}." if sd.get("special_sal") else "")
            )
            saeun_highlights = [
                f"세운 구조: {this_yr_detail['ganji']}({this_yr_detail['sipsung']}/{sd.get('sipsung_ji', '-')}) · 12운성 {sd.get('un12', '-')}",
                f"원국 합충·신살: {', '.join((sd_inter + sd.get('gilsin', []) + sd.get('special_sal', []))[:4]) or '특이 충극 없음'}",
                f"핵심 체크: 공망({sd['gongmang']}) · 양인({sd['yangin']}) · 원진({sd['wonjin']}) · 명궁({sd['myunggung']})",
            ]
    else:
        saeun_content = "올해는 큰 흐름 안에서 우선순위를 정해 핵심 목표를 분기별로 점검하는 것이 유리합니다."
        saeun_highlights = [f"올해 세운: {cs['ganji']}({cs['ganji_kr']}, {cs['sipsung']})" if cs else "80년 세운표 참고"]

    oh_kor_word = {"목": "나무(성장)", "화": "불(열정)", "토": "흙(안정)", "금": "쇠(결단)", "수": "물(지혜)"}

    def _clean_modern(text: str) -> str:
        """쉬운 현대어 모드용 최종 문장 정제: 성별 부적합 문장 차단 + 한자 자연어 치환 + 전문용어 순화."""
        if not text or not is_modern:
            return text
        out = _filter_gender_sentences(str(text), gender)
        if not out:
            return ""
        # 1) [17권 해람 ...], [편관], [甲子_체질] 등 대괄호 태그 제거
        out = re.sub(r"\[[^\]]*\]\s*", "", out)
        # 고전 용어 잔재 선제 순화
        out = out.replace("극제(도식)하므로", "표현력과 실행 흐름을 억제하기 쉬워")
        out = out.replace("도식(倒食)", "실행력이 막히는 흐름")
        out = out.replace("도식", "실행력이 막히는 흐름")
        out = out.replace("극제하므로", "억제하기 쉬워")
        out = out.replace("극제", "억제")
        # 2) (甲木), (午卯破), (일지), (시지) 등 한자·궁위 괄호 제거
        out = re.sub(r"\([^)]*[\u4e00-\u9fff][^)]*\)", "", out)
        out = re.sub(r"\((?:일지|월지|년지|시지|일간|월간|년간|시간|일주|월주|년주|시주)\)", "", out)
        # 3) 한자를 무조건 지우면 앞 주어가 날아가 "은/는"으로 시작하므로, 먼저 자연 한국어로 치환
        hanja_phrase_map = (
            ("生木", "성장하는 나무 기운"),
            ("死木", "단단하게 가공된 나무 기운"),
            ("財物", "재물"),
            ("財星", "재물 흐름"),
            ("官星", "책임과 지위"),
            ("印星", "배움과 조력"),
            ("食傷", "표현과 실행력"),
            ("比劫", "동료와 자존심"),
            ("日干", "타고난 본성"),
            ("日柱", "이 사주"),
            ("月令", "계절 환경"),
            ("大運", "대운"),
            ("歲運", "세운"),
            ("身強", "주관이 뚜렷한 성향"),
            ("身弱", "섬세하고 유연한 성향"),
            ("陰陽", "음양의 균형"),
            ("五行", "오행"),
            ("甲木", "큰 나무 기운"),
            ("乙木", "유연한 풀·화초 기운"),
            ("丙火", "밝은 태양 기운"),
            ("丁火", "따뜻한 촛불 기운"),
            ("戊土", "든든한 큰 산 기운"),
            ("己土", "비옥한 대지 기운"),
            ("庚金", "단단한 원석 기운"),
            ("辛金", "섬세한 보석 기운"),
            ("壬水", "넓은 바다 기운"),
            ("癸水", "맑은 빗물 기운"),
        )
        for src_h, dst_h in hanja_phrase_map:
            out = out.replace(src_h, dst_h)
        # 60갑자 2글자 한자(예: 乙卯, 丙午) → 조사 보존을 위해 "이 사주"로 치환
        out = re.sub(r"[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]", "이 사주", out)
        # 남은 한자 뒤에 바로 조사가 붙어 있으면 주어 대명사로 치환해 주어 탈락 방지
        out = re.sub(r"[\u4e00-\u9fff]+(?=(?:은|는|이|가|을|를|에|에서|에는|에서는|의|와|과|로|으로)(?:\s|$|[.,!?]))", "이 기운", out)
        for bad_j, good_j in (
            ("이 기운는", "이 기운은"),
            ("이 기운를", "이 기운을"),
            ("이 기운가", "이 기운이"),
            ("이 기운와", "이 기운과"),
            ("이 기운로", "이 기운으로"),
            ("·이 기운", "이 기운"),
        ):
            out = out.replace(bad_j, good_j)
        # 그 외 본문에 남은 단독 한자 정리
        out = re.sub(r"[\u4e00-\u9fff]+", "", out)
        # 4) 핵심 명리 전문용어 → 일반인이 바로 이해하는 자연 한국어 치환
        replacements = (
            ("배우자궁", "배우자와의 관계"),
            ("자식궁", "자식·아랫사람과의 관계"),
            ("부모궁", "부모·직장 환경"),
            ("조상궁", "초년·가정 배경"),
            ("일지", "배우자 자리"),
            ("시지", "자식·말년 자리"),
            ("월지", "직장·사회 무대"),
            ("년지", "초년·주변 환경"),
            ("신강", "자기 주관이 뚜렷한 성향"),
            ("신약", "주변 환경에 민감하고 섬세한 성향"),
            ("비겁", "동료·자존심 기운"),
            ("겁재", "경쟁과 동료 기운"),
            ("비견", "독립심과 주체성"),
            ("식상", "표현력과 실행력"),
            ("식신", "꾸준한 실무·창작력"),
            ("상관", "순발력과 표현력"),
            ("재성", "재물·현실 감각"),
            ("정재", "안정적 수입·관리력"),
            ("편재", "넓은 활동력·사업 감각"),
            ("관살", "책임감과 사회적 압박"),
            ("관성", "책임감과 사회적 지위"),
            ("정관", "신뢰와 원칙·조직운"),
            ("편관", "강한 추진력과 돌파력"),
            ("인성", "배움과 주변 조력"),
            ("정인", "따뜻한 도움과 학업운"),
            ("편인", "직관과 깊은 통찰력"),
            ("용신", "핵심 보완 기운"),
            ("희신", "도움이 되는 기운"),
            ("기신", "주의해야 할 기운"),
            ("합충파형해", "관계의 조화와 갈등"),
            ("합충", "관계의 결합과 충돌"),
            ("충극", "부딪힘과 변동"),
            ("입묘", "기운이 잠겨 답답해지는 흐름"),
            ("천을귀인", "결정적 도움을 주는 귀인"),
            ("천주귀인", "먹을 복과 실속을 돕는 귀인"),
            ("문창귀인", "글·기획·시험운을 돕는 기운"),
            ("학당귀인", "배움과 전문성을 돕는 기운"),
            ("문곡귀인", "언어·표현 감각을 돕는 기운"),
            ("태극귀인", "어려움을 반전시키는 복"),
            ("복성귀인", "마음의 평안을 돕는 복"),
            ("월덕귀인", "갈등을 풀어주는 덕망"),
            ("천덕귀인", "위기를 막아주는 보호 기운"),
            ("암록", "숨은 재복과 조력"),
            ("금여록", "생활 안정과 가정의 복"),
            ("건록", "자력 성취의 기반"),
            ("양차살", "입장 차이로 관계가 어긋나기 쉬운 흐름"),
            ("음착살", "사소한 오해로 마음이 엇갈리기 쉬운 흐름"),
            ("백호대살", "과로나 급한 성격으로 인한 돌발 변수"),
            ("괴강살", "강한 고집과 카리스마"),
            ("귀문관살", "생각이 깊어져 예민해지는 성향"),
            ("고진과숙", "가까운 관계에서 문득 느끼는 외로움"),
            ("탕화살", "순간적인 화나 조급함"),
            ("홍염살", "돋보이는 매력과 감정 기복"),
            ("공망", "기대가 잠시 비거나 지연되는 흐름"),
            ("양인살", "지나치게 강해지는 승부욕"),
            ("원진살", "가까운 사이에서 예민해지는 감정"),
        )
        for src_w, dst_w in replacements:
            out = out.replace(src_w, dst_w)
        out = re.sub(r"\s{2,}", " ", out).replace(" .", ".").replace(" ,", ",").strip()
        return out

    health_parts = []
    if is_modern:
        oh_organ_plain = {
            "목": "간과 담, 눈·근육의 피로 회복",
            "화": "심장과 혈액순환, 수면 리듬",
            "토": "위장과 소화 기능, 체력 바탕",
            "금": "호흡기와 기관지, 피부 컨디션",
            "수": "신장과 방광, 하체 순환과 체온 유지",
        }
        temp_hint = "열기가 쌓이기 쉬운 체질" if "열성" in str(const.get("label", "")) else ("몸이 차가워지기 쉬운 체질" if "한성" in str(const.get("label", "")) else "계절 변화에 민감한 체질")
        health_parts.append(
            f"타고난 체질은 {temp_hint}이며, 부족한 {oh_kor_word[weakest_oh]} 기운과 관련된 {oh_organ_plain[weakest_oh]}을 평소에 챙기고, "
            f"상대적으로 강한 {oh_kor_word[strongest_oh]} 기운이 몰리는 {oh_organ_plain[strongest_oh]}에 과부하가 걸리지 않도록 조절하는 것이 핵심입니다."
        )
        if const.get("luck_health_notes"):
            health_parts.append(_clean_modern(const["luck_health_notes"][0]))
        health_parts.append(
            f"식단과 생활 습관에서는 {l_diet}을 꾸준히 챙기고, 환절기나 피로가 누적되는 시기에는 무리한 야근과 과식을 줄여 회복 시간을 먼저 확보해 주세요."
        )
    else:
        if const.get("label"):
            health_parts.append(f"타고난 체질과 장기 균형을 보면 {const['label']}.")
        if const.get("luck_health_notes"):
            health_parts.append(_clean_modern(" ".join(const["luck_health_notes"][:2])))
        if card_ilju:
            health_parts.append(f"[{day_gj} 일주 체질] {card_ilju['core_meaning']}")
        if card_diet:
            health_parts.append(f"[부족 오행({weakest_oh}) 5미 음식요법] {card_diet['core_meaning']}")
        elif health:
            health_parts.append(_clean_modern(health[0]["core_meaning"]))

    yc_summary = ", ".join(f"{g['role']}({g['sipsung']})" for g in gender_yc[:3]) or "원국 균형형"
    gilsin_plain_list = [v for k, v in gilsin_plain_map.items() if any(k in g for g in gilsin_labels)]
    special_plain_list = [v for k, v in special_plain_map.items() if any(k in s for s in special_labels)]

    # 고사양 / 저사양 모드도 modern 모드 시 완전 자연어 정제
    if is_modern:
        power_modes = {
            "high_spec": {
                "title": "최고의 성과가 날 때 (고사양 모드)",
                "trigger": f"나만의 핵심 강점({sipsung_plain.get(dom_ss[0], '주체적 실행력') if dom_ss else '주체적 실행력'})이 살아나고 부족한 {oh_kor_word[weakest_oh]} 기운이 채워지는 환경",
                "traits": [_clean_modern(t) for t in power_modes["high_spec"]["traits"]],
            },
            "low_spec": {
                "title": "에너지가 방전될 때 (저사양 주의 모드)",
                "trigger": f"지나치게 강한 {oh_kor_word[strongest_oh]} 에너지가 과열되거나 가까운 관계의 스트레스가 쌓일 때",
                "traits": [_clean_modern(t) for t in power_modes["low_spec"]["traits"]],
            },
        }

    # 초년운(0~30세)·중년운(30~60세)·말년운(60세 이후) 3시기 섹션 생성 (LIFE-STAGE-SECTIONS-SPEC.md)
    korean_age_now = int(timing.get("korean_age") or 30)
    life_stages_data = _group_daeun_by_life_stage(saju_data, korean_age_now)
    daeun_cards_pool = [c for c in cards if c.get("category") == "daewoon"]
    used_stage_card_ids: set[str] = set()

    def _oh_kr_norm(oh_val: str) -> str:
        return {"木": "목", "火": "화", "土": "토", "金": "금", "金": "금", "水": "수"}.get(oh_val, oh_val)

    def _sipsung_explain(ss_name: str) -> str:
        base = sipsung_plain.get(ss_name, "새로운 변화의 기운")
        return f"{base}({ss_name})" if ss_name else base

    def _build_stage_section(st_key: str, sec_id: str, sec_num: str) -> dict[str, Any]:
        st = life_stages_data[st_key]
        ps = st["pillars"]
        is_cur = st["is_current"]
        is_past = st["is_past"]
        cur_tag = " · 지금 이 시기" if is_cur else ""

        # 대운 구간 나이·간지 나열 + 경계(30/60세) 언급
        p_descs: list[str] = []
        basis_list: list[str] = []
        match_weak_cnt = 0
        match_strong_cnt = 0
        dominant_ss_in_stage: list[str] = []

        for p in ps:
            ar = p.get("age_range", f"{p.get('start_age', 0)}~{p.get('end_age', 0)}")
            gj = p.get("ganji", "")
            gj_kr = f"{p.get('gan_kr', '')}{p.get('ji_kr', '')}"
            ss = p.get("sipsung", "")
            if ss:
                dominant_ss_in_stage.append(ss)
            gan_oh_k = _oh_kr_norm((p.get("oh") or {}).get("gan", {}).get("element", ""))
            ji_oh_k = _oh_kr_norm((p.get("oh") or {}).get("ji", {}).get("element", ""))
            if weakest_oh in (gan_oh_k, ji_oh_k):
                match_weak_cnt += 1
            if strongest_oh in (gan_oh_k, ji_oh_k):
                match_strong_cnt += 1

            cross_note = ""
            if st_key == "early" and p.get("crosses_30"):
                cross_note = "(30대 초반까지 이어지는) "
            elif st_key == "middle" and p.get("crosses_60"):
                cross_note = "(60대 초반까지 이어지는) "

            if is_modern:
                p_descs.append(f"{cross_note}{ar}세에는 {gj_kr} 대운")
            else:
                p_descs.append(f"{cross_note}{ar}세 {gj}({gj_kr}, {ss}) 대운")
            basis_list.append(f"{ar}세 {gj}({ss})")

        # 1) headline
        stage_headlines = {
            "early": ("기초를 다지며 방향을 찾는 성장기" if match_weak_cnt >= 1 else "경험을 쌓으며 나만의 기준을 세우는 시기"),
            "middle": ("실력과 기반이 열매 맺는 본격 성취기" if match_weak_cnt >= 1 else "중심을 지키며 실속과 균형을 다지는 시기"),
            "late": ("이룬 성과를 편안히 누리는 안정기" if match_weak_cnt >= 1 else "건강과 마음의 여유를 돌보며 결실을 지키는 시기"),
        }
        headline = stage_headlines[st_key] + (" (현재 지나고 있는 시기)" if is_cur else " (지나온 시기)" if is_past else "")

        # 2) content (5~6문장 유료급 심층 시기 서술: 나이·간지 + 대운별 실제 삶의 변화 + 오행 보완/충돌 + 시기별 현실 조언)
        stage_ss_life_map = {
            "early": {
                "비견": "또래와의 경쟁 속에서 자기만의 주관을 세우고 독립심을 키우는 경험이 많았습니다",
                "겁재": "환경 변화와 치열한 경쟁을 겪으며 일찍 현실 감각과 승부욕을 다지게 됩니다",
                "식신": "자신이 좋아하는 분야를 꾸준히 파고들며 평생 쓸 재능과 생활 감각의 씨앗을 뿌리게 됩니다",
                "상관": "남다른 호기심과 표현력이 두드러져 기존 틀보다 자유로운 진로와 창의적 도전을 꿈꾸게 됩니다",
                "편재": "일찍부터 세상 물정과 넓은 대인관계에 눈을 뜨고 다양한 활동으로 시야를 넓히게 됩니다",
                "정재": "성실하게 실력을 쌓고 현실적인 목표와 안정적인 진로를 차근차근 준비하게 됩니다",
                "편관": "남보다 이른 책임감과 압박을 견디며 어려운 과제를 돌파하는 단단한 내공을 기르게 됩니다",
                "정관": "규칙과 신뢰를 중시하며 학업·자격·조직 생활의 바른 토대를 다지게 됩니다",
                "편인": "남들과 다른 독창적인 관심사에 깊이 몰입하며 전문적인 직관과 통찰을 키우게 됩니다",
                "정인": "학업과 배움의 운이 열리고 주변 어른이나 스승의 도움을 받아 탄탄한 기초를 쌓게 됩니다",
            },
            "middle": {
                "비견": "스스로 주도권을 쥐고 독립·전문 영역을 세우며 동등한 파트너와 판을 키우는 흐름이 강해집니다",
                "겁재": "강한 추진력으로 큰 도전에 나서게 되며, 동업·투자·지출 관리에서 냉정한 기준이 성과를 가릅니다",
                "식신": "그동안 다져온 전문 기술과 실력이 꾸준한 수입과 평판으로 연결되어 생활 기반이 두터워집니다",
                "상관": "기존 방식을 깨는 기획·사업·프리랜서 확장 운이 열리며 말과 결과물로 존재감을 크게 드러냅니다",
                "편재": "사업 확장·투자·인맥 교류가 활발해지며 큰 현금흐름과 새로운 수익 기회를 마주하게 됩니다",
                "정재": "안정적인 직장·사업 수익과 자산 축적이 본격화되며 가정과 재정의 기틀이 단단해집니다",
                "편관": "무거운 직책과 리더십을 맡아 사회적 영향력을 넓히는 대신, 과로와 스트레스 관리가 핵심 과제가 됩니다",
                "정관": "승진·명예·사회적 신뢰가 높아지며 조직이나 업계 안에서 안정적인 지위를 확보하게 됩니다",
                "편인": "전문 자격·컨설팅·특수 분야에서 독보적인 입지를 세우며 커리어의 깊이를 한 단계 끌어올립니다",
                "정인": "문서·부동산·계약 운과 윗사람의 후원이 맞물려 안정적으로 기반을 다지고 자산을 지키게 됩니다",
            },
            "late": {
                "비견": "주체적인 생활 리듬을 유지하며 마음이 맞는 동료·지인들과 활기찬 일상을 이어가게 됩니다",
                "겁재": "주변 사람들과 교류가 활발해지되, 노후 자산만큼은 본인 명의로 단단히 지켜두는 지혜가 필요합니다",
                "식신": "의식주가 풍요롭고 소소한 취미·건강·가족과의 평안한 일상을 누리는 복이 따릅니다",
                "상관": "경륜을 바탕으로 강의·조언·창작 활동 등 자신만의 방식으로 세상과 계속 소통하며 활력을 얻습니다",
                "편재": "여유로운 활동 반경과 재정 감각이 살아나며 여행·취미·사회 활동에서 즐거움을 찾게 됩니다",
                "정재": "평생 성실히 일군 자산과 안정된 생활 기반 위에서 큰 걱정 없이 차분한 노후를 누리게 됩니다",
                "편관": "사회적 책임과 무거운 역할은 서서히 내려놓고, 체력과 혈압·관절 등 건강 관리를 최우선에 두어야 합니다",
                "정관": "그동안 쌓아온 명예와 신뢰가 주변의 존중으로 돌아오며 품격 있고 질서 있는 일상을 보내게 됩니다",
                "편인": "정신적 여유와 깊이 있는 공부·명상·취미 생활에서 큰 만족과 마음의 평안을 얻게 됩니다",
                "정인": "가족과 후배들의 든든한 보살핌과 존중 속에서 편안하고 따뜻한 안식처를 누리게 됩니다",
            },
        }
        chung_pair_stage = {
            "子": "午", "午": "子", "丑": "未", "未": "丑", "寅": "申", "申": "寅",
            "卯": "酉", "酉": "卯", "辰": "戌", "戌": "辰", "巳": "亥", "亥": "巳",
        }
        stage_clash_ages = [
            p.get("age_range") for p in ps
            if p.get("ji") and (p.get("ji") == chung_pair_stage.get(day_ji) or p.get("ji") == chung_pair_stage.get(mon_ji))
        ]

        body_sents: list[str] = []
        if st_key == "early" and st["pre_daeun_end"] >= 1:
            pre_txt = f"대운이 시작되기 전(0~{st['pre_daeun_end']}세)의 가정·성장 바탕을 지나, "
        else:
            pre_txt = ""

        if p_descs:
            verb_end = "지나왔어요." if is_past else "지나는 흐름이에요."
            body_sents.append(f"{pre_txt}{', '.join(p_descs)}을 {verb_end}")
        else:
            body_sents.append(f"{st['label']}은 원국의 기본 기운을 바탕으로 차분히 이어지는 흐름이에요.")

        lead_ss = dominant_ss_in_stage[0] if dominant_ss_in_stage else (dom_ss[0] if dom_ss else "")
        second_ss = dominant_ss_in_stage[1] if len(dominant_ss_in_stage) > 1 else ""
        stage_map = stage_ss_life_map.get(st_key, {})
        if lead_ss and lead_ss in stage_map:
            body_sents.append(f"이 시기 전반에는 {stage_map[lead_ss]}.")
        if second_ss and second_ss != lead_ss and second_ss in stage_map:
            body_sents.append(f"이어지는 구간에서는 {stage_map[second_ss]}.")

        # 원국 용신(부족 오행) 부합 여부 + 전환점 나이대
        turn_age = ps[-1].get("start_age") if len(ps) >= 2 else (ps[0].get("start_age") if ps else None)
        if match_weak_cnt >= 1:
            fit_sent = f"부족한 {oh_kor_word[weakest_oh]} 기운이 대운에서 채워져 " + (
                "어려움 속에서도 자연스럽게 길이 열렸던 상승 흐름이에요." if is_past else "노력한 만큼 성과와 안정감이 뚜렷하게 살아나는 상승 흐름이에요."
            )
        elif match_strong_cnt >= 2:
            fit_sent = f"이미 강한 {oh_kor_word[strongest_oh]} 기운이 더해져 에너지가 커지는 만큼, 속도 조절과 여유를 챙길수록 실속이 커져요."
        else:
            fit_sent = "원국과 큰 무리 없이 경험을 쌓아가며 단계적으로 기반이 단단해지는 흐름이에요."
        if turn_age:
            fit_sent += f" 특히 {turn_age}세 무렵이 이 시기의 흐름이 바뀌는 중요한 전환점이 됩니다."
        body_sents.append(fit_sent)

        if stage_clash_ages:
            c_age = stage_clash_ages[0]
            if is_past:
                body_sents.append(f"다만 {c_age}세 무렵에는 환경 변화나 관계·진로에서 크고 작은 흔들림을 겪으며 인생의 기준을 다시 세우는 계기가 있었을 가능성이 높습니다.")
            else:
                body_sents.append(f"다만 {c_age}세 무렵에는 거주지·직장·건강 중 한 곳에서 큰 변화가 찾아오기 쉬우니, 그 시기를 앞두고는 무리한 확장보다 안전망을 미리 챙겨 두세요.")

        # 시기별 종합 길흉 이벤트(구체적 나이·연도) 결합
        st_ev = (domain_events.get("stages") or {}).get(st_key) or {}
        if st_ev.get("good_text"):
            body_sents.append(st_ev["good_text"])
        if st_ev.get("bad_text"):
            body_sents.append(st_ev["bad_text"])

        good_yr_str = ", ".join(x["label"] for x in (st_ev.get("good_years") or []))
        bad_yr_str = ", ".join(x["label"] for x in (st_ev.get("bad_years") or []))

        # 3) highlights 3개 (대표 호운 시기, 대표 고비 시기, 핵심 과제)
        if st_key == "early":
            hl = [
                f"초년 도약 시기: {good_yr_str or '성장기 초반'} — 학업·자격·첫 진로 기반 형성",
                f"초년 고비 시기: {bad_yr_str or '전환기'} — 환경 변화·진로 흔들림·관계 조율",
                f"핵심 과제: {'당시 형성된 학습·인간관계 패턴을 현재의 자산으로 이해하기' if is_past else '폭넓은 경험 속에서 평생 쓸 수 있는 핵심 강점 1~2가지 찾기'}",
            ]
        elif st_key == "middle":
            hl = [
                f"중년 전성기: {good_yr_str or '핵심 성취 구간'} — 승진·사업 확장·목돈·자산 도약",
                f"중년 주의 고비: {bad_yr_str or '변동 구간'} — 손재·보증·관재·과로 건강 경계",
                f"핵심 과제: {'이 시기에 쌓아온 경력과 인적 네트워크의 실속을 단단히 정리하기' if is_past else '전문성·현금흐름·가정의 균형을 맞추며 대표 성과 만들기'}",
            ]
        else:
            hl = [
                f"말년 복록 시기: {good_yr_str or '안정 구간'} — 자산 결실·가족 경사·평안한 일상",
                f"말년 건강·자산 주의: {bad_yr_str or '고비 구간'} — 정기 검진·낙상·보증 유출 경계",
                "핵심 과제: 건강한 생활 리듬을 지키며 가족·후배들과 지혜와 여유를 나누기",
            ]

        # 4) action_tip (지난 시기는 회고 관점, 현재·미래 시기는 구체 행동)
        if is_past:
            if st_key == "early":
                tip = f"이 시기에 만들어진 {lead_ss or '기초'} 습관과 선택 기준이 지금의 든든한 뿌리가 되었으니, 당시 잘 해냈던 방식의 장점을 현재에도 이어가 보세요."
            else:
                tip = f"이 시기에 쌓아 올린 {lead_ss or '성취'} 경험과 신뢰가 말년 안정의 기반이 되니, 무리한 확장보다 이미 이룬 자산을 편안히 정리해 보세요."
        else:
            if st_key == "early":
                tip = "빠른 결과에 조급해하기보다 지금 배우는 일과 자격·경험을 차곡차곡 기록해 나만의 방향을 선명하게 잡아 보세요."
            elif st_key == "middle":
                tip = "전환점이 되는 대운 앞뒤 1~2년에는 중요한 이직·계약·자산 결정을 미리 계획해 실속을 챙겨 보세요."
            else:
                tip = "건강 관리와 규칙적인 산책·취미 루틴을 최우선으로 두고, 마음이 편안한 사람들과 따뜻한 시간을 늘려 보세요."

        return {
            "id": sec_id,
            "group": "life_stage",
            "number": sec_num,
            "title": f"{st['label']} · {st['subtitle']}{cur_tag}",
            "headline": headline,
            "basis": basis_list[:4] or [st["label"]],
            "plain_basis": [f"{st['label']} 흐름" + (" (현재)" if is_cur else "")],
            "is_current_stage": is_cur,
            "is_past_stage": is_past,
            "free_preview_summary": True,
            "content": " ".join(body_sents),
            "highlights": hl,
            "action_tip": tip,
        }

    concrete_readings = _build_concrete_life_readings(saju_data, timing, gender)
    life_events = _build_life_events_facts(saju_data, timing, gender)
    domain_events = _build_domain_event_timelines(saju_data, timing, gender)
    basic_reading = _build_traditional_basic_reading(saju_data, cards, timing, gender)
    life_stage_sections = [
        _build_stage_section("early", "early_life", "②"),
        _build_stage_section("middle", "middle_life", "③"),
        _build_stage_section("late", "late_life", "④"),
    ]
    ev_facts = life_events.get("section_facts") or {}
    resolution_forecast = _build_resolution_forecast(saju_data, timing)
    rf_ms = resolution_forecast.get("milestones") or {}
    saeun_resolve_tail = (
        f" 지금 느끼는 답답함이나 진행 중인 일은 빠르면 {rf_ms.get('first_relief', '가까운 시기')}부터 첫 숨통이 트이고, "
        f"{rf_ms.get('peak_month', '상승기')}에 가장 매끄럽게 풀리며, {rf_ms.get('best_year', '내년')}에 본격적인 전환점이 열립니다."
    )

    def _card_plain_body(card_list: list[dict[str, Any]], fallback: str) -> str:
        """쉬운 현대 모드 본문용: 카드 원문(core_meaning) 대신 strengths/cautions/modern_advice 중심 조립."""
        def _to_sentence(raw: str) -> str:
            t = _clean_modern(raw).strip()
            if not t:
                return ""
            if t.endswith("있음"):
                t = t[:-2] + "있어요."
            elif t.endswith("없음"):
                t = t[:-2] + "없어요."
            elif t.endswith("못함"):
                t = t[:-2] + "못할 수 있어요."
            elif t.endswith("함"):
                t = t[:-1] + "합니다."
            elif t.endswith("됨"):
                t = t[:-1] + "됩니다."
            elif t[-1] not in ".!?":
                t += "."
            return t

        parts: list[str] = []
        for c in card_list[:2]:
            st_list = c.get("strengths") or []
            ca_list = c.get("cautions") or []
            adv = str(c.get("modern_advice") or "").strip()
            if st_list:
                parts.append(_to_sentence(str(st_list[0])))
            if ca_list and len(parts) < 2:
                parts.append(_to_sentence(str(ca_list[0])))
            if adv and len(parts) < 3:
                parts.append(_to_sentence(adv))
        joined = " ".join(p for p in parts if p).strip()
        return joined or fallback

    day_gan_ch = (saju_data.get("pillars") or {}).get("day", {}).get("gan", "甲")
    ilgan_prof = _ILGAN_MASTER_PROFILE.get(day_gan_ch, _ILGAN_MASTER_PROFILE["甲"])

    def _strip_diet_sents(text: str) -> str:
        """성격 섹션에 식단·혈압 문장이 섞이지 않도록 분리."""
        diet_kws = ("혈압", "소화기", "과식", "신맛", "쓴맛", "단맛", "매운맛", "짠맛", "음식을", "섭취하세요")
        kept = [s.strip() for s in re.split(r"(?<=[.!?])\s+", str(text or "")) if s.strip() and not any(k in s for k in diet_kws)]
        return " ".join(kept)

    # 사주 총평 통합 서술 (별도 1~6 번호 박스 없이, 일간·일주·부족오행·격국·대운수·재물위치·핵심사건을 하나의 자연스러운 글로 통합)
    br_s1 = basic_reading.get("step1_ilgan") or {}
    br_s2 = basic_reading.get("step2_ilju") or {}
    br_s3 = basic_reading.get("step3_lacking") or {}
    br_s4 = basic_reading.get("step4_gyeokguk") or {}
    br_s5 = basic_reading.get("step5_daeun") or {}
    br_s6 = basic_reading.get("step6_wealth_where") or {}

    summary_paras: list[str] = []
    # 문단 1: 일간·일주 본질과 선천 체질
    p1_parts = [
        f"{name_subj} {br_s1.get('symbol', '')}".strip(),
        ilgan_prof["core"],
        f"선천적으로 {br_s1.get('body', '체력 바탕')} 쪽에 기운이 연결되어 있어 피로가 쌓일 때 이 부위를 먼저 살피는 것이 좋습니다." if br_s1.get("body") else "",
    ]
    summary_paras.append(" ".join(x for x in p1_parts if x))

    # 문단 2: 부족한 오행과 신상 영향 (또는 오행구족)
    if br_s3.get("is_complete"):
        summary_paras.append(br_s3.get("complete_note", ""))
    else:
        lack_lbls = ", ".join(br_s3.get("lacking_labels") or [])
        lack_items = br_s3.get("items") or []
        p2_parts = [f"타고난 여덟 글자 가운데 {lack_lbls} 기운이 비어 있는 구조입니다."]
        for it in lack_items[:2]:
            p2_parts.append(it.get("impact", ""))
        summary_paras.append(" ".join(x for x in p2_parts if x))

    # 문단 3: 격국 고유의 현실적 특징 (번호 없이 자연스럽게 3가지 핵심만 연결)
    gk_bullets = br_s4.get("bullets") or []
    p3_parts = [
        f"삶의 큰 틀을 보면 {br_s4.get('gyeok_name', '타고난 구조')}의 색깔이 뚜렷하게 나타납니다.",
        *gk_bullets[:3],
    ]
    summary_paras.append(" ".join(x for x in p3_parts if x))

    # 문단 4: 대운수·현재 대운 + 사주 속 재물 위치 + 최근/향후 핵심 사건
    p4_parts = [
        f"대운 흐름은 {br_s5.get('age_sequence', '')} 순으로 바뀌며, {br_s5.get('current_daeun_text', '')}".strip(),
        br_s6.get("status", ""),
        br_s6.get("explain", ""),
        ev_facts.get("summary", ""),
    ]
    summary_paras.append(" ".join(x for x in p4_parts if x))
    unified_summary_modern = "\n\n".join(p for p in summary_paras if p.strip())

    # ⑨ 자식운(자녀운) 정밀 서술 생성 (성별 자녀성 + 시주 자식궁 + 연도별 경사·소통 주의 시기)
    is_male_ch = gender in ("남", "M", "m", "male")
    is_female_ch = gender in ("여", "F", "f", "female")
    child_star_cnt = grp_cnts.get("관성", 0) if is_male_ch else (grp_cnts.get("식상", 0) if is_female_ch else (grp_cnts.get("식상", 0) + grp_cnts.get("관성", 0)) // 2)
    child_star_label = "관성(정관·편관)" if is_male_ch else ("식상(식신·상관)" if is_female_ch else "자녀성")

    if child_star_cnt == 0:
        ch_base_txt = (
            "타고난 사주 원국에서 자녀 인연의 기운이 약하게 잡혀 있어, 자녀 인연이 비교적 늦게 열리거나 자녀가 일찍 독립·유학 등으로 떨어져 지내는 흐름이 나타나기 쉽습니다. "
            "가까이 붙어 일일이 간섭하기보다 서로의 독립성을 존중하며 멀리서 든든히 응원할수록 자녀와의 유대와 효도가 오히려 깊어집니다."
        )
    elif child_star_cnt <= 2:
        ch_base_txt = (
            "타고난 사주에 자녀 인연의 기운이 균형 있게 자리 잡아, 자녀와 자연스럽게 정을 나누며 부모의 가치관과 성실함을 이어받는 든든한 흐름입니다. "
            "말년으로 갈수록 자녀가 자기 앞가림을 단단히 해내며 부모의 마음의 버팀목이 되어 주는 복이 따르기 좋습니다."
        )
    else:
        ch_base_txt = (
            "타고난 사주에 자녀 인연의 기운이 매우 왕성해, 자녀에 대한 애정과 책임감이 남다르고 자녀를 통해 삶의 큰 보람을 얻는 구조입니다. "
            "다만 자녀 걱정에 부모 자신의 체력과 재정을 지나치게 소진하지 않도록, 성인이 된 뒤에는 스스로 선택하고 책임지게 두는 지혜가 필요합니다."
        )

    hour_p = (saju_data.get("pillars") or {}).get("hour") or {}
    unk_time_ch = bool((saju_data.get("input") or {}).get("unknown_time"))
    hour_ji_ss = _norm_sipsung(hour_p.get("sipsung_ji") or "")
    hour_ss_trait = {
        "비견": "자존심과 독립심이 강해 친구처럼 대등하게 소통할수록 잘 따르는 기질",
        "겁재": "승부욕과 추진력이 강하고 자기 방식이 뚜렷해 자율성을 존중해야 크게 성장하는 기질",
        "식신": "성실하고 온화하며 예술·기술·전문 분야에서 꾸준한 복록을 쌓는 기질",
        "상관": "총명하고 표현력이 뛰어나며 창의적 분야나 남다른 진로에서 두각을 나타내는 기질",
        "편재": "활동 반경이 넓고 사교성과 사업 감각이 밝아 바깥 무대에서 크게 활약하는 기질",
        "정재": "현실 감각과 책임감이 탄탄해 안정적인 직업과 재무 기반을 착실히 일구는 기질",
        "편관": "리더십과 돌파력이 강해 공직·전문직·조직의 핵심 역할에서 존재감을 드러내는 기질",
        "정관": "예의 바르고 반듯하며 학업·자격·사회적 신뢰로 부모의 명예를 높여주는 기질",
        "편인": "직관력과 개성이 독특해 연구·기획·특수 전문 영역에서 남다른 재능을 발휘하는 기질",
        "정인": "정이 많고 학구적이며 부모의 마음을 깊이 헤아려 효성이 깊은 기질",
    }
    if unk_time_ch or not hour_p.get("ji"):
        ch_palace_txt = (
            "태어난 시간 정보가 없어 자녀 자리(시주)의 세부 기질은 삼주 기준으로 해석했으며, "
            "태어난 시간을 확인해 입력하시면 자녀의 성향과 말년 자녀 복을 훨씬 더 정밀하게 보실 수 있습니다."
        )
    else:
        h_trait = hour_ss_trait.get(hour_ji_ss, "자기만의 개성과 생활력을 단단히 키워가는 기질")
        h_has_chung = any(("시지 충" in x or "시지 형" in x or "시지 파" in x) for x in hcp_matches)
        h_has_hap = any(("시지 육합" in x or "시·" in x or "·시 합" in x) for x in hcp_matches)
        ch_palace_txt = (
            f"자녀 자리를 살펴보면 자녀는 {h_trait}을 띠기 쉽습니다. "
            + (
                "자녀 자리에 변동과 부딪힘 기운이 함께 있어 사춘기나 독립 시기에 의견 충돌이 생기기 쉬우므로, 훈계보다 경청으로 대화를 이어가면 갈등을 크게 줄일 수 있습니다."
                if h_has_chung else
                "자녀 자리가 안정적으로 화합하는 흐름이어서, 따뜻한 대화와 신뢰를 쌓아두면 말년에 자녀의 든든한 보살핌과 기쁨을 누리기 좋습니다."
                if h_has_hap else
                "자녀의 적성과 선택을 믿고 기다려 줄수록 스스로 단단하게 성장해 부모에게 큰 보람을 안겨 주는 흐름입니다."
            )
        )

    sections = [
        {
            "id": "summary",
            "group": "core",
            "number": "①",
            "title": "사주 총평 & 핵심 성향" if is_modern else "사주 총평 & 원국 핵심 구조",
            "headline": (
                f"{name_subj} {_josa(sipsung_plain.get(dom_ss[0], '스스로 길을 여는 에너지') if dom_ss else '스스로 길을 여는 에너지', '이/가')} 중심이 되는 성향입니다"
                if is_modern else
                f"{name}({gender}) · {day_gj}({day_gj_kr}) 일주" + (f" · {gk['gyeok_name']}" if gk.get("gyeok_name") else "")
            ),
            "basis": [x for x in [f"원국 {pillars_str}", tg.get("label", "")[:28], gk.get("gyeok_name", ""), f"주도십성 {','.join(dom_ss[:2])}" if dom_ss else ""] if x][:4],
            "content": (
                unified_summary_modern
                if is_modern else
                (
                    f"{name_poss} 원국은 {pillars_str}이며 오행 분포는 목({oh_cnt['목']})·화({oh_cnt['화']})·토({oh_cnt['토']})·금({oh_cnt['금']})·수({oh_cnt['수']})입니다. "
                    f"{tg.get('label', '')} {tc.get('label', '')} "
                    + (f"자평진전 격국은 {gk['label']}입니다." if gk.get("label") else "")
                    + bias_note
                    + case_note
                ).strip()
            ),
            "highlights": (
                [
                    f"타고난 조력 복: {', '.join(gilsin_plain_list[:2]) or '스스로 길을 개척하는 자립형 에너지'}",
                    f"살펴야 할 변수: {special_plain_list[0] if special_plain_list else '큰 돌발 변수 없이 안정적인 바탕'}",
                    f"균형 포인트: 부족한 {oh_kor_word[weakest_oh]} 기운을 채우고 강한 {oh_kor_word[strongest_oh]} 기운을 부드럽게 조절",
                ]
                if is_modern else
                [
                    f"강점 길신: {', '.join(gilsin_labels[:5]) or '원국 오행 균형 중심'}",
                    f"주의 특수살: {', '.join(special_labels[:5]) or '특이 흉살 없음'}",
                    f"핵심 보완 오행: {weakest_oh}({oh_cnt[weakest_oh]}자) 보완 · {strongest_oh}({oh_cnt[strongest_oh]}자) 조절",
                ]
            ),
            "action_tip": (
                f"부족한 {oh_kor_word[weakest_oh]} 기운을 채우는 {l_color} 소품이나 {l_space} 습관 1가지를 오늘 일정에 바로 넣어 보세요."
                if is_modern else
                _clean_modern(matched_cases[0].get("ai_learning_rule") if matched_cases else f"부족한 {oh_kor_word[weakest_oh]} 기운을 일상 루틴으로 채우고 나만의 강점에 집중하세요.")
            ),
        },
        *life_stage_sections,
        {
            "id": "personality",
            "group": "core",
            "number": "⑤",
            "title": "타고난 기질과 내면 심리",
            "headline": "겉으로 드러나는 매력과 속마음의 진짜 동기" if is_modern else f"{day_gj}({day_gj_kr}) 일주 본성 · {year_ji} 띠 기질 · 내면 심리",
            "basis": [x for x in [f"{day_gj}_체질", f"{year_ji}_띠별성질", *(c["target_key"] for c in cards_bias[:1]), *(am_matches[:1])] if x],
            "content": " ".join(
                x for x in [
                    ilgan_prof["personality"] if is_modern else "",
                    (
                        _strip_diet_sents(_card_plain_body([c for c in [card_ilju, *pers[:1]] if c], ""))
                        if is_modern else
                        (_clean_modern(card_ilju["core_meaning"]) if card_ilju else (_clean_modern(pers[0]["core_meaning"]) if pers else ""))
                    ),
                    (_strip_diet_sents(_card_plain_body([card_tti], "")) if is_modern else f"[띠 기질] {card_tti['core_meaning']}") if card_tti else "",
                    ("겉으로 다 드러내지 않아도 내면의 정서적 몰입과 애착이 깊은 편입니다." if is_modern else f"[숨은 내면 암합] {', '.join(am_matches[:2])} — 겉으로 드러나지 않는 내면의 욕구와 정서적 몰입력이 깊습니다.") if am_matches else "",
                ] if x
            ),
            "highlights": [_clean_modern(x) for x in ((all_strengths[:2] + all_cautions[:1])[:3] or ["고유한 리듬과 주체적 판단력 보유"])],
            "action_tip": _clean_modern(card_ilju["modern_advice"] if card_ilju else (pers[0]["modern_advice"] if pers else "자신의 고유한 리듬을 지키며 강점을 발휘하세요.")),
        },
        {
            "id": "wealth",
            "group": "career",
            "number": "⑥",
            "title": "재물운과 자산 관리 전략",
            "headline": "돈이 모이는 나만의 방식과 연도별 재물·손재 시기" if is_modern else f"재성 {grp_cnts.get('재성', 0)}자 · 식상 {grp_cnts.get('식상', 0)}자 기반 자산 형성 구조",
            "basis": [f"재성 {grp_cnts.get('재성', 0)}자", f"식상 {grp_cnts.get('식상', 0)}자"] + [c["target_key"] for c in wealth[:2]],
            "content": " ".join(
                x for x in [
                    concrete_readings.get("wealth", ""),
                    ilgan_prof["wealth"] if is_modern else "",
                    (
                        _card_plain_body(wealth, "꾸준한 실력과 신용을 쌓을수록 수입과 자산이 안정적으로 모이는 흐름이에요.")
                        if is_modern else
                        _clean_modern(" ".join(c["core_meaning"] for c in wealth[:2]))
                    ),
                    (
                        "결정적인 순간에 예상치 못한 재정적 도움이나 실속 있는 수익 흐름이 열리는 복이 뒷받침되어 있습니다." if is_modern else "원국에 암록·금여·천주귀인 등 재복 길신이 있어 위기 시 숨은 조력이나 실속형 현금흐름을 만들기 유리합니다."
                    ) if any(k in "".join(gilsin_labels) for k in ("암록", "금여", "천주")) else "",
                    domain_events["wealth"]["good_text"],
                    domain_events["wealth"]["bad_text"],
                ] if x
            ),
            "highlights": (
                [
                    f"재물 상승기: {', '.join(x['label'] for x in domain_events['wealth']['good_years'])} — 목돈·수익·자산 확대 기회",
                    f"손재 주의기: {', '.join(x['label'] for x in domain_events['wealth']['bad_years'])} — 보증·동업·무리한 투자 경계",
                    f"자산 포인트: {_clean_modern(wealth[0]['modern_advice'])}" if wealth else "현금흐름과 비상자금을 먼저 확보한 뒤 투자 비중을 늘리는 편이 안전합니다.",
                ]
                if is_modern else
                [f"[{c['target_key']}] {c['modern_advice']}" for c in wealth[:3]]
            ),
            "action_tip": _clean_modern(wealth[0]["modern_advice"] if wealth else "단기 투기보다 본인 성향에 맞는 안정적 현금흐름과 분산 원칙을 세우세요."),
        },
        {
            "id": "career",
            "group": "career",
            "number": "⑦",
            "title": "직업 적성과 사회적 성공 공식",
            "headline": "실력이 빛나는 분야와 승진·이직·고비 시기" if is_modern else f"{gk.get('gyeok_name') or (dom_ss[0] if dom_ss else '일간')} 중심 커리어 확장 전략",
            "basis": [x for x in [gk.get("gyeok_name", ""), *(c["target_key"] for c in career[:2])] if x],
            "content": " ".join(
                x for x in [
                    concrete_readings.get("career", ""),
                    ilgan_prof["career"] if is_modern else "",
                    (
                        _card_plain_body(career, "본인의 강점과 전문성을 꾸준히 쌓아갈수록 주변의 신뢰와 성과로 이어지는 구조예요.")
                        if is_modern else
                        _clean_modern(" ".join(c["core_meaning"] for c in career[:2]))
                    ),
                    (
                        "배움과 기획·자격 취득에 유리한 재능이 뒷받침되어 전문직·기획·교육·컨설팅 분야에서 두각을 나타내기 좋습니다." if is_modern else f"학문·자격 길신({', '.join(g for g in gilsin_labels if any(k in g for k in ('문창', '학당', '문곡', '태극')))})이 뒷받침되어 전문 자격·기획·교육·연구 분야에서 강점을 발휘하기 좋습니다."
                    ) if any(k in "".join(gilsin_labels) for k in ("문창", "학당", "문곡", "태극")) else "",
                    domain_events["career"]["good_text"],
                    domain_events["career"]["bad_text"],
                ] if x
            ),
            "highlights": (
                [
                    f"승진·도약기: {', '.join(x['label'] for x in domain_events['career']['good_years'])} — 승진·합격·이직·창업 호기",
                    f"직장·구설 주의기: {', '.join(x['label'] for x in domain_events['career']['bad_years'])} — 마찰·관재·충동 퇴사 주의",
                    f"성장 전략: {_clean_modern(career[0]['modern_advice'])}" if career else "대표 포트폴리오나 자격 1가지를 중심축으로 삼아 확장해 보세요.",
                ]
                if is_modern else
                [f"[{c['target_key']}] {c['modern_advice']}" for c in career[:3]]
            ),
            "action_tip": _clean_modern(career[0]["modern_advice"] if career else "자신의 강점이 가장 잘 쓰이는 전문 영역을 장기 커리어 축으로 삼으세요."),
        },
        {
            "id": "love",
            "group": "relation",
            "number": "⑧",
            "title": "연애 스타일과 배우자·결혼운",
            "headline": "사랑의 방식과 결혼운·이별수 구체 시기" if is_modern else f"일지({day_ji}) 배우자궁 · {gender}성 핵심 육친 분석",
            "basis": [f"일지 {day_ji}", *(f"{g['role']}:{g['sipsung']}" for g in gender_yc[:2]), *(c["target_key"] for c in love[:1])],
            "content": " ".join(
                x for x in [
                    concrete_readings.get("love", ""),
                    ilgan_prof["love"] if is_modern else "",
                    (
                        _card_plain_body(love, "상대의 마음을 세심히 살피면서도 솔직한 대화를 나눌수록 깊어지는 연애 흐름이에요.")
                        if is_modern else
                        _clean_modern(" ".join(c["core_meaning"] for c in love[:2]))
                    ),
                    domain_events["love"]["good_text"],
                    domain_events["love"]["bad_text"],
                ] if x
            ),
            "highlights": (
                [
                    f"결혼·인연 상승기: {', '.join(x['label'] for x in domain_events['love']['good_years'])} — 좋은 인연·결혼·가정 경사",
                    f"이별·갈등 주의기: {', '.join(x['label'] for x in domain_events['love']['bad_years'])} — 오해·권태·관계 흔들림 대비",
                    f"유지 포인트: {_clean_modern(card_ilju['cautions'][0])}" if (card_ilju and card_ilju.get("cautions")) else "사소한 오해는 미루지 말고 바로 풀어내는 것이 좋습니다.",
                ]
                if is_modern else
                [
                    f"성별 핵심 육친: {yc_summary}",
                    f"[{love[0]['target_key']}] {love[0]['modern_advice']}" if love else "서로의 리듬을 존중하는 소통이 핵심입니다.",
                    f"원국 관계 변수: {', '.join((cg_matches + hcp_matches)[:2]) or '큰 충극 없이 안정적'}",
                ]
            ),
            "action_tip": _clean_modern(love[0]["modern_advice"] if love else "서운한 점은 쌓아두지 말고 '나는 이렇게 느꼈어' 형태로 부드럽게 먼저 전해 보세요."),
        },
        {
            "id": "children",
            "group": "relation",
            "number": "⑨",
            "title": "자식운과 자녀와의 인연",
            "headline": "타고난 자녀 복과 자녀 경사·소통 주의 시기" if is_modern else f"시주({hour_p.get('ganji') or '삼주'}) 자식궁 · {child_star_label} {child_star_cnt}자 분석",
            "basis": [f"시주 {hour_p.get('ganji') or '미상'}", f"{child_star_label} {child_star_cnt}자"],
            "content": " ".join(
                x for x in [
                    ch_base_txt,
                    ch_palace_txt,
                    domain_events["children"]["good_text"],
                    domain_events["children"]["bad_text"],
                ] if x
            ),
            "highlights": [
                f"자녀 경사·성장 호기: {', '.join(x['label'] for x in domain_events['children']['good_years'])} — 자녀 인연·학업·진로·집안 경사",
                f"자녀 소통·독립 주의기: {', '.join(x['label'] for x in domain_events['children']['bad_years'])} — 진로 변동·세대 갈등 경계",
                f"자녀 기질 포인트: {hour_ss_trait.get(hour_ji_ss, '스스로의 개성과 독립심을 존중할수록 크게 성장하는 흐름') if not unk_time_ch else '태어난 시간을 입력하면 자녀 기질까지 정밀 분석 가능'}",
            ],
            "action_tip": "자녀에게 지시나 걱정부터 건네기보다 '네 생각은 어때?'라고 먼저 물어보는 대화 습관이 평생의 든든한 유대를 만들어 줍니다.",
        },
        {
            "id": "relationships",
            "group": "relation",
            "number": "⑩",
            "title": "대인관계·귀인운과 갈등 포인트",
            "headline": "나를 돕는 귀인 시기와 구설·갈등 주의 시기" if is_modern else f"귀인 {len(gilsin_labels)}종 · 일지({day_ji})/월지({mon_ji}) 지지 상호작용",
            "basis": [*(gilsin_labels[:2]), *(c["target_key"] for c in cards_haeram[:2])],
            "content": " ".join(
                x for x in [
                    ilgan_prof["relation"] if is_modern else "",
                    concrete_readings.get("relationships", ""),
                    (
                        (f"타고난 귀인 복으로는 {', '.join(gilsin_plain_list[:2])} 기운이 있어, 혼자 끙끙대기보다 믿을 만한 선배·전문가와 상의할 때 예상 밖의 해결책이 열립니다." if gilsin_plain_list else "화려한 인맥보다 진정성과 약속을 지키는 태도로 오랜 신뢰를 쌓아가는 대인 흐름입니다.")
                        if is_modern else
                        (_clean_modern(rel[0]["core_meaning"]) if rel else "")
                    ),
                    domain_events["relationships"]["good_text"],
                    domain_events["relationships"]["bad_text"],
                ] if x
            ),
            "highlights": (
                [
                    f"귀인·협업 호기: {', '.join(x['label'] for x in domain_events['relationships']['good_years'])} — 멘토·동업자·후원자 인연",
                    f"구설·마찰 주의기: {', '.join(x['label'] for x in domain_events['relationships']['bad_years'])} — 금전거래·말실수·단절 주의",
                    "갈등 예방: 중요한 약속이나 금전·업무 분담은 구두보다 짧은 메모로 확인해 오해를 줄이세요.",
                ]
                if is_modern else
                [
                    f"귀인·길신 조력: {', '.join(gilsin_labels[:4]) or '자수성가형'}",
                    f"원국 합·충: {', '.join((cg_matches + sh_matches + hcp_matches)[:3]) or '원만한 배치'}",
                    f"[{rel[0]['target_key']}] {rel[0]['modern_advice']}" if rel else "신뢰 기반 장기 파트너십을 구축하세요.",
                ]
            ),
            "action_tip": "중요한 협업이나 약속은 구두로만 넘기지 말고 역할과 기한을 짧게 메모해 공유하세요." if is_modern else _clean_modern(cards_haeram[0]["modern_advice"] if cards_haeram else "신뢰 기반 장기 파트너십을 구축하세요."),
        },
        {
            "id": "daeun_flow",
            "group": "timing",
            "number": "⑪",
            "title": "현재 10년 대운의 상·하반기 흐름" if is_modern else "현재 대운(10년) 상·하반기 흐름과 인생 전환기",
            "headline": (
                f"현재 {timing.get('korean_age', '-')}세 · 10년 흐름({cd['age_range']}세) 중 {cd['year_in_daeun']}년 차 ({'앞 5년' if cd['phase']=='상반기' else '뒤 5년'})"
                if (is_modern and cd) else
                (f"현재 {timing.get('korean_age', '-')}세 · {cd['age_range']}세 대운 {cd['ganji']}({cd['ganji_kr']}) · {cd.get('phase_label', cd['sipsung'])}" if cd else "10년 주기 대운 환경 분석")
            ),
            "basis": [cd["ganji"], f"{cd['phase']} 7:3 배분", f"천간 {cd['sipsung']} / 지지 {cd.get('branch_sipsung', '-')}"] if cd else ["대운 흐름"],
            "content": daeun_content,
            "highlights": daeun_highlights,
            "action_tip": (
                f"지금은 10년 흐름의 {cd['year_in_daeun']}년 차({'앞 5년' if cd['phase']=='상반기' else '뒤 5년'})이므로 "
                + ("대외 활동·새로운 기획·명분 쌓기에 힘을 실어 보세요." if cd["phase"] == "상반기" else "실질적인 성과와 재정·생활 기반을 단단히 다지는 데 집중하세요.")
                if cd else "10년 주기의 큰 방향성에 맞춰 중장기 마일스톤을 설계하십시오."
            ),
        },
        {
            "id": "saeun_year",
            "group": "timing",
            "number": "⑫",
            "title": f"올해({timing['current_year']}년) 운세 흐름과 전략" if is_modern else f"올해({timing['current_year']}년) 세운과 상·하반기 전략",
            "headline": (
                f"{cs['year']}년은 {_josa(sipsung_plain.get(cs['sipsung'], '새로운 흐름'), '이/가')} 중심이 되는 해입니다"
                if (is_modern and cs) else
                (f"{cs['year']}년 {cs['ganji']}({cs['ganji_kr']})년 · 천간 {cs['sipsung']} 흐름" if cs else f"{timing['current_year']}년 세운 흐름")
            ),
            "basis": [f"{cs['year']}년 {cs['ganji']}", f"천간 {cs['sipsung']}"] if cs else ["올해 세운"],
            "content": saeun_content + saeun_resolve_tail,
            "highlights": saeun_highlights,
            "action_tip": "② 오늘·12개월 월운 탭의 가장 좋은 달에 중요한 결정을 배치하고, 주의할 달에는 점검과 휴식을 우선하세요.",
        },
        {
            "id": "health",
            "group": "health",
            "number": "⑬",
            "title": "건강 체질과 컨디션 관리",
            "headline": f"부족한 {oh_kor_word[weakest_oh]} 기운 보완과 연도별 건강 고비 대비" if is_modern else (const.get("label") or f"부족 오행({weakest_oh}) 보완 · 과다 오행({strongest_oh}) 조절"),
            "basis": [x for x in [f"부족 {weakest_oh}({oh_cnt[weakest_oh]})", f"과다 {strongest_oh}({oh_cnt[strongest_oh]})", f"{day_gj}_체질" if card_ilju else "", f"{weakest_oh}_음식요법" if card_diet else ""] if x],
            "content": " ".join(x for x in [concrete_readings.get("health", ""), *health_parts, domain_events["health"]["bad_text"]] if x),
            "highlights": [
                f"건강·안전 고비 시기: {', '.join(x['label'] for x in domain_events['health']['bad_years'])} — 정기 검진·과로 방지 필수",
                f"체질 균형: 부족한 {oh_kor_word[weakest_oh]} 기운을 채우고 강한 {oh_kor_word[strongest_oh]} 기운의 과열을 식혀주는 것이 핵심" if is_modern else f"오행 분포: 목{oh_cnt['목']} · 화{oh_cnt['화']} · 토{oh_cnt['토']} · 금{oh_cnt['금']} · 수{oh_cnt['수']}",
                f"추천 맞춤 식단: {l_diet}",
            ],
            "action_tip": "오늘 밤 취침 시간을 30분 앞당기고, 따뜻한 물 한 잔과 가벼운 스트레칭으로 하루의 피로를 부드럽게 풀어 보세요.",
        },
        {
            "id": "advice",
            "group": "health",
            "number": "⑭",
            "title": "맞춤형 개운 액션 플랜",
            "headline": "길운을 키우고 흉운을 미리 피하는 실전 개운 로드맵" if is_modern else f"부족 오행({weakest_oh}) 보완 + 18권 지식 DB 핵심 실행 3선",
            "basis": [f"{weakest_oh} 보완", *(c["target_key"] for c in advice[:2])],
            "content": (
                f"타고난 사주의 길흉화복을 내 편으로 바꾸려면 부족한 {oh_kor_word[weakest_oh]} 기운은 일상에 자주 들이고, 지나치게 강한 {oh_kor_word[strongest_oh]} 기운은 한 템포 식혀주는 환경 개운부터 시작해야 합니다. "
                f"생활 공간과 패션에는 {l_color} 계열 포인트를 가까이 두고, {l_space} 습관을 꾸준히 이어가면 흔들리던 판단력과 체력이 눈에 띄게 안정됩니다. "
                f"시기별 선제 방어 전략으로는 {domain_events['advice']['bad_pair_phrase']}을 앞두고 무리한 보증·투자·과로를 미리 차단하고 현금과 건강검진을 먼저 챙겨 두세요. "
                f"반대로 {domain_events['advice']['good_pair_phrase']}에는 망설이지 말고 자격·계약·사업·인연의 승부수를 과감히 던져 복을 두 배로 키워 보세요. "
                "매일 같은 시간 20분 산책과 주 1회 지출·일정 점검만 습관화해도 다가올 흉운의 충격은 절반 이하로 줄어들고 길운의 성과는 크게 살아납니다."
                if is_modern else
                _clean_modern(" ".join(c["modern_advice"] for c in advice[:3]))
            ),
            "highlights": (
                [
                    f"1단계 환경 개운: {l_color} 소품과 {l_space} 루틴으로 부족한 {oh_kor_word[weakest_oh]} 기운 채우기",
                    f"2단계 흉운 방어: {domain_events['advice']['next_bad']}·{domain_events['advice']['next_health_bad']} 전후 보증·과로 차단 및 비상자금·건강검진 선점",
                    f"3단계 길운 극대화: {domain_events['advice']['next_good']}·{domain_events['advice']['next_love_good']}에 계약·이직·자산·인연 핵심 승부수 배치",
                ]
                if is_modern else
                [f"[{c['target_key']}] {c['modern_advice']}" for c in advice[:3]]
            ),
            "action_tip": f"오늘 바로 책상이나 자주 쓰는 물건에 {l_color} 포인트를 더하고, {domain_events['advice']['next_good']}에 이룰 핵심 목표 1가지를 메모장에 적어 보세요.",
        },
    ]

    # tone-softening-rules.md (10대 규칙) + 성별 필터 + 최소 3문장 보장 후처리
    _postprocess_sections(sections, is_modern=is_modern, gender=gender)

    # 6순위: 점수 카드 근거 + 75점 미만 항목 보완법 자동 첨부
    score_rows = [
        {
            "label": "성격·추진력",
            "score": sc_pers,
            "comment": "자기 중심과 실행 에너지가 살아나는 구조입니다." if is_modern else f"{tg.get('level', '원국')} · 주도 십성({', '.join(dom_ss[:2]) or '균형'}) 기반",
            "boost_tip": "작은 목표를 정해 완수하는 루틴을 만들면 추진력이 빠르게 살아납니다." if sc_pers < 75 else "",
        },
        {
            "label": "재물·자산",
            "score": sc_wealth,
            "comment": "수입 흐름과 현실적 자산 관리 역량을 반영한 점수입니다." if is_modern else f"재성 {grp_cnts.get('재성', 0)}자 · 식상 {grp_cnts.get('식상', 0)}자 흐름",
            "boost_tip": "단기 투자보다 자동 저축과 지출 기록으로 현금흐름을 먼저 단단히 지키세요." if sc_wealth < 75 else "",
        },
        {
            "label": "직업·성취",
            "score": sc_career,
            "comment": "전문성을 살릴수록 인정받기 좋은 구조입니다." if is_modern else (gk.get("gyeok_name") or f"관인 {grp_cnts.get('관성', 0) + grp_cnts.get('인성', 0)}자 역량"),
            "boost_tip": "자격·포트폴리오처럼 눈에 보이는 전문 근거를 하나씩 쌓아가면 유리합니다." if sc_career < 75 else "",
        },
        {
            "label": "연애·배우자",
            "score": sc_love,
            "comment": "가까운 파트너와의 호흡과 관계 안정도를 반영했습니다." if is_modern else f"일지({day_ji}) 배우자궁 · 합충 밸런스",
            "boost_tip": "감정이 쌓이기 전에 부드럽게 생각을 나누고, 서로의 개인 시간을 존중해 주세요." if sc_love < 75 else "",
        },
        {
            "label": "대인·귀인",
            "score": sc_rel,
            "comment": "주변의 도움과 협업 시너지를 반영한 점수입니다." if is_modern else f"길신 {len(gilsin_labels)}종 조력 및 원국 교류",
            "boost_tip": "넓은 인맥보다 신뢰할 수 있는 소수의 파트너와 깊게 소통하는 편이 좋습니다." if sc_rel < 75 else "",
        },
        {
            "label": "건강·컨디션",
            "score": sc_health,
            "comment": f"부족한 {oh_kor_word[weakest_oh]} 기운 보완과 체력 밸런스를 반영했습니다." if is_modern else f"부족 오행({weakest_oh}) 보완 · 한열 조후",
            "boost_tip": "무리한 야근과 일정을 줄이고 수면·수분 루틴부터 일정하게 맞춰 보세요." if sc_health < 75 else "",
        },
    ]

    # 6순위: 리포트 맨 아래 마무리 한 문단 (올해 핵심 조언 3가지)
    yr_now = timing.get("current_year", 2026)
    closing_summary = {
        "title": f"마무리 · {yr_now}년 꼭 챙겨야 할 핵심 조언 3가지",
        "paragraph": _polish_tone_text(
            f"{name_poss} 사주는 {oh_kor_word[strongest_oh]}의 강점을 살리면서 부족한 {oh_kor_word[weakest_oh]} 기운을 채워줄 때 가장 편안하게 빛납니다. "
            f"올해({yr_now}년)는 욕심을 한꺼번에 부리기보다 아래 세 가지 원칙만 지켜도 흐름이 훨씬 단단해집니다."
        ),
        "tips": [
            _polish_tone_text("① 흐름 활용: 대운(10년 단위로 바뀌는 큰 흐름)과 올해 세운(그해의 흐름)에 맞춰 중요한 결정은 컨디션이 좋은 달에 집중하세요."),
            _polish_tone_text("② 관계·재정 조율: 가까운 사람과의 약속이나 큰 금전 결정은 혼자 밀어붙이기보다 한 번 더 상의하고 문서로 확인하세요."),
            _polish_tone_text(f"③ 공간·색상 루틴: {l_color} 포인트와 {_josa(l_space, '을/를')} 일상에 자연스럽게 배치해 마음의 여유를 지키세요."),
        ],
    }

    kw_list = (
        [oh_kor_word[strongest_oh].split("(")[0] + "에너지", oh_kor_word[weakest_oh].split("(")[0] + "보완", *(g.split(" ")[0] for g in gilsin_plain_list[:2]), "균형성장"][:5]
        if is_modern else
        list(dict.fromkeys([day_gj + "일주", *(dom_ss[:2]), gk.get("gyeok_name") or (weakest_oh + "보완"), *(g.split("(")[0] for g in gilsin_labels[:2])]))[:5]
    )

    persona_title = (
        _polish_tone_text(f"{sipsung_plain.get(dom_ss[0], '자신만의 리듬으로 길을 여는 성향') if dom_ss else '자신만의 리듬으로 길을 여는 성향'}")
        if is_modern else
        f"{day_gj}({day_gj_kr}) 일주 · " + (f"{gk['gyeok_name']} 기반 " if gk.get("gyeok_name") else "") + (f"{dom_ss[0]} 주도의 " if dom_ss else "") + "정밀 명조"
    )
    if has_real_name and is_modern:
        persona_title = f"{name} · {persona_title}"

    report_out = {
        "mode": "local_db_pro",
        "tone": tone,
        "model": "명리 원서 18권 · 실제 상담 사례 기반",
        "notice": notice,
        "matched_card_count": len(cards),
        "matched_cards": [
            {
                "id": c.get("id"),
                "category": c.get("category"),
                "target_key": c.get("target_key"),
                "condition": c.get("condition"),
            }
            for c in cards
        ],
        "persona": {
            "title": persona_title,
            "subtitle": f"{name_poss} 타고난 기질과 올해 흐름을 명리 원서 18권과 실제 상담 사례로 정리했습니다.",
            "keywords": kw_list,
        },
        "power_modes": {
            "high_spec": {
                "title": _polish_tone_text(power_modes["high_spec"]["title"]),
                "trigger": _polish_tone_text(power_modes["high_spec"]["trigger"]),
                "traits": [_polish_tone_text(t) for t in power_modes["high_spec"]["traits"]],
            },
            "low_spec": {
                "title": _polish_tone_text(power_modes["low_spec"]["title"]),
                "trigger": _polish_tone_text(power_modes["low_spec"]["trigger"]),
                "traits": [_polish_tone_text(t) for t in power_modes["low_spec"]["traits"]],
            },
        },
        "scores": score_rows,
        "lucky_profile": {
            "color": f"{l_color} ({oh_kor_word[weakest_oh]} 기운 보완)" if is_modern else f"{l_color} ({weakest_oh} 오행 보완)",
            "space": l_space,
            "habit": "매일 20분 가벼운 산책과 일정한 수면·호흡 루틴",
            "avoid": _polish_tone_text(_clean_modern(all_cautions[0])[:65] if all_cautions else f"과열된 {oh_kor_word[strongest_oh]} 에너지와 무리한 일정"),
        },
        "closing_summary": closing_summary,
        "resolution_forecast": resolution_forecast,
        "life_events": life_events,
        "basic_reading": basic_reading,
        "timing": timing,
        "sections": sections,
    }
    _apply_report_wide_gender_filter(report_out, gender)
    return report_out


def _call_gemini(
    system_prompt: str,
    user_prompt: str,
    api_key: str,
    *,
    json_mode: bool = True,
    temperature: float = 0.75,
) -> tuple[str, str]:
    """공통 Gemini 호출기 (빠른 타임아웃 + 모델 자동 폴백)."""
    from google import genai
    from google.genai import types

    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(
            timeout=45000,
            retry_options=types.HttpRetryOptions(attempts=1),
        ),
    )
    preferred_model = os.environ.get("GEMINI_MODEL", "gemini-3.1-flash-lite").strip() or "gemini-3.1-flash-lite"
    candidate_models = [preferred_model] + [
        m for m in ("gemini-3.1-flash-lite", "gemini-3.6-flash", "gemini-3.5-flash")
        if m != preferred_model
    ]

    cfg_kwargs: dict[str, Any] = {
        "system_instruction": system_prompt,
        "temperature": temperature,
    }
    if json_mode:
        cfg_kwargs["response_mime_type"] = "application/json"

    last_exc: Exception | None = None
    for idx, model_name in enumerate(candidate_models):
        max_tries = 2 if idx == 0 else 1
        for attempt in range(max_tries):
            try:
                resp = client.models.generate_content(
                    model=model_name,
                    contents=user_prompt,
                    config=types.GenerateContentConfig(**cfg_kwargs),
                )
                return resp.text, model_name
            except Exception as exc:
                last_exc = exc
                print(f"[Gemini] {model_name} (try {attempt+1}) failed: {type(exc).__name__}: {str(exc)[:140]}", flush=True)
                if attempt + 1 < max_tries and "503" in str(exc):
                    time.sleep(2.0)
                    continue
                break
    raise last_exc or RuntimeError("Gemini 모델 호출에 실패했습니다.")


def _compact_saju_summary(saju_data: dict[str, Any]) -> dict[str, Any]:
    p = saju_data.get("pillars", {})
    inp = saju_data.get("input", {})
    daeun = saju_data.get("daeun", {})
    hcp = saju_data.get("hap_chung_pa_hyung_hae_summary", {})
    timing = _find_current_daeun_and_saeun(saju_data)
    return {
        "이름": inp.get("name") or "미입력",
        "성별": inp.get("gender"),
        "양력": inp.get("solar"),
        "음력": inp.get("lunar"),
        "시간모름": inp.get("unknown_time", False),
        "사주4주": {
            k: {
                "간지": f"{p[k]['ganji']}({p[k]['ganji_kr']})",
                "십성": p[k].get("sipsung"),
                "지장간": p[k].get("jijanggan", {}).get("stems"),
                "사령지장간": p[k].get("jijanggan", {}).get("dominant_stem"),
                "12운성": p[k].get("un12"),
                "12신살": p[k].get("sinsal12"),
            }
            for k in ("year", "month", "day", "hour")
            if k in p
        },
        "오행분포": saju_data.get("oh_summary"),
        "오행장기_한열체질_대운세운건강": saju_data.get("constitution_summary"),
        "십성분포_주도십성": saju_data.get("sipsung_profile", {}).get("label"),
        "육친궁_배치": saju_data.get("sipsung_profile", {}).get("yukchin_palaces"),
        "성별_핵심육친": saju_data.get("sipsung_profile", {}).get("gender_yukchin"),
        "일간_통근강약": saju_data.get("tonggeun_summary", {}).get("label"),
        "월령_투출": saju_data.get("tuchul_summary", {}).get("label"),
        "자평진전_월령격국": saju_data.get("gyeokguk_summary", {}).get("label"),
        "원국_천간합": [m["label"] for m in saju_data.get("cheongan_hap_summary", {}).get("matches", [])],
        "원국_삼합반합": [m["label"] for m in saju_data.get("samhap_summary", {}).get("matches", [])],
        "원국_암합": [m["label"] for m in saju_data.get("amhap_summary", {}).get("matches", [])],
        "원국_특수배열": [m["label"] for m in saju_data.get("special_adjacency_summary", {}).get("matches", [])],
        "원국_합충파형해": [m["label"] for m in hcp.get("matches", [])],
        "보강신살_길신": saju_data.get("extended_shinsal", {}).get("gilsin_labels", []),
        "보강신살_특수살": saju_data.get("extended_shinsal", {}).get("special_labels", []),
        "부가신살": saju_data.get("extra"),
        "대운": {
            "방향": daeun.get("direction"),
            "대운수": daeun.get("start_age"),
            "흐름": [
                f"{item['age_range']}세 {item['ganji']}({item.get('gan_kr', '')}{item.get('ji_kr', '')}, {item.get('sipsung') or '초운'})"
                for item in daeun.get("pillars", [])[:8]
            ],
        },
        "현재시점_운세": timing,
    }


TONE_SOFTENING_RULES_BLOCK = """[문장 다듬기 규칙 — 반드시 지킬 것]

1. 말투는 부드러운 존댓말 하나로 통일한다. "~입니다", "~해요", "~하세요"만 쓴다.
   "~이다", "~하라", "~하십시오", "~할 것" 같은 말투는 쓰지 않는다.

2. 단정하지 말고 경향으로 말한다.
   - 나쁜 예: "올해 이별수가 있다."
   - 좋은 예: "올해는 관계에서 거리감이 생기기 쉬운 흐름이에요. 평소보다 먼저 마음을 표현하면 도움이 됩니다."
   - 나쁜 예: "재물운이 나쁘다."
   - 좋은 예: "올해는 지출이 늘기 쉬운 시기라, 큰 결정은 한 번 더 살펴보는 편이 좋아요."

3. 사람을 평가하는 거친 단어는 쓰지 않는다. 행동과 흐름으로 바꿔 말한다.
   - 안일무사, 나태 → "쉬고 싶어지는 흐름이 강해질 수 있어요"
   - 고집이 세다 → "한번 정한 방향을 쉽게 바꾸지 않는 편이에요"
   - 변덕스럽다 → "관심사가 자주 바뀌며 새로운 자극을 찾는 편이에요"
   - 마마보이 등 비하·조롱 표현 → 삭제하고, 필요하면 "가족의 의견을 중요하게 여기는 편이에요"로 바꾼다.

4. 부정적인 내용을 말할 때는 반드시 같은 문단 안에 대처법을 함께 붙인다.
   겁주는 문장으로 문단을 끝내지 않는다.
   구조: [흐름 설명] → [그래서 생길 수 있는 일] → [이렇게 하면 도움이 됩니다]

5. 건강은 진단처럼 쓰지 않는다. 특정 장기의 병을 단정하지 않는다.
   - 나쁜 예: "간장·담낭이 과로한다."
   - 좋은 예: "피로가 쌓이기 쉬운 시기이니, 수면과 휴식을 평소보다 챙기세요."
   - 건강 섹션 마지막에는 다음 문장을 넣는다:
     "건강 관련 내용은 참고용이며, 증상이 있으면 전문가와 상담하세요."

6. 전문용어는 처음 나올 때 괄호로 쉬운 설명을 붙인다.
   예: 대운(10년 단위로 바뀌는 큰 흐름), 세운(그해의 흐름), 오행(목·화·토·금·수 다섯 가지 기운)
   설명을 붙일 수 없는 용어는 쉬운 말로 바꾸거나 뺀다.

7. 같은 문장을 반복하지 않는다.
   본문에서 한 말을 bullet이나 실천 팁에 그대로 다시 쓰지 않는다.
   - 본문: 왜 그런지 설명
   - bullet: 핵심만 한 줄로 요약 (본문과 다른 표현으로)
   - 실천 팁: 오늘 할 수 있는 행동만

8. 호칭 규칙: 이름이 있으면 "○○님", 없으면 호칭을 생략하거나 "당신"으로 쓴다.
   "나님" 같은 표현은 쓰지 않는다.

9. 내부 근거 태그, 해시태그, 개발용 표시(예: 근거: OO_체질, #인성_편중, 로컬 DB, 계산 시간)는
   출력에 절대 포함하지 않는다.

10. 문단 길이는 3~4문장 이내로 끊는다. 한 문장이 60자를 넘으면 둘로 나눈다."""

HEALTH_DISCLAIMER_LINE = "건강 관련 내용은 참고용이며, 증상이 있으면 전문가와 상담하세요."

_PLAIN_BASIS_MAP: dict[str, list[str]] = {
    "summary": ["타고난 기질과 균형", "실제 상담 사례 기준"],
    "early_life": ["초년(0~30세) 대운 흐름"],
    "middle_life": ["중년(30~60세) 대운 흐름"],
    "late_life": ["말년(60세 이후) 대운 흐름"],
    "personality": ["타고난 성격과 내면 성향"],
    "wealth": ["재물이 모이는 흐름과 관리 성향"],
    "career": ["강점이 빛나는 직업 적성"],
    "love": ["가까운 관계와 파트너십 패턴"],
    "relationships": ["주변 귀인과 대인관계 조율"],
    "daeun_flow": ["대운(10년 단위로 바뀌는 큰 흐름) 분석"],
    "saeun_year": ["세운(그해의 흐름) 분석"],
    "health": ["체질과 컨디션 균형 (참고용)"],
    "advice": ["일상에서 바로 실천할 개운 습관"],
}

_NEGATIVE_END_KEYWORDS = (
    "주의", "경계", "갈등", "충돌", "균열", "위기", "손실", "손재", "위험", "고비",
    "피로", "스트레스", "약해", "불안", "어려움", "거리감", "누수", "소모", "흔들",
    "부담", "예민", "다툼", "오해", "지출이 늘", "과열", "냉각", "방전",
    "가볍게 여기", "외화내빈", "인색", "부족", "기복", "위축",
)
_COPING_CUES = (
    "도움이 됩니다", "좋습니다", "좋아요", "하세요", "보세요", "챙기세요", "추천",
    "예방", "지킬 수", "넘길 수", "줄일 수", "완화", "관리하면", "점검하면",
    "참고용", "안전합니다", "유리합니다", "편안하게", "리셋", "습관", "균형",
)


_FEMALE_ONLY_HEALTH_KEYWORDS = (
    "부인과", "자궁", "유방", "임신", "난소", "생리", "출산", "산후", "월경", "불임", "부인병", "부인 질환", "모성애",
)
_MALE_ONLY_HEALTH_KEYWORDS = (
    "전립선", "고환", "발기",
)


def _josa(word: str, pair: str = "이/가") -> str:
    """마지막 한글 음절 받침 유무에 따라 자연스러운 조사(은/는, 이/가, 을/를, 과/와, 으로/로) 자동 부착."""
    text = str(word or "").strip()
    if not text:
        return text
    c_form, v_form = pair.split("/")
    # 괄호·기호를 건너뛰고 마지막 한글 음절 탐색
    last_kor = ""
    for ch in reversed(text):
        if "가" <= ch <= "힣":
            last_kor = ch
            break
    if not last_kor:
        return f"{text}{v_form}"
    jong = (ord(last_kor) - 0xAC00) % 28
    if pair == "으로/로":
        # ㄹ 받침(jong == 8) 또는 받침 없음(jong == 0)이면 '로'
        return f"{text}{v_form if jong in (0, 8) else c_form}"
    return f"{text}{c_form if jong != 0 else v_form}"


def _filter_gender_sentences(text: str, gender: str = "") -> str:
    """성별에 맞지 않는 건강·신체 문장 차단(원본 카드 보존). 성별 미입력 시 양쪽 성별 전용 문구 모두 차단."""
    if not text:
        return text
    g = str(gender or "").strip().lower()
    is_male = g in ("남", "남자", "남성", "m", "male")
    is_female = g in ("여", "여자", "여성", "f", "female")
    if is_male:
        blocked = _FEMALE_ONLY_HEALTH_KEYWORDS
    elif is_female:
        blocked = _MALE_ONLY_HEALTH_KEYWORDS
    else:
        blocked = _FEMALE_ONLY_HEALTH_KEYWORDS + _MALE_ONLY_HEALTH_KEYWORDS
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", str(text)) if s.strip()]
    kept = [s for s in sents if not any(kw in s for kw in blocked)]
    return " ".join(kept)


def _apply_report_wide_gender_filter(report: dict[str, Any], gender: str = "") -> None:
    """리포트 전체(persona·power_modes·scores·lucky_profile·closing_summary)에 성별 필터를 일괄 적용."""
    psn = report.get("persona")
    if isinstance(psn, dict):
        for k in ("title", "subtitle"):
            if psn.get(k):
                psn[k] = _filter_gender_sentences(psn[k], gender)
    pm = report.get("power_modes")
    if isinstance(pm, dict):
        for side in ("high_spec", "low_spec"):
            blk = pm.get(side)
            if isinstance(blk, dict):
                for k in ("title", "trigger"):
                    if blk.get(k):
                        blk[k] = _filter_gender_sentences(blk[k], gender)
                if isinstance(blk.get("traits"), list):
                    blk["traits"] = [t for t in (_filter_gender_sentences(x, gender) for x in blk["traits"]) if t]
    for sc in report.get("scores", []):
        if isinstance(sc, dict):
            for k in ("comment", "boost_tip"):
                if sc.get(k):
                    sc[k] = _filter_gender_sentences(sc[k], gender)
    lp = report.get("lucky_profile")
    if isinstance(lp, dict):
        for k in ("color", "space", "habit", "avoid"):
            if lp.get(k):
                lp[k] = _filter_gender_sentences(lp[k], gender)
    cs = report.get("closing_summary")
    if isinstance(cs, dict):
        if cs.get("paragraph"):
            cs["paragraph"] = _filter_gender_sentences(cs["paragraph"], gender)
        if isinstance(cs.get("tips"), list):
            cs["tips"] = [t for t in (_filter_gender_sentences(x, gender) for x in cs["tips"]) if t]


def _group_daeun_by_life_stage(saju_data: dict[str, Any], korean_age: int) -> dict[str, Any]:
    """기존 daeun.pillars를 초년(0~30세)·중년(30~60세)·말년(60세 이후) 3시기로 배정 (경계 겹침은 더 많이 속한 시기 우선)."""
    daeun = saju_data.get("daeun") or {}
    pillars = daeun.get("pillars") or []
    start_age = int(daeun.get("start_age") or 1)

    buckets: dict[str, list[dict[str, Any]]] = {"early": [], "middle": [], "late": []}
    stage_ranges = {"early": (0, 30), "middle": (30, 60), "late": (60, 120)}

    for p in pillars:
        s_age = int(p.get("start_age", 0))
        e_age = int(p.get("end_age", s_age + 9))
        best_stage = "early"
        best_overlap = -1
        for st_key, (lo, hi) in stage_ranges.items():
            ov = max(0, min(e_age + 1, hi) - max(s_age, lo))
            if ov > best_overlap:
                best_overlap = ov
                best_stage = st_key
        item = dict(p)
        item["crosses_30"] = (s_age < 30 <= e_age)
        item["crosses_60"] = (s_age < 60 <= e_age)
        buckets[best_stage].append(item)

    if korean_age < 30:
        cur_stage = "early"
        past_stages: set[str] = set()
    elif korean_age < 60:
        cur_stage = "middle"
        past_stages = {"early"}
    else:
        cur_stage = "late"
        past_stages = {"early", "middle"}

    meta = {
        "early": ("초년운 (0~30세)", "성장과 진로의 토대"),
        "middle": ("중년운 (30~60세)", "사회적 성취와 확장"),
        "late": ("말년운 (60세 이후)", "안정과 삶의 결실"),
    }
    out: dict[str, Any] = {}
    for st_key in ("early", "middle", "late"):
        lbl, sub = meta[st_key]
        out[st_key] = {
            "key": st_key,
            "label": lbl,
            "subtitle": sub,
            "pillars": buckets[st_key],
            "is_current": (st_key == cur_stage),
            "is_past": (st_key in past_stages),
            "pre_daeun_end": max(0, start_age - 1) if st_key == "early" else 0,
        }
    return out


def _polish_tone_text(text: str) -> str:
    """tone-softening-rules.md 1·2·3·5·8·9번 규칙을 모든 출력 문장에 일관 적용."""
    if not text:
        return text
    out = str(text)

    # 9번: 내부 근거 태그·해시태그·개발용 표시 제거
    out = re.sub(r"#[가-힣A-Za-z0-9_]+", "", out)
    out = re.sub(r"근거\s*:\s*[^\s,.)]+_[^\s,.)]+", "", out)
    out = re.sub(r"로컬\s*DB", "명리 원서 기준", out)
    out = re.sub(r"계산\s*\d+\s*ms", "", out)

    # 1·2·3·5·8번: 거친/단정/진단형/비하/반말·명령조 표현 순화
    soft_map = (
        # 8번 호칭
        ("의뢰인님", "당신"),
        ("나님", "당신"),
        # 2·3번 단정·평가 표현 → 경향·행동 표현 (비문·중복 방지)
        ("안일무사하고 나태한 흐름이다.", "쉬고 싶어지는 흐름이 강해질 수 있는 시기예요. 작은 목표를 정해두면 리듬을 유지하기 좋습니다."),
        ("안일무사·나태", "쉬고 싶어지는 흐름"),
        ("안일무사", "현실에 안주하려는 흐름"),
        ("나태", "쉬고 싶어지는 흐름"),
        ("고집이 세다.", "한번 정한 방향을 쉽게 바꾸지 않는 편이에요."),
        ("고집이 세다", "한번 정한 방향을 쉽게 바꾸지 않는 편이에요"),
        ("고집이 강하다.", "한번 정한 방향을 쉽게 바꾸지 않는 편이에요."),
        ("고집이 강하다", "한번 정한 방향을 쉽게 바꾸지 않는 편이에요"),
        ("고집이 셉니다", "한번 정한 방향을 쉽게 바꾸지 않는 편이에요"),
        ("고집이 강합니다", "한번 정한 방향을 쉽게 바꾸지 않는 편이에요"),
        ("변덕스럽다.", "관심사가 자주 바뀌며 새로운 자극을 찾는 편이에요."),
        ("변덕스럽다", "관심사가 자주 바뀌며 새로운 자극을 찾는 편이에요"),
        ("변덕스럽습니다", "관심사가 자주 바뀌며 새로운 자극을 찾는 편이에요"),
        ("마마보이", "가족의 의견을 중요하게 여기는 편이에요"),
        ("이별수가 강하다.", "관계에서 거리감이 생기기 쉬운 흐름이에요. 서운한 일이 있으면 미루지 말고 부드럽게 전해보세요."),
        ("이별수가 있다.", "관계에서 거리감이 생기기 쉬운 흐름이에요. 평소보다 먼저 마음을 표현하면 도움이 됩니다."),
        ("이별수", "관계에서 거리감이 생기기 쉬운 흐름"),
        ("재물운이 나쁘다.", "지출이 늘기 쉬운 시기라, 큰 결정은 한 번 더 살펴보는 편이 좋아요."),
        ("재물운이 나쁘다", "지출이 늘기 쉬운 시기라 큰 결정은 한 번 더 살펴보는 편이 좋아요"),
        ("통근이 약하다.", "타고난 기운의 뿌리가 약한 편이라, 환경이 바뀌면 적응에 시간이 걸릴 수 있어요."),
        ("통근이 약하다", "타고난 기운의 뿌리가 약한 편이라 환경이 바뀌면 적응에 시간이 걸릴 수 있어요"),
        ("파산", "재정적 큰 변동"),
        ("패가망신", "재정 관리에 큰 주의가 필요한 흐름"),
        ("사망", "건강과 안전을 최우선으로 챙겨야 하는 고비"),
        ("불구", "신체 무리를 각별히 피해야 하는 시기"),
        # 5번 건강 진단형 표현 순화
        ("간장·담낭이 과로한다.", "피로가 쌓이기 쉬운 시기이니, 수면과 휴식을 평소보다 챙기세요."),
        ("간장·담낭이 과로하니 주의하라.", "피로가 쌓이기 쉬운 시기이니 수면과 휴식을 챙기세요."),
        ("간장·담낭 과로", "피로가 쌓이기 쉬우니 충분한 휴식을 챙기세요"),
        ("간·담 과로", "피로가 쌓이기 쉬우니 휴식을 챙기세요"),
        ("폐·대장 질환", "호흡기와 장 컨디션 관리가 필요해요"),
        ("신장·방광 질환", "수분 섭취와 하체 보온을 챙기는 게 좋아요"),
        ("심장·소장 질환", "과도한 긴장과 열기를 식혀주는 휴식이 좋아요"),
        ("위장 질환", "규칙적인 식사와 소화기 관리가 중요해요"),
        # 조사·오타 보정
        ("기운가 ", "기운이 "),
        ("계획와", "계획과"),
        ("환경와", "환경과"),
        ("구도이 ", "구도가 "),
        ("구도과 ", "구도와 "),
        ("두십세요", "두세요"),
        # 1번 말투 통일 (특수 동사 '두십시오/마십시오'를 일반 '하십시오'보다 먼저 치환)
        ("두십시오.", "두세요."),
        ("두십시오", "두세요"),
        ("마십시오.", "마세요."),
        ("마십시오", "마세요"),
        ("가지십시오.", "가지세요."),
        ("가지십시오", "가지세요"),
        ("지키십시오.", "지키세요."),
        ("지키십시오", "지키세요"),
        ("챙기십시오.", "챙기세요."),
        ("챙기십시오", "챙기세요"),
        ("하십시오.", "하세요."),
        ("하십시오", "하세요"),
        ("보십시오.", "보세요."),
        ("보십시오", "보세요"),
        ("삼으십시오.", "삼으세요."),
        ("세우십시오.", "세우세요."),
        ("집중하십시오.", "집중하세요."),
        ("유지하십시오.", "유지하세요."),
        ("반영하십시오.", "반영하세요."),
        ("활용하십시오.", "활용하세요."),
        ("구축하십시오.", "구축하세요."),
        ("설계하십시오.", "설계하세요."),
        ("점검하십시오.", "점검하세요."),
        ("주의하라.", "주의하세요."),
        ("주의하라", "주의하세요"),
        ("피하라.", "피하세요."),
        ("피하라", "피하세요"),
        ("챙겨라.", "챙기세요."),
        ("조언할 것.", "조언해 드려요."),
        ("주의할 것.", "주의하세요."),
        ("피할 것.", "피하는 편이 좋아요."),
        ("할 것.", "하세요."),
        ("이다.", "입니다."),
        ("한다.", "합니다."),
        ("된다.", "됩니다."),
        ("있다.", "있습니다."),
        ("없다.", "없습니다."),
        ("좋다.", "좋습니다."),
        ("나쁘다.", "아쉬운 편이에요."),
        ("크다.", "큽니다."),
        ("강하다.", "강합니다."),
        ("약하다.", "약합니다."),
        ("높다.", "높습니다."),
        ("낮다.", "낮습니다."),
        ("쉽다.", "쉽습니다."),
        ("어렵다.", "어렵습니다."),
        ("많다.", "많습니다."),
        ("적다.", "적습니다."),
        ("유리하다.", "유리합니다."),
        ("불리하다.", "불리합니다."),
        ("필요하다.", "필요합니다."),
        ("중요하다.", "중요합니다."),
        ("나타난다.", "나타납니다."),
        ("작용한다.", "작용합니다."),
        ("발휘한다.", "발휘합니다."),
        ("경향이 있다", "경향이 있습니다"),
    )
    for src_w, dst_w in soft_map:
        out = out.replace(src_w, dst_w)

    # 명령조·평서형 반말 어미 정규식 정리 (~하라 / ~해라 / ~마라 / ~이다 / ~하다 / ~한다 / ~된다 / ~있다 / ~없다 / ~할 것)
    out = re.sub(r"([가-힣])하라(?=[.!?]|\s|$)", r"\1하세요", out)
    out = re.sub(r"([가-힣])해라(?=[.!?]|\s|$)", r"\1하세요", out)
    out = re.sub(r"([가-힣])마라(?=[.!?]|\s|$)", r"\1마세요", out)
    out = re.sub(r"([가-힣])하십시오(?=[.!?]|\s|$)", r"\1하세요", out)
    out = re.sub(r"([가-힣])시오(?=[.!?]|\s|$)", r"\1세요", out)
    out = re.sub(r"할\s*것(?=[.!?]|$)", "하세요", out)
    out = re.sub(r"일\s*것(?=[.!?]|$)", "일 거예요", out)
    out = re.sub(r"([가-힣])이다(?=[.!?]|$)", r"\1입니다", out)
    out = re.sub(r"([가-힣])하다(?=[.!?]|$)", r"\1합니다", out)
    out = re.sub(r"([가-힣])한다(?=[.!?]|$)", r"\1합니다", out)
    out = re.sub(r"([가-힣])된다(?=[.!?]|$)", r"\1됩니다", out)
    out = re.sub(r"([가-힣])있다(?=[.!?]|$)", r"\1있습니다", out)
    out = re.sub(r"([가-힣])없다(?=[.!?]|$)", r"\1없습니다", out)
    out = re.sub(r"([가-힣])좋다(?=[.!?]|$)", r"\1좋습니다", out)
    out = re.sub(r"([가-힣])크다(?=[.!?]|$)", r"\1큽니다", out)
    out = re.sub(r"([가-힣])높다(?=[.!?]|$)", r"\1높습니다", out)
    out = re.sub(r"([가-힣])낮다(?=[.!?]|$)", r"\1낮습니다", out)
    out = re.sub(r"([가-힣])많다(?=[.!?]|$)", r"\1많습니다", out)
    out = re.sub(r"([가-힣])적다(?=[.!?]|$)", r"\1적습니다", out)
    out = re.sub(r"([가-힣])쉽다(?=[.!?]|$)", r"\1쉽습니다", out)
    out = re.sub(r"([가-힣])어렵다(?=[.!?]|$)", r"\1어렵습니다", out)
    out = re.sub(r"([가-힣])드물다(?=[.!?]|$)", r"\1드뭅니다", out)
    out = re.sub(r"([가-힣])뛰어나다(?=[.!?]|$)", r"\1뛰어납니다", out)
    out = re.sub(r"([가-힣])진다(?=[.!?]|$)", r"\1집니다", out)
    out = re.sub(r"([가-힣])난다(?=[.!?]|$)", r"\1납니다", out)
    out = re.sub(r"([가-힣])는다(?=[.!?]|$)", r"\1습니다", out)

    # 문장 앞 주어가 잘려 "은/는/이/가/을/를/에/의" 등으로 시작하는 경우 자동 복구
    def _fix_dangling_lead(s: str) -> str:
        lead_map = (
            (r"^은\s+", "이 사주는 "),
            (r"^는\s+", "이 사주는 "),
            (r"^이\s+", "이 흐름이 "),
            (r"^가\s+", "이 기운이 "),
            (r"^을\s+", "이 흐름을 "),
            (r"^를\s+", "이 기운을 "),
            (r"^에는\s+", "이 시기에는 "),
            (r"^에서는\s+", "이 흐름에서는 "),
            (r"^에\s+", "이 흐름에 "),
            (r"^의\s+", "이 사주의 "),
            (r"^와\s+", "이 기운과 "),
            (r"^과\s+", "이 기운과 "),
            (r"^로\s+", "이 기운으로 "),
            (r"^으로\s+", "이 기운으로 "),
        )
        for pat, rep in lead_map:
            if re.match(pat, s):
                return re.sub(pat, rep, s, count=1)
        return s

    sents_fixed = [_fix_dangling_lead(s.strip()) for s in re.split(r"(?<=[.!?])\s+", out) if s.strip()]
    out = " ".join(sents_fixed) if sents_fixed else _fix_dangling_lead(out)
    out = re.sub(r"\s{2,}", " ", out).strip()
    return out


def _split_long_korean_sentences(sents: list[str], max_len: int = 65) -> list[str]:
    """10번 규칙: 60~65자를 넘는 긴 문장을 자연스러운 한국어 접속·서술 경계에서 둘로 분리."""
    result: list[str] = []
    # 안전한 문장 분리 패턴 (동사 어간 '들이고/트이고/보이고' 등을 오인하지 않도록 접속 경계만 분리)
    safe_splits = (
        (r"(?<!들)(?<!트)(?<!보)(?<!쓰)(?<!쌓)이며,\s+", "입니다. "),
        (r",\s+하지만\s+", ". 하지만 "),
        (r"\s+하지만\s+", ". 하지만 "),
        (r",\s+그러나\s+", ". 그러나 "),
        (r"\s+그러나\s+", ". 그러나 "),
        (r",\s+다만\s+", ". 다만 "),
        (r"\s+다만\s+", ". 다만 "),
        (r",\s+또한\s+", ". 또한 "),
        (r"\s+또한\s+", ". 또한 "),
        (r",\s+동시에\s+", ". 동시에 "),
        (r"\s+동시에\s+", ". 동시에 "),
        (r",\s+반면\s+", ". 반면 "),
        (r"\s+반면\s+", ". 반면 "),
    )
    for s in sents:
        s = s.strip()
        if not s:
            continue
        if len(s) <= max_len or HEALTH_DISCLAIMER_LINE in s:
            result.append(s)
            continue
        did_split = False
        for pat, rep in safe_splits:
            m = re.search(pat, s)
            if m and 18 <= m.start() <= len(s) - 15:
                parts = re.split(pat, s, maxsplit=1)
                if len(parts) == 2:
                    left = parts[0].rstrip(", ") + rep.split(" ")[0]
                    right = (" ".join(rep.split(" ")[1:]) + " " if len(rep.split(" ")) > 1 else "") + parts[1].strip()
                    result.append(left.strip())
                    result.append(right.strip())
                    did_split = True
                    break
        if not did_split:
            result.append(s)
    return result


def _ensure_coping_ending(sents: list[str]) -> list[str]:
    """4번 규칙: 부정적·주의 문장으로 문단이 끝나지 않도록 대처법 문장 보강."""
    if not sents:
        return sents
    last = sents[-1]
    if any(k in last for k in _NEGATIVE_END_KEYWORDS) and not any(c in last for c in _COPING_CUES):
        sents.append("평소보다 한 템포 여유를 두고 미리 점검하시면 충분히 편안하게 넘길 수 있어요.")
    return sents


def _annotate_first_terms(text: str, explained_terms: set[str]) -> str:
    """6번 규칙: 전문용어가 처음 등장할 때 괄호로 쉬운 설명을 1회만 자동 부착."""
    term_defs = (
        ("대운", "대운(10년 단위로 바뀌는 큰 흐름)"),
        ("세운", "세운(그해의 흐름)"),
        ("오행", "오행(목·화·토·금·수 다섯 가지 기운)"),
    )
    out = text
    for term, expanded in term_defs:
        if term in explained_terms:
            continue
        # 이미 괄호 설명이 붙어 있으면 기록만 하고 통과
        if f"{term}(" in out:
            explained_terms.add(term)
            continue
        if term in out:
            out = out.replace(term, expanded, 1)
            explained_terms.add(term)
    return out


_SECTION_CONCRETE_TIPS: dict[str, str] = {
    "summary": "오늘 일정 중 가장 중요한 일 1가지를 오전 시간대에 먼저 마무리하고, 나머지는 우선순위를 나누어 진행해 보세요.",
    "early_life": "배움과 다양한 경험 속에서 나만의 강점 1~2가지를 선명하게 찾아가는 시기로 삼아 보세요.",
    "middle_life": "쌓아온 실력과 인맥을 바탕으로 대표 성과와 안정적인 자산 기반을 차근차근 구축해 보세요.",
    "late_life": "무리한 확장보다 건강한 생활 리듬과 마음을 나누는 소중한 관계를 편안히 돌보는 데 집중하세요.",
    "personality": "감정이 올라오거나 결정이 흔들릴 때 10분만 산책하거나 메모로 생각을 정리한 뒤 답해 보세요.",
    "wealth": "이번 달 고정 지출과 변동 지출을 5분만 점검하고, 큰 금액의 결정은 하루 이상 숙고한 뒤 확정하세요.",
    "career": "지금 맡은 일에서 나만의 강점이 드러나는 핵심 과제 1가지를 정해 이번 주 대표 결과물로 완성해 보세요.",
    "love": "가까운 사람에게 고마웠던 점 1가지를 오늘 먼저 표현하고, 서운한 일은 미루지 말고 부드럽게 대화를 열어 보세요.",
    "relationships": "중요한 협업이나 약속은 구두로만 넘기지 말고 역할과 일정을 짧게 문자로 공유해 오해를 미리 줄여 보세요.",
    "daeun_flow": "향후 1~2년 안에 이루고 싶은 핵심 목표 1가지를 종이에 적고, 이번 달에 실행할 첫 단계를 바로 시작하세요.",
    "saeun_year": "② 오늘·12개월 월운 탭에서 컨디션이 좋은 달을 미리 표시해 두고, 중요한 계약과 결정은 그 시기에 배치하세요.",
    "health": "오늘 밤 취침 시간을 30분만 앞당기고, 따뜻한 물 한 잔과 가벼운 스트레칭으로 몸의 긴장을 풀어 주세요.",
    "advice": "오늘 책상이나 자주 쓰는 물건에 나에게 맞는 포인트를 더하고, 무리한 일정 1가지를 덜어내는 것부터 시작해 보세요.",
}


def _strip_label_prefix(text: str) -> str:
    """'강점: ...', '올해 컨디션 주의: ...' 같은 앞 라벨을 떼고 핵심 본문만 추출."""
    if ":" in text[:20]:
        return text.split(":", 1)[1].strip()
    return text.strip()


def _is_duplicate_text(candidate: str, seen_texts: list[str]) -> bool:
    """정규화 부분일치 + 단어 집합 유사도(55% 이상)로 본문·bullet·실천팁 간 반복 문장 정밀 차단."""
    core = _strip_label_prefix(candidate)
    norm_c = re.sub(r"[^가-힣A-Za-z0-9]", "", core)
    if len(norm_c) < 6:
        return False
    tokens_c = set(re.findall(r"[가-힣A-Za-z0-9]{2,}", core))
    for prev in seen_texts:
        norm_p = re.sub(r"[^가-힣A-Za-z0-9]", "", prev)
        if not norm_p:
            continue
        # 앞부분 일치 또는 포함 관계
        if norm_c[:28] == norm_p[:28] or (len(norm_c) >= 16 and norm_c in norm_p) or (len(norm_p) >= 16 and norm_p in norm_c):
            return True
        if tokens_c:
            tokens_p = set(re.findall(r"[가-힣A-Za-z0-9]{2,}", prev))
            if tokens_p:
                overlap = len(tokens_c & tokens_p) / min(len(tokens_c), len(tokens_p))
                if overlap >= 0.58:
                    return True
    return False


def _has_broken_orphan_particle(sentence: str) -> bool:
    """한자 탈락 등으로 문장 중간에 주어가 빠진 조사 덩어리('으로 는', '에는 ')가 남았는지 검출."""
    if re.match(r"^(?:은|는|이|가|을|를|에|에서|에는|에서는|의|와|과|로|으로)\s+", sentence):
        return True
    if re.search(r"\s(?:은|는|을|를|에는|에서는)\s+", sentence):
        return True
    return False


_SECTION_FALLBACK_SENTENCES: dict[str, list[str]] = {
    "summary": [
        "타고난 기질의 균형을 잘 이해하고 나만의 페이스를 지킬수록 삶이 한결 편안하게 풀립니다.",
        "강한 기운은 목표 추진에 활용하고, 부족한 기운은 일상 습관으로 보완하면 안정감이 커집니다.",
        "무리하게 속도를 내기보다 나에게 맞는 방향을 꾸준히 이어가는 것이 가장 큰 강점입니다.",
    ],
    "early_life": [
        "초년기는 학업과 주변 환경 속에서 나만의 가치관과 진로 방향이 서서히 잡혀가는 토대의 시기예요.",
        "가정과 학창 시절의 경험이 이후 선택의 기준이 되므로 기본기를 차분히 다질수록 큰 자산이 됩니다.",
        "빠른 결과보다 폭넓은 배움과 건강한 생활 습관을 익혀 두면 중년기의 도약이 훨씬 수월해집니다.",
    ],
    "middle_life": [
        "중년기는 그동안 쌓아온 역량을 사회적 성과와 안정적인 재정 기반으로 연결하는 핵심 도약기예요.",
        "일과 가정의 균형을 맞추면서 나만의 전문 영역을 분명히 세울수록 주변의 신뢰와 기회가 커집니다.",
        "흐름이 바뀌는 전환점마다 무리한 확장보다 실속을 챙기는 기준을 지키면 안정적으로 성장할 수 있어요.",
    ],
    "late_life": [
        "말년기는 그동안 이룬 성과를 차분히 누리며 건강한 컨디션과 마음의 여유를 지키는 안정기예요.",
        "가까운 가족·후배들과 따뜻한 지혜를 나누되, 나만의 소소한 취미와 규칙적인 생활 리듬을 챙기면 더욱 편안해집니다.",
        "무리한 부담을 내려놓고 건강 관리와 안정적인 자산 유지에 집중하면 품격 있는 결실을 누릴 수 있어요.",
    ],
    "personality": [
        "겉으로 보이는 차분한 인상 속에 자신만의 분명한 기준과 깊은 생각을 품고 있는 편이에요.",
        "익숙한 환경에서는 안정적인 집중력을 발휘하며, 신뢰가 쌓인 사람에게는 따뜻한 진심을 보입니다.",
        "마음이 복잡해질 때는 혼자 생각을 끌어안기보다 짧은 메모나 산책으로 감정을 환기하면 금세 중심이 돌아옵니다.",
    ],
    "wealth": [
        "한 번에 큰 수익을 노리기보다 실력과 신용을 바탕으로 안정적인 현금흐름을 쌓아갈 때 재물이 단단하게 모입니다.",
        "감정이나 주변 권유에 따라 즉흥적으로 지출·투자하기보다 사전에 기준을 세워두면 재정 누수를 크게 줄일 수 있어요.",
        "고정 지출을 정기적으로 점검하고 비상자금을 먼저 분리해 두면 어떤 시기에도 여유롭게 기회를 잡을 수 있습니다.",
    ],
    "career": [
        "단순 반복 업무보다 나만의 전문성과 판단력이 드러나는 영역에서 성취감과 인정을 크게 얻는 편이에요.",
        "초반에는 기본기를 차분히 다지고, 경력이 쌓일수록 대표 포트폴리오나 자격으로 자신만의 무기를 선명하게 만들면 유리합니다.",
        "협업할 때는 역할과 결과 기준을 미리 명확히 합의해 두면 불필요한 소모 없이 실력을 온전히 발휘할 수 있어요.",
    ],
    "love": [
        "가까운 관계일수록 겉치레보다 진심 어린 신뢰와 꾸준한 배려에서 깊은 안정감을 느끼는 편이에요.",
        "서로의 생활 리듬과 개인 시간을 존중하면서도 중요한 감정은 미루지 않고 부드럽게 나누면 관계가 훨씬 단단해집니다.",
        "오해가 생겼을 때는 결론을 서둘러 내리기보다 상대의 입장을 한 번 더 물어봐 주면 따뜻하게 풀립니다.",
    ],
    "relationships": [
        "넓고 얕은 인맥보다 서로의 신뢰와 약속을 지키는 소수의 든든한 파트너와 함께할 때 큰 시너지가 납니다.",
        "상대의 장점을 먼저 인정하고 부드럽게 소통하면 예상치 못한 순간에 결정적인 도움을 주는 귀인이 자연스럽게 붙습니다.",
        "갈등을 예방하려면 애매한 구두 약속을 줄이고 서로의 경계와 역할을 편안하게 조율해 두는 것이 가장 좋습니다.",
    ],
    "daeun_flow": [
        "10년 단위로 바뀌는 큰 흐름 안에서는 앞 5년의 대외적 변화와 뒤 5년의 현실적 정착을 나누어 전략을 세우는 것이 유리합니다.",
        "흐름이 열릴 때는 자신 있게 도전하고, 숨을 고르는 구간에는 실력과 기반을 다지면 다음 도약이 훨씬 커집니다.",
        "지금 시기의 핵심 과제를 1~2가지로 좁혀 꾸준히 이어가면 10년 전체의 완성도가 눈에 띄게 높아집니다.",
    ],
    "saeun_year": [
        "올해는 무리하게 여러 일을 동시에 벌이기보다 우선순위가 높은 핵심 목표에 에너지를 모을수록 성과가 선명해집니다.",
        "컨디션과 운기가 좋은 달에 중요한 계약이나 결정을 배치하고, 변수가 많은 시기에는 점검과 휴식을 우선해 보세요.",
        "작은 약속과 일정을 차분히 지켜나가면 하반기로 갈수록 안정적인 결실을 거두기 좋습니다.",
    ],
    "health": [
        "타고난 체질의 균형을 지키려면 과로가 쌓이기 전에 수면 시간과 식사 리듬을 일정하게 유지하는 것이 가장 중요합니다.",
        "계절이 바뀔 때는 체온 관리와 가벼운 유산소 운동으로 순환을 도와주면 피로 회복 속도가 훨씬 빨라집니다.",
    ],
    "advice": [
        "큰 변화를 한 번에 시도하기보다 매일 반복하는 공간·색상·수면 습관부터 가볍게 정돈하면 흐름이 자연스럽게 살아납니다.",
        "나에게 맞는 리듬을 지키며 무리한 일정을 하나씩 덜어낼수록 판단력과 컨디션이 동시에 좋아집니다.",
        "오늘 바로 실천할 수 있는 작은 습관 한 가지를 골라 일주일만 꾸준히 이어가 보세요.",
    ],
}


_TEXTBOOK_RANK_SENT_RE = re.compile(
    r"(1급|2급|3급|준최강|간지군|고근\s*가산점|\d+\+\d+=\d+점)"
)
_SEASON_MONTH_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"인[·,\s]?묘[·,\s]?진월"), "봄철(음력 1,2,3월, 양력 2월 초~5월 초)"),
    (re.compile(r"사[·,\s]?오[·,\s]?미월"), "여름철(음력 4,5,6월, 양력 5월 중순~8월)"),
    (re.compile(r"신[·,\s]?유[·,\s]?술월"), "가을철(음력 7,8,9월, 양력 8월 초~11월 초)"),
    (re.compile(r"해[·,\s]?자[·,\s]?축월"), "겨울철(음력 10,11,12월, 양력 11월 초~2월 초)"),
]
_PLAIN_TERM_REPLACEMENTS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"자좌\s*통근"), "태어난 날의 뿌리(버티는 힘)"),
    (re.compile(r"앉은\s*자리\s*지지"), "태어난 날의 자리"),
    (re.compile(r"자좌"), "태어난 날의 자리"),
    (re.compile(r"통근(?!\s*\()"), "뿌리(버티는 힘)"),
    (re.compile(r"생조"), "밀어주는 힘"),
    (re.compile(r"동류\s*기운"), "같은 편 기운"),
    (re.compile(r"신강(?!\s*\()"), "기운이 강한 편"),
    (re.compile(r"신약(?!\s*\()"), "기운이 약한 편"),
    (re.compile(r"용신(?!\s*\()"), "도움이 되는 기운"),
    (re.compile(r"기신(?!\s*\()"), "부담이 되는 기운"),
    (re.compile(r"격국(?!\s*\()"), "사주의 큰 틀(유형)"),
    (re.compile(r"월령|월지"), "태어난 달의 기운"),
    (re.compile(r"조후(?!\s*\()"), "계절의 덥고 추움 균형"),
    (re.compile(r"중화지도|중화(?!\s*\()"), "균형을 맞추는 것"),
    (re.compile(r"투출"), "겉으로 드러나는 기운"),
    (re.compile(r"지장간"), "속에 숨어 있는 기운"),
    (re.compile(r"고근"), "깊은 뿌리"),
    (re.compile(r"간지군"), "기운 유형"),
    (re.compile(r"쇠\(결단\)"), "금(결단)"),
    (re.compile(r"정동방"), "동쪽 방위"),
    (re.compile(r"정서방"), "서쪽 방위"),
    (re.compile(r"정남방"), "남쪽 방위"),
    (re.compile(r"정북방"), "북쪽 방위"),
    (re.compile(r"(지세지형|삼형살|자형살|무은지형|무례지형)"), "서로 강하게 부딪히는 기운"),
    (re.compile(r"해\([가-힣]{2}\)"), "은근히 방해하는 관계"),
    (re.compile(r"파\([가-힣]{2}\)"), "어긋나는 관계"),
    (re.compile(r"충\([가-힣]{2}\)"), "정면으로 부딪히는 관계"),
    (re.compile(r"합\([가-힣]{2}\)"), "서로 묶이고 끌리는 관계"),
    (re.compile(r"형\([가-힣]{2}\)"), "서로 깎고 압박하는 관계"),
]


def _sipsung_yukchin_map(gender: str = "") -> dict[str, str]:
    """성별(남/여/미입력)에 맞춘 십성 → 육친 실생활 병기 표 (PLAIN-LANGUAGE-SPEC.md 4절)."""
    g = (gender or "").strip()
    is_male = g.startswith("남")
    is_female = g.startswith("여")
    return {
        "비견": "비견(형제·친구·동료)",
        "겁재": "겁재(경쟁자·동업자)",
        "식신": "식신(먹고사는 재능·표현력·자녀)" if is_female else "식신(먹고사는 재능·표현력)",
        "상관": "상관(말·재능·자녀)" if is_female else "상관(말·재능·표현력)",
        "편재": "편재(돈·사업·투자·아버지·이성)" if is_male else ("편재(돈·사업·투자)" if is_female else "편재(돈·사업·투자·배우자·이성)"),
        "정재": "정재(월급·저축·안정 수입·아내)" if is_male else ("정재(월급·저축·안정 수입)" if is_female else "정재(월급·저축·안정 수입·배우자)"),
        "편관": "편관(압박·책임·상사·이성)" if is_female else ("편관(압박·책임·상사)" if is_male else "편관(압박·책임·상사·배우자·이성)"),
        "정관": "정관(직장·상사·명예·남편)" if is_female else ("정관(직장·상사·명예)" if is_male else "정관(직장·상사·명예·배우자)"),
        "편인": "편인(어머니·후원자·공부)",
        "정인": "정인(어머니·자격증·문서·보호)",
    }


def _plain_language_rewrite(text: str, gender: str = "") -> str:
    """PLAIN-LANGUAGE-SPEC.md 2~4절 규칙: 등급 나열 제거, 월지→계절 병기, 전문용어 쉬운 말, 십성→육친 병기."""
    if not text:
        return ""
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    kept: list[str] = []
    for s in sents:
        if _TEXTBOOK_RANK_SENT_RE.search(s):
            continue
        kept.append(s)
    out = " ".join(kept)
    for pat, repl in _SEASON_MONTH_PATTERNS:
        out = pat.sub(repl, out)
    for pat, repl in _PLAIN_TERM_REPLACEMENTS:
        out = pat.sub(repl, out)
    # 십성 단독 표기 → 육친 실생활 병기 (이미 괄호가 붙어 있으면 중복 병기 방지)
    yc_map = _sipsung_yukchin_map(gender)
    for ss, annotated in yc_map.items():
        out = re.sub(rf"{ss}(?!\s*\()", annotated, out)
    # 단독 "N점" 표기 시 만점 대비 명시 (이미 '만점'이 문장에 있으면 유지)
    def _ensure_max_score(m: re.Match[str]) -> str:
        num = int(m.group(1))
        base = 30 if (num <= 30 and "뿌리" in out) else 100
        return f"{base}점 만점에 {num}점"
    if "만점" not in out:
        out = re.sub(r"(?<!\d)(\d{1,3})점(?!\s*만점)", _ensure_max_score, out)
    return re.sub(r"\s{2,}", " ", out).strip()


def _postprocess_sections(
    sections: list[dict[str, Any]],
    is_modern: bool = True,
    gender: str = "",
) -> None:
    """tone-softening-rules.md 1~10번 + PLAIN-LANGUAGE-SPEC.md + 성별 필터 + 최소 3문장 보장을 일괄 적용."""
    seen_texts: list[str] = []
    explained_terms: set[str] = set()

    for sec in sections:
        sec_id = sec.get("id", "")
        if not sec.get("plain_basis"):
            sec["plain_basis"] = _PLAIN_BASIS_MAP.get(sec_id, ["명리 분석 기준"])
        hl_txt = _filter_gender_sentences(sec.get("headline", ""), gender)
        if is_modern:
            hl_txt = _plain_language_rewrite(hl_txt, gender)
        sec["headline"] = _polish_tone_text(hl_txt)

        # 1·2·3·5·8·9번 정제 + 성별 문장 필터 + PLAIN-LANGUAGE-SPEC 변환 + 전문용어 첫 등장 설명
        raw_content = _filter_gender_sentences(sec.get("content", ""), gender)
        if is_modern:
            raw_content = _plain_language_rewrite(raw_content, gender)
        raw_content = _polish_tone_text(raw_content)
        # 연속 중복 구문 축약 (예: "쉬고 싶어지는 흐름·쉬고 싶어지는 흐름")
        raw_content = re.sub(r"([가-힣\s]{4,20})[·,]\s*\1", r"\1", raw_content)
        if is_modern:
            raw_content = _annotate_first_terms(raw_content, explained_terms)

        # 7번: 섹션 간·내부 중복 문장 제거 + 주어 탈락 파손 문장 필터링
        sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", raw_content) if s.strip()]
        dedup_sents: list[str] = []
        for s in sents:
            if is_modern and _has_broken_orphan_particle(s):
                continue
            if not _is_duplicate_text(s, seen_texts):
                seen_texts.append(_strip_label_prefix(s))
                dedup_sents.append(s)

        # 10번 + P0 #3/#5: 65자 초과 분리 + 섹션별 최소 3문장 보장(건강은 2문장 + 고지 = 3문장)
        if is_modern:
            dedup_sents = _split_long_korean_sentences(dedup_sents, max_len=65)
            fb_pool = _SECTION_FALLBACK_SENTENCES.get(sec_id, [])
            min_body = 2 if sec_id == "health" else 3
            for fb in fb_pool:
                if len(dedup_sents) >= min_body:
                    break
                if not _is_duplicate_text(fb, seen_texts):
                    seen_texts.append(fb)
                    dedup_sents.append(fb)

            # 5번: 건강 섹션 마지막 고지 문장 확보 / 총평·초중말년·자식운·6대 핵심 분야는 유료급 다문단 심층 서술 허용
            deep_domain_ids = {"early_life", "middle_life", "late_life", "wealth", "career", "love", "children", "relationships", "advice"}
            if sec_id == "health":
                dedup_sents = [s for s in dedup_sents if HEALTH_DISCLAIMER_LINE not in s]
                dedup_sents = dedup_sents[:8]
                dedup_sents.append(HEALTH_DISCLAIMER_LINE)
            elif sec_id == "summary":
                dedup_sents = dedup_sents[:14]
            elif sec_id in deep_domain_ids:
                dedup_sents = dedup_sents[:15]
                if dedup_sents:
                    last = dedup_sents[-1]
                    if any(k in last for k in _NEGATIVE_END_KEYWORDS) and not any(c in last for c in _COPING_CUES):
                        if len(dedup_sents) >= 15:
                            dedup_sents = dedup_sents[:14]
                        dedup_sents = _ensure_coping_ending(dedup_sents)
            else:
                dedup_sents = dedup_sents[:7]
                if dedup_sents:
                    last = dedup_sents[-1]
                    if any(k in last for k in _NEGATIVE_END_KEYWORDS) and not any(c in last for c in _COPING_CUES):
                        if len(dedup_sents) >= 7:
                            dedup_sents = dedup_sents[:6]
                        dedup_sents = _ensure_coping_ending(dedup_sents)
        if sec_id in ("summary", "early_life", "middle_life", "late_life", "wealth", "career", "love", "children", "relationships", "health", "advice") and len(dedup_sents) >= 5:
            # 총평 및 6대 심층 분야는 3문장씩 자연스럽게 문단을 나눠 유료 감정서 가독성 확보
            grouped_p = [
                " ".join(dedup_sents[i : i + 3])
                for i in range(0, len(dedup_sents), 3)
            ]
            sec["content"] = "\n\n".join(grouped_p)
        else:
            sec["content"] = " ".join(dedup_sents)

        # 7번: bullet은 본문 복사 금지 + 성별 필터 + 쉬운 말 변환 + 짧고 중복 없는 핵심만
        new_hl: list[str] = []
        for h in sec.get("highlights", []):
            h_clean = _filter_gender_sentences(h, gender)
            if is_modern:
                h_clean = _plain_language_rewrite(h_clean, gender)
            hp = _polish_tone_text(h_clean)
            if not hp or (is_modern and _has_broken_orphan_particle(_strip_label_prefix(hp))):
                continue
            if _is_duplicate_text(hp, seen_texts):
                continue
            seen_texts.append(_strip_label_prefix(hp))
            new_hl.append(hp)
        sec["highlights"] = new_hl[:3]

        # 7번 + 구체 행동 팁: bullet/본문과 겹치면 섹션별 맞춤 구체 행동으로 교체
        tip_clean = _filter_gender_sentences(sec.get("action_tip", ""), gender)
        if is_modern:
            tip_clean = _plain_language_rewrite(tip_clean, gender)
        tip = _polish_tone_text(tip_clean)
        if not tip or _is_duplicate_text(tip, seen_texts) or (is_modern and _has_broken_orphan_particle(tip)):
            tip = _SECTION_CONCRETE_TIPS.get(sec_id, "오늘 일정에서 가장 중요한 한 가지를 정해 집중해 보세요.")
        seen_texts.append(_strip_label_prefix(tip))
        sec["action_tip"] = tip


def _format_cards_compact(cards: list[dict[str, Any]]) -> str:
    """1~18권 매칭 지식 카드를 핵심 위주 1줄 압축 포맷으로 변환해 Gemini 응답 속도·안정성 확보."""
    trimmed = cards[:45]
    lines = [f"[매칭 사주 지식 카드 핵심 {len(trimmed)}장 (전체 {len(cards)}장 중 1~18권 균형 선별)]"]
    for i, c in enumerate(trimmed, 1):
        tk = c.get("target_key", "")
        cond = c.get("condition", "없음")
        core = str(c.get("core_meaning", "")).replace("\n", " ").strip()[:95]
        adv = str(c.get("modern_advice", "")).replace("\n", " ").strip()[:60]
        cond_tag = f"({cond})" if cond and cond != "없음" else ""
        lines.append(f"{i}. [{tk}{cond_tag}] {core} / 조언: {adv}")
    return "\n".join(lines)


def _generate_gemini_interpretation(
    saju_data: dict[str, Any],
    cards: list[dict[str, Any]],
    api_key: str,
    tone: str = "modern",
) -> dict[str, Any]:
    """Gemini API로 프리미엄 대시보드 + 고사양/저사양 매뉴얼 + Citation 근거 + 13개 심층 섹션 생성."""
    timing = _find_current_daeun_and_saeun(saju_data)
    compact_saju = _compact_saju_summary(saju_data)
    life_stages = _group_daeun_by_life_stage(saju_data, int(timing.get("korean_age") or 30))
    compact_saju["시기별_대운_구간"] = {
        k: {
            "시기": v["label"],
            "현재_시기_여부": v["is_current"],
            "지난_시기_여부": v["is_past"],
            "대운_목록": [
                {
                    "나이": p.get("age_range"),
                    "간지": f"{p.get('ganji', '')}({p.get('gan_kr', '')}{p.get('ji_kr', '')})",
                    "십성": p.get("sipsung", ""),
                    "오행": f"{(p.get('oh') or {}).get('gan', {}).get('element', '')}/{(p.get('oh') or {}).get('ji', {}).get('element', '')}",
                }
                for p in v["pillars"]
            ],
        }
        for k, v in life_stages.items()
    }
    cards_text = _format_cards_compact(cards)
    matched_cases = KB.match_case_studies(extract_keys_from_saju(saju_data), limit=2)
    cases_text = format_case_studies_for_prompt(matched_cases)

    if tone == "expert":
        tone_instruction = (
            "풀이 톤은 [정통 명리 전문가 모드]로 작성하십시오. "
            "천간·지지·지장간 사령·통근·투출·합충파형해·십성 상호작용 등 명리학적 원리와 구조를 명확히 짚어주며, "
            "매칭된 지식 카드의 핵심 명리 규칙을 논리적으로 연결해 해설하십시오."
        )
    else:
        tone_instruction = (
            "풀이 톤은 [쉬운 현대 라이프 코칭 모드]로 작성하세요. "
            "본문(content)·제목(headline)·하이라이트(highlights)·실천팁(action_tip)에서는 "
            "괄호 한자나 사주 전문용어(예: 인오 반합, 일지, 시지, 午卯破, 겁재·비견, 천주귀인, 양차살, 건록 등)를 직접 쓰지 말고, "
            "반드시 일반인이 단번에 이해할 수 있는 자연스러운 일상 한국어 의미로 풀어서 서술하세요. "
            "(예: '천주귀인' → '먹을 복과 실질적 도움을 주는 귀인', '시지 파·양차살' → '자식이나 아랫사람과의 관계에서 사소한 오해와 입장 차이로 균열이 생길 수 있는 흐름'). "
            "명리학 원문 용어는 오직 각 섹션의 basis 배열(근거 배지)에만 표기하세요.\n"
            "[쉬운 말 전환 필수 규칙 (PLAIN-LANGUAGE-SPEC)]\n"
            "- 지식 카드의 원문(core_meaning) 이론 설명을 본문에 그대로 옮기지 말고 반드시 생활 언어로 바꿔 쓰세요.\n"
            "- 금지어(본문): 간지군, 고근, 자좌, 통근(단독), 생조, 투출, 지장간, 1급/2급/3급 등급 나열, 사·오·미월 같은 월지 나열, 해(인사)/충(인신) 같은 지지 조합 표기.\n"
            "- 점수를 언급할 때는 다른 간지 등급을 나열하지 말고 '30점 만점에 26점'처럼 본인 점수만 만점 대비 한 줄로 쓰세요.\n"
            "- 계절/월지는 '여름철(음력 4,5,6월, 양력 5월 중순~8월)'처럼 계절+음력+양력 기간을 병기하세요.\n"
            "- 십성을 쓸 때는 반드시 '편인(어머니·후원자·공부)', '정관(직장·상사·명예)'처럼 실생활 육친을 괄호로 병기하세요.\n\n"
            f"{TONE_SOFTENING_RULES_BLOCK}"
        )

    concrete_readings = _build_concrete_life_readings(saju_data, timing, str(saju_data.get("input", {}).get("gender", "남")))
    concrete_block = ""
    if concrete_readings:
        concrete_block = "\n[실전 현실 감명 핵심 단서 — 반드시 해당 섹션에 구체적 현실 사건·육친 인연으로 녹여낼 것]\n" + "\n".join(
            f"- {k}: {v}" for k, v in concrete_readings.items()
        )

    system_prompt = (
        "당신은 정통 자평명리학 기반의 프리미엄 사주 컨설턴트입니다. "
        "제공된 만세력 데이터(원국·오행·오행장기/한열체질·합충파형해·시기별_대운_구간·현재 대운·올해 세운)와 사주 지식 카드를 깊이 있게 종합하여, "
        "유료 프리미엄 리포트 수준의 입체적인 13개 섹션 풀이를 작성하세요. "
        "추상적이고 두루뭉술한 덕담만 늘어놓지 말고, 원국에서 드러나는 부모(부친·모친) 인연의 강약, 재물 누수·동업·보증 주의, "
        "배우자·연애 굴곡, 대운·세운 충극으로 인한 과거·현재·미래의 큰 고비(이별·환경 급변·수술·사고·건강 저하 등)처럼 "
        "실제 사주 상담에서 짚어주는 구체적인 현실 사건과 과거사 패턴을 부드럽지만 분명한 어조로 담아내세요. "
        "② 초년운(0~30세)·③ 중년운(30~60세)·④ 말년운(60세 이후) 섹션은 반드시 제공된 `시기별_대운_구간`의 나이·간지·십성 데이터만 사용해 작성하고 임의로 나이·간지를 지어내지 마세요. "
        "현재_시기_여부가 true인 시기에는 '지금 이 시기'를 명시하고, 지난_시기_여부가 true인 시기에는 미래 조언 대신 '이 시기에 만들어진 패턴/자산' 관점으로 서술하세요. "
        "특히 대운(⑩)·세운(⑪)·건강 체질(⑫) 섹션에서는 오행-오장(간·심·위·폐·신) 과다/부족, 출생 계절·시간대 한열 체질, "
        "현재 대운의 상·하반기 7:3 배분 원리(앞 5년 천간 70%·지지 30% vs 뒤 5년 천간 30%·지지 70%, 현재 몇 년 차인지 명시), "
        "그리고 현재 대운·올해 세운 오행이 체질·장기 균형에 미치는 조후 영향을 반드시 종합 판단해 반영하세요. "
        f"{tone_instruction}\n"
        "근거 없는 미신·공포 조장(단정 예언)은 피하되, 구조적 취약점과 고비 시기는 솔직하고 현실적으로 짚어주고 반드시 지정된 JSON 스키마로만 응답하세요."
    )
    user_prompt = f"""아래 만세력 데이터와 매칭된 지식 카드를 바탕으로 프리미엄 사주 리포트를 작성해 주세요.

[만세력 데이터]
{json.dumps(compact_saju, ensure_ascii=False, indent=2)}
{concrete_block}

{cards_text}

{cases_text}

[출력 JSON 스키마]
{{
  "persona": {{
    "title": "사주를 상징하는 인상적인 1줄 페르소나 타이틀 (20자 내외)",
    "subtitle": "원국의 핵심 특징을 담은 부제 (45자 내외)",
    "keywords": ["핵심키워드1", "핵심키워드2", "핵심키워드3", "핵심키워드4", "핵심키워드5"]
  }},
  "power_modes": {{
    "high_spec": {{
      "title": "나의 고사양 모드 (최고의 성과가 날 때)",
      "trigger": "강점이 극대화되는 환경·조건 (1문장)",
      "traits": ["고사양 발현 특징 1", "고사양 발현 특징 2", "고사양 발현 특징 3"]
    }},
    "low_spec": {{
      "title": "나의 저사양 모드 (에너지가 방전될 때)",
      "trigger": "스트레스·실수가 터지는 함정 조건 (1문장)",
      "traits": ["저사양 경고 신호 1", "저사양 경고 신호 2", "즉시 리셋 해법"]
    }}
  }},
  "scores": [
    {{"label": "성격·추진력", "score": 85, "comment": "15~25자 핵심 근거"}},
    {{"label": "재물·자산", "score": 78, "comment": "15~25자 핵심 근거"}},
    {{"label": "직업·성취", "score": 88, "comment": "15~25자 핵심 근거"}},
    {{"label": "연애·배우자", "score": 74, "comment": "15~25자 핵심 근거"}},
    {{"label": "대인·귀인", "score": 80, "comment": "15~25자 핵심 근거"}},
    {{"label": "건강·컨디션", "score": 72, "comment": "15~25자 핵심 근거"}}
  ],
  "lucky_profile": {{
    "color": "부족/용신 오행을 보완하는 추천 색상과 이유 (간결히)",
    "space": "운기를 살리는 추천 환경/활동 공간",
    "habit": "사주 균형을 맞추는 핵심 개운 습관",
    "avoid": "반드시 경계해야 할 습관/선택 패턴"
  }},
  "sections": [
    {{"id": "summary", "group": "core", "number": "①", "title": "사주 총평 & 원국 핵심 구조", "headline": "한 줄 핵심 요약", "basis": ["근거1(예: 일주/오행)", "근거2(예: 합충/통근)"], "content": "3~4문장 깊이 있는 해석", "highlights": ["핵심1", "핵심2", "핵심3"], "action_tip": "구체적 1줄 실행 팁"}},
    {{"id": "early_life", "group": "life_stage", "number": "②", "title": "초년운 (0~30세) · 성장과 진로의 토대", "headline": "한 줄 핵심 요약", "basis": ["초년 대운 간지·나이"], "content": "제공된 시기별_대운_구간.early 대운 나이·간지 순서대로 학업·성장·진로 흐름 3~4문장", "highlights": ["강점", "주의", "핵심과제"], "action_tip": "지난 시기면 회고 패턴, 현재/미래면 구체 행동 1줄"}},
    {{"id": "middle_life", "group": "life_stage", "number": "③", "title": "중년운 (30~60세) · 사회적 성취와 확장", "headline": "한 줄 핵심 요약", "basis": ["중년 대운 간지·나이"], "content": "제공된 시기별_대운_구간.middle 대운 나이·간지 순서대로 직업·재물·전환점 3~4문장", "highlights": ["강점", "주의", "핵심과제"], "action_tip": "지난 시기면 회고 패턴, 현재/미래면 구체 행동 1줄"}},
    {{"id": "late_life", "group": "life_stage", "number": "④", "title": "말년운 (60세 이후) · 안정과 삶의 결실", "headline": "한 줄 핵심 요약", "basis": ["말년 대운 간지·나이"], "content": "제공된 시기별_대운_구간.late 대운 나이·간지 순서대로 건강 관리·안정·인간관계 3~4문장(단정 예언 금지)", "highlights": ["강점", "주의", "핵심과제"], "action_tip": "구체적 1줄 실행 팁"}},
    {{"id": "personality", "group": "core", "number": "⑤", "title": "타고난 기질과 내면 심리", "headline": "한 줄 핵심 요약", "basis": ["근거1", "근거2"], "content": "겉성격·속마음·스트레스 패턴 3~4문장", "highlights": ["강점1", "강점2", "주의1"], "action_tip": "구체적 1줄 실행 팁"}},
    {{"id": "wealth", "group": "career", "number": "⑥", "title": "재물운과 자산 관리 전략", "headline": "한 줄 핵심 요약", "basis": ["근거1", "근거2"], "content": "수입 구조·재물 누수·투자 성향 3~4문장", "highlights": ["재물강점", "주의포인트", "추천전략"], "action_tip": "구체적 1줄 실행 팁"}},
    {{"id": "career", "group": "career", "number": "⑦", "title": "직업 적성과 사회적 성공 공식", "headline": "한 줄 핵심 요약", "basis": ["근거1", "근거2"], "content": "추천 직무 TOP3·조직형 vs 독립형 3~4문장", "highlights": ["추천직무1", "추천직무2", "성공열쇠"], "action_tip": "구체적 1줄 실행 팁"}},
    {{"id": "love", "group": "relation", "number": "⑧", "title": "연애 스타일과 배우자·결혼운", "headline": "한 줄 핵심 요약", "basis": ["근거1", "근거2"], "content": "연애 패턴·어울리는 파트너·유지법 3~4문장", "highlights": ["연애강점", "이상적파트너", "관계주의점"], "action_tip": "구체적 1줄 실행 팁"}},
    {{"id": "relationships", "group": "relation", "number": "⑨", "title": "대인관계·귀인운과 갈등 포인트", "headline": "한 줄 핵심 요약", "basis": ["근거1", "근거2"], "content": "귀인 유형·협업 스타일·갈등 예방 3~4문장", "highlights": ["귀인유형", "협업강점", "갈등주의"], "action_tip": "구체적 1줄 실행 팁"}},
    {{"id": "daeun_flow", "group": "timing", "number": "⑩", "title": "현재 대운(10년) 상·하반기 흐름과 인생 전환기", "headline": "한 줄 핵심 요약", "basis": ["현재대운간지·상하반기단계", "천간/지지십성작용"], "content": "현재 대운 상반기/하반기 7:3 배분 및 전략 3~4문장", "highlights": ["상반기포인트", "하반기포인트", "현재시점핵심전략"], "action_tip": "구체적 1줄 실행 팁"}},
    {{"id": "saeun_year", "group": "timing", "number": "⑪", "title": "올해({timing['current_year']}년) 세운과 상·하반기 전략", "headline": "한 줄 핵심 요약", "basis": ["올해세운간지", "십성작용"], "content": "올해 세운 작용·상하반기 행동 포커스 3~4문장", "highlights": ["올해핵심키워드", "상반기포커스", "하반기포커스"], "action_tip": "구체적 1줄 실행 팁"}},
    {{"id": "health", "group": "health", "number": "⑫", "title": "건강 체질과 컨디션 관리", "headline": "한 줄 핵심 요약", "basis": ["오행과다/부족", "합충근거"], "content": "오행 기반 체질·취약 부위·회복 루틴 3~4문장", "highlights": ["체질특징", "취약포인트", "추천루틴"], "action_tip": "구체적 1줄 실행 팁"}},
    {{"id": "advice", "group": "health", "number": "⑬", "title": "맞춤형 개운 액션 플랜", "headline": "한 줄 핵심 요약", "basis": ["핵심용신/보완오행"], "content": "직장·재무·관계 개운 전략 3~4문장", "highlights": ["액션1(직장)", "액션2(재무)", "액션3(관계)"], "action_tip": "오늘 당장 시작할 1가지 행동"}}
  ]
}}
"""

    raw_text, used_model = _call_gemini(system_prompt, user_prompt, api_key, json_mode=True, temperature=0.75)
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    parsed = json.loads(cleaned)
    sections = parsed.get("sections", [])
    if len(sections) < 10:
        raise ValueError("Gemini 응답 섹션 수가 부족합니다.")

    # Gemini 응답에도 tone-softening-rules.md (10대 규칙) + 성별 필터 후처리 보장
    is_modern = (tone != "expert")
    gender_val = saju_data.get("input", {}).get("gender", "")
    _postprocess_sections(sections, is_modern=is_modern, gender=gender_val)

    persona = parsed.get("persona", {})
    if is_modern and isinstance(persona, dict):
        persona["title"] = _polish_tone_text(persona.get("title", ""))
        persona["subtitle"] = _polish_tone_text(persona.get("subtitle", ""))

    scores = parsed.get("scores", [])
    if isinstance(scores, list):
        for sc in scores:
            if isinstance(sc, dict):
                sc["comment"] = _polish_tone_text(sc.get("comment", ""))
                if int(sc.get("score", 80) or 80) < 75 and not sc.get("boost_tip"):
                    sc["boost_tip"] = "무리하게 서두르기보다 작은 루틴부터 차근차근 쌓아가면 흐름이 안정적으로 올라옵니다."

    lucky_profile = parsed.get("lucky_profile", {})
    if is_modern and isinstance(lucky_profile, dict):
        for k in ("color", "space", "habit", "avoid"):
            if lucky_profile.get(k):
                lucky_profile[k] = _polish_tone_text(lucky_profile[k])

    closing_tips = [s.get("action_tip", "") for s in sections if s.get("id") in ("saeun_year", "wealth", "health") and s.get("action_tip")]
    closing_summary = parsed.get("closing_summary") or {
        "title": f"{timing['current_year']}년 핵심 조언 3가지",
        "tips": closing_tips[:3],
    }

    gemini_out = {
        "mode": "gemini",
        "tone": tone,
        "model": used_model,
        "notice": None,
        "matched_card_count": len(cards),
        "matched_cards": [
            {
                "id": c.get("id"),
                "category": c.get("category"),
                "target_key": c.get("target_key"),
                "condition": c.get("condition"),
            }
            for c in cards
        ],
        "persona": persona,
        "power_modes": parsed.get("power_modes", {}),
        "scores": scores,
        "lucky_profile": lucky_profile,
        "resolution_forecast": _build_resolution_forecast(saju_data, timing),
        "life_events": _build_life_events_facts(saju_data, timing, gender_val),
        "basic_reading": _build_traditional_basic_reading(saju_data, cards, timing, gender_val),
        "timing": timing,
        "sections": sections,
        "closing_summary": closing_summary,
    }
    _apply_report_wide_gender_filter(gemini_out, gender_val)
    return gemini_out


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.get("/", response_class=HTMLResponse)
async def serve_index() -> HTMLResponse:
    """메인 SPA HTML 페이지 제공."""
    if not INDEX_HTML_PATH.exists():
        raise HTTPException(status_code=500, detail="index.html 파일을 찾을 수 없습니다.")
    return HTMLResponse(content=INDEX_HTML_PATH.read_text(encoding="utf-8"))


@app.get("/app.js", response_class=PlainTextResponse)
async def serve_app_js() -> PlainTextResponse:
    """프론트엔드 로직 스크립트 제공."""
    js_path = APP_DIR / "app.js"
    if not js_path.exists():
        raise HTTPException(status_code=404, detail="app.js 파일을 찾을 수 없습니다.")
    return PlainTextResponse(content=js_path.read_text(encoding="utf-8"), media_type="application/javascript")


@app.get("/api/health")
async def health_check() -> dict[str, Any]:
    return {
        "status": "ok",
        "gemini_configured": bool(_get_gemini_api_key()),
        "knowledge_cards": len(KB.cards),
        "loaded_books": KB.loaded_books,
        "case_studies": len(KB.case_studies),
    }


@app.get("/api/cities")
async def api_list_cities() -> dict[str, Any]:
    """전국 162개 시군구 경도 목록(진태양시 보정용) 반환."""
    from python_src.korea_longitude import KOREA_CITY_LONGITUDE
    return {
        "count": len(KOREA_CITY_LONGITUDE),
        "cities": [
            {"name": name, "longitude": lon, "offset_min": round((lon - 135.0) * 4.0)}
            for name, lon in KOREA_CITY_LONGITUDE.items()
        ],
    }


@app.post("/api/manseryeok")
@app.post("/api/saju")
async def api_calculate_manseryeok(req: SajuRequest) -> dict[str, Any]:
    """1단계: 생년월일시와 성별을 받아 전통 만세력 JSON을 즉시 반환."""
    is_lunar = req.calendar_type in ("lunar", "lunar_leap")
    is_leap_month = req.calendar_type == "lunar_leap"

    if not is_lunar:
        try:
            datetime.date(req.year, req.month, req.day)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=f"유효하지 않은 양력 날짜입니다: {exc}") from exc

    calc_hour = 12 if req.unknown_time else (req.hour if req.hour is not None else 12)
    calc_minute = 0 if req.unknown_time else (req.minute if req.minute is not None else 0)
    calc_city = None if req.unknown_time else (req.birth_city.strip() or None)
    calc_eot = False if req.unknown_time else req.apply_eot

    try:
        result = calculate_saju(
            year=req.year,
            month=req.month,
            day=req.day,
            hour=calc_hour,
            minute=calc_minute,
            gender=req.gender,
            is_lunar=is_lunar,
            is_leap_month=is_leap_month,
            daeun_count=req.daeun_count,
            use_yajasi=req.use_yajasi,
            apply_dst=req.apply_dst,
            birth_city=calc_city,
            apply_eot=calc_eot,
            calendar_mode=req.calendar_mode,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"만세력 계산 중 오류가 발생했습니다: {exc}") from exc

    s_in = result["input"]["solar"]
    phase = getlunarfirst(s_in["year"], s_in["month"], s_in["day"])
    result["lunar_phases"] = {
        "start_new_moon": phase.start_new_moon.to_dict(),
        "full_moon": phase.full_moon.to_dict(),
        "next_new_moon": phase.next_new_moon.to_dict(),
    }

    actual_lunar = result["input"]["lunar"]
    leap_warning: str | None = None
    if is_leap_month and not actual_lunar["is_leap_month"]:
        leap_warning = f"{req.year}년 음력 {req.month}월은 윤달이 없어 평달 기준으로 계산되었습니다."

    result["input"]["name"] = req.name.strip()
    result["input"]["calendar_type"] = req.calendar_type
    result["input"]["unknown_time"] = req.unknown_time
    if leap_warning:
        result["input"]["warning"] = leap_warning

    if req.unknown_time:
        result["input"]["solar"]["hour"] = None
        result["input"]["solar"]["minute"] = None
        result["pillars"]["hour"] = {
            "unknown": True,
            "ganji": "미상",
            "ganji_kr": "미상",
            "gan": "?",
            "ji": "?",
            "gan_kr": "미상",
            "ji_kr": "미상",
            "gan_idx": None,
            "ji_idx": None,
            "oh": {
                "gan": {"element": "미상", "polarity": "", "label": "미상"},
                "ji": {"element": "미상", "polarity": "", "label": "미상"},
            },
            "sipsung": {"gan": "-", "ji": "-"},
            "jijanggan": {"stems": ["-", "-", "-"], "dominant_index": None, "dominant_stem": "-"},
            "un12": "-",
            "sinsal12": {"by_year": "-", "by_day": "-"},
            "hap_chung_pa_hyung_hae": {},
        }
        oh_counts = {"木": 0, "火": 0, "土": 0, "金": 0, "水": 0}
        for key in ("year", "month", "day"):
            oh_counts[result["pillars"][key]["oh"]["gan"]["element"]] += 1
            oh_counts[result["pillars"][key]["oh"]["ji"]["element"]] += 1
        result["oh_summary"] = oh_counts
        result["sipsung_summary"]["hour"] = {"gan": "-", "ji": "-"}
        result["extra"]["muyng_goong"] = None
        result["extra"]["muyng_goong_kr"] = None

    _attach_daeun_oh(result)
    result["cheongan_hap_summary"] = _compute_cheongan_hap(result, req.unknown_time)
    result["samhap_summary"] = _compute_samhap(result, req.unknown_time)
    result["amhap_summary"] = _compute_amhap(result, req.unknown_time)
    result["special_adjacency_summary"] = _compute_special_adjacency(result, req.unknown_time)
    result["hap_chung_pa_hyung_hae_summary"] = _compute_hcp_relations(result, req.unknown_time)
    result["tonggeun_summary"] = _compute_tonggeun(result, req.unknown_time)
    result["tuchul_summary"] = _compute_tuchul(result, req.unknown_time)
    result["sipsung_profile"] = _compute_sipsung_and_yukchin_profile(result, req.unknown_time)
    result["saeun_80"] = _compute_saeun_80(result)
    result["constitution_summary"] = _compute_constitution_health_profile(result, req.unknown_time)
    result["extended_shinsal"] = _compute_extended_shinsal(result, req.unknown_time)
    result["gyeokguk_summary"] = _compute_gyeokguk_profile(result, req.unknown_time)
    _enrich_pillars_for_table(result, req.unknown_time)

    # 두 가지 만세력(전통만세력 vs 컴퓨터/자연시 만세력) 자동 비교 감지 (8za.me 방식)
    dual_info: dict[str, Any] = {"has_diff": False, "current_mode": req.calendar_mode}
    if not req.unknown_time:
        alt_mode = "traditional" if req.calendar_mode == "computer" else "computer"
        try:
            alt_res = calculate_saju(
                year=req.year,
                month=req.month,
                day=req.day,
                hour=calc_hour,
                minute=calc_minute,
                gender=req.gender,
                is_lunar=is_lunar,
                is_leap_month=is_leap_month,
                daeun_count=req.daeun_count,
                use_yajasi=req.use_yajasi,
                apply_dst=req.apply_dst,
                birth_city=calc_city,
                apply_eot=calc_eot,
                calendar_mode=alt_mode,
            )
            cur_p = {k: result["pillars"][k]["ganji"] for k in ("year", "month", "day", "hour")}
            alt_p = {k: alt_res["pillars"][k]["ganji"] for k in ("year", "month", "day", "hour")}
            diff_keys = [k for k in ("hour", "day", "month", "year") if cur_p[k] != alt_p[k]]
            if diff_keys:
                trad_p = cur_p if req.calendar_mode == "traditional" else alt_p
                comp_p = cur_p if req.calendar_mode == "computer" else alt_p
                pos_map = {"hour": "시주", "day": "일주", "month": "월주", "year": "년주"}
                diff_kr = ", ".join(pos_map[k] for k in diff_keys)
                dual_info = {
                    "has_diff": True,
                    "current_mode": req.calendar_mode,
                    "diff_pillars": diff_keys,
                    "traditional": trad_p,
                    "computer": comp_p,
                    "reason": (
                        f"입력하신 생년월일시는 시간대 경계(정시 경계 vs 한국 자연시 -30분 보정)에 해당하여 "
                        f"전통만세력과 컴퓨터(자연시)만세력의 [{diff_kr}]가 다르게 나옵니다. 두 가지 사주풀이를 모두 확인해 보세요."
                    ),
                }
        except Exception:
            pass
    result["dual_manseryeok"] = dual_info
    return result


@app.post("/api/interpret")
async def api_interpret_saju(req: InterpretRequest) -> dict[str, Any]:
    """2단계: 18권 로컬 지식 DB 즉시 정밀 풀이(기본) 또는 Gemini AI 심층 풀이 생성."""
    try:
        _, selected_cards = _select_interpretation_cards(req.saju_data)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"만세력 데이터 분석 오류: {exc}") from exc

    if req.engine_mode == "local":
        return _build_local_fallback_interpretation(
            req.saju_data,
            selected_cards,
            notice=None,
            tone=req.tone,
        )

    api_key = _get_gemini_api_key()
    if not api_key:
        return _build_local_fallback_interpretation(
            req.saju_data,
            selected_cards,
            notice="GEMINI_API_KEY가 미설정되어 18권 로컬 정밀 지식 DB 리포트로 표시 중입니다.",
            tone=req.tone,
        )

    try:
        return _generate_gemini_interpretation(req.saju_data, selected_cards, api_key, tone=req.tone)
    except Exception as exc:
        return _build_local_fallback_interpretation(
            req.saju_data,
            selected_cards,
            notice=f"Gemini API 일시 오류({type(exc).__name__})로 18권 로컬 정밀 지식 DB 리포트로 자동 전환되었습니다.",
            tone=req.tone,
        )


@app.post("/api/today-and-monthly")
async def api_today_and_monthly(req: TodayMonthlyRequest) -> dict[str, Any]:
    """오늘의 일진 운세(일운·주간운·달운·년운·대운별) + 운세 달력 + 12개월 월운 + 10년 대운 타임라인."""
    try:
        periods = compute_period_fortunes(req.saju_data)
        today = periods["daily"]
        yearly = compute_yearly_fortune(req.saju_data, year=req.year)
        daeun_details = compute_daeun_detail_list(req.saju_data)
        periods["yearly"] = yearly
        calendar_data = compute_fortune_calendar(req.saju_data)
        monthly = compute_monthly_fortune(req.saju_data, year=req.year)
        daeun_timeline = compute_daeun_timeline(req.saju_data)
        four_luck_layers = _find_current_daeun_and_saeun(req.saju_data)
        return {
            "today": today,
            "periods": periods,
            "yearly": yearly,
            "daeun_details": daeun_details,
            "calendar": calendar_data,
            "monthly": monthly,
            "daeun_timeline": daeun_timeline,
            "four_luck_layers": four_luck_layers,
        }
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"시계열 운세 계산 오류: {exc}") from exc


class YearlyFortuneRequest(BaseModel):
    saju_data: dict[str, Any]
    year: int = Field(..., ge=1950, le=2100)


@app.post("/api/yearly-fortune")
async def api_yearly_fortune(req: YearlyFortuneRequest) -> dict[str, Any]:
    """지정 연도의 년운(세운) 상세 풀이 반환."""
    try:
        return compute_yearly_fortune(req.saju_data, year=req.year)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"년운 계산 오류: {exc}") from exc


class DailyFortuneRequest(BaseModel):
    saju_data: dict[str, Any]
    date: str = Field(..., min_length=8, max_length=12)


class FortuneCalendarRequest(BaseModel):
    saju_data: dict[str, Any]
    year: int = Field(..., ge=1950, le=2100)
    month: int = Field(..., ge=1, le=12)


@app.post("/api/daily-fortune")
async def api_daily_fortune(req: DailyFortuneRequest) -> dict[str, Any]:
    """운세 달력에서 특정 날짜 클릭 시 해당 일자의 상세 일운 풀이 반환."""
    try:
        dt = datetime.date.fromisoformat(req.date)
        return compute_today_fortune(req.saju_data, target_date=dt)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"일운 계산 오류: {exc}") from exc


@app.post("/api/fortune-calendar")
async def api_fortune_calendar(req: FortuneCalendarRequest) -> dict[str, Any]:
    """운세 달력 월 이동 시 해당 연·월의 일자별 점수 및 택일 태그 반환."""
    try:
        return compute_fortune_calendar(req.saju_data, year=req.year, month=req.month)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"운세 달력 계산 오류: {exc}") from exc


@app.post("/api/chat")
async def api_saju_chat(req: ChatRequest) -> dict[str, Any]:
    """내 사주 원국·대운·세운·지식카드를 컨텍스트로 고정한 1:1 AI 사주 상담 챗봇."""
    _, base_selected_cards = _select_interpretation_cards(req.saju_data)
    matched_topics, domain_cards = _select_chat_domain_cards(req.saju_data, req.message)
    # 질문 주제에 맞는 제5부(16~26장) 사항별 카드를 최우선 배치
    selected_cards: list[dict[str, Any]] = []
    seen_chat_ids: set[str] = set()
    for c in domain_cards + base_selected_cards:
        cid = c.get("id") or f"{c.get('target_key')}_{c.get('condition')}"
        if cid not in seen_chat_ids:
            seen_chat_ids.add(cid)
            selected_cards.append(c)

    api_key = _get_gemini_api_key()
    if not api_key:
        return {
            "reply": "GEMINI_API_KEY가 설정되지 않아 AI 챗봇 응답을 생성할 수 없습니다. config.env에 키를 설정해 주세요.",
            "model": "none",
            "basis_keys": [c["target_key"] for c in selected_cards[:5]],
            "matched_topics": matched_topics,
        }

    compact = _compact_saju_summary(req.saju_data)
    cards_text = format_cards_for_prompt(selected_cards[:16])
    chat_cases = KB.match_case_studies(extract_keys_from_saju(req.saju_data), limit=2)
    chat_cases_text = format_case_studies_for_prompt(chat_cases)
    tone_note = (
        "명리학 용어(천간·지지·통근·합충·십성)를 명확히 근거로 들어 전문적으로 설명하세요."
        if req.tone == "expert"
        else f"쉬운 현대어와 구체적 행동 조언 중심으로 친절하게 설명하세요.\n\n{TONE_SOFTENING_RULES_BLOCK}"
    )
    system_prompt = (
        "당신은 사용자의 실제 만세력 원국과 정통 사주 지식 카드를 바탕으로 답변하는 1:1 전담 사주 상담사입니다. "
        f"{tone_note}\n"
        "대운·시기 관련 질문에는 현재 대운의 상·하반기 7:3 배분 원리(앞 5년 천간 70%·지지 30%, 뒤 5년 천간 30%·지지 70%)와 현재 연차를 함께 반영해 답하세요. "
        "근거 없는 공포 조장은 피하고, 답변은 4~7문장 내외로 명쾌하고 실용적으로 작성하세요. "
        + (
            "마지막 줄에 `[참고 명리 근거: ...]` 형식으로 활용한 원국·십성·합충 근거를 짧게 덧붙이세요."
            if req.tone == "expert"
            else "내부 태그나 어려운 한자·명리 용어는 쓰지 말고 쉬운 말로만 답하세요."
        )
    )

    history_lines = []
    for h in req.history[-8:]:
        role_label = "사용자" if h.role == "user" else "상담사"
        history_lines.append(f"{role_label}: {h.content}")
    history_block = "\n".join(history_lines) if history_lines else "(첫 질문)"

    user_prompt = f"""[사용자 만세력 데이터]
{json.dumps(compact, ensure_ascii=False, indent=2)}

{cards_text}

{chat_cases_text}

[이전 대화]
{history_block}

[현재 사용자 질문]
{req.message}
"""
    try:
        reply_text, used_model = _call_gemini(system_prompt, user_prompt, api_key, json_mode=False, temperature=0.7)
        final_reply = _polish_tone_text(reply_text.strip()) if req.tone != "expert" else reply_text.strip()
        return {
            "reply": final_reply,
            "model": used_model,
            "basis_keys": list(dict.fromkeys(c["target_key"] for c in selected_cards[:8])),
            "matched_topics": matched_topics,
        }
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"AI 상담 응답 오류: {exc}") from exc


@app.post("/api/compatibility")
async def api_compatibility(req: CompatibilityRequest) -> dict[str, Any]:
    """2인 궁합 (연인·배우자 / 직장·동업 모드): 정량 점수 + AI 심층 궁합 리포트."""
    saju_a = await api_calculate_manseryeok(req.person_a)
    saju_b = await api_calculate_manseryeok(req.person_b)
    metrics = compute_compatibility(saju_a, saju_b, relation_type=req.relation_type)

    name_a = saju_a["input"].get("name") or "A님"
    name_b = saju_b["input"].get("name") or "B님"

    api_key = _get_gemini_api_key()
    ai_report: dict[str, Any] | None = None
    model_used = "local_metrics"

    if api_key:
        rel_label = "직장·동업·비즈니스 파트너 궁합" if req.relation_type == "business" else "연인·배우자 애정 궁합"
        system_prompt = (
            f"당신은 정통 자평명리학 기반의 {rel_label} 전문가입니다. "
            "두 사람의 만세력 원국과 정량 궁합 분석 결과를 토대로 실전적이고 따뜻한 궁합 리포트를 JSON으로 작성하세요.\n\n"
            f"{TONE_SOFTENING_RULES_BLOCK}"
        )
        if req.relation_type == "business":
            section_spec = """[
    {"title": "비즈니스 시너지 총평", "content": "3~4문장"},
    {"title": "최적 역할 분담 (A vs B)", "content": "3~4문장"},
    {"title": "의사결정·계약 시 갈등 예방 원칙", "content": "3~4문장"},
    {"title": "함께 성과를 키우는 실전 협업 팁", "content": "3~4문장"}
  ]"""
        else:
            section_spec = """[
    {"title": "두 사람의 인연과 애정 총평", "content": "3~4문장"},
    {"title": "서로 끌리는 매력과 보완 포인트", "content": "3~4문장"},
    {"title": "갈등이 생기기 쉬운 지점과 화해법", "content": "3~4문장"},
    {"title": "오래 행복하게 유지하는 관계 가이드", "content": "3~4문장"}
  ]"""
        compat_cards = _select_compatibility_cards(saju_a, saju_b, req.relation_type)
        compat_cards_text = format_cards_for_prompt(compat_cards) if compat_cards else ""
        compat_cases = KB.match_case_studies(
            extract_keys_from_saju(saju_a) + extract_keys_from_saju(saju_b) + ["궁합"],
            case_type_prefix="궁합_",
            limit=3,
        )
        compat_cases_text = format_case_studies_for_prompt(compat_cases)
        user_prompt = f"""[A ({name_a})]
{json.dumps(_compact_saju_summary(saju_a), ensure_ascii=False)}

[B ({name_b})]
{json.dumps(_compact_saju_summary(saju_b), ensure_ascii=False)}

[정량 궁합 분석]
{json.dumps(metrics, ensure_ascii=False)}

{compat_cards_text}

{compat_cases_text}

[출력 JSON 스키마]
{{
  "headline": "두 사람의 궁합을 한 줄로 요약 (25자 내외)",
  "sections": {section_spec}
}}
"""
        try:
            raw_text, model_used = _call_gemini(system_prompt, user_prompt, api_key, json_mode=True, temperature=0.75)
            ai_report = json.loads(raw_text)
        except Exception:
            ai_report = None

    if not ai_report:
        ai_report = {
            "headline": f"{name_a}과(와) {name_b}의 종합 궁합 {metrics['overall_score']}점",
            "sections": [
                {"title": "핵심 상호작용", "content": " ".join(metrics["core_notes"])},
                {"title": "오행 보완 포인트", "content": " ".join(metrics["complement_notes"])},
            ],
        }

    # 궁합 리포트에도 tone-softening-rules.md 후처리 적용
    if isinstance(ai_report, dict):
        if ai_report.get("headline"):
            ai_report["headline"] = _polish_tone_text(ai_report["headline"])
        for sec in ai_report.get("sections", []):
            if isinstance(sec, dict) and sec.get("content"):
                sec["content"] = _polish_tone_text(sec["content"])

    return {
        "person_a": {
            "name": name_a,
            "gender": saju_a["input"]["gender"],
            "pillars_text": " ".join(saju_a["pillars"][k]["ganji"] for k in ("year", "month", "day", "hour")),
            "oh_summary": saju_a["oh_summary"],
        },
        "person_b": {
            "name": name_b,
            "gender": saju_b["input"]["gender"],
            "pillars_text": " ".join(saju_b["pillars"][k]["ganji"] for k in ("year", "month", "day", "hour")),
            "oh_summary": saju_b["oh_summary"],
        },
        "metrics": metrics,
        "model": model_used,
        "report": ai_report,
    }


@app.post("/api/auspicious-dates")
async def api_auspicious_dates(req: AuspiciousRequest) -> dict[str, Any]:
    """주요 결정 택일·타이밍 시뮬레이터 (향후 7~90일 스캔)."""
    try:
        start_dt = (
            datetime.date.fromisoformat(req.start_date)
            if req.start_date
            else datetime.date.today()
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=f"유효하지 않은 시작 날짜입니다: {exc}") from exc

    try:
        return compute_auspicious_dates(
            req.saju_data,
            start_date=start_dt,
            days=req.days,
            purpose=req.purpose,
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"택일 계산 오류: {exc}") from exc


# ---------------------------------------------------------------------------
# 타로점 · 주역 64괘 · 기문둔갑 · 대육임 · 심리테스트 3종 API
# ---------------------------------------------------------------------------
class TarotRequest(BaseModel):
    spread: Literal["one", "three", "love"] = Field(default="one")
    question: str = Field(default="", max_length=200)
    selected_indices: list[int] | None = Field(default=None, max_length=10)
    deck_seed: int | None = Field(default=None)


class IchingRequest(BaseModel):
    method: Literal["coin", "random", "time"] = Field(default="coin")
    question: str = Field(default="", max_length=200)
    lines_val: list[int] | None = Field(default=None, min_length=6, max_length=6)


class HoraryRequest(BaseModel):
    year: int | None = Field(default=None, ge=1900, le=2100)
    month: int | None = Field(default=None, ge=1, le=12)
    day: int | None = Field(default=None, ge=1, le=31)
    hour: int | None = Field(default=None, ge=0, le=23)
    minute: int | None = Field(default=None, ge=0, le=59)
    question: str = Field(default="", max_length=200)
    category: str = Field(default="general", max_length=30)
    personal_day_gan: str | None = Field(default=None, max_length=4)


class PsychScoreRequest(BaseModel):
    test_id: str = Field(..., min_length=1, max_length=50)
    answers: list[str] = Field(..., min_length=1, max_length=30)


@app.post("/api/tarot")
async def api_tarot(req: TarotRequest) -> dict[str, Any]:
    from divination_engine import draw_tarot
    return draw_tarot(
        spread=req.spread,
        question=req.question,
        selected_indices=req.selected_indices,
        deck_seed=req.deck_seed,
    )


@app.post("/api/iching")
async def api_iching(req: IchingRequest) -> dict[str, Any]:
    from divination_engine import cast_iching
    return cast_iching(method=req.method, question=req.question, lines_val=req.lines_val)


@app.post("/api/qimen")
async def api_qimen(req: HoraryRequest) -> dict[str, Any]:
    from divination_engine import compute_qimen
    try:
        return compute_qimen(
            year=req.year, month=req.month, day=req.day,
            hour=req.hour, minute=req.minute, question=req.question,
            category=req.category, personal_day_gan=req.personal_day_gan,
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"기문둔갑 포국 오류: {exc}") from exc


@app.post("/api/liuren")
async def api_liuren(req: HoraryRequest) -> dict[str, Any]:
    from divination_engine import compute_liuren
    try:
        return compute_liuren(
            year=req.year, month=req.month, day=req.day,
            hour=req.hour, minute=req.minute, question=req.question,
            category=req.category, personal_day_gan=req.personal_day_gan,
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"대육임 포국 오류: {exc}") from exc


@app.get("/api/psych/tests")
async def api_psych_tests() -> dict[str, Any]:
    from divination_engine import get_psych_tests_meta
    return {"tests": get_psych_tests_meta()}


@app.post("/api/psych/score")
async def api_psych_score(req: PsychScoreRequest) -> dict[str, Any]:
    from divination_engine import score_psych_test
    try:
        return score_psych_test(req.test_id, req.answers)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


# ---------------------------------------------------------------------------
# 태어난 시간 찾기 (12시진 후보 추정 · BIRTH-TIME-FINDER-SPEC.md)
# ---------------------------------------------------------------------------
class BirthTimePrepareRequest(BaseModel):
    year: int = Field(..., ge=1800, le=2200)
    month: int = Field(..., ge=1, le=12)
    day: int = Field(..., ge=1, le=31)
    gender: Literal["남", "여", "M", "F"] = Field(default="남")
    calendar_type: Literal["solar", "lunar", "lunar_leap"] = Field(default="solar")
    approx_period: Literal["all", "dawn", "morning", "day", "evening"] = Field(default="all")
    apply_dst: bool = Field(default=True)


class BirthTimeEvaluateRequest(BirthTimePrepareRequest):
    answers: dict[str, str] = Field(default_factory=dict)


@app.post("/api/birth-time-finder/prepare")
async def api_birth_time_prepare(req: BirthTimePrepareRequest) -> dict[str, Any]:
    from birth_time_finder import prepare_birth_time_finder
    try:
        return prepare_birth_time_finder(
            year=req.year,
            month=req.month,
            day=req.day,
            gender=req.gender,
            is_lunar=req.calendar_type in ("lunar", "lunar_leap"),
            is_leap_month=req.calendar_type == "lunar_leap",
            approx_period=req.approx_period,
            apply_dst=req.apply_dst,
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"태어난 시간 찾기 준비 오류: {exc}") from exc


@app.post("/api/birth-time-finder/evaluate")
async def api_birth_time_evaluate(req: BirthTimeEvaluateRequest) -> dict[str, Any]:
    from birth_time_finder import evaluate_birth_time_finder
    try:
        return evaluate_birth_time_finder(
            year=req.year,
            month=req.month,
            day=req.day,
            gender=req.gender,
            is_lunar=req.calendar_type in ("lunar", "lunar_leap"),
            is_leap_month=req.calendar_type == "lunar_leap",
            approx_period=req.approx_period,
            apply_dst=req.apply_dst,
            answers=req.answers,
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"태어난 시간 찾기 채점 오류: {exc}") from exc
