"""정통 만세력 엔진(01_engine/python_src) 기반 확장 명리 분석 모듈.

- 오늘의 일진 운세 (compute_today_fortune)
- 올해 12개월 월운 점수 및 BEST/CAUTION (compute_monthly_fortune)
- 2인 궁합 정량 분석: 연인·배우자 / 직장·동업 (compute_compatibility)
- 주요 결정 택일·타이밍 시뮬레이터 (compute_auspicious_dates)
"""

from __future__ import annotations

import datetime
from typing import Any

from python_src import calculate_saju, get_sipsung
from python_src.saju_calc import get_jijanggan, get_sinsal12
from python_src.data import (
    GAN,
    GAN_KR,
    GAN_OH,
    HAP_CHUNG_PA_HYUNG_HAE,
    JI,
    JI_KR,
    JI_OH,
)

OH_NORM = {"木": "목", "火": "화", "土": "토", "金": "금", "金": "금", "水": "수"}
OH_COLOR_INFO = {
    "목": ("포레스트 그린 / 청록", "식물·우드 소품, 동쪽 방향 산책"),
    "화": ("버건디 / 코랄 레드", "따뜻한 조명, 활동적인 유산소 운동"),
    "토": ("샌드 베이지 / 머스타드", "도자기·흙 톤 소품, 규칙적인 식사"),
    "금": ("화이트 / 실버 그레이", "메탈 액세서리, 책상 미니멀 정리"),
    "수": ("딥 네이비 / 차콜 블랙", "충분한 수분 섭취, 조용한 독서·명상"),
}
OH_COLOR_HEX = {
    "목": "#1f7a4c",
    "화": "#c84b4b",
    "토": "#c9a25e",
    "금": "#d8dee9",
    "수": "#1e3a5f",
}

CHEONGAN_HAP_SET = {
    frozenset({0, 5}),  # 甲己
    frozenset({1, 6}),  # 乙庚
    frozenset({2, 7}),  # 丙辛
    frozenset({3, 8}),  # 丁壬
    frozenset({4, 9}),  # 戊癸
}

# 지지 인덱스(0=子..11=亥) 기준 삼합(생지, 왕지, 고지, 국명) & 방합 & 귀문관살
SAMHAP_IDX_TRIPLES: tuple[tuple[int, int, int, str, str], ...] = (
    (11, 3, 7, "해묘미 목국", "목"),  # 亥卯未
    (2, 6, 10, "인오술 화국", "화"),  # 寅午戌
    (5, 9, 1, "사유축 금국", "금"),   # 巳酉丑
    (8, 0, 4, "신자진 수국", "수"),   # 申子辰
)
BANGHAP_IDX_GROUPS: tuple[tuple[frozenset[int], str, str], ...] = (
    (frozenset({2, 3, 4}), "인묘진 동방목국", "목"),
    (frozenset({5, 6, 7}), "사오미 남방화국", "화"),
    (frozenset({8, 9, 10}), "신유술 서방금국", "금"),
    (frozenset({11, 0, 1}), "해자축 북방수국", "수"),
)
GUIMUN_IDX_PAIRS: tuple[frozenset[int], ...] = (
    frozenset({0, 9}),   # 子酉
    frozenset({1, 6}),   # 丑午
    frozenset({2, 7}),   # 寅未 (암합 동반 핵심)
    frozenset({3, 8}),   # 卯申
    frozenset({4, 11}),  # 辰亥
    frozenset({5, 10}),  # 巳戌
)
# 07장 육합 원리: 상생 육합(인해·진유) +8점, 상극·습기·열기 육합(자축·묘술·사신·오미) +4점 + 실제 오행 관계
YUKHAP_CH07_META: dict[frozenset[int], tuple[int, str]] = {
    frozenset({2, 11}): (8, "수생목 상생"),   # 寅亥
    frozenset({4, 9}):  (8, "토생금 상생"),   # 辰酉
    frozenset({0, 1}):  (4, "습토·수기"),     # 子丑
    frozenset({3, 10}): (4, "목극토 상극"),   # 卯戌
    frozenset({5, 8}):  (4, "화극금 상극"),   # 巳申
    frozenset({6, 7}):  (4, "남방 화열기"),   # 午未
}
AMHAP_GANJI_SET: set[str] = {"戊子", "丁亥", "壬午", "辛巳"}
AMHAP_JI_IDX_PAIRS: tuple[frozenset[int], ...] = (
    frozenset({0, 10}),  # 子戌
    frozenset({1, 2}),   # 丑寅
    frozenset({3, 8}),   # 卯申
    frozenset({6, 11}),  # 午亥
    frozenset({2, 7}),   # 寅未
)


def analyze_luck_interaction(
    saju_data: dict[str, Any],
    ext_gan_idx: int,
    ext_ji_idx: int,
) -> dict[str, Any]:
    """외부 행운(대운·년운·월운·일운) 간지 1개와 사주 원국 4기둥 간의 모든 합·충·형·파·해 및 살 분석."""
    pillars = saju_data["pillars"]
    pillar_labels = {"year": "년", "month": "월", "day": "일", "hour": "시"}
    active_keys = [k for k in ("year", "month", "day", "hour") if pillars[k].get("ji_idx") is not None]

    day_gan_idx = pillars["day"]["gan_idx"]
    day_ji_idx = pillars["day"]["ji_idx"]
    sipsung = get_sipsung(day_gan_idx, ext_gan_idx)
    if sipsung == "비겁":
        sipsung = "겁재"

    natal_jis = [pillars[k]["ji_idx"] for k in active_keys]
    natal_ji_set = set(natal_jis)
    ext_map = HAP_CHUNG_PA_HYUNG_HAE[ext_ji_idx]
    ext_ji_char = JI[ext_ji_idx]
    ext_gan_char = GAN[ext_gan_idx]

    cheongan_hap: list[str] = []
    samhap_events: list[str] = []
    banghap_events: list[str] = []
    amhap_events: list[str] = []
    hcp_events: list[str] = []
    shinsal_events: list[str] = []

    # 1) 천간합 (원국 4천간 대상) & 간지/지지 암합 (08장 원리)
    for k in active_keys:
        g_idx = pillars[k].get("gan_idx")
        if g_idx is not None and frozenset({ext_gan_idx, g_idx}) in CHEONGAN_HAP_SET:
            cheongan_hap.append(f"{pillar_labels[k]}간 천간합({ext_gan_char}{GAN[g_idx]})")
    if (ext_gan_char + ext_ji_char) in AMHAP_GANJI_SET:
        amhap_events.append(f"간지 암합({ext_gan_char}{ext_ji_char})")
    for k in active_keys:
        t_ji = pillars[k]["ji_idx"]
        if frozenset({ext_ji_idx, t_ji}) in AMHAP_JI_IDX_PAIRS:
            amhap_events.append(f"{pillar_labels[k]}지 지지암합({ext_ji_char}{JI[t_ji]})")

    # 2) 삼합 완성(원국 2자 + 행운 1자) 및 유효 반합 형성(왕지 포함 1자 + 행운 1자)
    for saeng, wang, go, guk_name, _ in SAMHAP_IDX_TRIPLES:
        triple = {saeng, wang, go}
        if ext_ji_idx not in triple:
            continue
        others = triple - {ext_ji_idx}
        if others.issubset(natal_ji_set):
            samhap_events.append(f"삼합 완성({guk_name} · {ext_ji_char} 합류)")
        elif ext_ji_idx == wang and (saeng in natal_ji_set or go in natal_ji_set):
            partner = JI[saeng] if saeng in natal_ji_set else JI[go]
            samhap_events.append(f"반합 형성({ext_ji_char}{partner} · {guk_name})")
        elif ext_ji_idx in (saeng, go) and wang in natal_ji_set:
            samhap_events.append(f"반합 형성({ext_ji_char}{JI[wang]} · {guk_name})")

    # 3) 방합 완성(원국 2자 + 행운 1자)
    for b_group, b_name, _ in BANGHAP_IDX_GROUPS:
        if ext_ji_idx in b_group and (b_group - {ext_ji_idx}).issubset(natal_ji_set):
            banghap_events.append(f"방합 완성({b_name} · {ext_ji_char} 합류)")

    # 4) 지지 육합·충·형·파·해 및 천극지충 (원국 4지지 대상)
    oh_ke_pairs = {frozenset({"목", "토"}), frozenset({"토", "수"}), frozenset({"수", "화"}), frozenset({"화", "금"}), frozenset({"금", "목"})}
    ext_gan_oh_kr = OH_NORM[GAN_OH[ext_gan_idx][0]]
    for k in active_keys:
        t_ji = pillars[k]["ji_idx"]
        t_gan = pillars[k].get("gan_idx")
        lbl = f"{pillar_labels[k]}지"
        if ext_map["합"] == t_ji:
            _, oh_note = YUKHAP_CH07_META.get(frozenset({ext_ji_idx, t_ji}), (4, "오행 생극"))
            hcp_events.append(f"{lbl} 육합({ext_ji_char}{JI[t_ji]} · {oh_note})")
        if ext_map["충"] == t_ji:
            is_cgc = False
            if t_gan is not None:
                t_gan_oh_kr = OH_NORM[GAN_OH[t_gan][0]]
                if frozenset({ext_gan_oh_kr, t_gan_oh_kr}) in oh_ke_pairs:
                    is_cgc = True
            if is_cgc:
                hcp_events.append(f"{pillar_labels[k]}주 천극지충({ext_gan_char}{ext_ji_char}↔{GAN[t_gan]}{JI[t_ji]})")
            else:
                hcp_events.append(f"{lbl} 충({ext_ji_char}{JI[t_ji]})")
        if ext_map["형"] == t_ji and ext_ji_idx != t_ji:
            hcp_events.append(f"{lbl} 형({ext_ji_char}{JI[t_ji]})")
        if ext_ji_idx == t_ji and ext_ji_idx in (4, 6, 9, 11):  # 辰辰·午午·酉酉·亥亥 자형(自刑)
            hcp_events.append(f"{lbl} 자형({ext_ji_char}{JI[t_ji]})")
        if ext_map["파"] == t_ji:
            hcp_events.append(f"{lbl} 파({ext_ji_char}{JI[t_ji]})")
        if ext_map["해"] == t_ji:
            hcp_events.append(f"{lbl} 해({ext_ji_char}{JI[t_ji]})")

    # 4-b) 3글자 삼형 완성 (인사신 2,5,8 / 축술미 1,10,7)
    for sh_triple, sh_name in (({2, 5, 8}, "인사신 삼형 완성"), ({1, 10, 7}, "축술미 삼형 완성")):
        if ext_ji_idx in sh_triple and (sh_triple - {ext_ji_idx}).issubset(natal_ji_set):
            hcp_events.append(f"{sh_name}({ext_ji_char} 합류)")

    # 5) 공망 · 원진살 · 양인살 · 귀문관살 · 12신살
    extra = saju_data.get("extra", {})
    if ext_ji_char in (extra.get("gongmang") or []):
        shinsal_events.append(f"공망({ext_ji_char}): 문서·계약·약속 무산 주의")
    if extra.get("wonjin") and ext_ji_char == extra.get("wonjin"):
        shinsal_events.append(f"원진살({ext_ji_char}): 이사·가족/대인 다툼 주의")
    if extra.get("yangin") and ext_ji_char == extra.get("yangin"):
        shinsal_events.append(f"양인({ext_ji_char}): 강한 추진력·과격함 조절")
    for k in active_keys:
        t_ji = pillars[k]["ji_idx"]
        if frozenset({ext_ji_idx, t_ji}) in GUIMUN_IDX_PAIRS:
            note = "(인미 암합 동반)" if frozenset({ext_ji_idx, t_ji}) == frozenset({2, 7}) else ""
            shinsal_events.append(f"{pillar_labels[k]}지 귀문관({ext_ji_char}{JI[t_ji]}){note}")
    s12_by_day = get_sinsal12(day_ji_idx, ext_ji_idx)
    if s12_by_day in ("역마살", "도화살", "화개살", "장성살", "겁살", "재살"):
        shinsal_events.append(f"일지기준 {s12_by_day}")

    all_tags = cheongan_hap + samhap_events + banghap_events + amhap_events + hcp_events + shinsal_events
    return {
        "ganji": ext_gan_char + ext_ji_char,
        "ganji_kr": GAN_KR[ext_gan_idx] + JI_KR[ext_ji_idx],
        "sipsung": sipsung,
        "cheongan_hap": cheongan_hap,
        "samhap": samhap_events,
        "banghap": banghap_events,
        "amhap": amhap_events,
        "hcp": hcp_events,
        "shinsal": shinsal_events,
        "all_tags": all_tags,
    }

SIPSUNG_TODAY_HINT = {
    "비견": "주체성과 추진력이 살아나는 날입니다. 주도적으로 일정을 이끌어 보세요.",
    "겁재": "경쟁심이 자극되는 날입니다. 무리한 자존심 싸움보다 협업 분담이 유리합니다.",
    "식신": "아이디어와 실행 집중력이 좋은 날입니다. 기획·창작·학습에 몰입하기 좋습니다.",
    "상관": "표현력과 순발력이 빛나는 날입니다. 다만 직설적 언행은 한 박자 조절하세요.",
    "편재": "활동 범위와 기회의 폭이 넓어지는 날입니다. 네트워킹·영업·새로운 시도에 유리합니다.",
    "정재": "안정과 실속을 챙기기 좋은 날입니다. 재무 점검·계약 정리·루틴 관리에 최적입니다.",
    "편관": "책임감과 돌파력이 요구되는 날입니다. 중요한 과제를 정면 돌파하되 과로는 피하세요.",
    "정관": "신뢰와 질서가 빛나는 날입니다. 보고·미팅·공식 일정에서 좋은 평가를 얻기 쉽습니다.",
    "편인": "직관과 통찰이 깊어지는 날입니다. 혼자만의 정리 시간이나 전략 구상에 적합합니다.",
    "정인": "도움과 안정감이 들어오는 날입니다. 멘토·주변인의 조언을 경청하면 길이 열립니다.",
}

PURPOSE_GOOD_SIPSUNG = {
    "계약/비즈니스": {"정재", "편재", "정관", "정인"},
    "이직/면접": {"정관", "편관", "정인", "식신"},
    "창업/오픈": {"편재", "식신", "비견", "정재"},
    "이사/이동": {"편재", "정인", "식신", "정재"},
    "고백/중요미팅": {"정재", "정관", "식신", "정인"},
}


def _deficient_elements(oh_summary: dict[str, int]) -> set[str]:
    norm_counts = {"목": 0, "화": 0, "토": 0, "금": 0, "수": 0}
    for k, v in oh_summary.items():
        nk = OH_NORM.get(k)
        if nk:
            norm_counts[nk] += int(v)
    min_val = min(norm_counts.values())
    return {k for k, v in norm_counts.items() if v == min_val or v == 0}


def _excess_elements(oh_summary: dict[str, int]) -> set[str]:
    norm_counts = {"목": 0, "화": 0, "토": 0, "금": 0, "수": 0}
    for k, v in oh_summary.items():
        nk = OH_NORM.get(k)
        if nk:
            norm_counts[nk] += int(v)
    return {k for k, v in norm_counts.items() if v >= 3}


def _score_stem_branch_against_chart(
    saju_data: dict[str, Any],
    ext_gan_idx: int,
    ext_ji_idx: int,
) -> tuple[int, list[str], str]:
    """외부 간지(일진/월건/대운)가 내 원국과 만났을 때의 정량 점수 및 근거 태그 산출."""
    pillars = saju_data["pillars"]
    day_gan_idx = pillars["day"]["gan_idx"]
    day_ji_idx = pillars["day"]["ji_idx"]
    month_ji_idx = pillars["month"]["ji_idx"]
    year_ji_idx = pillars["year"]["ji_idx"]

    sipsung = get_sipsung(day_gan_idx, ext_gan_idx)
    if sipsung == "비겁":
        sipsung = "겁재"

    score = 72
    reasons: list[str] = []

    # 1) 부족/과다 오행 보완 여부
    ext_g_oh = OH_NORM[GAN_OH[ext_gan_idx][0]]
    ext_j_oh = OH_NORM[JI_OH[ext_ji_idx][0]]
    def_elems = _deficient_elements(saju_data.get("oh_summary", {}))
    exc_elems = _excess_elements(saju_data.get("oh_summary", {}))

    if ext_g_oh in def_elems:
        score += 7
        reasons.append(f"부족 오행({ext_g_oh}) 천간 보완")
    if ext_j_oh in def_elems:
        score += 9
        reasons.append(f"부족 오행({ext_j_oh}) 지지 보완")
    if ext_j_oh in exc_elems:
        score -= 5
        reasons.append(f"과다 오행({ext_j_oh}) 중첩")

    # 2) 통합 행운 상호작용 분석 (천간합·삼합완성/반합·방합·육합·충·형·파·해·공망·원진·귀문관·12신살)
    inter = analyze_luck_interaction(saju_data, ext_gan_idx, ext_ji_idx)
    if inter["cheongan_hap"]:
        score += 6
        reasons.extend(inter["cheongan_hap"][:1])
    for ev in inter["samhap"]:
        score += 12 if "완성" in ev else 6
        reasons.append(ev)
    for ev in inter["banghap"]:
        score += 10
        reasons.append(ev)
    for ev in inter["hcp"]:
        if "천극지충" in ev:
            score -= 8
            reasons.append(ev)
        elif "삼형 완성" in ev:
            score -= 14
            reasons.append(ev)
        elif "자형" in ev:
            score -= 6
            reasons.append(ev)

    # 3) 지지 합·충·형·파·해 (일지 가중치 최대, 월지·년지 보조)
    ext_map = HAP_CHUNG_PA_HYUNG_HAE[ext_ji_idx]
    for label, target_ji, weight in (("일지", day_ji_idx, 1.0), ("월지", month_ji_idx, 0.7), ("년지", year_ji_idx, 0.4)):
        if target_ji is None:
            continue
        if ext_map["합"] == target_ji:
            base_pts, oh_note = YUKHAP_CH07_META.get(frozenset({ext_ji_idx, target_ji}), (4, "오행 생극"))
            score += int(base_pts * weight)
            reasons.append(f"{label} 육합({JI[ext_ji_idx]}{JI[target_ji]} · {oh_note})")
        if ext_map["충"] == target_ji:
            score -= int(14 * weight)
            reasons.append(f"{label} 충({JI[ext_ji_idx]}{JI[target_ji]})")
        if ext_map["형"] == target_ji and ext_ji_idx != target_ji:
            score -= int(8 * weight)
            reasons.append(f"{label} 형({JI[ext_ji_idx]}{JI[target_ji]})")
        if ext_map["파"] == target_ji:
            score -= int(5 * weight)
            reasons.append(f"{label} 파({JI[ext_ji_idx]}{JI[target_ji]})")
        if ext_map["해"] == target_ji:
            score -= int(5 * weight)
            reasons.append(f"{label} 해({JI[ext_ji_idx]}{JI[target_ji]})")

    # 4) 사주자 공망(空亡)·원진살(怨嗔殺)·귀문관살·12신살 작용 반영
    for ev in inter["shinsal"]:
        if ev.startswith("공망"):
            score -= 12
        elif ev.startswith("원진살"):
            score -= 12
        elif "귀문관" in ev:
            score -= 5
        reasons.append(ev)

    # 5) 십성 기본 안정 가중치
    if sipsung in ("정재", "정관", "정인", "식신"):
        score += 4
    elif sipsung in ("편재", "편인"):
        score += 2
    elif sipsung in ("겁재", "상관", "편관"):
        score -= 2

    score = max(35, min(98, score))
    if not reasons:
        reasons.append(f"{sipsung} 기운의 무난한 흐름")
    return score, reasons, sipsung


