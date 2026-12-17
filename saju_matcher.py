#!/usr/bin/env python3
"""
만세력 엔진(01_engine/python_src)과 구조화 지식 DB(book_01_merged.json)를
100% 키 매핑으로 연결하는 사주 지식 매칭기.
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent
ENGINE_DIR = ROOT_DIR / "01_engine"
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from python_src import calculate_saju  # noqa: E402


# ---------------------------------------------------------
# 1. 지식 DB 로더 및 검색기
# ---------------------------------------------------------
class SajuKnowledgeBase:
    def __init__(self, json_path: str | Path, *, load_siblings: bool = True):
        self.json_path = Path(json_path)
        self.load_siblings = load_siblings
        self.cards: list[dict[str, Any]] = []
        self.case_studies: list[dict[str, Any]] = []
        self.loaded_books: list[str] = []
        self.index_by_key: dict[str, list[dict[str, Any]]] = defaultdict(list)
        self._load()

    def _load_one_card_file(self, path: Path) -> None:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        cards = data["cards"] if isinstance(data, dict) and "cards" in data else data
        if not isinstance(cards, list):
            return
        self.loaded_books.append(path.name)
        for card in cards:
            self.cards.append(card)
            key = str(card.get("target_key", "")).strip()
            if key:
                self.index_by_key[key].append(card)

    def _load(self) -> None:
        if self.json_path.is_dir():
            for fp in sorted(self.json_path.glob("book_*_merged.json")):
                self._load_one_card_file(fp)
            base_dir = self.json_path
        else:
            self._load_one_card_file(self.json_path)
            base_dir = self.json_path.parent
            if self.load_siblings:
                for fp in sorted(base_dir.glob("book_*_merged.json")):
                    if fp.resolve() != self.json_path.resolve():
                        self._load_one_card_file(fp)

        # 실전 사주풀이 사례 학습 데이터(book_*_case_studies.json) 자동 로드
        for cfp in sorted(base_dir.glob("book_*_case_studies.json")):
            try:
                cdata = json.loads(cfp.read_text(encoding="utf-8"))
                cases = cdata.get("cases", []) if isinstance(cdata, dict) else cdata
                if isinstance(cases, list):
                    self.case_studies.extend(cases)
            except Exception:
                continue

    def match_case_studies(
        self,
        detected_keys: list[str],
        *,
        case_type_prefix: str | None = None,
        limit: int = 2,
    ) -> list[dict[str, Any]]:
        """현재 명식/궁합 키와 관련도가 높은 서적 실전 사례 학습 데이터를 반환합니다."""
        key_set = set(detected_keys)
        scored: list[tuple[int, dict[str, Any]]] = []
        for cs in self.case_studies:
            if case_type_prefix and not str(cs.get("case_type", "")).startswith(case_type_prefix):
                continue
            mkeys = set(cs.get("match_keys") or [])
            overlap = len(key_set & mkeys)
            if overlap > 0 or case_type_prefix:
                scored.append((overlap, cs))
        scored.sort(key=lambda x: -x[0])
        return [cs for _, cs in scored[:limit]]

    def match_cards(
        self,
        detected_keys: list[str],
        condition_filter: str | None = None,
        categories: set[str] | None = None,
    ) -> list[dict[str, Any]]:
        """추출된 키 목록에 해당하는 지식 카드를 중복 없이 반환합니다."""
        matched: list[dict[str, Any]] = []
        seen_ids: set[str] = set()

        for key in detected_keys:
            for card in self.index_by_key.get(key, []):
                if categories and card.get("category") not in categories:
                    continue

                card_cond = card.get("condition", "없음")
                if condition_filter and card_cond not in ("없음", condition_filter):
                    continue

                card_id = card.get("id") or f"{card.get('target_key')}_{card.get('core_meaning', '')[:15]}"
                if card_id not in seen_ids:
                    seen_ids.add(card_id)
                    matched.append(card)

        return matched


# ---------------------------------------------------------
# 2. 만세력 엔진 출력 → book_01_merged.json 표준 target_key 매핑
# ---------------------------------------------------------
# 엔진 출력 표기와 book_01_merged.json의 target_key 간 차이를 보정하는 매핑 테이블
KEY_ALIASES: dict[str, list[str]] = {
    # 일간 (한글 1자 -> 오행 결합 표준명 + 2권 그룹 키)
    "갑": ["갑목", "갑을목"], "을": ["을목", "갑을목"],
    "병": ["병화"], "정": ["정화"], "무": ["무토"], "기": ["기토"],
    "경": ["경금", "경신금"], "신": ["신금", "경신금"],
    "임": ["임수", "임계수"], "계": ["계수", "임계수"],
    # VB6 만세력 엔진은 겁재를 "비겁"으로 출력하므로 "겁재"도 함께 매칭
    "비겁": ["겁재"],
    # 개별 12신살 -> book_01의 "십이신살" + book_02의 개별 신살 키
    "겁살": ["십이신살"], "재살": ["십이신살"], "천살": ["십이신살"], "지살": ["십이신살"],
    "년살": ["도화살", "연살", "십이신살"], "도화살": ["연살", "십이신살"],
    "월살": ["십이신살"], "망신살": ["십이신살"],
    "장성살": ["십이신살"], "반안살": ["십이신살"], "역마살": ["십이신살"], "화개살": ["십이신살"],
    "육해살": ["육해살", "십이신살"], "육화살": ["육해살", "십이신살"],
    "백호살": ["백호대살"],
    # 천간합 -> 상위 "천간합" 포함
    "갑기합": ["천간합"], "을경합": ["천간합"], "병신합": ["천간합"],
    "정임합": ["천간합"], "무계합": ["천간합"],
    # 지지 삼합 -> 상위 "삼합" 포함
    "해묘미삼합": ["삼합"], "인오술삼합": ["삼합"],
    "사유축삼합": ["삼합"], "신자진삼합": ["삼합"],
    # 지지 육합 -> 상위 "육합" 포함
    "자축합": ["육합"], "인해합": ["육합"], "묘술합": ["육합"],
    "진유합": ["육합"], "사신합": ["육합"], "오미합": ["육합"],
    # 지지 육충 -> 상위 "육충", "충극", "지지충" 포함
    "자오충": ["육충", "충극", "지지충"], "묘유충": ["육충", "충극", "지지충"],
    "인신충": ["육충", "충극", "지지충"], "사해충": ["육충", "충극", "지지충"],
    "진술충": ["육충", "충극", "지지충"], "축미충": ["육충", "충극", "지지충"],
}

OH_HANJA_TO_KR: dict[str, str] = {
    "木": "목",
    "火": "화",
    "土": "토",
    "金": "금",
    "金": "금",  # U+F90A (VB6/CP949 호환 한자)
    "水": "수",
}

CHEONGAN_HAP: dict[frozenset[str], str] = {
    frozenset({"갑", "기"}): "갑기합",
    frozenset({"을", "경"}): "을경합",
    frozenset({"병", "신"}): "병신합",
    frozenset({"정", "임"}): "정임합",
    frozenset({"무", "계"}): "무계합",
}

# (생지, 왕지, 고지) -> 삼합명 (05장 기준: 왕지 포함 생지+왕지 또는 왕지+고지만 유효 반합)
SAMHAP_TRIPLES: tuple[tuple[str, str, str, str], ...] = (
    ("해", "묘", "미", "해묘미삼합"),
    ("인", "오", "술", "인오술삼합"),
    ("사", "유", "축", "사유축삼합"),
    ("신", "자", "진", "신자진삼합"),
)
TO_GUK_BRANCHES: frozenset[str] = frozenset({"진", "술", "축", "미"})

BANGHAP_GROUPS: tuple[frozenset[str], ...] = (
    frozenset({"인", "묘", "진"}),
    frozenset({"사", "오", "미"}),
    frozenset({"신", "유", "술"}),
    frozenset({"해", "자", "축"}),
)

YUKHAP_PAIRS: dict[frozenset[str], str] = {
    frozenset({"자", "축"}): "자축합",
    frozenset({"인", "해"}): "인해합",
    frozenset({"묘", "술"}): "묘술합",
    frozenset({"진", "유"}): "진유합",
    frozenset({"사", "신"}): "사신합",
    frozenset({"오", "미"}): "오미합",
}

YUKCHUNG_PAIRS: dict[frozenset[str], str] = {
    frozenset({"자", "오"}): "자오충",
    frozenset({"묘", "유"}): "묘유충",
    frozenset({"인", "신"}): "인신충",
    frozenset({"사", "해"}): "사해충",
    frozenset({"진", "술"}): "진술충",
    frozenset({"축", "미"}): "축미충",
}
STEM_OH_KR: dict[str, str] = {
    "갑": "목", "을": "목", "병": "화", "정": "화", "무": "토",
    "기": "토", "경": "금", "신": "금", "임": "수", "계": "수",
}
OH_KE_PAIRS: set[frozenset[str]] = {
    frozenset({"목", "토"}), frozenset({"토", "수"}), frozenset({"수", "화"}),
    frozenset({"화", "금"}), frozenset({"금", "목"}),
}

AMHAP_PILLARS: set[str] = {"정해", "무자", "신사", "임오"}
AMHAP_BRANCH_PAIRS: tuple[frozenset[str], ...] = (
    frozenset({"자", "술"}),
    frozenset({"축", "인"}),
    frozenset({"묘", "신"}),
    frozenset({"오", "해"}),
    frozenset({"인", "미"}),
)
GUIMUN_PAIRS: tuple[frozenset[str], ...] = (
    frozenset({"자", "유"}),
    frozenset({"축", "오"}),
    frozenset({"인", "미"}),
    frozenset({"묘", "신"}),
    frozenset({"진", "해"}),
    frozenset({"사", "술"}),
)
BAEKHO_PILLARS: set[str] = {"갑진", "을미", "병술", "정축", "무진", "임술", "계축"}
GOEGANG_PILLARS: set[str] = {"무진", "무술", "경진", "경술", "임진", "임술"}


def extract_keys_from_saju(saju_result: dict[str, Any]) -> list[str]:
    """
    `01_engine/python_src.calculate_saju()`의 실제 반환 dict에서
    `book_01_merged.json`의 `target_key`와 매칭되는 키워드 목록을 추출합니다.
    """
    raw_keys: list[str] = []
    pillars: dict[str, dict[str, Any]] = saju_result.get("pillars", {})
    pillar_order = [p for p in ("year", "month", "day", "hour") if p in pillars]

    # 1) 일간 + 일주 간지 (예: "무오" 일주 직접 매칭용)
    day_pillar = pillars.get("day", {})
    if ilgan_kr := day_pillar.get("gan_kr"):
        raw_keys.append(ilgan_kr)
    if day_ganji_kr := day_pillar.get("ganji_kr"):
        if day_ganji_kr != "미상":
            raw_keys.append(day_ganji_kr)

    # 2) 십성 (원국 천간·지지)
    sipsung_summary = saju_result.get("sipsung_summary", {})
    for p_key in pillar_order:
        ss = sipsung_summary.get(p_key) or pillars[p_key].get("sipsung", {})
        for side in ("gan", "ji"):
            val = ss.get(side)
            if val and val != "일간":
                raw_keys.append(val)

    # 3) 오행 과다/부족 (oh_summary 기준: 총 8글자 중 0개=부족, 3개 이상=과다 + 2권 12장 오행과다반극)
    oh_summary = saju_result.get("oh_summary", {})
    has_excess_oh = False
    for elem_hanja, count in oh_summary.items():
        elem_kr = OH_HANJA_TO_KR.get(elem_hanja, elem_hanja)
        if count == 0:
            raw_keys.append(f"{elem_kr}_부족")
        elif count >= 3:
            raw_keys.append(f"{elem_kr}_과다")
            has_excess_oh = True
    if has_excess_oh:
        raw_keys.append("오행과다반극")

    # 4) 천간합 (인접 기둥 간 천간 결합) & 천간충 (2권 13·18장)
    stems_kr = [pillars[p]["gan_kr"] for p in pillar_order if "gan_kr" in pillars[p]]
    cheongan_chung_pairs = {
        frozenset({"갑", "경"}), frozenset({"을", "신"}),
        frozenset({"병", "임"}), frozenset({"정", "계"}),
    }
    for i in range(len(stems_kr) - 1):
        pair = frozenset({stems_kr[i], stems_kr[i + 1]})
        if hap_name := CHEONGAN_HAP.get(pair):
            raw_keys.append(hap_name)
    for s1, s2 in combinations(stems_kr, 2):
        if frozenset({s1, s2}) in cheongan_chung_pairs:
            raw_keys.append("천간충")

    # 5) 지지 합·충·형·파·해 (삼합, 방합, 육합, 육충, 삼형살, 육파살, 육해살)
    branches_kr = [pillars[p]["ji_kr"] for p in pillar_order if "ji_kr" in pillars[p]]
    branches_hanja = [pillars[p]["ji"] for p in pillar_order if "ji" in pillars[p]]
    branch_kr_set = set(branches_kr)

    # 삼합 (3자 완전합 또는 왕지 포함 생지+왕지 / 왕지+고지 유효 반합)
    for saeng, wang, go, name in SAMHAP_TRIPLES:
        has_saeng = saeng in branch_kr_set
        has_wang = wang in branch_kr_set
        has_go = go in branch_kr_set
        if (has_saeng and has_wang and has_go) or (has_wang and (has_saeng or has_go)):
            raw_keys.append(name)

    # 진술축미 토국 (3글자 이상 모일 때)
    if len(TO_GUK_BRANCHES & branch_kr_set) >= 3:
        raw_keys.append("진술축미토국")

    # 방합 (3자 모두 존재)
    for group in BANGHAP_GROUPS:
        if group.issubset(branch_kr_set):
            raw_keys.append("방합")

    # 육합 & 육충 & 천극지충
    has_any_hap = any(k in raw_keys for k in ("갑기합", "을경합", "병신합", "정임합", "무계합", "해묘미삼합", "인오술삼합", "사유축삼합", "신자진삼합"))
    has_any_chung = False
    for idx1, idx2 in combinations(range(len(branches_kr)), 2):
        b1, b2 = branches_kr[idx1], branches_kr[idx2]
        pair = frozenset({b1, b2})
        if name := YUKHAP_PAIRS.get(pair):
            raw_keys.append(name)
            has_any_hap = True
        if name := YUKCHUNG_PAIRS.get(pair):
            raw_keys.append(name)
            has_any_chung = True
            if idx1 < len(stems_kr) and idx2 < len(stems_kr):
                oh1, oh2 = STEM_OH_KR.get(stems_kr[idx1], ""), STEM_OH_KR.get(stems_kr[idx2], "")
                if frozenset({oh1, oh2}) in OH_KE_PAIRS:
                    raw_keys.append("천극지충")
    if has_any_hap and has_any_chung:
        raw_keys.append("합충관계")

    # 형·파·해 (엔진이 각 기둥별로 계산한 hap_chung_pa_hyung_hae 활용 + 2권 19장 세부 4종 형살)
    for i, p_key in enumerate(pillar_order):
        hcp = pillars[p_key].get("hap_chung_pa_hyung_hae", {})
        other_branches = [branches_hanja[j] for j in range(len(branches_hanja)) if j != i]
        if hcp.get("형") in other_branches:
            raw_keys.append("삼형살")
        if hcp.get("파") in other_branches:
            raw_keys.append("육파살")
        if hcp.get("해") in other_branches:
            raw_keys.append("육해살")

    if len({"인", "사", "신"} & branch_kr_set) >= 2:
        raw_keys.extend(["인사신삼형", "삼형살"])
    if len({"축", "술", "미"} & branch_kr_set) >= 2:
        raw_keys.extend(["축술미삼형", "삼형살"])
    if {"자", "묘"}.issubset(branch_kr_set):
        raw_keys.extend(["자묘형", "삼형살"])
    if any(branches_kr.count(zb) >= 2 for zb in ("진", "오", "유", "해")):
        raw_keys.extend(["자형살", "삼형살"])

    # 사생지(인신사해)·사왕지(자오묘유)·사고지(진술축미) 집중 (2권 15장)
    if sum(1 for b in branches_kr if b in ("인", "신", "사", "해")) >= 2:
        raw_keys.append("사생지")
    if sum(1 for b in branches_kr if b in ("자", "오", "묘", "유")) >= 2:
        raw_keys.append("사왕지")
    if sum(1 for b in branches_kr if b in ("진", "술", "축", "미")) >= 2:
        raw_keys.append("사고지")

    # 6) 암합 / 백호살 / 괴강살 / 간여지동 (원국 4주 간지 기준, 2권 11장)
    gan_yeo_ji_dong = {"갑인", "을묘", "병오", "정사", "무진", "무술", "기축", "기미", "경신", "신유", "임자", "계해"}
    ganji_kr_list = [pillars[p]["ganji_kr"] for p in pillar_order if "ganji_kr" in pillars[p]]
    for gj in ganji_kr_list:
        if gj in AMHAP_PILLARS:
            raw_keys.append("암합")
        if gj in BAEKHO_PILLARS:
            raw_keys.append("백호살")
        if gj in GOEGANG_PILLARS:
            raw_keys.append("괴강살")
        if gj in gan_yeo_ji_dong:
            raw_keys.append("간여지동")
    for b1, b2 in combinations(branches_kr, 2):
        if frozenset({b1, b2}) in AMHAP_BRANCH_PAIRS:
            raw_keys.append("암합")

    # 7) 신살 (12신살, 원진살, 공망, 귀문관살, 명궁)
    for p_key in pillar_order:
        s12 = pillars[p_key].get("sinsal12", {})
        for basis in ("by_year", "by_day"):
            if val := s12.get(basis):
                raw_keys.append(val)

    extra = saju_result.get("extra", {})
    if extra.get("wonjin") in branches_hanja:
        raw_keys.append("원진살")
    if extra.get("yangin") in branches_hanja:
        raw_keys.append("양인살")
    if any(gm in branches_hanja for gm in extra.get("gongmang", [])):
        raw_keys.append("공망")
    for b1, b2 in combinations(branches_kr, 2):
        if frozenset({b1, b2}) in GUIMUN_PAIRS:
            raw_keys.append("귀문관살")
    if extra.get("muyng_goong"):
        raw_keys.append("명궁")

    # 8) 좌우간지 특수관계: 선전(1~4급) · 상순(1~5급) · 복음 (11장 원리)
    for i in range(len(pillar_order) - 1):
        p1, p2 = pillars[pillar_order[i]], pillars[pillar_order[i + 1]]
        g1, j1 = p1.get("gan_idx"), p1.get("ji_idx")
        g2, j2 = p2.get("gan_idx"), p2.get("ji_idx")
        if None in (g1, j1, g2, j2):
            continue
        if g1 == g2 and j1 == j2:
            raw_keys.append("복음")
            continue
        dg = (g2 - g1) % 10
        if dg > 5:
            dg -= 10
        dj = (j2 - j1) % 12
        if dj > 6:
            dj -= 12
        if dg == -dj and 1 <= abs(dg) <= 4:
            raw_keys.append("선전")
        elif dg == dj and 1 <= abs(dg) <= 5:
            raw_keys.append("상순")

    # 9) 십이운성 (2권 23장: 일지·월지 개별 운성 키 포함) / 통근(자좌통근 포함) / 대운
    if any(pillars[p].get("un12") for p in pillar_order):
        raw_keys.append("십이운성")
        for pk in ("day", "month"):
            u = pillars.get(pk, {}).get("un12")
            if u and u != "-":
                raw_keys.append(u)

    if day_pillar.get("gan"):
        raw_keys.append("통근")
        raw_keys.append("자좌통근")
        raw_keys.append("계절통근")
        raw_keys.append("투출")
        # 제5부(15~26장) 십성·육친·육친궁 해석용 키
        raw_keys.extend(["십성", "육친", "육친궁", "년주궁", "월주궁", "일주궁", "시주궁"])
        # 6권 십이지각론 매칭용 월지·일지 표준 지지 키
        branch_key_map = {
            "자": "자수", "축": "축토", "인": "인목", "묘": "묘목",
            "진": "진토", "사": "사화", "오": "오화", "미": "미토",
            "신": "신금(申)", "유": "유금", "술": "술토", "해": "해수",
        }
        for pk in ("month", "day"):
            bkr = pillars.get(pk, {}).get("ji_kr", "")
            if bk := branch_key_map.get(bkr):
                raw_keys.append(bk)

        # 2권 제1장·제3장 오행-오장·계절/시간 한열 조후·수화 균형 키
        raw_keys.extend(["오행", "조후", "수화"])
        month_ji_kr = pillars.get("month", {}).get("ji_kr", "")
        hour_ji_kr = pillars.get("hour", {}).get("ji_kr", "")
        if hour_ji_kr == "축":
            raw_keys.append("축토")
        if month_ji_kr in ("사", "오", "미") and hour_ji_kr in ("사", "오", "미"):
            raw_keys.append("화")
        if month_ji_kr in ("해", "자", "축") and hour_ji_kr in ("해", "자", "축"):
            raw_keys.append("수")

    # 십성 그룹 키 보강 (관살·식상·비겁·재성·인성 — 1권 16장 및 3권 심리편 매칭용)
    if any(k in raw_keys for k in ("정관", "편관")):
        raw_keys.append("관살")
    if any(k in raw_keys for k in ("식신", "상관")):
        raw_keys.append("식상")
    if any(k in raw_keys for k in ("비견", "겁재")):
        raw_keys.append("비겁")
    if any(k in raw_keys for k in ("정재", "편재")):
        raw_keys.append("재성")
    if any(k in raw_keys for k in ("정인", "편인")):
        raw_keys.append("인성")

    # 3권(성별 처성·남편성) · 4권(용신·억부·조후·천을귀인) · 5권(일간 오행) 매칭 키 보강
    gender = str(saju_result.get("input", {}).get("gender", "남"))
    raw_keys.append("남편성" if gender in ("여", "F", "f", "female") else "처성")
    raw_keys.extend(["용신", "억부용신", "조후용신", "신강신약"])

    day_oh_hanja = day_pillar.get("oh", {}).get("gan", {}).get("element", "")
    if day_oh_kr := OH_HANJA_TO_KR.get(day_oh_hanja):
        raw_keys.append(day_oh_kr)

    # 천을귀인 감지 (4권 3장 신살 6종 매칭용)
    cheon_eul_map = {
        "갑": ("축", "미"), "무": ("축", "미"), "경": ("축", "미"),
        "을": ("자", "신"), "기": ("자", "신"),
        "병": ("해", "유"), "정": ("해", "유"),
        "임": ("사", "묘"), "계": ("사", "묘"),
        "신": ("인", "오"),
    }
    if ilgan_kr := day_pillar.get("gan_kr"):
        if any(b in branch_kr_set for b in cheon_eul_map.get(ilgan_kr, ())):
            raw_keys.append("천을귀인")

    # 11권(명리신론-홍정) 보강 신살 18종 키 & 12권(자평진전) 정팔격·취운 키 자동 연동
    for sk in saju_result.get("extended_shinsal", {}).get("keys", []):
        raw_keys.append(sk)
    for gk in saju_result.get("gyeokguk_summary", {}).get("keys", []):
        raw_keys.append(gk)

    if saju_result.get("daeun"):
        raw_keys.append("대운")

    # 9) 표준 키 변환 및 원본 키 모두 포함 (중복 제거, 순서 유지)
    normalized: list[str] = []
    for k in raw_keys:
        if k not in normalized:
            normalized.append(k)
        for alias in KEY_ALIASES.get(k, []):
            if alias not in normalized:
                normalized.append(alias)

    return normalized


# ---------------------------------------------------------
# 3. LLM 프롬프트 주입용 텍스트 포맷터
# ---------------------------------------------------------
def format_cards_for_prompt(cards: list[dict[str, Any]], max_cards: int | None = None) -> str:
    """매칭된 지식 카드를 LLM 프롬프트에 바로 넣을 수 있는 텍스트로 변환합니다."""
    target_cards = cards[:max_cards] if max_cards else cards
    lines = ["[참고할 사주 해석 지식 카드]"]
    for i, c in enumerate(target_cards, 1):
        lines.append(
            f"\n{i}. ({c.get('id', '-')}) [{c.get('category')}] {c.get('target_key')} "
            f"(조건: {c.get('condition', '없음')})\n"
            f"   - 핵심: {c.get('core_meaning', '')}\n"
            f"   - 강점: {', '.join(c.get('strengths', []))}\n"
            f"   - 주의: {', '.join(c.get('cautions', []))}\n"
            f"   - 조언: {c.get('modern_advice', '')}"
        )
    return "\n".join(lines)


def format_case_studies_for_prompt(cases: list[dict[str, Any]]) -> str:
    """서적 실전 사주풀이 사례 및 AI 학습 규칙을 프롬프트용 텍스트로 포맷합니다."""
    if not cases:
        return ""
    lines = ["[서적 실전 사주풀이 사례 및 AI 학습 지침]"]
    for i, cs in enumerate(cases, 1):
        lines.append(
            f"\n{i}. ({cs.get('case_id', '-')}) {cs.get('title', '')}\n"
            f"   - 책 원리: {cs.get('book_analysis', {}).get('key_points', '')}\n"
            f"   - 실전 학습 규칙: {cs.get('ai_learning_rule', '')}"
        )
    return "\n".join(lines)


# ---------------------------------------------------------
# 4. 실제 만세력 엔진 연동 실행 테스트
# ---------------------------------------------------------
if __name__ == "__main__":
    db_path = ROOT_DIR / "02_knowledge_base" / "structured" / "book_01_merged.json"
    kb = SajuKnowledgeBase(db_path)

    # 샘플 생년월일시: 1990-05-15 14:30 남자 (양력)
    saju = calculate_saju(
        year=1990,
        month=5,
        day=15,
        hour=14,
        minute=30,
        gender="남",
    )

    p = saju["pillars"]
    print("=== 실제 만세력 계산 결과 (1990-05-15 14:30 남) ===")
    print(
        f"사주 4주: {p['year']['ganji']}({p['year']['ganji_kr']})년 "
        f"{p['month']['ganji']}({p['month']['ganji_kr']})월 "
        f"{p['day']['ganji']}({p['day']['ganji_kr']})일 "
        f"{p['hour']['ganji']}({p['hour']['ganji_kr']})시"
    )
    print(f"오행 분포: {saju['oh_summary']}")

    keys = extract_keys_from_saju(saju)
    # condition_filter="없음"으로 기본 핵심 카드만 우선 조회 (전체 조회 시 condition_filter=None)
    matched_base_cards = kb.match_cards(keys, condition_filter="없음")
    matched_all_cards = kb.match_cards(keys, condition_filter=None)

    print(f"\n추출된 검색 키 ({len(keys)}개): {keys}")
    print(f"매칭된 기본 카드 수 (condition='없음'): {len(matched_base_cards)}개")
    print(f"매칭된 전체 카드 수 (조건별 카드 포함): {len(matched_all_cards)}개\n")
    print(format_cards_for_prompt(matched_base_cards))
