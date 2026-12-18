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
        if ext_map["파"] == t_ji:
            hcp_events.append(f"{lbl} 파({ext_ji_char}{JI[t_ji]})")
        if ext_map["해"] == t_ji:
            hcp_events.append(f"{lbl} 해({ext_ji_char}{JI[t_ji]})")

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

    category_details = [
        {
            "key": "overall",
            "label": "전체운",
            "score": score,
            "score_text": f"100점 만점에 {score}점",
            "reading": SIPSUNG_TODAY_HINT.get(sipsung, "균형 잡힌 하루를 보내기 좋은 흐름이에요."),
        },
        {
            "key": "wealth",
            "label": "재물운",
            "score": money_score,
            "score_text": f"100점 만점에 {money_score}점",
            "reading": (
                "수입이나 실속을 챙기기 좋은 흐름이에요. 미뤄둔 정산이나 자산 점검을 해두면 도움이 됩니다."
                if money_score >= 76 else
                "무리한 수익 욕심보다 지금 가진 자산을 지키는 쪽이 유리해요. 큰 지출은 하루만 더 생각해 보세요."
            ),
        },
        {
            "key": "career",
            "label": "사업·일운",
            "score": work_score,
            "score_text": f"100점 만점에 {work_score}점",
            "reading": (
                "일 처리의 집중력과 신뢰도가 올라가는 흐름이에요. 중요한 보고나 제안을 차분히 밀어 보기 좋아요."
                if work_score >= 76 else
                "새로운 일을 벌이기보다 진행 중인 업무의 빈틈을 점검하고 우선순위를 정리하는 편이 실속 있어요."
            ),
        },
        {
            "key": "cashflow",
            "label": "금전·소비운",
            "score": cashflow_score,
            "score_text": f"100점 만점에 {cashflow_score}점",
            "reading": (
                "예산 안에서 계획적으로 쓰기 좋은 흐름이에요. 필요한 지출과 불필요한 지출을 깔끔히 구분해 보세요."
                if cashflow_score >= 74 else
                "기분 전환용 충동 소비가 늘기 쉬워요. 결제 전 장바구니에서 한 번만 숨을 고르면 지출이 줄어듭니다."
            ),
        },
        {
            "key": "love",
            "label": "애정·관계운",
            "score": love_score,
            "score_text": f"100점 만점에 {love_score}점",
            "reading": (
                "대화가 부드럽게 이어지고 공감이 잘 통하는 날이에요. 가까운 사람에게 먼저 안부를 건네 보세요."
                if love_score >= 76 else
                "작은 말투 차이로 오해가 생기기 쉬운 흐름이에요. 결론을 서두르기보다 상대 이야기를 끝까지 들어 보세요."
            ),
        },
        {
            "key": "health",
            "label": "건강·컨디션운",
            "score": health_score,
            "score_text": f"100점 만점에 {health_score}점",
            "reading": (
                "전반적인 체력 리듬이 무난한 편이에요. 가벼운 스트레칭과 수분 섭취로 컨디션을 이어가세요."
                if health_score >= 74 else
                "피로가 평소보다 빠르게 쌓일 수 있어요. 무리한 야근이나 과식을 줄이고 일찍 휴식을 챙기세요."
            ),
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
        "갑작스러운 변수나 일정 변경이 생길 수 있으니 약속 시간과 서류를 한 번 더 확인하세요."
        if (has_chung_hyung or has_gongmang) else
        "흐름이 무난할수록 방심하기 쉬워요. 중요한 약속은 메모로 남겨두면 실수가 없습니다."
    )
    action_tip = f"오늘은 {lucky_tip}처럼 가벼운 루틴을 하나 챙기고, 가장 중요한 일 1가지를 오전에 먼저 마무리해 보세요."

    # 길시 추천 (일지와 합하는 지지 시진)
    day_ji_idx = saju_data["pillars"]["day"]["ji_idx"]
    hap_ji_idx = HAP_CHUNG_PA_HYUNG_HAE[day_ji_idx]["합"]
    sijin_ranges = [
        "23:30~01:30 (자시)", "01:30~03:30 (축시)", "03:30~05:30 (인시)", "05:30~07:30 (묘시)",
        "07:30~09:30 (진시)", "09:30~11:30 (사시)", "11:30~13:30 (오시)", "13:30~15:30 (미시)",
        "15:30~17:30 (신시)", "17:30~19:30 (유시)", "19:30~21:30 (술시)", "21:30~23:30 (해시)",
    ]

    return {
        "date": dt.isoformat(),
        "iljin": {
            "ganji": tp["ganji"],
            "ganji_kr": tp["ganji_kr"],
            "gan_oh": tp["oh"]["gan"]["element"],
            "ji_oh": tp["oh"]["ji"]["element"],
        },
        "sipsung": sipsung,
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
        "category_details": category_details,
        "reasons": reasons,
        "summary": SIPSUNG_TODAY_HINT.get(sipsung, "균형 잡힌 하루를 보내기 좋은 흐름입니다."),
        "lucky_time": sijin_ranges[hap_ji_idx],
        "lucky_oh": lucky_oh,
        "lucky_color": lucky_color,
        "lucky_color_hex": lucky_color_hex,
        "lucky_numbers": lucky_numbers,
        "lucky_action": lucky_tip,
        "caution_tip": caution_tip,
        "action_tip": action_tip,
        "daily_auspicious_tags": daily_auspicious_tags,
    }


def compute_period_fortunes(
    saju_data: dict[str, Any],
    target_date: datetime.date | None = None,
) -> dict[str, Any]:
    """일운(선택일)·주간운(이번 주 7일)·달운(이번 달) 생활 언어 풀이 + 6대 분야 차트 통합 반환."""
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
    wk_cats = [
        {"key": "overall", "label": "전체운", "score": wk_avg, "score_text": f"100점 만점에 {wk_avg}점",
         "reading": f"이번 주는 {wk_best['weekday']}요일({wk_best['date']}) 흐름이 가장 활기차고, {wk_low['weekday']}요일은 속도를 조절하면 좋아요."},
        {"key": "wealth", "label": "재물운", "score": min(98, max(40, wk_avg + 2)), "score_text": f"100점 만점에 {min(98, max(40, wk_avg + 2))}점",
         "reading": "수입과 지출의 균형을 맞추기 좋은 주간이에요. 고정 지출을 한 번 점검해 보세요."},
        {"key": "career", "label": "사업·일운", "score": min(98, max(40, wk_avg + 3)), "score_text": f"100점 만점에 {min(98, max(40, wk_avg + 3))}점",
         "reading": f"중요한 미팅이나 마감은 기운이 좋은 {wk_best['weekday']}요일 전후에 배치하면 효율이 높아요."},
        {"key": "cashflow", "label": "금전·소비운", "score": min(98, max(40, wk_avg - 1)), "score_text": f"100점 만점에 {min(98, max(40, wk_avg - 1))}점",
         "reading": "주중 자잘한 지출이 쌓이지 않도록 이번 주 예산 상한을 미리 정해 두세요."},
        {"key": "love", "label": "애정·관계운", "score": min(98, max(40, wk_avg + 1)), "score_text": f"100점 만점에 {min(98, max(40, wk_avg + 1))}점",
         "reading": "가까운 사람과 짧은 식사나 안부 연락이 이번 주 기분 전환에 큰 힘이 됩니다."},
        {"key": "health", "label": "건강·컨디션운", "score": min(98, max(40, wk_avg)), "score_text": f"100점 만점에 {min(98, max(40, wk_avg))}점",
         "reading": f"컨디션이 다소 처지기 쉬운 {wk_low['weekday']}요일 전후에는 수면 시간을 30분만 더 확보해 보세요."},
    ]
    weekly = {
        "period_label": f"{week_start.isoformat()} ~ {(week_start + datetime.timedelta(days=6)).isoformat()} (주간운)",
        "overall_score": wk_avg,
        "score_text": f"100점 만점에 {wk_avg}점",
        "summary": f"이번 주 전체 흐름은 100점 만점에 {wk_avg}점이에요. {wk_best['weekday']}요일에 핵심 일정을 모으고 {wk_low['weekday']}요일은 점검·휴식으로 비워 두면 알차게 보낼 수 있어요.",
        "category_details": wk_cats,
        "lucky_numbers": daily["lucky_numbers"],
        "caution_tip": f"{wk_low['weekday']}요일({wk_low['date']})에는 무리한 약속이나 즉흥 결정을 피하는 편이 안전해요.",
        "action_tip": f"주 초반에 이번 주 핵심 목표 2가지를 메모하고, 기운이 가장 좋은 {wk_best['weekday']}요일에 집중 실행해 보세요.",
    }

    # 달운(이번 달): dt.year, dt.month 15일 기준 월건 풀이
    mc = calculate_saju(year=dt.year, month=dt.month, day=15, hour=12, minute=0, gender="남", daeun_count=5)
    mp = mc["pillars"]["month"]
    m_score, m_reasons, m_ss = _score_stem_branch_against_chart(saju_data, mp["gan_idx"], mp["ji_idx"])
    m_work = min(98, max(40, m_score + (5 if m_ss in ("정관", "편관", "식신", "정인") else -1)))
    m_money = min(98, max(40, m_score + (6 if m_ss in ("정재", "편재") else -1)))
    m_cash = min(98, max(40, m_score + (4 if m_ss in ("정재", "식신") else -3)))
    m_love = min(98, max(40, m_score + (5 if any("합" in r for r in m_reasons) else -2)))
    m_health = min(98, max(40, m_score + (-5 if any("충" in r or "형" in r for r in m_reasons) else 2)))
    mo_cats = [
        {"key": "overall", "label": "전체운", "score": m_score, "score_text": f"100점 만점에 {m_score}점",
         "reading": f"{dt.month}월은 {SIPSUNG_TODAY_HINT.get(m_ss, '차분히 균형을 잡아가기 좋은 달이에요.')}"},
        {"key": "wealth", "label": "재물운", "score": m_money, "score_text": f"100점 만점에 {m_money}점",
         "reading": "한 달 단위 수입·저축 목표를 세우고 꾸준히 지키면 실속이 차곡차곡 쌓이는 흐름이에요."},
        {"key": "career", "label": "사업·일운", "score": m_work, "score_text": f"100점 만점에 {m_work}점",
         "reading": "협업과 역할 분담을 명확히 해둘수록 이달 성과가 또렷하게 드러납니다."},
        {"key": "cashflow", "label": "금전·소비운", "score": m_cash, "score_text": f"100점 만점에 {m_cash}점",
         "reading": "월말 지출이 몰리지 않도록 고정비와 변동비를 나눠 관리해 보세요."},
        {"key": "love", "label": "애정·관계운", "score": m_love, "score_text": f"100점 만점에 {m_love}점",
         "reading": "진심을 담아 꾸준히 소통하면 오래가는 신뢰가 단단해지는 달이에요."},
        {"key": "health", "label": "건강·컨디션운", "score": m_health, "score_text": f"100점 만점에 {m_health}점",
         "reading": "계절 변화에 맞춰 수면과 식사 리듬을 일정하게 유지하는 것이 가장 좋은 보약이에요."},
    ]
    monthly_current = {
        "period_label": f"{dt.year}년 {dt.month}월 (달운 · {mp['ganji']}({mp['ganji_kr']})월)",
        "overall_score": m_score,
        "score_text": f"100점 만점에 {m_score}점",
        "summary": f"{dt.year}년 {dt.month}월 전체 흐름은 100점 만점에 {m_score}점이에요. {SIPSUNG_TODAY_HINT.get(m_ss, '')}",
        "category_details": mo_cats,
        "lucky_numbers": daily["lucky_numbers"],
        "caution_tip": "이달 중 큰 계약이나 이동은 아래 운세 달력에서 점수가 높고 비교적 무난한 날을 골라 진행해 보세요.",
        "action_tip": f"{dt.month}월 말까지 꼭 끝내고 싶은 핵심 과제 1가지를 달력에 표시해 두고 차근차근 진행해 보세요.",
    }

    return {
        "daily": daily,
        "weekly": weekly,
        "monthly_current": monthly_current,
    }


def compute_yearly_fortune(
    saju_data: dict[str, Any],
    year: int | None = None,
) -> dict[str, Any]:
    """지정 연도(기본 올해)의 년운(세운) 생활 언어 풀이 + 6대 분야 차트."""
    target_year = year or datetime.date.today().year
    yc = calculate_saju(year=target_year, month=6, day=15, hour=12, minute=0, gender="남", daeun_count=5)
    yp = yc["pillars"]["year"]
    score, reasons, sipsung = _score_stem_branch_against_chart(saju_data, yp["gan_idx"], yp["ji_idx"])

    def_elems = sorted(_deficient_elements(saju_data.get("oh_summary", {})))
    lucky_oh = def_elems[0] if def_elems else OH_NORM[GAN_OH[yp["gan_idx"]][0]]
    oh_lucky_nums = {"목": [3, 8], "화": [2, 7], "토": [5, 10], "금": [4, 9], "수": [1, 6]}
    lucky_numbers = oh_lucky_nums.get(lucky_oh, [3, 8])

    work_score = min(98, max(40, score + (6 if sipsung in ("정관", "편관", "식신", "정인") else -1)))
    money_score = min(98, max(40, score + (7 if sipsung in ("정재", "편재") else (-3 if sipsung == "겁재" else 0))))
    cash_score = min(98, max(40, score + (5 if sipsung in ("정재", "식신") else (-4 if sipsung in ("겁재", "상관") else 1))))
    love_score = min(98, max(40, score + (6 if any("합" in r for r in reasons) else (-4 if any("충" in r for r in reasons) else 0))))
    health_score = min(98, max(40, score + (-6 if any("충" in r or "형" in r for r in reasons) else 3)))

    birth_year = int((saju_data.get("solar") or {}).get("year") or target_year)
    k_age = max(1, target_year - birth_year + 1)

    cats = [
        {"key": "overall", "label": "전체운", "score": score, "score_text": f"100점 만점에 {score}점",
         "reading": f"{target_year}년({k_age}세)은 {SIPSUNG_TODAY_HINT.get(sipsung, '차분히 실속을 다져가기 좋은 한 해예요.')}"},
        {"key": "wealth", "label": "재물운", "score": money_score, "score_text": f"100점 만점에 {money_score}점",
         "reading": (
             "한 해 동안 수익 기회를 넓히고 자산을 차곡차곡 불리기 좋은 흐름이에요."
             if money_score >= 76 else
             "무리한 확장이나 고위험 투자보다 현금흐름을 안정적으로 지키는 전략이 유리한 해예요."
         )},
        {"key": "career", "label": "사업·일운", "score": work_score, "score_text": f"100점 만점에 {work_score}점",
         "reading": (
             "실력을 인정받고 역할이나 무대가 한 단계 넓어지기 좋은 해예요. 핵심 프로젝트에 집중해 보세요."
             if work_score >= 76 else
             "속도를 높이기보다 기본기를 다지고 업무 구조를 정돈하면 다음 해 도약의 발판이 됩니다."
         )},
        {"key": "cashflow", "label": "금전·소비운", "score": cash_score, "score_text": f"100점 만점에 {cash_score}점",
         "reading": "연간 예산과 비상자금 비율을 연초에 정해 두면 예상치 못한 지출에도 흔들리지 않아요."},
        {"key": "love", "label": "애정·관계운", "score": love_score, "score_text": f"100점 만점에 {love_score}점",
         "reading": (
             "새로운 인연이나 기존 관계의 신뢰가 깊어지기 좋은 흐름이에요. 열린 태도로 소통해 보세요."
             if love_score >= 76 else
             "가까운 사이일수록 예의를 지키고 서운함은 초기에 부드럽게 풀어내는 편이 좋아요."
         )},
        {"key": "health", "label": "건강·컨디션운", "score": health_score, "score_text": f"100점 만점에 {health_score}점",
         "reading": "계절이 바뀔 때마다 정기 점검과 규칙적인 수면·운동 루틴을 챙기면 한 해 컨디션이 안정됩니다."},
    ]

    has_ch = any("충" in r or "형" in r for r in reasons)
    caution_tip = (
        f"{target_year}년은 변화와 이동 변수가 섞이기 쉬우니 계약·이직·큰 지출은 조건을 두 번 확인한 뒤 결정하세요."
        if has_ch else
        f"{target_year}년은 흐름이 비교적 안정적인 만큼, 상반기에 세운 계획을 하반기까지 꾸준히 밀어가는 힘이 중요해요."
    )
    action_tip = f"{target_year}년에 꼭 이루고 싶은 대표 목표 1~2가지를 정하고, 아래 12개월 월운 차트에서 기회인 달(BEST 3)에 실행 일정을 맞춰 보세요."

    return {
        "year": target_year,
        "age": k_age,
        "ganji": yp["ganji"],
        "ganji_kr": yp["ganji_kr"],
        "sipsung": sipsung,
        "period_label": f"{target_year}년 년운 ({k_age}세 · {yp['ganji']}({yp['ganji_kr']})년)",
        "overall_score": score,
        "score_text": f"100점 만점에 {score}점",
        "summary": f"{target_year}년({k_age}세) 전체 흐름은 100점 만점에 {score}점이에요. {SIPSUNG_TODAY_HINT.get(sipsung, '')}",
        "category_details": cats,
        "lucky_numbers": lucky_numbers,
        "caution_tip": caution_tip,
        "action_tip": action_tip,
        "reasons": reasons,
    }


def compute_daeun_detail_list(saju_data: dict[str, Any]) -> list[dict[str, Any]]:
    """인생 전체 10년 대운별 상세 풀이 목록 (앞 5년/뒤 5년 7:3 흐름 + 6대 분야 차트)."""
    timeline = compute_daeun_timeline(saju_data)
    birth_year = int((saju_data.get("solar") or {}).get("year") or datetime.date.today().year)
    cur_age = max(1, datetime.date.today().year - birth_year + 1)

    def_elems = sorted(_deficient_elements(saju_data.get("oh_summary", {})))
    lucky_oh = def_elems[0] if def_elems else "목"
    oh_lucky_nums = {"목": [3, 8], "화": [2, 7], "토": [5, 10], "금": [4, 9], "수": [1, 6]}
    lucky_numbers = oh_lucky_nums.get(lucky_oh, [3, 8])

    out: list[dict[str, Any]] = []
    for idx, d in enumerate(timeline):
        score = int(d["score"])
        sipsung = d["sipsung"]
        reasons = d.get("reasons") or []
        age_start = int(d.get("age", 1))
        age_end = age_start + 9
        is_current = age_start <= cur_age <= age_end

        work_score = min(98, max(40, score + (6 if sipsung in ("정관", "편관", "식신", "정인") else -1)))
        money_score = min(98, max(40, score + (7 if sipsung in ("정재", "편재") else (-3 if sipsung == "겁재" else 0))))
        cash_score = min(98, max(40, score + (4 if sipsung in ("정재", "식신") else -2)))
        love_score = min(98, max(40, score + (5 if any("합" in r for r in reasons) else (-4 if any("충" in r for r in reasons) else 0))))
        health_score = min(98, max(40, score + (-5 if any("충" in r or "형" in r for r in reasons) else 3)))

        fh_s = d.get("first_half_score", score)
        sh_s = d.get("second_half_score", score)
        fh_rng = d.get("first_half_age_range", f"{age_start}~{age_start + 4}")
        sh_rng = d.get("second_half_age_range", f"{age_start + 5}~{age_end}")
        trend_lbl = d.get("trend_label", "")
        half_note = f"앞 5년({fh_rng}세)은 100점 만점에 {fh_s}점, 뒤 5년({sh_rng}세)은 100점 만점에 {sh_s}점으로 {trend_lbl} 흐름이에요."

        cats = [
            {"key": "overall", "label": "전체운", "score": score, "score_text": f"100점 만점에 {score}점",
             "reading": f"{d['age_range']}세 10년 구간은 {SIPSUNG_TODAY_HINT.get(sipsung, '균형을 잡으며 성장하는 시기예요.')} {half_note}"},
            {"key": "wealth", "label": "재물운", "score": money_score, "score_text": f"100점 만점에 {money_score}점",
             "reading": (
                 "장기 자산 기반을 키우고 수입 파이프라인을 넓히기 좋은 10년이에요."
                 if money_score >= 76 else
                 "단기 수익보다 안정적인 저축·부채 관리로 재무 체력을 다지는 편이 유리한 10년이에요."
             )},
            {"key": "career", "label": "사업·일운", "score": work_score, "score_text": f"100점 만점에 {work_score}점",
             "reading": (
                 "사회적 입지와 전문성이 또렷하게 자리 잡는 시기예요. 대표 경력을 쌓는 데 집중해 보세요."
                 if work_score >= 76 else
                 "새로운 분야를 서둘러 벌이기보다 내 실력과 자격·네트워크를 깊게 다지는 준비기로 삼으면 좋아요."
             )},
            {"key": "cashflow", "label": "금전·소비운", "score": cash_score, "score_text": f"100점 만점에 {cash_score}점",
             "reading": "10년 단위 큰 지출(주거·교육·투자)을 미리 계획해 두면 자금 흐름이 훨씬 편안해집니다."},
            {"key": "love", "label": "애정·관계운", "score": love_score, "score_text": f"100점 만점에 {love_score}점",
             "reading": "함께 오래 갈 수 있는 신뢰 중심의 인간관계와 가정의 안정을 챙길수록 운기가 살아납니다."},
            {"key": "health", "label": "건강·컨디션운", "score": health_score, "score_text": f"100점 만점에 {health_score}점",
             "reading": "10년 리듬이 바뀌는 전환기에는 무리한 과로를 피하고 체력 관리 루틴을 꾸준히 이어가세요."},
        ]

        out.append({
            "index": idx,
            "age_range": d["age_range"],
            "ganji": d["ganji"],
            "ganji_kr": d.get("ganji_kr", ""),
            "sipsung": sipsung,
            "branch_sipsung": d.get("branch_sipsung", ""),
            "is_current": is_current,
            "first_half_age_range": fh_rng,
            "second_half_age_range": sh_rng,
            "first_half_score": fh_s,
            "second_half_score": sh_s,
            "trend_label": trend_lbl,
            "period_label": f"{d['age_range']}세 대운 · {d['ganji']}({d.get('ganji_kr', '')})" + (" [현재 대운]" if is_current else ""),
            "overall_score": score,
            "score_text": f"100점 만점에 {score}점",
            "summary": f"{d['age_range']}세 10년 대운은 100점 만점에 {score}점이에요. {half_note}",
            "category_details": cats,
            "lucky_numbers": lucky_numbers,
            "caution_tip": "10년 대운이 바뀌는 첫 1~2년은 환경 변화가 잦을 수 있으니 무리한 결정보다 방향 점검에 시간을 쓰세요.",
            "action_tip": f"이 10년 구간에서는 { '뒤 5년 상승 흐름을 대비해 앞 5년에 실력을 쌓는 전략' if sh_s > fh_s else '앞 5년 좋은 흐름을 활용해 핵심 성과를 빠르게 굳히는 전략' }이 가장 유리해요.",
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
        months.append({
            "month": m,
            "label": f"{m}월",
            "ganji": mp["ganji"],
            "ganji_kr": mp["ganji_kr"],
            "sipsung": sipsung,
            "score": score,
            "reasons": reasons,
            "hint": SIPSUNG_TODAY_HINT.get(sipsung, ""),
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