def compute_today_fortune(
    saju_data: dict[str, Any],
    target_date: datetime.date | None = None,
) -> dict[str, Any]:
    """오늘(또는 지정일)의 일진과 내 원국을 대조해 오늘의 운세 산출."""
    dt = target_date or datetime.date.today()
    today_chart = calculate_saju(
        year=dt.year,
        month=dt.month,
        day=dt.day,
        hour=12,
        minute=0,
        gender="남",
        daeun_count=5,
    )
    tp = today_chart["pillars"]["day"]
    score, reasons, sipsung = _score_stem_branch_against_chart(
        saju_data, tp["gan_idx"], tp["ji_idx"]
    )

    def_elems = sorted(_deficient_elements(saju_data.get("oh_summary", {})))
    lucky_oh = def_elems[0] if def_elems else OH_NORM[GAN_OH[tp["gan_idx"]][0]]
    lucky_color, lucky_tip = OH_COLOR_INFO[lucky_oh]
    lucky_color_hex = OH_COLOR_HEX.get(lucky_oh, "#334155")

    # 어제 일진 점수 대비 변화량 계산
    ydt = dt - datetime.timedelta(days=1)
    y_chart = calculate_saju(
        year=ydt.year,
        month=ydt.month,
        day=ydt.day,
        hour=12,
        minute=0,
        gender="남",
        daeun_count=5,
    )
    yp = y_chart["pillars"]["day"]
    y_score, _, _ = _score_stem_branch_against_chart(saju_data, yp["gan_idx"], yp["ji_idx"])
    score_diff = score - y_score
    if score_diff > 0:
        yesterday_compare = f"어제({y_score}점)보다 +{score_diff}점 올라간 활기찬 흐름이에요."
    elif score_diff < 0:
        yesterday_compare = f"어제({y_score}점)보다 {score_diff}점 차분해진 흐름이에요. 속도를 조절해 보세요."
    else:
        yesterday_compare = f"어제({y_score}점)와 비슷한 안정적인 흐름이 이어져요."

    # 영역별 6대 세부 점수 (전체운·재물운·사업운·금전운·애정운·건강운)
    work_score = min(98, max(40, score + (6 if sipsung in ("정관", "편관", "식신", "정인") else -2)))
    money_score = min(98, max(40, score + (7 if sipsung in ("정재", "편재") else (-4 if sipsung == "겁재" else 0))))
    cashflow_score = min(98, max(40, score + (5 if sipsung in ("정재", "식신") else (-5 if sipsung in ("겁재", "상관") else 1))))
    love_score = min(98, max(40, score + (6 if any("합" in r for r in reasons) else (-5 if any("충" in r for r in reasons) else 0))))
    health_score = min(98, max(40, score + (-6 if any("충" in r or "형" in r for r in reasons) else 3)))

    oh_lucky_nums = {"목": [3, 8], "화": [2, 7], "토": [5, 10], "금": [4, 9], "수": [1, 6]}
    lucky_numbers = oh_lucky_nums.get(lucky_oh, [3, 8])

    has_chung_hyung = any("충" in r or "형" in r for r in reasons)
    has_hap = any("합" in r for r in reasons)
    has_gongmang = any("공망" in r for r in reasons)

    guide = SIPSUNG_DEEP_GUIDE.get(sipsung, SIPSUNG_DEEP_GUIDE["정인"])
    day_gan_idx = saju_data["pillars"]["day"]["gan_idx"]
    jjg = get_jijanggan(tp["ji_idx"], 15)
    main_br_stem = (jjg.get("stems") or [""])[-1]
    branch_sipsung = sipsung
    if main_br_stem in GAN:
        bs = get_sipsung(day_gan_idx, GAN.index(main_br_stem))
        branch_sipsung = "겁재" if bs == "비겁" else bs
    br_guide = SIPSUNG_DEEP_GUIDE.get(branch_sipsung, guide)

    opportunities, risks, inter_narrative = _describe_luck_events(reasons, sipsung, "오늘")

    # 길시 추천 (일지와 합하는 지지 시진)
    day_ji_idx = saju_data["pillars"]["day"]["ji_idx"]
    hap_ji_idx = HAP_CHUNG_PA_HYUNG_HAE[day_ji_idx]["합"]
    sijin_ranges = [
        "23:30~01:30 (자시)", "01:30~03:30 (축시)", "03:30~05:30 (인시)", "05:30~07:30 (묘시)",
        "07:30~09:30 (진시)", "09:30~11:30 (사시)", "11:30~13:30 (오시)", "13:30~15:30 (미시)",
        "15:30~17:30 (신시)", "17:30~19:30 (유시)", "19:30~21:30 (술시)", "21:30~23:30 (해시)",
    ]
    lucky_time_str = sijin_ranges[hap_ji_idx]

    # 시간대별 상세 흐름 (오전 · 오후 · 저녁)
    morning_detail = (
        f"오전에는 천간 '{sipsung}'의 기운이 먼저 열립니다. "
        f"{'머리가 맑고 집중력이 살아나는 흐름이므로 가장 중요한 결정·보고·핵심 업무를 오전에 먼저 끝내두면 하루가 매우 수월해집니다.' if score >= 75 else '오전 초반에는 서두르기보다 오늘 할 일의 우선순위를 3가지로 추리고 약속·서류 누락이 없는지 점검하며 워밍업하는 편이 유리합니다.'}"
    )
    afternoon_detail = (
        f"오후에는 지지 '{branch_sipsung}'의 기운과 대인·실무 흐름이 본격적으로 움직입니다. "
        f"{'외부 미팅·협의·영업·계약처럼 사람과 부딪치는 일정에서 좋은 반응이 나오기 쉽습니다. 특히 ' + lucky_time_str + ' 전후를 핵심 승부 시간으로 써보세요.' if (has_hap or score >= 76) else '예상치 못한 일정 변경이나 자잘한 변수가 끼어들 수 있으니, 오후 일정 사이에는 15~20분씩 여유 버퍼를 두고 대응하는 편이 안전합니다.'}"
    )
    evening_detail = (
        f"저녁에는 하루 동안 쓴 기운을 정리하고 컨디션을 회복하는 구간입니다. "
        f"{'가까운 사람과 가볍게 식사하거나 안부를 나누며 좋은 기운을 이어가기에 좋습니다.' if love_score >= 74 else '피로가 쌓이면 말투가 날카로워지기 쉬우니 무리한 모임·야근을 줄이고 따뜻한 휴식과 수면으로 하루를 마무리하세요.'}"
    )
    time_slot_flow = {
        "morning": morning_detail,
        "afternoon": afternoon_detail,
        "evening": evening_detail,
    }

    summary_parts = [
        f"{dt.isoformat()}({tp['ganji']}({tp['ganji_kr']})일)은 '{guide['theme']}'의 기운이 흐르는 하루입니다.",
        SIPSUNG_TODAY_HINT.get(sipsung, guide["overview"]),
    ]
    if branch_sipsung != sipsung:
        summary_parts.append(f"오전에는 {sipsung}의 기운이 주도하고, 오후로 갈수록 {branch_sipsung}({br_guide['theme'].split(' · ')[0]})의 현실적인 결과로 이어집니다.")
    if inter_narrative:
        summary_parts.append(inter_narrative)
    summary_parts.append(f"오늘의 추천 시간대인 {lucky_time_str}에 가장 중요한 일정을 배치하면 실속이 커집니다.")

    category_details = [
        {
            "key": "overall",
            "label": "오늘 총운",
            "score": score,
            "score_text": f"100점 만점에 {score}점",
            "reading": f"{SIPSUNG_TODAY_HINT.get(sipsung, '')} {inter_narrative or '큰 변수 없이 계획한 흐름대로 하루를 이끌어가기 좋은 날입니다.'} {yesterday_compare}",
        },
        {
            "key": "wealth",
            "label": "재물 · 수익운",
            "score": money_score,
            "score_text": f"100점 만점에 {money_score}점",
            "reading": (
                f"{guide['wealth_good']} 미뤄둔 정산·거래 조건 확인이나 자산 점검을 오늘 처리하면 실속이 남습니다."
                if money_score >= 75 else
                f"{guide['wealth_caution']} 오늘 들어오는 수익 제안이나 큰 지출은 즉결하지 말고 하루만 더 비교해 보세요."
            ),
        },
        {
            "key": "career",
            "label": "사업 · 일운",
            "score": work_score,
            "score_text": f"100점 만점에 {work_score}점",
            "reading": (
                f"{guide['career_good']} 중요한 보고·제안·미팅을 {lucky_time_str} 전후에 맞추면 설득력과 신뢰도가 한층 높아집니다."
                if work_score >= 75 else
                f"{guide['career_caution']} 오늘은 새로운 일을 무리하게 벌이기보다 진행 중인 과제의 빈틈을 마감하는 데 집중하세요."
            ),
        },
        {
            "key": "cashflow",
            "label": "금전 · 소비운",
            "score": cashflow_score,
            "score_text": f"100점 만점에 {cashflow_score}점",
            "reading": (
                f"{guide['cashflow']} 오늘 지출은 꼭 필요한 항목 위주로 깔끔하게 정리되어 만족도가 높습니다."
                if cashflow_score >= 74 else
                f"{guide['cashflow']} 기분 전환용 즉흥 결제만 한 번 멈춰도 오늘 지갑이 훨씬 가벼워지지 않습니다."
            ),
        },
        {
            "key": "love",
            "label": "애정 · 관계운",
            "score": love_score,
            "score_text": f"100점 만점에 {love_score}점",
            "reading": (
                f"{guide['love_good']} 가까운 연인·가족·동료에게 먼저 짧은 안부나 감사 인사를 건네면 관계가 한층 부드러워집니다."
                if love_score >= 75 else
                f"{guide['love_caution']} 사소한 말투 차이로 서운함이 생기기 쉬운 날이니 결론을 서두르지 말고 상대 이야기를 끝까지 들어보세요."
            ),
        },
        {
            "key": "health",
            "label": "건강 · 컨디션운",
            "score": health_score,
            "score_text": f"100점 만점에 {health_score}점",
            "reading": f"{guide['health']} 건강 관련 내용은 참고용이며, 컨디션 이상이 이어지면 전문가와 상담하세요.",
        },
    ]

    # 생활 택일 태그 (단정 금지 — '비교적 무난한 날' 수준으로 표현)
    daily_auspicious_tags: list[str] = []
    if score >= 76 and not has_chung_hyung and not has_gongmang:
        daily_auspicious_tags.append("이사·이동 비교적 무난한 날")
    if sipsung in ("식신", "정인", "정재", "편재") and not has_chung_hyung:
        daily_auspicious_tags.append("이발·이미지 정돈 비교적 무난한 날")
    if (has_hap or sipsung in ("정관", "정재", "정인")) and not has_gongmang:
        daily_auspicious_tags.append("미팅·약속 비교적 무난한 날")
    if not daily_auspicious_tags:
        daily_auspicious_tags.append("무리한 일정보다 정리·휴식에 어울리는 날")

    caution_tip = (
        f"오늘은 {risks[0]}에 유의하세요. 갑작스러운 일정 변경이나 서류 누락이 생길 수 있으니 약속 시간과 조건을 출발 전 한 번 더 확인하세요."
        if (has_chung_hyung or has_gongmang) else
        f"흐름이 무난할수록 방심하기 쉽습니다. {risks[0]}만 가볍게 경계하고 중요한 약속은 메모로 남겨두면 실수가 없습니다."
    )
    action_tip = f"오늘은 {lucky_color} 계열 소품이나 '{lucky_tip}' 루틴을 챙기고, 길시인 {lucky_time_str} 전후에 가장 중요한 일 1가지를 집중 처리해 보세요."

    return {
        "date": dt.isoformat(),
        "iljin": {
            "ganji": tp["ganji"],
            "ganji_kr": tp["ganji_kr"],
            "gan_oh": tp["oh"]["gan"]["element"],
            "ji_oh": tp["oh"]["ji"]["element"],
        },
        "sipsung": sipsung,
        "branch_sipsung": branch_sipsung,
        "theme": guide["theme"],
        "overall_score": score,
        "score_text": f"100점 만점에 {score}점",
        "yesterday_score": y_score,
        "score_diff": score_diff,
        "yesterday_compare": yesterday_compare,
        "sub_scores": {
            "업무·학업": work_score,
            "재물·소비": money_score,
            "대인·애정": love_score,
            "건강·컨디션": health_score,
        },
        "time_slot_flow": time_slot_flow,
        "key_events": {
            "opportunities": opportunities,
            "risks": risks,
        },
        "category_details": category_details,
        "reasons": reasons,
        "summary": " ".join(summary_parts),
        "lucky_time": lucky_time_str,
        "lucky_oh": lucky_oh,
        "lucky_color": lucky_color,
        "lucky_color_hex": lucky_color_hex,
        "lucky_numbers": lucky_numbers,
        "lucky_action": lucky_tip,
        "caution_tip": caution_tip,
        "action_tip": action_tip,
        "daily_auspicious_tags": daily_auspicious_tags,
    }


def _pick_month_key_dates(
    saju_data: dict[str, Any],
    year: int,
    month: int,
) -> tuple[list[str], list[str]]:
    """지정 연·월의 전체 일진을 O(1)로 산출해 길일 TOP 3와 주의일 TOP 2를 구체 날짜 문자열로 반환."""
    import calendar as pycal

    base_dt = datetime.date(2000, 1, 1)  # 戊午 (gan=4, ji=6)
    _, num_days = pycal.monthrange(year, month)
    wd_kr = "월화수목금토일"
    scored: list[tuple[int, int, str, bool]] = []
    for d in range(1, num_days + 1):
        dt = datetime.date(year, month, d)
        diff = (dt - base_dt).days
        g_idx = (4 + diff) % 10
        j_idx = (6 + diff) % 12
        sc, reasons, _ = _score_stem_branch_against_chart(saju_data, g_idx, j_idx)
        has_ch = any("충(" in r or "형(" in r or "천극지충" in r or "공망" in r for r in reasons)
        lbl = f"{month}월 {d}일({wd_kr[dt.weekday()]})"
        scored.append((sc, d, lbl, has_ch))

    best_pool = sorted(scored, key=lambda x: (-x[0], 1 if x[3] else 0, x[1]))
    caut_pool = sorted(scored, key=lambda x: (x[0], 0 if x[3] else 1, x[1]))
    best_dates = [x[2] for x in best_pool[:3]]
    best_days_set = {x[1] for x in best_pool[:3]}
    caution_dates = [x[2] for x in caut_pool if x[1] not in best_days_set][:2]
    return best_dates, caution_dates


def compute_period_fortunes(
    saju_data: dict[str, Any],
    target_date: datetime.date | None = None,
) -> dict[str, Any]:
    """일운(선택일)·주간운(이번 주 7일)·달운(이번 달) 유료급 심층 풀이 + 6대 분야 차트 통합 반환."""
    dt = target_date or datetime.date.today()
    daily = compute_today_fortune(saju_data, target_date=dt)

    # 주간운: dt가 속한 주(월~일 7일) 평균 점수 및 최고/주의 요일 산출
    week_start = dt - datetime.timedelta(days=dt.weekday())
    week_days: list[dict[str, Any]] = []
    for offset in range(7):
        d_cur = week_start + datetime.timedelta(days=offset)
        c_cur = calculate_saju(year=d_cur.year, month=d_cur.month, day=d_cur.day, hour=12, minute=0, gender="남", daeun_count=5)
        p_cur = c_cur["pillars"]["day"]
        sc_cur, r_cur, ss_cur = _score_stem_branch_against_chart(saju_data, p_cur["gan_idx"], p_cur["ji_idx"])
        week_days.append({"date": d_cur.isoformat(), "weekday": "월화수목금토일"[d_cur.weekday()], "score": sc_cur, "sipsung": ss_cur, "reasons": r_cur})

    wk_avg = round(sum(x["score"] for x in week_days) / 7)
    wk_best = max(week_days, key=lambda x: x["score"])
    wk_low = min(week_days, key=lambda x: x["score"])
    wk_guide = SIPSUNG_DEEP_GUIDE.get(wk_best["sipsung"], SIPSUNG_DEEP_GUIDE["정인"])
    wk_cats = [
        {"key": "overall", "label": "주간 총운", "score": wk_avg, "score_text": f"100점 만점에 {wk_avg}점",
         "reading": f"이번 주(평균 {wk_avg}점)는 {wk_best['weekday']}요일({wk_best['date']} · {wk_best['score']}점)에 추진력과 기회가 가장 밝게 열리고, {wk_low['weekday']}요일({wk_low['score']}점)은 숨을 고르며 점검하기 좋은 리듬입니다. 강약이 뚜렷하므로 핵심 일정을 좋은 요일에 몰아 배치하면 효율이 크게 올라갑니다."},
        {"key": "wealth", "label": "재물 · 수익운", "score": min(98, max(40, wk_avg + 2)), "score_text": f"100점 만점에 {min(98, max(40, wk_avg + 2))}점",
         "reading": f"{wk_guide['wealth_good'] if wk_avg >= 74 else wk_guide['wealth_caution']} 중요한 결제·계약·정산은 {wk_best['weekday']}요일 전후에 처리하는 편이 유리합니다."},
        {"key": "career", "label": "사업 · 일운", "score": min(98, max(40, wk_avg + 3)), "score_text": f"100점 만점에 {min(98, max(40, wk_avg + 3))}점",
         "reading": f"{wk_guide['career_good'] if wk_avg >= 74 else wk_guide['career_caution']} 발표·보고·중요 미팅은 {wk_best['weekday']}요일에 맞추고, {wk_low['weekday']}요일은 내부 정리와 자료 보완에 쓰세요."},
        {"key": "cashflow", "label": "금전 · 소비운", "score": min(98, max(40, wk_avg - 1)), "score_text": f"100점 만점에 {min(98, max(40, wk_avg - 1))}점",
         "reading": f"{wk_guide['cashflow']} 주중 자잘한 지출이 쌓이지 않도록 이번 주 예산 상한을 월요일에 미리 정해 두세요."},
        {"key": "love", "label": "애정 · 관계운", "score": min(98, max(40, wk_avg + 1)), "score_text": f"100점 만점에 {min(98, max(40, wk_avg + 1))}점",
         "reading": f"{wk_guide['love_good'] if wk_avg >= 74 else wk_guide['love_caution']} {wk_best['weekday']}요일 전후에 가까운 사람과 식사나 대화를 나누면 관계 온기가 살아납니다."},
        {"key": "health", "label": "건강 · 컨디션운", "score": min(98, max(40, wk_avg)), "score_text": f"100점 만점에 {min(98, max(40, wk_avg))}점",
         "reading": f"컨디션이 다소 처지기 쉬운 {wk_low['weekday']}요일 전후에는 무리한 야근과 음주를 피하고 수면 시간을 30분만 더 확보해 보세요. {wk_guide['health']}"},
    ]
    weekly = {
        "period_label": f"{week_start.isoformat()} ~ {(week_start + datetime.timedelta(days=6)).isoformat()} (주간운)",
        "theme": f"최고의 날 {wk_best['weekday']}요일({wk_best['score']}점) · 숨 고르기 {wk_low['weekday']}요일({wk_low['score']}점)",
        "overall_score": wk_avg,
        "score_text": f"100점 만점에 {wk_avg}점",
        "summary": f"이번 주 전체 흐름은 100점 만점에 {wk_avg}점입니다. 기운이 가장 활기찬 {wk_best['weekday']}요일({wk_best['date']} · {wk_best['score']}점)에 핵심 미팅·계약·실행을 집중하고, 속도가 차분해지는 {wk_low['weekday']}요일({wk_low['date']} · {wk_low['score']}점)은 점검과 휴식으로 비워 두면 한 주 전체의 실속이 크게 높아집니다.",
        "key_events": {
            "opportunities": [
                f"{wk_best['weekday']}요일({wk_best['date']} · {wk_best['score']}점): 이번 주 가장 추진력이 좋은 승부일 — {wk_guide['opportunity_event']}",
                "주간 핵심 목표 2가지를 초반에 확정해 밀어가면 주말 전 뚜렷한 마감 성과 기대",
            ],
            "risks": [
                f"{wk_low['weekday']}요일({wk_low['date']} · {wk_low['score']}점): 피로 누적이나 사소한 변수 주의 — 즉흥 결정·큰 지출 보류 권장",
                wk_guide["risk_event"],
            ],
        },
        "category_details": wk_cats,
        "lucky_numbers": daily["lucky_numbers"],
        "caution_tip": f"{wk_low['weekday']}요일({wk_low['date']})에는 무리한 약속이나 즉흥 결정을 피하고 서류·일정을 한 번 더 확인하는 편이 안전합니다.",
        "action_tip": f"주 초반에 이번 주 핵심 목표 2가지를 메모하고, 기운이 가장 좋은 {wk_best['weekday']}요일에 집중 실행해 보세요.",
    }

    # 달운(이번 달): dt.year, dt.month 15일 기준 월건 심층 풀이
    mc = calculate_saju(year=dt.year, month=dt.month, day=15, hour=12, minute=0, gender="남", daeun_count=5)
    mp = mc["pillars"]["month"]
    m_score, m_reasons, m_ss = _score_stem_branch_against_chart(saju_data, mp["gan_idx"], mp["ji_idx"])
    m_guide = SIPSUNG_DEEP_GUIDE.get(m_ss, SIPSUNG_DEEP_GUIDE["정인"])
    m_opps, m_risks, m_inter = _describe_luck_events(m_reasons, m_ss, f"{dt.month}월")
    m_work = min(98, max(40, m_score + (5 if m_ss in ("정관", "편관", "식신", "정인") else -1)))
    m_money = min(98, max(40, m_score + (6 if m_ss in ("정재", "편재") else -1)))
    m_cash = min(98, max(40, m_score + (4 if m_ss in ("정재", "식신") else -3)))
    m_love = min(98, max(40, m_score + (5 if any("합" in r for r in m_reasons) else -2)))
    m_health = min(98, max(40, m_score + (-5 if any("충" in r or "형" in r for r in m_reasons) else 2)))
    mo_cats = [
        {"key": "overall", "label": "이달 총운", "score": m_score, "score_text": f"100점 만점에 {m_score}점",
         "reading": f"{dt.month}월은 '{m_guide['theme']}'의 흐름이 들어오는 달입니다. {m_guide['overview']} {m_inter}"},
        {"key": "wealth", "label": "재물 · 소비운", "score": m_money, "score_text": f"100점 만점에 {m_money}점",
         "reading": f"{m_guide['wealth_good'] if m_money >= 75 else m_guide['wealth_caution']} {m_guide['cashflow']}"},
        {"key": "career", "label": "사업 · 직장운", "score": m_work, "score_text": f"100점 만점에 {m_work}점",
         "reading": m_guide["career_good"] if m_work >= 75 else m_guide["career_caution"]},
        {"key": "love", "label": "연애 · 가정운", "score": m_love, "score_text": f"100점 만점에 {m_love}점",
         "reading": m_guide["love_good"] if m_love >= 75 else m_guide["love_caution"]},
        {"key": "children", "label": "자녀 · 가족운", "score": min(98, max(40, m_score + (4 if any("합" in r for r in m_reasons) else -2))), "score_text": f"100점 만점에 {min(98, max(40, m_score + (4 if any('합' in r for r in m_reasons) else -2)))}점",
         "reading": (
             "자녀의 학업·진로·성장 면에서 반가운 소식이 들리거나 가족 간 대화가 부드럽게 이어지기 좋은 달입니다. 칭찬과 응원으로 분위기를 살려 주세요."
             if m_score >= 74 else
             "자녀나 아랫사람과 의견 차이가 생기기 쉬운 달입니다. 지시나 잔소리보다 '네 생각은 어때?'라고 먼저 물어보는 태도가 갈등을 줄여 줍니다."
         )},
        {"key": "health", "label": "건강 · 컨디션운", "score": m_health, "score_text": f"100점 만점에 {m_health}점",
         "reading": f"{m_guide['health']} 건강 관련 내용은 참고용이며, 증상이 있으면 전문가와 상담하세요."},
        {"key": "gaeun", "label": "이달의 개운법", "score": m_score, "score_text": f"행운 오행 · {daily['lucky_oh']}",
         "reading": f"이달에는 {daily['lucky_color']} 계열 소품과 '{daily['lucky_action']}' 루틴을 가까이 두세요. {m_guide['strategy']}"},
    ]
    m_best_dates, m_caut_dates = _pick_month_key_dates(saju_data, dt.year, dt.month)
    m_best_str = ", ".join(m_best_dates)
    m_caut_str = ", ".join(m_caut_dates)
    monthly_current = {
        "period_label": f"{dt.year}년 {dt.month}월 월운 ({mp['ganji']}({mp['ganji_kr']})월 · {m_ss})",
        "theme": m_guide["theme"],
        "overall_score": m_score,
        "score_text": f"100점 만점에 {m_score}점",
        "summary": f"{dt.year}년 {dt.month}월({mp['ganji']}월)은 100점 만점에 {m_score}점이며 '{m_guide['theme']}'가 핵심입니다. {m_guide['overview']} {m_inter}".strip(),
        "best_dates": m_best_dates,
        "caution_dates": m_caut_dates,
        "key_events": {"opportunities": m_opps, "risks": m_risks},
        "category_details": mo_cats,
        "lucky_numbers": daily["lucky_numbers"],
        "caution_tip": f"이달 주의일({m_caut_str})에는 {m_risks[0]}에 유의하고, 중요한 계약·이동은 이달 길일({m_best_str})에 맞춰 진행해 보세요.",
        "action_tip": f"{m_guide['strategy']} 이달 가장 기운이 좋은 {m_best_str}에 핵심 목표를 집중 배치해 보세요.",
    }

    return {
        "daily": daily,
        "weekly": weekly,
        "monthly_current": monthly_current,
    }


SIPSUNG_DEEP_GUIDE: dict[str, dict[str, str]] = {
    "비견": {
        "theme": "주체성 강화 · 독립과 자립 · 내 기준을 세우는 시기",
        "overview": "스스로 중심을 잡고 주도권을 쥐려는 기운이 뚜렷해집니다. 남의 의견에 휘둘리기보다 내가 옳다고 믿는 방향으로 밀고 나갈 때 성과가 커집니다.",
        "wealth_good": "내 실력과 직접적인 노력이 그대로 수입으로 연결되는 흐름입니다. 동업이나 남의 손에 맡기기보다 단독 명의나 내가 직접 통제할 수 있는 자산·사업 구조에서 실속이 쌓입니다.",
        "wealth_caution": "주변 지인과의 공동 투자, 보증, 무리한 자존심 지출로 돈이 새기 쉬운 구간입니다. 수입이 들어와도 분배나 경쟁 비용이 커질 수 있으니 지갑과 계약 명의를 철저히 분리하세요.",
        "career_good": "독립적인 프로젝트, 1인 책임 직무, 프리랜서·전문직 영역에서 존재감이 크게 살아납니다. 내 이름을 걸고 추진하는 일일수록 평가와 권한이 함께 따라옵니다.",
        "career_caution": "동료나 경쟁자와 주도권 다툼이 생기기 쉬워 협업 피로가 커질 수 있습니다. 고집으로 밀어붙이기보다 역할과 권한의 경계를 문서로 명확히 해두는 편이 안전합니다.",
        "cashflow": "고정비 외에 모임·경조사·체면 지출이 늘기 쉬우므로 월별 지출 상한선을 미리 정해두세요. 남과 비교하는 소비만 줄여도 현금 여력이 눈에 띄게 달라집니다.",
        "love_good": "서로의 개성과 생활 리듬을 존중하는 대등한 파트너십이 잘 맞습니다. 취미나 목표를 함께 나누는 관계에서는 친구처럼 편안한 신뢰가 깊어집니다.",
        "love_caution": "내 방식대로만 이끌려다 배우자나 연인과 사소한 주도권 갈등이 생기기 쉽습니다. 옳고 그름을 따지기 전에 상대의 입장을 먼저 한 번 들어주는 여유가 필요합니다.",
        "health": "체력과 버티는 힘은 좋은 편이지만 스스로 무리하는 경향이 있어 근육 긴장·피로 누적이 찾아오기 쉽습니다. 주 2~3회 땀을 빼는 유산소 운동으로 에너지를 순환시키세요.",
        "opportunity_event": "독립·분가·단독 프로젝트 수주, 내 브랜드나 전문 영역을 확립할 기회",
        "risk_event": "동료·형제·지인과의 금전 마찰, 자존심 대립으로 인한 기회 손실",
        "strategy": "혼자서도 완결할 수 있는 핵심 무기를 하나 만들고, 돈과 계약만큼은 지인이라도 명확한 기준을 지키세요.",
    },
    "겁재": {
        "theme": "강한 승부욕 · 경쟁 돌파 · 재물 변동과 판 바꾸기",
        "overview": "주변과의 경쟁 구도가 뚜렷해지고 판을 크게 뒤집고 싶은 승부욕이 강하게 올라옵니다. 에너지를 잘 쓰면 단기간에 큰 돌파구를 열지만, 과열되면 손실도 커질 수 있는 양날의 시기입니다.",
        "wealth_good": "경쟁 입찰, 영업 확장, 과감한 구조 개편을 통해 큰 매출이나 목돈을 움직일 기회가 열립니다. 다만 들어온 돈이 머물도록 안전 자산으로 바로 묶어두는 장치가 필수입니다.",
        "wealth_caution": "예상치 못한 지출, 투자 손실, 지인의 금전 부탁이나 동업 트러블로 재물이 흩어지기 쉬운 구간입니다. '확실한 대박'처럼 보이는 제안일수록 한 발 물러서서 검증하세요.",
        "career_good": "위기 돌파, 신규 시장 개척, 치열한 경쟁 현장에서 남들보다 한 발 앞서는 추진력이 빛납니다. 어려운 과제를 맡아 해결하면 단번에 입지가 달라집니다.",
        "career_caution": "팀 내 알력이나 공적 가로채기, 성급한 이직 충동이 찾아올 수 있습니다. 감정적으로 판을 깨기보다 실적을 기록으로 남겨 내 몫을 단단히 지키세요.",
        "cashflow": "현금이 통장에 오래 머물지 않고 빠르게 빠져나가기 쉬운 흐름입니다. 급여나 매출이 들어오는 날 자동이체로 비상금·저축을 먼저 떼어두는 선저축 전략이 가장 효과적입니다.",
        "love_good": "강렬한 끌림과 활력이 살아나 관계에 새로운 자극이 생깁니다. 함께 활동적인 여행이나 공동 목표에 도전하면 열정이 긍정적으로 풀립니다.",
        "love_caution": "질투심이나 경쟁심, 제3자의 개입으로 관계가 예민해지기 쉽습니다. 배우자·연인에게 지기 싫어하는 말투만 줄여도 큰 다툼을 미리 막을 수 있습니다.",
        "health": "신경이 예민해지고 과로·수면 부족으로 열이 오르거나 혈압·심박 피로가 쌓이기 쉽습니다. 승부욕을 내려놓고 하루 20분이라도 완전히 쉬는 이완 루틴을 만드세요.",
        "opportunity_event": "경쟁을 뚫고 따내는 대형 성과, 위기를 기회로 바꾸는 과감한 전환",
        "risk_event": "갑작스러운 손재(지출·투자 손실), 동업·보증 분쟁, 주변인과의 갈등",
        "strategy": "돈을 지키기 위한 안전장치(분산·선저축)를 먼저 깔아두고, 강한 승부욕은 투자 도박이 아니라 내 실력과 영업력 확장에 쓰세요.",
    },
    "식신": {
        "theme": "꾸준한 생산력 · 전문성 숙성 · 실속과 복록이 쌓이는 시기",
        "overview": "억지로 애쓰지 않아도 아이디어가 자연스럽게 흐르고, 내가 만든 결과물이 차곡차곡 실속으로 돌아오는 안정적인 생산기입니다. 조급함을 버리고 꾸준히 쌓을수록 큰 복록이 열립니다.",
        "wealth_good": "내 기술·콘텐츠·서비스가 꾸준한 현금흐름을 만들어내는 알짜 재물운입니다. 한 방의 투기보다 정기 수익, 반복 매출, 장기 적립식 자산에서 탄탄한 성과가 납니다.",
        "wealth_caution": "편안함에 안주해 지출 관리가 느슨해지거나 취미·미식·여가 소비가 야금야금 커질 수 있습니다. 소소한 정기 구독과 생활비만 점검해도 저축률이 크게 올라갑니다.",
        "career_good": "기획·연구·개발·교육·창작·상담 등 내 전문성을 깊게 파고드는 일에서 높은 평가를 받습니다. 묵묵히 쌓은 포트폴리오가 자연스럽게 다음 기회로 이어집니다.",
        "career_caution": "속도가 다소 느려지거나 변화에 소극적일 수 있는 시기입니다. 완성도에만 매달려 마감이나 홍보 타이밍을 놓치지 않도록 중간 점검 일정을 잡아두세요.",
        "cashflow": "수입과 지출의 균형이 비교적 부드럽게 유지되는 시기입니다. 생활의 질을 높이면서도 전체 수입의 20~30%는 자동으로 쌓이도록 구조를 만들어두기 좋습니다.",
        "love_good": "따뜻하고 다정한 분위기가 살아나 연애·가정 모두 편안한 온기가 돕니다. 함께 맛있는 식사를 나누고 소소한 일상을 공유할수록 애정이 단단해집니다.",
        "love_caution": "표현을 아끼거나 너무 익숙해져 상대에게 무심하게 비칠 수 있습니다. 고마운 마음은 속으로만 두지 말고 짧은 말과 행동으로 자주 건네세요.",
        "health": "전반적으로 회복력이 좋은 편이나, 식복이 늘어 과식·체중 증가·소화기 부담이 생기기 쉽습니다. 규칙적인 식사량 조절과 가벼운 산책이 최고의 컨디션 관리법입니다.",
        "opportunity_event": "전문 자격·작품·서비스 출시, 꾸준한 수익원 확보, 가정 내 기쁜 경사",
        "risk_event": "안일함으로 인한 기회 지연, 과식·생활 리듬 느슨해짐",
        "strategy": "내가 가장 잘하는 한 우물을 깊게 파서 '잠자는 동안에도 가치를 만드는 결과물'을 남기는 데 집중하세요.",
    },
    "상관": {
        "theme": "탁월한 표현력 · 혁신과 반전 · 기존 틀을 깨는 변화의 시기",
        "overview": "감각이 예리해지고 기존의 답답한 틀을 바꾸고 싶은 혁신 에너지가 강하게 분출됩니다. 말·글·기획·트렌드 감각이 크게 빛나지만, 직설적인 언행과 권위 충돌을 다스리는 지혜가 관건입니다.",
        "wealth_good": "남들이 못 보는 틈새를 포착해 아이디어·마케팅·브랜딩·특수 기술로 빠른 수익을 올리기 좋습니다. 새로운 수익 모델이나 부업·창업 아이디어가 빛을 발합니다.",
        "wealth_caution": "기분이나 충동에 따라 일을 벌였다가 유지 비용이 커지거나, 구설·계약 분쟁으로 예상치 못한 비용이 나갈 수 있습니다. 새 시도는 작은 규모로 검증한 뒤 키우세요.",
        "career_good": "프레젠테이션, 영업, 디자인, 방송·미디어, 문제 해결 분야에서 독보적인 두각을 나타냅니다. 답답하던 조직이나 업무 방식을 새롭게 바꿀 전기가 마련됩니다.",
        "career_caution": "상사·조직·규정과 부딪히거나 참아왔던 불만이 터져 이직·퇴사 충동이 강해질 수 있습니다. 대안 없이 감정적으로 사표를 던지기보다 다음 자리를 확보한 뒤 움직이세요.",
        "cashflow": "수입의 기복이 생기기 쉬운 시기이므로, 잘 벌릴 때 미리 예비비를 확보해 두어야 합니다. 트렌드·자기표현 소비가 과해지지 않게 24시간 보류 규칙을 써보세요.",
        "love_good": "매력과 센스가 돋보여 이성의 시선을 끌기 쉽고, 대화가 잘 통하는 새로운 인연이 다가오기 좋은 흐름입니다. 유머와 섬세한 표현이 관계에 생기를 불어넣습니다.",
        "love_caution": "상대의 단점이 유독 크게 보여 날카로운 말 한마디로 깊은 상처를 주기 쉽습니다. 감정이 올라올 때는 10초만 숨을 고르고 부드러운 표현으로 바꿔 말하세요.",
        "health": "머리를 많이 쓰고 신경을 곤두세워 불면·두통·목과 호흡기 피로가 찾아오기 쉽습니다. 디지털 기기에서 잠시 떨어져 조용히 뇌를 쉬게 하는 시간이 꼭 필요합니다.",
        "opportunity_event": "파격적인 이직·창업·콘텐츠 흥행, 막힌 문제를 뒤집는 창의적 돌파",
        "risk_event": "말실수·구설수, 상사·기관과의 마찰, 성급한 결정으로 인한 후회",
        "strategy": "날카로운 비판 에너지를 사람에게 쏟지 말고 '문제를 고치는 기획과 결과물'로 전환하면 최고의 성과가 납니다.",
    },
    "편재": {
        "theme": "활동 반경 확장 · 큰 기회와 인맥 · 유동 재물이 움직이는 시기",
        "overview": "시야가 넓어지고 바깥으로 뻗어나가며 새로운 사람·시장·기회를 만나는 역동적인 확장기입니다. 움직인 만큼 판이 커지므로, 큰 그림을 보되 실속을 챙기는 마감력이 중요합니다.",
        "wealth_good": "사업 확장, 영업 성과, 투자·부업·부동산·유통 등 큰 단위의 유동 재물이 활발하게 움직입니다. 정보력과 인맥을 잘 연결하면 기대 이상의 수익 기회를 잡을 수 있습니다.",
        "wealth_caution": "들어오는 돈만큼 나가는 돈도 커져 '빛 좋은 개살구'가 되기 쉽습니다. 무리한 레버리지나 검증되지 않은 지인 투자처는 피하고 수익의 일부는 반드시 안전자산으로 잠그세요.",
        "career_good": "대외 영업, 제휴, 해외·출장, 신규 사업 개발, 프리랜서 활동에서 무대가 크게 넓어집니다. 책상 안에만 머물지 않고 현장을 발로 뛸수록 좋은 제안이 들어옵니다.",
        "career_caution": "벌여놓은 일이 너무 많아 정작 핵심 하나를 끝맺지 못할 위험이 있습니다. 욕심을 줄여 수익성과 가능성이 가장 높은 2가지 프로젝트에 에너지를 모으세요.",
        "cashflow": "현금 흐름의 진폭이 커지는 시기입니다. 대금 결제일과 지출일을 캘린더로 철저히 관리하고, 최소 3~6개월 치 고정비 예비금을 따로 떼어두세요.",
        "love_good": "사교 모임과 외부 활동을 통해 매력적인 인연을 만날 확률이 높아집니다. 시원시원하고 여유 있는 태도가 상대에게 큰 호감을 줍니다.",
        "love_caution": "바쁜 외부 일정과 잦은 모임 때문에 정작 가장 가까운 가족·연인이 소외감을 느낄 수 있습니다. 일과 관계의 균형을 의식적으로 챙겨주세요.",
        "health": "이동과 약속이 많아 체력 소모가 크고, 잦은 외식·음주로 간과 위장에 부담이 쌓이기 쉽습니다. 바쁠수록 주 2일은 술과 야식을 쉬는 회복일로 비워두세요.",
        "opportunity_event": "매출 급증·신규 판로 개척·뜻밖의 투자/부수입 기회·귀인 인맥 확장",
        "risk_event": "과도한 확장으로 인한 자금 경색, 잦은 지출, 집중력 분산",
        "strategy": "기회가 몰려올 때일수록 '무엇을 하지 않을지'를 먼저 정하고, 번 돈의 30% 이상은 건드리지 않는 안전 계좌에 따로 쌓으세요.",
    },
    "정재": {
        "theme": "안정과 실속 · 착실한 축재 · 신뢰가 자산이 되는 시기",
        "overview": "화려한 요행보다 땀 흘린 만큼 정직하게 쌓이는 안정과 결실의 시기입니다. 생활의 기반을 단단히 다지고, 문서·계약·가정·재무의 틀을 안정적으로 완성하기에 가장 좋습니다.",
        "wealth_good": "정기 급여 상승, 안정적 사업 수익, 적금·배당·실거주 자산 등 눈에 보이는 알짜 재산이 차곡차곡 늘어납니다. 계획적인 저축과 장기 자산 배분이 최고의 결과를 냅니다.",
        "wealth_caution": "큰 손실 위험은 적지만 지나친 보수성으로 좋은 전환 기회를 놓치거나, 작은 아까움에 집착해 피로가 쌓일 수 있습니다. 꼭 필요한 자기 투자에는 과감히 쓰세요.",
        "career_good": "성실함과 꼼꼼한 마감 능력으로 조직과 고객에게 깊은 신뢰를 얻습니다. 재무·관리·운영·전문 실무 분야에서 안정적인 승진과 장기 계약이 따릅니다.",
        "career_caution": "급격한 변화나 모험을 피하려다 업무가 단조롭게 느껴질 수 있습니다. 기존 루틴을 지키되 업무 자동화나 새 도구를 하나씩 도입해 효율을 끌어올리세요.",
        "cashflow": "예산 계획이 가장 잘 맞아떨어지는 황금 구간입니다. 대출 정리, 보험·고정비 리모델링, 장기 재무 목표 재설계를 실행하면 향후 몇 년이 편안해집니다.",
        "love_good": "진중하고 책임감 있는 인연이 다가오며, 연애 중이라면 결혼·동거·미래 설계로 자연스럽게 이어지기 좋습니다. 가정 내 안정감과 신뢰가 한층 깊어집니다.",
        "love_caution": "현실적인 계산이나 잔소리가 늘어나면 로맨틱한 분위기가 식을 수 있습니다. 가끔은 효율을 내려놓고 상대를 위한 작은 이벤트나 따뜻한 칭찬을 건네보세요.",
        "health": "생활 리듬이 일정해져 전반적인 건강 관리가 수월한 시기입니다. 다만 앉아 있는 시간이 길어지기 쉬우니 허리·목 스트레칭과 규칙적인 걷기를 습관화하세요.",
        "opportunity_event": "승진·연봉 협상·부동산/자산 마련·결혼 및 가정의 안정적 정착",
        "risk_event": "지나친 경직·소심함으로 인한 기회 지연, 일상 매너리즘",
        "strategy": "화려한 지름길보다 '매달 남는 구조'와 '신뢰할 수 있는 계약'을 차근차근 쌓아두면 평생의 든든한 기반이 됩니다.",
    },
    "편관": {
        "theme": "강한 책임과 시험 · 위기 돌파 · 권위와 실력을 증명하는 시기",
        "overview": "어깨에 얹히는 책임과 압박감이 평소보다 무거워지지만, 그만큼 어려운 과제를 정면 돌파해 한 단계 높은 지위로 올라설 수 있는 단련의 시기입니다. 피하지 않고 구조화해 대응할수록 명예가 커집니다.",
        "wealth_good": "어려운 프로젝트를 완수하거나 높은 직책·전문 자격을 얻음으로써 수입 단가가 한 단계 올라가는 흐름입니다. 명예와 신뢰가 곧 돈으로 이어집니다.",
        "wealth_caution": "세금·벌금·소송·의료비·수리비 등 예상치 못한 강제 지출이나 압박성 비용이 생기기 쉽습니다. 무리한 빚을 내거나 법적·계약상 허점이 있는 거래는 절대 피하세요.",
        "career_good": "조직 내 핵심 난제 해결, 팀장·임원 승진, 공직·전문직·관리직 등 권한이 커지는 자리에 오를 기회가 옵니다. 위기 상황에서 리더십을 보여주면 평가가 급상승합니다.",
        "career_caution": "과중한 업무량, 까다로운 상사·고객, 외부 압박으로 번아웃이 오기 쉽습니다. 모든 짐을 혼자 짊어지지 말고 우선순위를 나눠 도움과 권한 위임을 요청하세요.",
        "cashflow": "돌발 지출에 대비해 현금 비중을 평소보다 넉넉히 유지하는 것이 안전합니다. 고위험 투자나 보증은 철저히 멀리하고 세무·계약 서류를 꼼꼼히 챙기세요.",
        "love_good": "어려운 시기를 함께 버텨주며 깊은 전우애와 신뢰를 확인하는 관계로 발전할 수 있습니다. 카리스마 있고 듬직한 인연이 눈에 들어오기 쉽습니다.",
        "love_caution": "밖에서 받은 스트레스와 예민함이 가정이나 연인에게 날카롭게 튀기 쉽습니다. 힘들수록 속으로 삭이거나 화를 내기보다 솔직하게 지친 마음을 공유하세요.",
        "health": "스트레스성 피로, 면역력 저하, 급작스러운 몸살·사고·근골격계 부상을 각별히 주의해야 합니다. 정기 검진을 미루지 말고 과로 신호가 오면 즉시 멈춰 쉬세요.",
        "opportunity_event": "중책 발탁·승진·난관 돌파 후 명예 상승·전문 권위 확립",
        "risk_event": "과로·건강 적신호, 까다로운 갈등·관재/분쟁, 돌발 지출 압박",
        "strategy": "압박이 클수록 정면으로 부딪쳐 소진되기보다, 문서·규정·전문가의 도움을 활용해 문제를 차분히 쪼개어 해결하세요.",
    },
    "정관": {
        "theme": "신뢰와 명예 · 공식적 인정 · 질서 속에서 승진·안정을 얻는 시기",
        "overview": "사회적 신용과 명예가 올라가고, 그동안 성실히 쌓아온 노력이 공식적인 자리·직함·평가로 인정받는 반듯한 시기입니다. 원칙과 약속을 지킬수록 윗사람과 기관의 지원이 자연스럽게 따라옵니다.",
        "wealth_good": "안정적인 직위 상승, 공식 계약, 공공·대기업·우량 거래처와의 협업을 통해 예측 가능하고 탄탄한 수익이 이어집니다. 신용도가 높아져 금융 조건도 유리해집니다.",
        "wealth_caution": "편법이나 단기 시세 차익을 노리면 오히려 명예와 돈을 함께 잃기 쉽습니다. 투명하고 합법적인 정공법 재테크와 장기 자산 관리가 가장 큰 복을 부릅니다.",
        "career_good": "승진, 합격, 정규직 전환, 공식 직책 수여, 수상 등 사회적으로 이름을 알리고 자리를 굳히기에 최적의 시기입니다. 보고와 매뉴얼을 깔끔히 챙길수록 신뢰가 배가됩니다.",
        "career_caution": "체면이나 완벽주의 때문에 스스로를 지나치게 옭아매어 피로해질 수 있습니다. 모든 사람을 다 만족시키려 애쓰기보다 핵심 원칙만 지키고 유연함을 남겨두세요.",
        "cashflow": "고정 수입과 계획 지출이 안정적으로 맞물리는 시기입니다. 신용 관리와 세금·연금·보험 같은 제도권 재무 기반을 정비하기에 아주 좋습니다.",
        "love_good": "품격 있고 신뢰할 수 있는 좋은 인연을 만나거나, 배우자·가족과의 관계가 한층 단정하고 화목해집니다. 결혼·상견례·가족 행사에도 길한 기운이 돕니다.",
        "love_caution": "원칙과 예의를 지나치게 강조하다 상대가 딱딱하거나 거리감을 느낄 수 있습니다. 가까운 사이에서는 '맞는 말'보다 '따뜻한 공감'이 훨씬 큰 힘을 발휘합니다.",
        "health": "규칙적인 생활 패턴을 잡기 좋은 시기이지만, 책임감으로 인한 어깨·목 결림과 만성 긴장에 주의하세요. 정해진 시간에 자고 일어나는 수면 루틴이 큰 보약입니다.",
        "opportunity_event": "승진·시험 합격·공식 계약 성사·명예 상승·결혼 및 가정 경사",
        "risk_event": "체면과 완벽주의로 인한 심리적 압박, 융통성 부족으로 인한 피로",
        "strategy": "공식적인 자격·문서·평판을 탄탄히 다져두면 이 시기에 얻은 신뢰가 앞으로 수년간 든든한 방패가 되어줍니다.",
    },
    "편인": {
        "theme": "깊은 통찰과 직관 · 방향 재정비 · 남다른 아이디어가 열리는 시기",
        "overview": "겉으로 드러나는 분주함보다 내면의 생각과 직관이 깊어지고, 남들이 보지 못하는 이면을 꿰뚫어 보는 통찰력이 살아납니다. 기존의 방식에 의문이 들며 삶의 방향을 새롭게 재설계하게 됩니다.",
        "wealth_good": "지식·연구·기획·IT·상담·특수 자격·지적재산 등 머리와 전문성을 쓰는 분야에서 뜻밖의 수익 통로가 열립니다. 남들 다 하는 투자보다 깊이 공부한 틈새 영역이 유리합니다.",
        "wealth_caution": "생각이 너무 많아 실행 타이밍을 놓치거나, 반대로 조급함에 검증되지 않은 정보에 현혹되어 손실을 볼 수 있습니다. 계약서와 숫자는 반드시 제3자와 함께 교차 확인하세요.",
        "career_good": "전략 수립, 리서치, 기술 연구, 기획, 글쓰기, 자격증 취득, 학업 심화에서 탁월한 집중력이 발휘됩니다. 혼자 깊이 파고드는 과업에서 남다른 해답을 찾아냅니다.",
        "career_caution": "현실의 업무가 지루하게 느껴져 마음이 붕 뜨거나, 주변과 소통이 줄어 오해가 생기기 쉽습니다. 머릿속 아이디어를 짧게라도 문서로 공유해 접점을 유지하세요.",
        "cashflow": "수입의 흐름이 다소 불규칙하거나 지연될 수 있으므로 여유 자금을 넉넉히 두세요. 자기계발·강의·도구 구매가 과소비가 되지 않게 꼭 쓸 것만 고르세요.",
        "love_good": "가벼운 만남보다 속마음과 가치관이 깊이 통하는 소울메이트 같은 인연에 끌립니다. 조용한 대화와 정서적 교감이 관계의 깊이를 더해줍니다.",
        "love_caution": "상대의 말뜻을 지나치게 해석하거나 혼자 서운해하며 마음의 문을 닫기 쉽습니다. 추측으로 결론 내리기 전에 부드럽게 직접 물어보는 습관이 관계를 지켜줍니다.",
        "health": "생각 과다로 인한 불면, 소화 불량, 만성 피로, 기분 기복이 찾아오기 쉽습니다. 밤늦게 고민을 붙잡지 말고 따뜻한 차·명상·가벼운 산책으로 머리를 비워주세요.",
        "opportunity_event": "특수 자격·학위·연구 성과, 독창적 아이디어 발굴, 인생 방향의 깊은 깨달음",
        "risk_event": "생각 과다로 인한 실행 지연, 고립감, 문서·계약 착오",
        "strategy": "혼자만의 사색 시간을 '공부·자격·설계도'라는 구체적 결과물로 바꾸고, 큰 결정은 신뢰하는 조언자 1명과 꼭 상의하세요.",
    },
    "정인": {
        "theme": "귀인의 도움 · 문서와 학업 · 안정을 회복하고 복을 받는 시기",
        "overview": "막막했던 일에 숨통이 트이고 윗사람·멘토·기관의 도움과 따뜻한 지지가 들어오는 귀인운의 시기입니다. 무리하게 싸워 얻기보다 배우고 준비하며 품격을 지킬 때 문서운과 명예가 함께 열립니다.",
        "wealth_good": "부동산·계약서·자격증·상속/지원금·장기 자산 등 문서와 관련된 재물운이 매우 길합니다. 급하게 굴리는 돈보다 안전하게 뿌리내리는 자산에서 큰 실속이 생깁니다.",
        "wealth_caution": "주변의 호의에 기대다 스스로 재무 점검을 미루거나, 인정에 이끌려 거절하지 못해 지출이 늘어날 수 있습니다. 문서 도장을 찍기 전 조건만 차분히 챙기면 무난합니다.",
        "career_good": "시험 합격, 자격 취득, 학업·연수, 좋은 상사나 멘토의 발탁, 안정적인 부서 이동 등 경력의 토대를 탄탄히 다지기 좋습니다. 배운 지식이 곧바로 무기가 됩니다.",
        "career_caution": "생각과 준비만 길어지고 정작 현장 실행이 늦어질 수 있습니다. '완벽히 준비된 뒤'를 기다리지 말고 70% 준비되면 바로 실행에 옮겨 피드백을 받으세요.",
        "cashflow": "전반적으로 안정적이고 예측 가능한 자금 흐름이 이어집니다. 장기 저축, 내 집 마련 계획, 교육·자격 투자처럼 미래 가치를 키우는 지출이 큰 보람으로 돌아옵니다.",
        "love_good": "따뜻하게 보살펴주고 지지해 주는 편안한 인연이 다가오며, 가족·부모·어른들의 축복 속에 관계가 안정됩니다. 마음의 안식처 같은 관계가 깊어집니다.",
        "love_caution": "상대에게 지나치게 의존하거나, 반대로 상대를 과하게 챙기다 지칠 수 있습니다. 서로의 자율성을 존중하면서 따뜻하게 응원해 주는 균형이 좋습니다.",
        "health": "지쳤던 몸과 마음이 회복되는 치유의 흐름이 강합니다. 수면의 질을 높이고 따뜻한 식사와 규칙적인 휴식을 챙기면 기초 체력이 눈에 띄게 올라옵니다.",
        "opportunity_event": "문서·계약·부동산 성사, 시험·자격 합격, 윗사람·귀인의 결정적 도움",
        "risk_event": "실행력 저하·미루기 습관, 지나친 의존으로 인한 결정 지연",
        "strategy": "도움을 요청할 줄 아는 열린 태도와 문서·배움을 통한 실력 축적이 이 시기의 행운을 2배로 키워줍니다.",
    },
}


def _describe_luck_events(
    reasons: list[str],
    sipsung: str,
    period_name: str,
) -> tuple[list[str], list[str], str]:
    """원국 상호작용(합·충·형·파·해·공망·원진·오행 보완)을 구체적인 사건·경사·고비 문장으로 변환."""
    guide = SIPSUNG_DEEP_GUIDE.get(sipsung, SIPSUNG_DEEP_GUIDE["정인"])
    opportunities: list[str] = [guide["opportunity_event"]]
    risks: list[str] = [guide["risk_event"]]
    narrative_parts: list[str] = []

    has_def = any("부족 오행" in r for r in reasons)
    has_exc = any("과다 오행" in r for r in reasons)
    has_samhap = any("삼합" in r or "방합" in r for r in reasons)
    has_yukhap = any("육합" in r or "천간합" in r for r in reasons)
    has_cgc = any("천극지충" in r for r in reasons)
    has_chung = any("충(" in r for r in reasons)
    has_hyung_pa_hae = any(("형(" in r or "파(" in r or "해(" in r) for r in reasons)
    has_gongmang = any("공망" in r for r in reasons)
    has_wonjin = any("원진" in r or "귀문관" in r for r in reasons)
    has_bokeum = any("복음" in r for r in reasons)

    if has_def:
        opportunities.append("원국에 부족했던 기운이 채워지며 막혔던 일의 숨통이 트이고 체력·실속이 살아나는 흐름")
        narrative_parts.append(f"{period_name}에는 내 사주에 모자랐던 오행 기운이 적시에 보완되어, 답답했던 흐름이 서서히 풀리고 일의 추진력이 붙습니다.")
    if has_samhap:
        opportunities.append("주변 사람과 뜻이 하나로 모여 큰 판을 만들거나 귀인·팀의 힘으로 도약하는 경사")
        narrative_parts.append("주변과 강하게 결합하는 기운이 들어와 혼자 해결하기 어렵던 과제가 협력과 귀인의 도움으로 빠르게 진전됩니다.")
    elif has_yukhap:
        opportunities.append("좋은 계약·인연 결합·마음이 통하는 파트너십이 자연스럽게 성사되는 흐름")
        narrative_parts.append("서로 끌어당기는 화합의 기운이 작용해 계약·협업·대인관계에서 부드러운 합의를 이끌어내기 좋습니다.")

    if has_cgc:
        risks.append("직장·주거·관계·건강 중 한 축에서 급작스러운 판 흔들림이나 큰 변동이 찾아올 수 있는 고비")
        narrative_parts.append("다만 겉과 속이 동시에 부딪치는 강한 변동 기운이 겹치므로, 성급한 투자·이직·감정적 결별을 피하고 안전장치를 먼저 점검해야 합니다.")
    elif has_chung:
        risks.append("이사·부서 이동·관계 변동·예상치 못한 일정 변경 등 환경의 급변 주의")
        narrative_parts.append("기존 환경이 흔들리며 이동·변화가 생기기 쉬운 시기이므로, 변화를 억지로 막기보다 미리 준비된 방향(이사·업무 개편·정리)으로 주도권을 잡는 편이 유리합니다.")

    if has_hyung_pa_hae:
        risks.append("가까운 사람과의 사소한 균열, 계약 조건 마찰, 구설·피로 누적 주의")
        narrative_parts.append("작은 약속이나 서류 조건에서 삐걱거림이 생길 수 있으니 구두 합의 대신 기록과 재확인을 습관화하세요.")
    if has_gongmang:
        risks.append("기대했던 약속·계약의 지연이나 무산 가능성 — 2안(플랜 B) 준비 필수")
        narrative_parts.append("공들인 계획이 막판에 지연되거나 빈손으로 돌아가지 않도록 대안 일정을 미리 마련해 두는 지혜가 필요합니다.")
    if has_wonjin:
        risks.append("이유 없는 예민함, 가족·동료와의 감정적 서운함 및 이사·이동 갈등 주의")
    if has_exc:
        risks.append("이미 강한 기운이 한 번 더 겹쳐 고집·과열·체력 과부하가 오기 쉬운 흐름")
        narrative_parts.append("내 사주에 원래 많던 기운이 한 번 더 겹치므로, 같은 실수를 반복하거나 스스로 과열되지 않도록 브레이크를 챙겨주세요.")
    if has_bokeum:
        risks.append("내 띠와 같은 기운이 겹치는 시기 — 무리한 확장보다 점검·휴식·체력 관리 권장")

    # 중복 제거 및 최대 3개
    opportunities = list(dict.fromkeys(opportunities))[:3]
    risks = list(dict.fromkeys(risks))[:3]
    narrative = " ".join(narrative_parts[:2])
    return opportunities, risks, narrative


def compute_yearly_fortune(
    saju_data: dict[str, Any],
    year: int | None = None,
) -> dict[str, Any]:
    """지정 연도(기본 올해)의 유료급 년운(세운) 심층 풀이 + 상/하반기 흐름 + 경사/고비 + 6대 분야."""
    target_year = year or datetime.date.today().year
    yc = calculate_saju(year=target_year, month=6, day=15, hour=12, minute=0, gender="남", daeun_count=5)
    yp = yc["pillars"]["year"]
    score, reasons, sipsung = _score_stem_branch_against_chart(saju_data, yp["gan_idx"], yp["ji_idx"])
    guide = SIPSUNG_DEEP_GUIDE.get(sipsung, SIPSUNG_DEEP_GUIDE["정인"])

    # 지지 본기 십성도 산출해 하반기·체감 흐름 반영
    day_gan_idx = saju_data["pillars"]["day"]["gan_idx"]
    jjg = get_jijanggan(yp["ji_idx"], 15)
    main_br_stem = (jjg.get("stems") or [""])[-1]
    branch_sipsung = sipsung
    if main_br_stem in GAN:
        bs = get_sipsung(day_gan_idx, GAN.index(main_br_stem))
        branch_sipsung = "겁재" if bs == "비겁" else bs

    def_elems = sorted(_deficient_elements(saju_data.get("oh_summary", {})))
    lucky_oh = def_elems[0] if def_elems else OH_NORM[GAN_OH[yp["gan_idx"]][0]]
    oh_lucky_nums = {"목": [3, 8], "화": [2, 7], "토": [5, 10], "금": [4, 9], "수": [1, 6]}
    lucky_numbers = oh_lucky_nums.get(lucky_oh, [3, 8])

    work_score = min(98, max(40, score + (6 if sipsung in ("정관", "편관", "식신", "정인") else -1)))
    money_score = min(98, max(40, score + (7 if sipsung in ("정재", "편재") else (-3 if sipsung == "겁재" else 0))))
    cash_score = min(98, max(40, score + (5 if sipsung in ("정재", "식신") else (-4 if sipsung in ("겁재", "상관") else 1))))
    love_score = min(98, max(40, score + (6 if any("합" in r for r in reasons) else (-4 if any("충" in r for r in reasons) else 0))))
    health_score = min(98, max(40, score + (-6 if any("충" in r or "형" in r for r in reasons) else 3)))

    birth_year = int(
        (saju_data.get("input") or {}).get("solar", {}).get("year")
        or (saju_data.get("solar") or {}).get("year")
        or target_year
    )
    k_age = max(1, target_year - birth_year + 1)

    # 1~12월 점수를 계산해 상반기(1~6월) vs 하반기(7~12월) 실제 흐름 산출
    monthly_preview = compute_monthly_fortune(saju_data, year=target_year)
    m_list = monthly_preview["months"]
    fh_months = m_list[:6]
    sh_months = m_list[6:]
    fh_avg = round(sum(m["score"] for m in fh_months) / 6)
    sh_avg = round(sum(m["score"] for m in sh_months) / 6)
    fh_best = max(fh_months, key=lambda x: x["score"])
    fh_low = min(fh_months, key=lambda x: x["score"])
    sh_best = max(sh_months, key=lambda x: x["score"])
    sh_low = min(sh_months, key=lambda x: x["score"])

    opportunities, risks, inter_narrative = _describe_luck_events(reasons, sipsung, f"{target_year}년")
    has_ch = any("충" in r or "형" in r for r in reasons)

    fh_detail = (
        f"상반기(1~6월) 평균 흐름은 {fh_avg}점이며, 특히 {fh_best['month']}월({fh_best['score']}점)에 추진력과 기회가 가장 밝게 열립니다. "
        f"{'상반기에 기운이 더 강한 만큼 연초부터 핵심 계획과 계약·도전을 빠르게 실행에 옮기는 편이 유리합니다.' if fh_avg >= sh_avg else '상반기는 하반기 도약을 위해 실력과 자금·체력을 차근차근 정비하는 준비기로 삼으면 실속이 큽니다.'} "
        f"반면 {fh_low['month']}월({fh_low['score']}점) 전후에는 무리한 지출이나 성급한 판단을 피하고 점검에 시간을 쓰세요."
    )
    sh_detail = (
        f"하반기(7~12월) 평균 흐름은 {sh_avg}점이며, {sh_best['month']}월({sh_best['score']}점)에 결실과 전환의 흐름이 가장 뚜렷해집니다. "
        f"{'하반기로 갈수록 운기가 올라가는 후반 상승형이므로, 상반기에 뿌린 씨앗을 거두고 중요한 승부수를 띄우기에 좋습니다.' if sh_avg > fh_avg else '하반기는 상반기에 얻은 성과를 지키고 빈틈을 마감하는 수성 전략이 가장 빛을 발합니다.'} "
        f"특히 {sh_low['month']}월({sh_low['score']}점) 무렵에는 건강·대인관계·문서 조건을 한 번 더 챙기며 속도를 조절하세요."
    )

    summary_parts = [
        f"{target_year}년({k_age}세 · {yp['ganji']}({yp['ganji_kr']})년)은 '{guide['theme']}'가 핵심 화두가 되는 해입니다.",
        guide["overview"],
    ]
    if branch_sipsung != sipsung:
        br_guide = SIPSUNG_DEEP_GUIDE.get(branch_sipsung)
        if br_guide:
            summary_parts.append(f"겉으로는 {sipsung}의 흐름이 먼저 움직이고, 하반기와 현실 기반에서는 {branch_sipsung}({br_guide['theme'].split(' · ')[0]})의 기운이 결과를 마무리합니다.")
    if inter_narrative:
        summary_parts.append(inter_narrative)
    summary_parts.append(f"연간 전체 흐름은 100점 만점에 {score}점이며, 상반기({fh_avg}점)와 하반기({sh_avg}점) 중 {('하반기' if sh_avg > fh_avg else '상반기')}에 더 큰 승부처가 놓여 있습니다.")

    cats = [
        {
            "key": "overall",
            "label": "연간 총운",
            "score": score,
            "score_text": f"100점 만점에 {score}점",
            "reading": f"{target_year}년은 {guide['overview']} {inter_narrative or '큰 흐름이 안정적으로 이어지는 만큼 초반에 정한 방향을 끝까지 밀어가는 힘이 성과로 직결됩니다.'}",
        },
        {
            "key": "wealth",
            "label": "재물 · 자산운",
            "score": money_score,
            "score_text": f"100점 만점에 {money_score}점",
            "reading": f"{guide['wealth_good'] if money_score >= 75 else guide['wealth_caution']} 특히 {fh_best['month']}월과 {sh_best['month']}월에 재물 기회를 적극적으로 검토하되, {sh_low['month']}월 전후에는 보수적인 현금 관리를 권장합니다.",
        },
        {
            "key": "career",
            "label": "사업 · 직장운",
            "score": work_score,
            "score_text": f"100점 만점에 {work_score}점",
            "reading": f"{guide['career_good'] if work_score >= 75 else guide['career_caution']} 중요한 이직·계약·프로젝트 제안은 운기가 높은 {fh_best['month']}월·{sh_best['month']}월에 맞추면 성사율이 높아집니다.",
        },
        {
            "key": "cashflow",
            "label": "금전 · 소비운",
            "score": cash_score,
            "score_text": f"100점 만점에 {cash_score}점",
            "reading": f"{guide['cashflow']} 연초에 고정비와 비상자금 비율을 미리 분리해 두면 {fh_low['month']}월·{sh_low['month']}월의 돌발 지출에도 흔들리지 않습니다.",
        },
        {
            "key": "love",
            "label": "애정 · 관계운",
            "score": love_score,
            "score_text": f"100점 만점에 {love_score}점",
            "reading": f"{guide['love_good'] if love_score >= 75 else guide['love_caution']} {'원국과 화합하는 기운이 들어와 새로운 인연이나 기존 관계의 결속이 한층 깊어지기 좋습니다.' if any('합' in r for r in reasons) else '가까운 사이일수록 감정이 쌓이기 전에 짧고 부드럽게 대화하는 편이 관계를 단단히 지켜줍니다.'}",
        },
        {
            "key": "health",
            "label": "건강 · 컨디션운",
            "score": health_score,
            "score_text": f"100점 만점에 {health_score}점",
            "reading": f"{guide['health']} 건강 관련 내용은 참고용이며, 평소와 다른 증상이 이어지면 전문가와 상담하세요.",
        },
    ]

    caution_tip = (
        f"{target_year}년은 변화와 이동 변수가 섞이기 쉬우니 {fh_low['month']}월·{sh_low['month']}월 전후의 계약·이직·큰 지출은 조건을 두 번 확인하고 결정하세요."
        if has_ch else
        f"{target_year}년은 큰 틀이 안정적인 만큼, {fh_low['month']}월과 {sh_low['month']}월의 일시적 정체기에 흔들리지 않고 본래 계획을 꾸준히 밀어가는 힘이 중요합니다."
    )
    action_tip = f"{guide['strategy']} 올해 최고의 기회인 {fh_best['month']}월과 {sh_best['month']}월에 핵심 목표(계약·이직·출시·자산 점검)를 집중 배치해 보세요."

    lucky_color, lucky_habit = OH_COLOR_INFO.get(lucky_oh, ("포레스트 그린", "규칙적인 산책과 호흡 루틴"))
    best_ms = monthly_preview.get("best_months") or []
    caut_ms = monthly_preview.get("caution_months") or []
    best_m_txt = ", ".join(f"{x['month']}월({x['score']}점)" for x in best_ms[:3]) or f"{fh_best['month']}월, {sh_best['month']}월"
    caut_m_txt = ", ".join(f"{x['month']}월({x['score']}점)" for x in caut_ms[:3]) or f"{fh_low['month']}월, {sh_low['month']}월"

    yearly_deep_sections = [
        {
            "id": "yr_summary",
            "number": "①",
            "title": f"{target_year}년 연간 총평 · 상·하반기 흐름",
            "headline": f"{target_year}년({k_age}세) 핵심 화두: {guide['theme']}",
            "content": f"{' '.join(summary_parts)}\n\n{fh_detail}\n\n{sh_detail}",
            "highlights": [
                f"올해 최고 기회 달(BEST 3): {best_m_txt}",
                f"올해 주의·점검 달(CAUTION 3): {caut_m_txt}",
                f"핵심 경사·기회: {opportunities[0] if opportunities else guide['opportunity_event']}",
            ],
            "action_tip": action_tip,
        },
        {
            "id": "yr_wealth",
            "number": "②",
            "title": f"{target_year}년 재물 · 자산 · 소비운",
            "headline": f"재물운 {money_score}점 · 소비운 {cash_score}점 — 올해 돈이 모이고 새는 시기",
            "content": (
                f"{guide['wealth_good'] if money_score >= 75 else guide['wealth_caution']} "
                f"{guide['cashflow']}\n\n"
                f"올해 금전 기회가 가장 밝게 열리는 달은 {fh_best['month']}월과 {sh_best['month']}월이며, "
                f"매출 확대·계약·자산 배분·정산 같은 중요한 재무 결정을 이 시기에 배치하면 실속이 큽니다. "
                f"반대로 {fh_low['month']}월과 {sh_low['month']}월에는 예상치 못한 지출이나 보증·무리한 투자로 손재가 생기기 쉬우니 현금을 단단히 지켜야 합니다."
            ),
            "highlights": [
                f"재물 상승 시기: {fh_best['month']}월 · {sh_best['month']}월 — 수익 확대·계약·정산 적기",
                f"손재 주의 시기: {fh_low['month']}월 · {sh_low['month']}월 — 보증·고위험 투자·충동 지출 경계",
                "현금 방어: 고정비와 비상자금을 연초에 먼저 분리해 두면 한 해 재정이 흔들리지 않습니다.",
            ],
            "action_tip": f"올해 {fh_best['month']}월과 {sh_best['month']}월에 재무 점검·수익 확장을 집중하고, {sh_low['month']}월 전후 큰 지출은 반드시 24시간 이상 보류해 보세요.",
        },
        {
            "id": "yr_career",
            "number": "③",
            "title": f"{target_year}년 사업 · 직장 · 성취운",
            "headline": f"사업·일운 {work_score}점 — 승진·이직·계약 타이밍과 주의점",
            "content": (
                f"{guide['career_good'] if work_score >= 75 else guide['career_caution']} "
                f"{inter_narrative or '큰 충돌 없이 실력과 평판을 차곡차곡 쌓아가기 좋은 환경입니다.'}\n\n"
                f"직장인의 승진·이직·자격 도전이나 사업가의 신규 계약·오픈은 운기가 가장 높은 {best_m_txt} 전후에 실행할수록 성사율이 높습니다. "
                f"반면 {caut_m_txt} 무렵에는 상사·동료·거래처와의 오해나 업무 과부하로 구설이 생기기 쉬우니 구두 합의보다 문서와 기록으로 내 몫을 챙기세요."
            ),
            "highlights": [
                f"커리어 도약 달: {fh_best['month']}월 · {sh_best['month']}월 — 제안·이직·승진·계약 호기",
                f"마찰·구설 주의 달: {fh_low['month']}월 · {sh_low['month']}월 — 성급한 퇴사·감정 대응 경계",
                f"핵심 전략: {guide['strategy']}",
            ],
            "action_tip": f"올해 대표 성과로 남길 핵심 프로젝트 1~2가지를 정하고, {fh_best['month']}월 전에 초안을 완성해 보세요.",
        },
        {
            "id": "yr_love_family",
            "number": "④",
            "title": f"{target_year}년 연애 · 가정 · 자식운",
            "headline": f"애정·관계운 {love_score}점 — 인연의 흐름과 가족·자녀 화목 포인트",
            "content": (
                f"{guide['love_good'] if love_score >= 75 else guide['love_caution']} "
                f"{'올해는 원국과 화합하는 기운이 함께 들어와 미혼이라면 진중한 인연이 깊어지거나 결혼 이야기가 오가기 좋고, 기혼이라면 가정의 신뢰와 경사가 따르기 좋은 흐름입니다.' if any('합' in r for r in reasons) else '가까운 배우자·연인·자녀 사이일수록 익숙함에 기대어 말을 줄이기보다, 서운함이 쌓이기 전에 짧고 따뜻하게 마음을 전하는 편이 관계를 지켜 줍니다.'}\n\n"
                f"가족·자녀와 관련된 중요한 결정(이사·학업·진로·가족 행사)은 분위기가 부드러운 {fh_best['month']}월과 {sh_best['month']}월에 맞추고, "
                f"감정이 예민해지기 쉬운 {fh_low['month']}월·{sh_low['month']}월에는 결론을 서두르지 말고 서로의 입장을 먼저 들어주세요."
            ),
            "highlights": [
                f"관계·가정 호기: {fh_best['month']}월 · {sh_best['month']}월 — 인연 깊어짐·가족 경사·화합",
                f"오해·갈등 주의: {fh_low['month']}월 · {sh_low['month']}월 — 말투 조절·감정적 단정 경계",
                "자녀·가족 포인트: 지시보다 경청과 응원으로 대화를 시작하면 집안 온기가 살아납니다.",
            ],
            "action_tip": f"이번 달부터 가까운 가족·연인과 월 1회 이상 방해 없는 식사·대화 시간을 정해 두세요.",
        },
        {
            "id": "yr_relation",
            "number": "⑤",
            "title": f"{target_year}년 대인 · 귀인운과 갈등 방어",
            "headline": "올해 나를 돕는 귀인 유형과 인간관계 주의 포인트",
            "content": (
                f"올해는 '{guide['theme'].split(' · ')[0]}'의 흐름 속에서 내 주변 인맥의 결이 새롭게 정리되는 해입니다. "
                f"특히 {opportunities[0] if opportunities else guide['opportunity_event']}과 관련된 자리에서 뜻밖의 조력자나 좋은 소개가 이어질 가능성이 높습니다.\n\n"
                f"다만 {risks[0] if risks else guide['risk_event']}을 경계해야 하며, 아무리 가까운 지인이라도 금전 거래·보증·확실하지 않은 동업 제안에는 명확히 선을 그어야 뒤탈이 없습니다."
            ),
            "highlights": [
                f"귀인·협업 기회: {opportunities[0] if opportunities else guide['opportunity_event']}",
                f"인간관계 주의: {risks[0] if risks else guide['risk_event']}",
                "신뢰 원칙: 중요한 약속과 역할 분담은 구두보다 짧은 문자·메모로 남겨 오해를 예방하세요.",
            ],
            "action_tip": f"올해 상반기 안에 믿을 만한 선배·전문가 1~2명과 먼저 안부를 나누며 조언 채널을 열어 두세요.",
        },
        {
            "id": "yr_health",
            "number": "⑥",
            "title": f"{target_year}년 건강 · 컨디션 관리",
            "headline": f"건강·컨디션운 {health_score}점 — 체력 저하 시기와 예방 루틴",
            "content": (
                f"{guide['health']} "
                f"{'올해는 원국과 부딪히는 변동 기운이 섞여 있어 과로가 누적되면 급성 피로나 낙상·운전 부주의 같은 안전 변수로 이어지기 쉬우니 각별한 주의가 필요합니다.' if has_ch else '전반적인 체력 리듬이 비교적 안정적인 해이므로, 무리만 줄이면 기초 체력을 한 단계 끌어올리기 좋습니다.'}\n\n"
                f"특히 컨디션이 떨어지기 쉬운 {fh_low['month']}월과 {sh_low['month']}월 전후에는 야근·과음을 줄이고 상반기 안에 정기 건강검진을 미리 챙겨 두세요. "
                "건강 관련 내용은 참고용이며, 증상이 있으면 전문가와 상담하세요."
            ),
            "highlights": [
                f"체력 주의 달: {fh_low['month']}월 · {sh_low['month']}월 — 과로·수면 부족·안전 사고 주의",
                f"추천 개운 루틴: {lucky_habit}",
                "정기 점검: 상반기 중 기본 검진과 수면 리듬 점검으로 하반기 체력을 미리 확보하세요.",
            ],
            "action_tip": f"매일 같은 시간대 20분 걷기와 충분한 수분 섭취로 {fh_low['month']}월·{sh_low['month']}월 체력 고비를 미리 대비하세요.",
        },
        {
            "id": "yr_action_plan",
            "number": "⑦",
            "title": f"{target_year}년 맞춤형 개운 액션 플랜",
            "headline": "올해의 길운을 키우고 고비를 피해 가는 3단계 전략",
            "content": (
                f"{target_year}년의 운기를 내 편으로 만들려면 부족한 오행({lucky_oh})을 채우는 '{lucky_color}' 계열 소품과 '{lucky_habit}'을 일상에 자연스럽게 들이는 것부터 시작하세요.\n\n"
                f"시기 전략으로는 기운이 가장 밝은 {best_m_txt}에 계약·이직·자산 점검·중요한 만남을 집중 배치하고, "
                f"주의가 필요한 {caut_m_txt}에는 무리한 확장 대신 건강검진·서류 점검·휴식으로 에너지를 비축하는 완급 조절이 한 해의 성패를 가릅니다."
            ),
            "highlights": [
                f"1단계 일상 개운: 행운 컬러({lucky_color}) · 행운 숫자({', '.join(map(str, lucky_numbers))}) · {lucky_habit}",
                f"2단계 고비 방어: {caut_m_txt} 전후 보증·무리한 투자·과로 차단",
                f"3단계 승부 집중: {best_m_txt}에 올해 핵심 목표 1~2가지 집중 실행",
            ],
            "action_tip": action_tip,
        },
    ]

    return {
        "year": target_year,
        "age": k_age,
        "ganji": yp["ganji"],
        "ganji_kr": yp["ganji_kr"],
        "sipsung": sipsung,
        "branch_sipsung": branch_sipsung,
        "theme": guide["theme"],
        "period_label": f"{target_year}년 신년운세 · 년운 ({k_age}세 · {yp['ganji']}({yp['ganji_kr']})년)",
        "overall_score": score,
        "score_text": f"100점 만점에 {score}점",
        "summary": " ".join(summary_parts),
        "half_year_flow": {
            "first_half_score": fh_avg,
            "second_half_score": sh_avg,
            "first_half_best_month": fh_best["month"],
            "first_half_low_month": fh_low["month"],
            "second_half_best_month": sh_best["month"],
            "second_half_low_month": sh_low["month"],
            "first_half_detail": fh_detail,
            "second_half_detail": sh_detail,
        },
        "key_events": {
            "opportunities": opportunities,
            "risks": risks,
        },
        "category_details": cats,
        "deep_sections": yearly_deep_sections,
        "lucky_numbers": lucky_numbers,
        "caution_tip": caution_tip,
        "action_tip": action_tip,
        "reasons": reasons,
    }


def compute_daeun_detail_list(saju_data: dict[str, Any]) -> list[dict[str, Any]]:
    """인생 전체 10년 대운별 유료급 심층 풀이 목록 (앞 5년/뒤 5년 7:3 흐름 + 사건·경사·고비 + 6대 분야)."""
    timeline = compute_daeun_timeline(saju_data)
    birth_year = int(
        (saju_data.get("input") or {}).get("solar", {}).get("year")
        or (saju_data.get("solar") or {}).get("year")
        or datetime.date.today().year
    )
    cur_age = max(1, datetime.date.today().year - birth_year + 1)

    def_elems = sorted(_deficient_elements(saju_data.get("oh_summary", {})))
    lucky_oh = def_elems[0] if def_elems else "목"
    oh_lucky_nums = {"목": [3, 8], "화": [2, 7], "토": [5, 10], "금": [4, 9], "수": [1, 6]}
    lucky_numbers = oh_lucky_nums.get(lucky_oh, [3, 8])

    out: list[dict[str, Any]] = []
    for idx, d in enumerate(timeline):
        score = int(d["score"])
        sipsung = d["sipsung"]
        branch_sipsung = d.get("branch_sipsung") or sipsung
        reasons = d.get("reasons") or []
        age_nums = [int(x) for x in str(d.get("age_range", "")).replace("~", " ").split() if x.isdigit()]
        age_start = age_nums[0] if age_nums else int(d.get("age", 1))
        age_end = age_nums[1] if len(age_nums) > 1 else (age_start + 9)
        is_current = age_start <= cur_age <= age_end

        guide = SIPSUNG_DEEP_GUIDE.get(sipsung, SIPSUNG_DEEP_GUIDE["정인"])
        br_guide = SIPSUNG_DEEP_GUIDE.get(branch_sipsung, guide)

        work_score = min(98, max(40, score + (6 if sipsung in ("정관", "편관", "식신", "정인") else -1)))
        money_score = min(98, max(40, score + (7 if sipsung in ("정재", "편재") else (-3 if sipsung == "겁재" else 0))))
        cash_score = min(98, max(40, score + (4 if sipsung in ("정재", "식신") else -2)))
        love_score = min(98, max(40, score + (5 if any("합" in r for r in reasons) else (-4 if any("충" in r for r in reasons) else 0))))
        health_score = min(98, max(40, score + (-5 if any("충" in r or "형" in r for r in reasons) else 3)))

        fh_s = int(d.get("first_half_score", score))
        sh_s = int(d.get("second_half_score", score))
        fh_rng = d.get("first_half_age_range", f"{age_start}~{age_start + 4}")
        sh_rng = d.get("second_half_age_range", f"{age_start + 5}~{age_end}")
        trend_lbl = d.get("trend_label", "")

        opportunities, risks, inter_narrative = _describe_luck_events(reasons, sipsung, f"{d['age_range']}세 대운")
        if branch_sipsung != sipsung and br_guide["opportunity_event"] not in opportunities:
            opportunities = (opportunities + [f"후반 5년({sh_rng}세): {br_guide['opportunity_event']}"])[:3]

        first_half_detail = (
            f"전반 5년({fh_rng}세 · {fh_s}점)은 천간 '{sipsung}'의 기운이 70% 비중으로 앞장서며 대외 활동과 새로운 방향 설정을 이끕니다. "
            f"{guide['overview']} "
            f"{'전반부터 기운이 강하게 열리므로 대운 초입 1~2년 적응기만 넘기면 곧바로 핵심 승부수를 띄우기 좋습니다.' if fh_s >= 76 else '전반 5년은 환경 변화에 적응하며 무리한 확장보다 실력과 기반을 다지는 정지 작업에 집중할수록 후반이 편안해집니다.'}"
        )
        second_half_detail = (
            f"후반 5년({sh_rng}세 · {sh_s}점)은 지지 '{branch_sipsung}'의 기운이 70% 비중으로 자리 잡으며 현실적인 결실과 생활 기반을 확정짓습니다. "
            f"{br_guide['overview']} "
            f"{'후반으로 갈수록 운기가 탄탄해지는 흐름이므로 전반에 쌓은 경력과 자산을 이 시기에 확실히 수확할 수 있습니다.' if sh_s >= fh_s else '전반에 거둔 성과를 지키는 수성 전략과 건강·계약·관계의 빈틈 관리가 후반 5년의 핵심 과제가 됩니다.'}"
        )

        summary_parts = [
            f"{d['age_range']}세 10년 대운({d['ganji']}({d.get('ganji_kr', '')}))은 '{guide['theme']}'의 흐름으로 인생의 한 챕터를 열어가는 시기입니다.",
            f"앞 5년({fh_rng}세 · {fh_s}점)은 {sipsung} 기운이 주도하고, 뒤 5년({sh_rng}세 · {sh_s}점)은 {branch_sipsung} 기운이 중심이 되는 {trend_lbl} 구조입니다.",
        ]
        if inter_narrative:
            summary_parts.append(inter_narrative)
        summary_parts.append(f"이 10년은 전체 100점 만점에 {score}점 흐름으로, {('인생의 대표 도약기로 삼아 과감하게 실력을 펼치기 좋은 시기' if score >= 80 else ('안정적으로 실속을 쌓으며 내실을 다지기 좋은 시기' if score >= 70 else '무리한 모험보다 리스크 관리와 체질 개선에 집중하면 다음 10년이 크게 열리는 전환기'))}입니다.")

        cats = [
            {
                "key": "overall",
                "label": "10년 총운",
                "score": score,
                "score_text": f"100점 만점에 {score}점",
                "reading": f"{guide['overview']} {inter_narrative or '대운 초입 1~2년의 변화에 차분히 적응하면 10년 전체의 리듬을 내 편으로 만들 수 있습니다.'}",
            },
            {
                "key": "wealth",
                "label": "재물 · 자산운",
                "score": money_score,
                "score_text": f"100점 만점에 {money_score}점",
                "reading": f"{guide['wealth_good'] if money_score >= 75 else guide['wealth_caution']} 10년 단위 큰 자산 결정(부동산·사업·장기 투자)은 점수가 더 높은 {'후반 5년(' + sh_rng + '세)' if sh_s > fh_s else '전반 5년(' + fh_rng + '세)'}에 무게를 두는 편이 유리합니다.",
            },
            {
                "key": "career",
                "label": "사업 · 직업운",
                "score": work_score,
                "score_text": f"100점 만점에 {work_score}점",
                "reading": f"{guide['career_good'] if work_score >= 75 else guide['career_caution']} 이 10년간 나를 대표할 경력·자격·포지션을 하나 분명하게 세워두면 다음 대운까지 탄탄한 자산이 됩니다.",
            },
            {
                "key": "cashflow",
                "label": "금전 · 소비운",
                "score": cash_score,
                "score_text": f"100점 만점에 {cash_score}점",
                "reading": f"{guide['cashflow']} 10년 주기의 큰 지출(주거·교육·노후·사업자금)을 3년 단위로 나눠 미리 준비하면 자금 압박을 크게 줄일 수 있습니다.",
            },
            {
                "key": "love",
                "label": "애정 · 가정운",
                "score": love_score,
                "score_text": f"100점 만점에 {love_score}점",
                "reading": f"{guide['love_good'] if love_score >= 75 else guide['love_caution']} 대운이 바뀌면 주변 인간관계의 결도 자연스럽게 재편되므로, 오래 함께 갈 신뢰 중심의 인연을 중심으로 관계를 정리해 보세요.",
            },
            {
                "key": "health",
                "label": "건강 · 컨디션운",
                "score": health_score,
                "score_text": f"100점 만점에 {health_score}점",
                "reading": f"{guide['health']} 특히 대운이 바뀌는 첫 1~2년({age_start}~{age_start + 1}세)은 체력 리듬이 흔들리기 쉬우니 정기 검진과 수면 관리에 각별히 신경 쓰세요.",
            },
        ]

        lucky_color, lucky_habit = OH_COLOR_INFO.get(lucky_oh, ("포레스트 그린", "규칙적인 산책과 호흡 루틴"))
        peak_half_lbl = f"후반 5년({sh_rng}세)" if sh_s >= fh_s else f"전반 5년({fh_rng}세)"
        prep_half_lbl = f"전반 5년({fh_rng}세)" if sh_s >= fh_s else f"후반 5년({sh_rng}세)"
        daeun_deep_sections = [
            {
                "id": "du_summary",
                "number": "①",
                "title": f"{d['age_range']}세 10년 대운 총평 · 전·후반 흐름",
                "headline": f"{d['ganji']}({d.get('ganji_kr', '')}) 대운 핵심 테마: {guide['theme']}",
                "content": f"{' '.join(summary_parts)}\n\n{first_half_detail}\n\n{second_half_detail}",
                "highlights": [
                    f"전반 5년({fh_rng}세 · {fh_s}점): 천간 '{sipsung}' 기운 70% 주도",
                    f"후반 5년({sh_rng}세 · {sh_s}점): 지지 '{branch_sipsung}' 기운 70% 주도",
                    f"10년 핵심 경사: {opportunities[0] if opportunities else guide['opportunity_event']}",
                ],
                "action_tip": f"이 10년 구간에서는 {peak_half_lbl}에 핵심 승부수를 집중하고, {prep_half_lbl}에는 실력·자금·체력을 다지는 전략이 가장 유리합니다.",
            },
            {
                "id": "du_wealth",
                "number": "②",
                "title": f"{d['age_range']}세 대운 재물 · 자산운",
                "headline": f"재물운 {money_score}점 · 소비운 {cash_score}점 — 10년 자산 형성 전략",
                "content": (
                    f"{guide['wealth_good'] if money_score >= 75 else guide['wealth_caution']} "
                    f"{guide['cashflow']}\n\n"
                    f"이 10년간 부동산·사업 투자·장기 자산 배분 같은 큰 재무 결정은 기운이 더 강한 {peak_half_lbl}에 무게를 두는 편이 실속이 큽니다. "
                    f"반대로 대운이 바뀌는 교운기({age_start}~{age_start + 1}세)에는 보증·동업·무리한 레버리지를 피하고 현금 비중을 넉넉히 지켜 두어야 합니다."
                ),
                "highlights": [
                    f"자산 확장 적기: {peak_half_lbl} — 장기 자산·매출·수입 기반 확대",
                    f"재정 주의 구간: {age_start}~{age_start + 1}세 교운기 — 무리한 확장·보증·동업 경계",
                    "자금 관리: 10년 단위의 큰 지출(주거·교육·노후)을 3년 주기로 나눠 미리 준비하세요.",
                ],
                "action_tip": f"{peak_half_lbl}에 수익을 안전자산으로 잠글 장기 재무 목표 1가지를 미리 설계해 두세요.",
            },
            {
                "id": "du_career",
                "number": "③",
                "title": f"{d['age_range']}세 대운 사업 · 직업운",
                "headline": f"사업·직업운 {work_score}점 — 10년간 세워야 할 대표 커리어",
                "content": (
                    f"{guide['career_good'] if work_score >= 75 else guide['career_caution']} "
                    f"{br_guide['career_good'] if sh_s >= 75 else br_guide['career_caution']}\n\n"
                    f"전반 5년({fh_rng}세)에는 대외 활동과 새로운 방향·자격·네트워크를 넓히고, 후반 5년({sh_rng}세)에는 나를 대표하는 직함·사업 모델·전문 영역을 확실히 굳히는 2단계 전략이 가장 큰 성과를 냅니다."
                ),
                "highlights": [
                    f"전반 5년({fh_rng}세): {sipsung} 기운 중심 — 방향 설정·기획·대외 확장",
                    f"후반 5년({sh_rng}세): {branch_sipsung} 기운 중심 — 실적 마감·지위·기반 확정",
                    f"핵심 전략: {guide['strategy']}",
                ],
                "action_tip": f"이 10년이 끝날 때 나를 대표할 경력·자격·사업 자산 1가지를 분명히 정해 밀어가세요.",
            },
            {
                "id": "du_love_family",
                "number": "④",
                "title": f"{d['age_range']}세 대운 연애 · 가정 · 자식운",
                "headline": f"애정·가정운 {love_score}점 — 배우자·가족·자녀 관계의 변화",
                "content": (
                    f"{guide['love_good'] if love_score >= 75 else guide['love_caution']} "
                    f"{br_guide['love_good'] if sh_s >= 75 else br_guide['love_caution']}\n\n"
                    f"10년 대운이 바뀌면 가정의 생활 패턴과 자녀의 성장 단계도 함께 달라지므로, {age_start}~{age_start + 1}세 전환기에는 배우자·가족과 삶의 우선순위를 미리 맞추어 두는 대화가 큰 힘이 됩니다."
                ),
                "highlights": [
                    f"관계·가정 기회: {opportunities[0] if opportunities else guide['opportunity_event']}",
                    f"관계 주의 포인트: {risks[0] if risks else guide['risk_event']}",
                    "가정 안정: 바쁜 시기일수록 가족·자녀와 정기적으로 소통하는 시간을 지켜 두세요.",
                ],
                "action_tip": "대운이 바뀌는 초반 1~2년에 가족과 주거·재정·교육 계획을 함께 정리해 두면 10년이 편안해집니다.",
            },
            {
                "id": "du_relation",
                "number": "⑤",
                "title": f"{d['age_range']}세 대운 대인 · 귀인운",
                "headline": "이 10년간 만나는 귀인과 인간관계 재편 흐름",
                "content": (
                    f"대운이 바뀌면 자연스럽게 어울리는 사람과 인맥의 결도 새로 바뀝니다. "
                    f"이 10년 구간에서는 {sipsung}과 {branch_sipsung} 기운에 맞는 실무 파트너·멘토·업계 동료가 핵심 귀인이 되어 줍니다.\n\n"
                    f"다만 {risks[0] if risks else guide['risk_event']}처럼 인간관계에서 비롯되는 금전·구설 변수를 미리 경계하고, 오래 함께 갈 신뢰 중심의 인연에 에너지를 집중하세요."
                ),
                "highlights": [
                    f"핵심 귀인 흐름: {guide['theme'].split(' · ')[0]}에 맞닿은 멘토·전문 파트너",
                    f"주의할 갈등: {risks[0] if risks else guide['risk_event']}",
                    "인맥 원칙: 넓은 피상적 인맥보다 10년을 함께 갈 신뢰 관계 3~5명을 깊게 챙기세요.",
                ],
                "action_tip": "중요한 동업이나 공동 계약은 아무리 친한 사이여도 역할·수익·책임을 문서로 명확히 남겨 두세요.",
            },
            {
                "id": "du_health",
                "number": "⑥",
                "title": f"{d['age_range']}세 대운 건강 · 컨디션 관리",
                "headline": f"건강·컨디션운 {health_score}점 — 교운기 체력 관리와 예방 포인트",
                "content": (
                    f"{guide['health']} "
                    f"특히 10년 대운이 새로 시작되는 {age_start}~{age_start + 1}세 교운기에는 환경 변화와 스트레스가 겹치며 평소 약했던 부위에 피로가 집중되기 쉽습니다.\n\n"
                    f"이 10년 동안 '{lucky_habit}' 같은 기초 체력 루틴을 꾸준히 이어가고 매년 정기 검진을 챙기면 큰 탈 없이 10년을 완주할 수 있습니다. "
                    "건강 관련 내용은 참고용이며, 증상이 있으면 전문가와 상담하세요."
                ),
                "highlights": [
                    f"집중 관리 구간: {age_start}~{age_start + 1}세 교운기 — 수면·면역·안전 관리 필수",
                    f"추천 체력 습관: {lucky_habit}",
                    "예방 원칙: 피로 신호가 올 때 버티지 말고 즉시 회복 시간을 확보하세요.",
                ],
                "action_tip": f"교운기({age_start}~{age_start + 1}세)에는 무리한 야근과 과음을 줄이고 기초 체력 루틴부터 고정하세요.",
            },
            {
                "id": "du_action_plan",
                "number": "⑦",
                "title": f"{d['age_range']}세 대운 맞춤형 개운 플랜",
                "headline": "이 10년의 복을 극대화하고 고비를 줄이는 실행 전략",
                "content": (
                    f"{d['age_range']}세 10년 대운을 가장 잘 쓰려면 부족한 오행({lucky_oh})을 보완하는 '{lucky_color}' 계열 환경과 '{lucky_habit}'을 생활의 기본 틀로 삼으세요.\n\n"
                    f"전반 5년({fh_rng}세 · {fh_s}점)과 후반 5년({sh_rng}세 · {sh_s}점)의 흐름 차이를 정확히 활용해, "
                    f"{peak_half_lbl}에는 과감히 승부하고 {prep_half_lbl}에는 내실과 안전망을 다지면 10년 뒤 완전히 다른 성취를 손에 쥐게 됩니다."
                ),
                "highlights": [
                    f"1단계 환경 개운: {lucky_color} 소품 · 행운 숫자({', '.join(map(str, lucky_numbers))}) · {lucky_habit}",
                    f"2단계 교운기 방어: {age_start}~{age_start + 1}세 무리한 올인·보증 차단 및 방향 검증",
                    f"3단계 10년 승부: {peak_half_lbl}에 대표 경력·자산·인생 목표 집중 달성",
                ],
                "action_tip": f"{guide['strategy']} 이 10년 구간에서는 {'뒤 5년 상승 흐름을 대비해 앞 5년에 실력과 기반을 다지는 전략' if sh_s > fh_s else '앞 5년 좋은 흐름을 활용해 핵심 성과를 빠르게 굳히고 후반에 지키는 전략'}이 가장 유리합니다.",
            },
        ]

        out.append({
            "index": idx,
            "age_range": d["age_range"],
            "ganji": d["ganji"],
            "ganji_kr": d.get("ganji_kr", ""),
            "sipsung": sipsung,
            "branch_sipsung": branch_sipsung,
            "theme": guide["theme"],
            "is_current": is_current,
            "first_half_age_range": fh_rng,
            "second_half_age_range": sh_rng,
            "first_half_score": fh_s,
            "second_half_score": sh_s,
            "first_half_detail": first_half_detail,
            "second_half_detail": second_half_detail,
            "trend_label": trend_lbl,
            "key_events": {
                "opportunities": opportunities,
                "risks": risks,
            },
            "period_label": f"{d['age_range']}세 10년 대운 · {d['ganji']}({d.get('ganji_kr', '')})" + (" [현재 대운]" if is_current else ""),
            "overall_score": score,
            "score_text": f"100점 만점에 {score}점",
            "summary": " ".join(summary_parts),
            "category_details": cats,
            "deep_sections": daeun_deep_sections,
            "lucky_numbers": lucky_numbers,
            "caution_tip": f"대운이 전환되는 {age_start}~{age_start + 1}세 교운기에는 환경과 마음의 변동이 잦을 수 있으니, 무리한 올인보다 방향 검증과 체력 확보에 우선순위를 두세요.",
            "action_tip": f"{guide['strategy']} 이 10년 구간에서는 {'뒤 5년 상승 흐름을 대비해 앞 5년에 실력과 기반을 다지는 전략' if sh_s > fh_s else '앞 5년 좋은 흐름을 활용해 핵심 성과를 빠르게 굳히고 후반에 지키는 전략'}이 가장 유리합니다.",
        })
    return out


def compute_fortune_calendar(
    saju_data: dict[str, Any],
    year: int | None = None,
    month: int | None = None,
) -> dict[str, Any]:
    """지정 연·월의 운세 달력 (일자별 점수·등급·이사/이발 등 비교적 무난한 날 태그)."""
    import calendar as pycal

    today = datetime.date.today()
    y = year or today.year
    mo = month or today.month
    first_wd, num_days = pycal.monthrange(y, mo)
    # 일요일 시작 달력 오프셋 (0=일 .. 6=토)
    start_offset_sun = (first_wd + 1) % 7

    days_out: list[dict[str, Any]] = []
    for d in range(1, num_days + 1):
        dt = datetime.date(y, mo, d)
        c = calculate_saju(year=y, month=mo, day=d, hour=12, minute=0, gender="남", daeun_count=5)
        tp = c["pillars"]["day"]
        sc, reasons, ss = _score_stem_branch_against_chart(saju_data, tp["gan_idx"], tp["ji_idx"])
        has_ch = any("충" in r or "형" in r for r in reasons)
        has_km = any("공망" in r for r in reasons)
        has_hap = any("합" in r for r in reasons)

        short_tags: list[str] = []
        if sc >= 78 and not has_ch and not has_km:
            short_tags.append("이사 무난")
        if ss in ("식신", "정인", "정재", "편재") and not has_ch:
            short_tags.append("이발 무난")
        if (has_hap or ss in ("정관", "정재")) and not has_km and len(short_tags) < 2:
            short_tags.append("미팅 무난")

        grade = "좋음" if sc >= 78 else ("차분" if sc <= 62 else "무난")
        days_out.append({
            "day": d,
            "date": dt.isoformat(),
            "weekday": "월화수목금토일"[dt.weekday()],
            "ganji": tp["ganji"],
            "ganji_kr": tp["ganji_kr"],
            "sipsung": ss,
            "score": sc,
            "grade": grade,
            "tags": short_tags[:2],
            "is_today": dt == today,
        })

    return {
        "year": y,
        "month": mo,
        "start_offset_sun": start_offset_sun,
        "guide_text": "날짜를 눌러 그날의 운세를 확인해 보세요. 풀이는 참고용이며, 하루의 선택은 본인의 몫입니다.",
        "days": days_out,
    }


def compute_monthly_fortune(
    saju_data: dict[str, Any],
    year: int | None = None,
) -> dict[str, Any]:
    """지정 연도(기본 올해) 1~12월 월건별 운세 점수 및 BEST/CAUTION 산출."""
    target_year = year or datetime.date.today().year
    year_ji_idx = saju_data.get("pillars", {}).get("year", {}).get("ji_idx")
    def_elems = sorted(_deficient_elements(saju_data.get("oh_summary", {})))
    lucky_oh = def_elems[0] if def_elems else "목"
    lucky_color, lucky_habit = OH_COLOR_INFO.get(lucky_oh, ("포레스트 그린", "규칙적인 산책과 호흡 루틴"))
    oh_lucky_nums = {"목": [3, 8], "화": [2, 7], "토": [5, 10], "금": [4, 9], "수": [1, 6]}
    lucky_nums_str = ", ".join(map(str, oh_lucky_nums.get(lucky_oh, [3, 8])))
    months: list[dict[str, Any]] = []

    for m in range(1, 13):
        # 매월 15일은 절기 전환 이후이므로 해당 월의 확정 월건 반환
        mc = calculate_saju(
            year=target_year,
            month=m,
            day=15,
            hour=12,
            minute=0,
            gender="남",
            daeun_count=5,
        )
        mp = mc["pillars"]["month"]
        score, reasons, sipsung = _score_stem_branch_against_chart(
            saju_data, mp["gan_idx"], mp["ji_idx"]
        )
        # 2권 제3장 9절(book02_137): 자신의 띠(연지)와 같은 지지 달은 무리한 확장보다 휴식·점검 권장
        if year_ji_idx is not None and mp["ji_idx"] == year_ji_idx:
            score = max(35, score - 4)
            reasons = list(reasons) + [f"자기 띠({mp['ji']})와 같은 달(복음 월운): 무리한 확장보다 휴식·체력 점검 권장"]
        guide = SIPSUNG_DEEP_GUIDE.get(sipsung, SIPSUNG_DEEP_GUIDE["정인"])
        day_gan_idx = saju_data["pillars"]["day"]["gan_idx"]
        jjg = get_jijanggan(mp["ji_idx"], 15)
        main_br_st = (jjg.get("stems") or [""])[-1]
        branch_ss = sipsung
        if main_br_st in GAN:
            bs = get_sipsung(day_gan_idx, GAN.index(main_br_st))
            branch_ss = "겁재" if bs == "비겁" else bs
        br_guide = SIPSUNG_DEEP_GUIDE.get(branch_ss, guide)
        opps, risks, inter_txt = _describe_luck_events(reasons, sipsung, f"{m}월")
        has_ch_m = any("충(" in r or "형(" in r or "천극지충" in r for r in reasons)

        p1 = (
            f"{target_year}년 {m}월({mp['ganji']}({mp['ganji_kr']})월 · 천간 {sipsung}/지지 {branch_ss})은 '{guide['theme']}'가 핵심이 되는 달입니다. "
            f"{guide['overview']} "
            + (f"월 초반에는 {sipsung}의 기운이 움직이고, 중·하순으로 갈수록 {branch_ss}({br_guide['theme'].split(' · ')[0]})의 현실적인 결과로 이어집니다." if branch_ss != sipsung else "")
        ).strip()
        p2 = (
            f"{inter_txt or '원국과의 큰 충돌 없이 계획한 일정을 차분히 밀어가기 무난한 흐름입니다.'} "
            f"{'이달은 전체적으로 기운이 열려 있으므로 미뤄두었던 계약·제안·이직·수익 확장을 초·중순부터 적극적으로 추진해 볼 만합니다.' if score >= 78 else ('이달은 변화와 변수가 섞이기 쉬우니 큰 결정이나 지출은 조건을 두 번 확인하고, 무리한 확장보다 점검과 체력 회복에 무게를 두는 편이 실속 있습니다.' if (score <= 65 or has_ch_m) else '급하게 승부를 보기보다 현재 진행 중인 일의 완성도를 높이고 지출·인간관계의 균형을 챙기면 안정적인 결실이 쌓입니다.')}"
        )
        m_best_dates, m_caut_dates = _pick_month_key_dates(saju_data, target_year, m)
        m_best_str = ", ".join(m_best_dates)
        m_caut_str = ", ".join(m_caut_dates)
        best_timing_hint = (
            f"이달 추천 길일은 {m_best_str}이며, 중요한 계약·미팅·이사·결정은 이 날짜에 맞추세요. "
            f"반면 조심해야 할 날짜는 {m_caut_str}이므로 큰 지출·다툼·즉흥 결정을 피하는 편이 안전합니다."
        )
        has_hour_clash = any(("시지 충" in r or "시지 형" in r or "시지 파" in r or "시지 해" in r) for r in reasons)
        has_hour_hap = any("시지 육합" in r for r in reasons)
        children_tip = (
            f"{m}월은 자녀·아랫사람과의 유대가 깊어지고 학업·진로·성장 면에서 반가운 소식이 들리기 좋은 달입니다. 칭찬과 격려를 아끼지 않으면 좋은 기운이 배가 됩니다."
            if (has_hour_hap or score >= 76) else
            f"{m}월은 자녀나 아랫사람과 세대 차이·진로 문제로 의견이 엇갈리기 쉬운 달입니다. 앞서서 지시하기보다 먼저 이야기를 끝까지 들어주는 태도가 관계를 지켜 줍니다."
            if (has_hour_clash or score <= 64) else
            f"{m}월은 자녀의 생활 리듬과 학업·진로를 차분히 점검하며 정서적 응원을 건네기 무난한 달입니다. 짧은 식사나 산책으로 대화 시간을 챙겨 보세요."
        )
        gaeun_tip = (
            f"부족한 기운({lucky_oh})을 채우는 {lucky_color} 소품과 '{lucky_habit}'을 가까이 두고, "
            f"행운 숫자({lucky_nums_str})를 활용해 보세요. {best_timing_hint}"
        )
        months.append({
            "month": m,
            "label": f"{m}월",
            "ganji": mp["ganji"],
            "ganji_kr": mp["ganji_kr"],
            "sipsung": sipsung,
            "branch_sipsung": branch_ss,
            "theme": guide["theme"],
            "score": score,
            "reasons": reasons,
            "hint": SIPSUNG_TODAY_HINT.get(sipsung, ""),
            "detail_reading": f"{p1}\n\n{p2}",
            "best_dates": m_best_dates,
            "caution_dates": m_caut_dates,
            "best_timing_hint": best_timing_hint,
            "wealth_tip": f"{guide['wealth_good'] if score >= 75 else guide['wealth_caution']} {guide['cashflow']}",
            "career_tip": guide["career_good"] if score >= 75 else guide["career_caution"],
            "love_tip": guide["love_good"] if score >= 75 else guide["love_caution"],
            "children_tip": children_tip,
            "health_tip": f"{guide['health']} 건강 관련 내용은 참고용이며, 증상이 있으면 전문가와 상담하세요.",
            "caution": f"특히 {m_caut_str}에 {risks[0]}에 유의하세요. {guide['strategy']}",
            "gaeun_tip": gaeun_tip,
            "opportunities": opps,
            "risks": risks,
        })

    sorted_desc = sorted(months, key=lambda x: (-x["score"], x["month"]))
    sorted_asc = sorted(months, key=lambda x: (x["score"], x["month"]))

    return {
        "year": target_year,
        "months": months,
        "best_months": [
            {"month": x["month"], "ganji": x["ganji"], "score": x["score"], "reason": ", ".join(x["reasons"][:2])}
            for x in sorted_desc[:3]
        ],
        "caution_months": [
            {"month": x["month"], "ganji": x["ganji"], "score": x["score"], "reason": ", ".join(x["reasons"][:2])}
            for x in sorted_asc[:3]
        ],
    }


def score_daeun_halves(
    saju_data: dict[str, Any],
    ext_gan_idx: int,
    ext_ji_idx: int,
) -> dict[str, Any]:
    """13권(사주정설) 대운 상·하반기 7:3 배분 원리 정량 산출.

    - 상반기(앞 5년): 천간 70% · 지지 30% 가중
    - 하반기(뒤 5년): 천간 30% · 지지 70% 가중
    """
    pillars = saju_data["pillars"]
    day_gan_idx = pillars["day"]["gan_idx"]
    day_ji_idx = pillars["day"]["ji_idx"]
    month_ji_idx = pillars["month"]["ji_idx"]
    year_ji_idx = pillars["year"]["ji_idx"]

    stem_sipsung = get_sipsung(day_gan_idx, ext_gan_idx)
    if stem_sipsung == "비겁":
        stem_sipsung = "겁재"

    jjg = get_jijanggan(ext_ji_idx, 15)
    main_branch_stem = (jjg.get("stems") or [""])[-1]
    branch_sipsung = "-"
    if main_branch_stem in GAN:
        branch_sipsung = get_sipsung(day_gan_idx, GAN.index(main_branch_stem))
        if branch_sipsung == "비겁":
            branch_sipsung = "겁재"

    ext_g_oh = OH_NORM[GAN_OH[ext_gan_idx][0]]
    ext_j_oh = OH_NORM[JI_OH[ext_ji_idx][0]]
    def_elems = _deficient_elements(saju_data.get("oh_summary", {}))
    exc_elems = _excess_elements(saju_data.get("oh_summary", {}))
    inter = analyze_luck_interaction(saju_data, ext_gan_idx, ext_ji_idx)

    # 1) 천간(앞 5년 주도) 단독 점수
    stem_score = 72
    stem_reasons: list[str] = []
    if ext_g_oh in def_elems:
        stem_score += 12
        stem_reasons.append(f"부족 오행({ext_g_oh}) 천간 보완")
    if ext_g_oh in exc_elems:
        stem_score -= 7
        stem_reasons.append(f"과다 오행({ext_g_oh}) 천간 중첩")
    if inter["cheongan_hap"]:
        stem_score += 10
        stem_reasons.extend(inter["cheongan_hap"][:1])
    if any("천극지충" in ev for ev in inter["hcp"]):
        stem_score -= 8
        stem_reasons.append("천극지충 천간 충돌")
    if stem_sipsung in ("정재", "정관", "정인", "식신"):
        stem_score += 3
    elif stem_sipsung in ("편관", "상관", "겁재"):
        stem_score -= 2
    stem_score = max(30, min(99, stem_score))

    # 2) 지지(뒤 5년 주도) 단독 점수
    branch_score = 72
    branch_reasons: list[str] = []
    if ext_j_oh in def_elems:
        branch_score += 12
        branch_reasons.append(f"부족 오행({ext_j_oh}) 지지 보완")
    if ext_j_oh in exc_elems:
        branch_score -= 7
        branch_reasons.append(f"과다 오행({ext_j_oh}) 지지 중첩")
    for ev in inter["samhap"]:
        branch_score += 14 if "완성" in ev else 7
        branch_reasons.append(ev)
    for ev in inter["banghap"]:
        branch_score += 12
        branch_reasons.append(ev)
    for ev in inter["hcp"]:
        if "천극지충" in ev:
            branch_score -= 6
            branch_reasons.append(ev)

    ext_map = HAP_CHUNG_PA_HYUNG_HAE[ext_ji_idx]
    for label, target_ji, weight in (("일지", day_ji_idx, 1.0), ("월지", month_ji_idx, 0.7), ("년지", year_ji_idx, 0.4)):
        if target_ji is None:
            continue
        if ext_map["합"] == target_ji:
            base_pts, oh_note = YUKHAP_CH07_META.get(frozenset({ext_ji_idx, target_ji}), (4, "오행 생극"))
            branch_score += int(base_pts * weight)
            branch_reasons.append(f"{label} 육합({JI[ext_ji_idx]}{JI[target_ji]} · {oh_note})")
        if ext_map["충"] == target_ji:
            branch_score -= int(14 * weight)
            branch_reasons.append(f"{label} 충({JI[ext_ji_idx]}{JI[target_ji]})")
        if ext_map["형"] == target_ji and ext_ji_idx != target_ji:
            branch_score -= int(8 * weight)
            branch_reasons.append(f"{label} 형({JI[ext_ji_idx]}{JI[target_ji]})")
        if ext_map["파"] == target_ji:
            branch_score -= int(5 * weight)
            branch_reasons.append(f"{label} 파({JI[ext_ji_idx]}{JI[target_ji]})")
        if ext_map["해"] == target_ji:
            branch_score -= int(5 * weight)
            branch_reasons.append(f"{label} 해({JI[ext_ji_idx]}{JI[target_ji]})")

    for ev in inter["shinsal"]:
        if ev.startswith("공망"):
            branch_score -= 12
            branch_reasons.append(ev)
        elif ev.startswith("원진살"):
            branch_score -= 12
            branch_reasons.append(ev)
    branch_score = max(25, min(99, branch_score))

    # 3) 상반기(앞 5년: 천간 70% · 지지 30%) / 하반기(뒤 5년: 천간 30% · 지지 70%)
    first_half_score = round(stem_score * 0.7 + branch_score * 0.3)
    second_half_score = round(stem_score * 0.3 + branch_score * 0.7)
    diff = second_half_score - first_half_score
    if diff >= 8:
        trend_label = "전저후고 (상반기 기반 정비 → 하반기 지지 상승)"
    elif diff <= -8:
        trend_label = "전고후저 (상반기 천간 주도 상승 → 하반기 지지 변동 주의)"
    else:
        trend_label = "전·후반기 균형 흐름"

    return {
        "stem_sipsung": stem_sipsung,
        "branch_sipsung": branch_sipsung,
        "stem_score": stem_score,
        "branch_score": branch_score,
        "first_half_score": first_half_score,
        "second_half_score": second_half_score,
        "score_diff": diff,
        "trend_label": trend_label,
        "stem_reasons": stem_reasons[:3],
        "branch_reasons": branch_reasons[:4],
    }


def compute_daeun_timeline(saju_data: dict[str, Any]) -> list[dict[str, Any]]:
    """인생 10년 주기 대운별 정량 점수 타임라인 산출 (상·하반기 5년 7:3 배분 포함)."""
    timeline: list[dict[str, Any]] = []
    for item in saju_data.get("daeun", {}).get("pillars", [])[:8]:
        g_idx = GAN.index(item["gan"])
        j_idx = JI.index(item["ji"])
        score, reasons, sipsung = _score_stem_branch_against_chart(saju_data, g_idx, j_idx)
        halves = score_daeun_halves(saju_data, g_idx, j_idx)
        s_age = item.get("start_age")
        e_age = item.get("end_age")
        first_range = f"{s_age}~{s_age + 4}" if isinstance(s_age, int) else "-"
        second_range = f"{s_age + 5}~{e_age}" if isinstance(s_age, int) and isinstance(e_age, int) else "-"
        timeline.append({
            "age_range": item["age_range"],
            "first_half_age_range": first_range,
            "second_half_age_range": second_range,
            "ganji": item["ganji"],
            "ganji_kr": f"{item.get('gan_kr', '')}{item.get('ji_kr', '')}",
            "sipsung": item.get("sipsung") or sipsung,
            "branch_sipsung": halves["branch_sipsung"],
            "score": score,
            "first_half_score": halves["first_half_score"],
            "second_half_score": halves["second_half_score"],
            "stem_score": halves["stem_score"],
            "branch_score": halves["branch_score"],
            "trend_label": halves["trend_label"],
            "reasons": reasons,
        })
    return timeline


def compute_compatibility(
    saju_a: dict[str, Any],
    saju_b: dict[str, Any],
    relation_type: str = "romance",
) -> dict[str, Any]:
    """2인 사주 정량 궁합 분석 (연인·배우자 / 직장·동업 공용)."""
    pa = saju_a["pillars"]
    pb = saju_b["pillars"]

    # 1) 오행 상호 보완도
    def_a = _deficient_elements(saju_a.get("oh_summary", {}))
    def_b = _deficient_elements(saju_b.get("oh_summary", {}))
    oh_a = {OH_NORM.get(k, k): v for k, v in saju_a.get("oh_summary", {}).items()}
    oh_b = {OH_NORM.get(k, k): v for k, v in saju_b.get("oh_summary", {}).items()}

    complement_notes: list[str] = []
    comp_score = 70
    for el in def_a:
        if oh_b.get(el, 0) >= 2:
            comp_score += 8
            complement_notes.append(f"B가 A의 부족 오행({el})을 강하게 보완")
    for el in def_b:
        if oh_a.get(el, 0) >= 2:
            comp_score += 8
            complement_notes.append(f"A가 B의 부족 오행({el})을 강하게 보완")

    # 1-b) 2권 제3장 10절·20절(book02_140, 159~160): 8글자 열조(熱燥)·한습(寒濕) 조후(한난) 궁합 보완
    warm_stems = {"甲", "乙", "丙", "丁", "戊"}
    cool_stems = {"己", "庚", "辛", "壬", "癸"}
    warm_branches = {"寅", "卯", "巳", "午", "未", "戌"}
    cool_branches = {"申", "酉", "亥", "子", "丑", "辰"}

    def _thermal_diff(pl: dict[str, Any]) -> tuple[int, int, int]:
        w = c = 0
        for pk in ("year", "month", "day", "hour"):
            p = pl.get(pk) or {}
            if p.get("unknown"):
                continue
            g, j = p.get("gan", ""), p.get("ji", "")
            if g in warm_stems:
                w += 1
            elif g in cool_stems:
                c += 1
            if j in warm_branches:
                w += 1
            elif j in cool_branches:
                c += 1
        return w, c, w - c

    wa, ca, diff_a = _thermal_diff(pa)
    wb, cb, diff_b = _thermal_diff(pb)
    if (diff_a >= 2 and diff_b <= -2) or (diff_a <= -2 and diff_b >= 2):
        comp_score += 6
        complement_notes.append(
            f"조후(한난) 상호 보완: A(열조{wa}:한습{ca})와 B(열조{wb}:한습{cb})가 서로의 기온·리듬을 균형 있게 보완"
        )
    elif diff_a >= 2 and diff_b >= 2:
        complement_notes.append(
            f"조후 유의(둘 다 열조 우세: A {wa}:{ca} / B {wb}:{cb}): 감정 과열 시 잠시 멈추는 쿨다운 규칙 권장"
        )
    elif diff_a <= -2 and diff_b <= -2:
        complement_notes.append(
            f"조후 유의(둘 다 한습 우세: A {wa}:{ca} / B {wb}:{cb}): 의식적인 따뜻한 표현·활동적 교류 권장"
        )

    comp_score = min(98, comp_score)

    # 2) 일간 & 일지 핵심 궁합
    a_dg, a_dj = pa["day"]["gan_idx"], pa["day"]["ji_idx"]
    b_dg, b_dj = pb["day"]["gan_idx"], pb["day"]["ji_idx"]
    a_to_b_ss = get_sipsung(a_dg, b_dg)
    b_to_a_ss = get_sipsung(b_dg, a_dg)
    if a_to_b_ss == "비겁":
        a_to_b_ss = "겁재"
    if b_to_a_ss == "비겁":
        b_to_a_ss = "겁재"

    core_notes: list[str] = []
    chem_score = 74
    conflict_score = 78

    has_gan_hap = frozenset({a_dg, b_dg}) in CHEONGAN_HAP_SET
    if has_gan_hap:
        chem_score += 14
        core_notes.append(f"일간 천간합({GAN[a_dg]}{GAN[b_dg]}): 강한 끌림과 파트너십")

    # 일간 오행 상극 여부 (Book 2 제2장 10절 천극지충 사례 반영)
    a_oh = GAN_OH[a_dg][0]
    b_oh = GAN_OH[b_dg][0]
    oh_ke = {frozenset({"木", "土"}), frozenset({"土", "水"}), frozenset({"水", "火"}), frozenset({"火", "金"}), frozenset({"金", "木"})}
    has_gan_ke = frozenset({a_oh, b_oh}) in oh_ke
    same_polarity = (a_dg % 2) == (b_dg % 2)

    dj_map = HAP_CHUNG_PA_HYUNG_HAE[a_dj]
    if a_dg == b_dg and a_dj == b_dj:
        # Book 2 제2장 10절(丙申 vs 丙申) 동일 일주 복음 궁합 양면성
        chem_score += 6
        conflict_score -= 8
        core_notes.append(
            f"동일 일주 복음({GAN[a_dg]}{JI[a_dj]}·{GAN[b_dg]}{JI[b_dj]}): "
            "성향이 같아 좋을 땐 환상적으로 통하나 문제 발생 시 서로 탓하기 쉬운 양면성 주의"
        )
    elif dj_map["합"] == b_dj:
        chem_score += 15
        conflict_score += 10
        if has_gan_hap:
            core_notes.append(f"일주 천합지합({GAN[a_dg]}{JI[a_dj]}·{GAN[b_dg]}{JI[b_dj]}): 천간·지지 동시 합으로 최상급 상호 보완 인연")
        else:
            core_notes.append(f"일지 육합({JI[a_dj]}{JI[b_dj]}): 깊은 유대감과 속마음 일치")
    elif dj_map["충"] == b_dj:
        conflict_score -= 22
        if has_gan_ke:
            conflict_score -= 10
            pol_note = "(동음양 강극)" if same_polarity else ""
            core_notes.append(
                f"일주 천극지충({GAN[a_dg]}{JI[a_dj]}·{GAN[b_dg]}{JI[b_dj]}){pol_note}: "
                "일간 상극과 일지 충이 겹쳐 가치관·생활 충돌이 크므로 독립 영역·역할 분리 필수"
            )
        else:
            core_notes.append(f"일지 충({JI[a_dj]}{JI[b_dj]}): 생활 방식·의사결정 충돌 주의")
    elif dj_map["형"] == b_dj:
        conflict_score -= 14
        core_notes.append(f"일지 형({JI[a_dj]}{JI[b_dj]}): 사소한 오해·예민함 조율 필요")
    elif dj_map["파"] == b_dj or dj_map["해"] == b_dj:
        conflict_score -= 10
        core_notes.append(f"일지 파/해({JI[a_dj]}{JI[b_dj]}): 기대치 차이 사전 조율 권장")
    else:
        core_notes.append(f"일지({JI[a_dj]}·{JI[b_dj]}): 큰 충돌 없이 안정적 거리 유지")

    # 3) 원국 전체 지지 합·충 카운트
    a_jis = [pa[k]["ji_idx"] for k in ("year", "month", "day", "hour") if pa[k].get("ji_idx") is not None]
    b_jis = [pb[k]["ji_idx"] for k in ("year", "month", "day", "hour") if pb[k].get("ji_idx") is not None]
    hap_cnt = sum(1 for x in a_jis for y in b_jis if HAP_CHUNG_PA_HYUNG_HAE[x]["합"] == y)
    chung_cnt = sum(1 for x in a_jis for y in b_jis if HAP_CHUNG_PA_HYUNG_HAE[x]["충"] == y)

    comm_score = min(98, max(45, 74 + hap_cnt * 5 - chung_cnt * 6))
    chem_score = min(98, max(45, chem_score + hap_cnt * 3))
    conflict_score = min(98, max(40, conflict_score - chung_cnt * 4))

    overall = round((comp_score * 0.30) + (chem_score * 0.30) + (comm_score * 0.20) + (conflict_score * 0.20))

    if relation_type == "business":
        sub_scores = [
            {"label": "역할·오행 보완", "score": comp_score},
            {"label": "업무 추진 시너지", "score": chem_score},
            {"label": "소통·의사결정", "score": comm_score},
            {"label": "리스크·갈등 안정도", "score": conflict_score},
        ]
    else:
        sub_scores = [
            {"label": "오행 상호 보완", "score": comp_score},
            {"label": "애정·속마음 케미", "score": chem_score},
            {"label": "대화·생활 호흡", "score": comm_score},
            {"label": "갈등 회복력", "score": conflict_score},
        ]

    return {
        "relation_type": relation_type,
        "overall_score": overall,
        "sub_scores": sub_scores,
        "a_to_b_sipsung": a_to_b_ss,
        "b_to_a_sipsung": b_to_a_ss,
        "hap_count": hap_cnt,
        "chung_count": chung_cnt,
        "complement_notes": complement_notes or ["두 사람 모두 오행 분포가 고르거나 독립적인 균형을 이룹니다."],
        "core_notes": core_notes,
    }


def compute_auspicious_dates(
    saju_data: dict[str, Any],
    start_date: datetime.date,
    days: int = 30,
    purpose: str = "계약/비즈니스",
) -> dict[str, Any]:
    """지정 기간(최대 90일) 동안 일진을 스캔해 목적별 추천 길일 TOP 5 & 주의일 TOP 3 산출."""
    days = max(7, min(90, days))
    good_ss = PURPOSE_GOOD_SIPSUNG.get(purpose, {"정재", "정관", "식신", "정인"})
    scored_days: list[dict[str, Any]] = []

    for offset in range(days):
        dt = start_date + datetime.timedelta(days=offset)
        dc = calculate_saju(
            year=dt.year,
            month=dt.month,
            day=dt.day,
            hour=12,
            minute=0,
            gender="남",
            daeun_count=5,
        )
        dp = dc["pillars"]["day"]
        score, reasons, sipsung = _score_stem_branch_against_chart(
            saju_data, dp["gan_idx"], dp["ji_idx"]
        )
        if sipsung in good_ss:
            score = min(99, score + 7)
            reasons.insert(0, f"'{purpose}'에 유리한 {sipsung} 일진")
        # 실전 택일 가중 감점: 계약/창업은 공망일 회피, 이사/미팅은 원진일 회피
        extra = saju_data.get("extra", {})
        if purpose in ("계약/비즈니스", "창업/오픈") and dp["ji"] in (extra.get("gongmang") or []):
            score = max(20, score - 10)
        if purpose in ("이사/이동", "고백/중요미팅") and dp["ji"] == extra.get("wonjin"):
            score = max(20, score - 10)
        scored_days.append({
            "date": dt.isoformat(),
            "weekday": dc["input"]["weekday"],
            "ganji": dp["ganji"],
            "ganji_kr": dp["ganji_kr"],
            "sipsung": sipsung,
            "score": score,
            "reasons": reasons,
        })

    best = sorted(scored_days, key=lambda x: (-x["score"], x["date"]))[:5]
    avoid = sorted(scored_days, key=lambda x: (x["score"], x["date"]))[:3]

    return {
        "purpose": purpose,
        "start_date": start_date.isoformat(),
        "days_scanned": days,
        "recommended_dates": best,
        "avoid_dates": avoid,
    }
