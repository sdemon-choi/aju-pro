"""태어난 시간 찾기 (12시진 후보 생성 · 차이 추출 · 변별력 정렬 질문 · 점수제 채점 · 확신도 3단계).

BIRTH-TIME-FINDER-SPEC.md 기준 구현:
- 기존 01_engine의 calculate_saju()를 12시진 대표 시각으로 호출해 후보별 시주 특징을 추출합니다.
- 결과는 확정 출생 시간이 아닌 참고용 추정이며, 확신도(높음/보통/낮음)만 표시합니다.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
ENGINE_DIR = ROOT_DIR / "01_engine"
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from python_src import calculate_saju  # noqa: E402

SIJIN_TABLE: list[dict[str, Any]] = [
    {"id": "자시", "branch": "子", "label": "자시(子時)", "range": "23:30~01:30", "hour": 0, "minute": 30, "period": "dawn"},
    {"id": "축시", "branch": "丑", "label": "축시(丑時)", "range": "01:30~03:30", "hour": 2, "minute": 0, "period": "dawn"},
    {"id": "인시", "branch": "寅", "label": "인시(寅時)", "range": "03:30~05:30", "hour": 4, "minute": 0, "period": "dawn"},
    {"id": "묘시", "branch": "卯", "label": "묘시(卯時)", "range": "05:30~07:30", "hour": 6, "minute": 0, "period": "morning"},
    {"id": "진시", "branch": "辰", "label": "진시(辰時)", "range": "07:30~09:30", "hour": 8, "minute": 0, "period": "morning"},
    {"id": "사시", "branch": "巳", "label": "사시(巳時)", "range": "09:30~11:30", "hour": 10, "minute": 0, "period": "day"},
    {"id": "오시", "branch": "午", "label": "오시(午時)", "range": "11:30~13:30", "hour": 12, "minute": 0, "period": "day"},
    {"id": "미시", "branch": "未", "label": "미시(未時)", "range": "13:30~15:30", "hour": 14, "minute": 0, "period": "day"},
    {"id": "신시", "branch": "申", "label": "신시(申時)", "range": "15:30~17:30", "hour": 16, "minute": 0, "period": "day"},
    {"id": "유시", "branch": "酉", "label": "유시(酉時)", "range": "17:30~19:30", "hour": 18, "minute": 0, "period": "evening"},
    {"id": "술시", "branch": "戌", "label": "술시(戌時)", "range": "19:30~21:30", "hour": 20, "minute": 0, "period": "evening"},
    {"id": "해시", "branch": "亥", "label": "해시(亥時)", "range": "21:30~23:30", "hour": 22, "minute": 0, "period": "evening"},
]

_SIPSUNG_GROUP = {
    "비견": "비겁", "겁재": "비겁",
    "식신": "식상", "상관": "식상",
    "편재": "재성", "정재": "재성",
    "편관": "관성", "정관": "관성",
    "편인": "인성", "정인": "인성",
}
_OH_KR = {"木": "목", "火": "화", "土": "토", "金": "금", "金": "금", "水": "수"}
_STRONG_UN12 = {"장생", "관대", "건록", "제왕"}
_CALM_UN12 = {"쇠", "병", "사", "묘", "절", "태", "양"}


def _extract_candidate_features(saju: dict[str, Any]) -> dict[str, Any]:
    """후보 시진 사주에서 시주(時柱)에 의해 달라지는 핵심 특징만 추출."""
    hp = saju["pillars"]["hour"]
    dp = saju["pillars"]["day"]
    g_ss = hp["sipsung"]["gan"]
    j_ss = hp["sipsung"]["ji"]
    g_grp = _SIPSUNG_GROUP.get(g_ss, "")
    j_grp = _SIPSUNG_GROUP.get(j_ss, "")
    groups = {x for x in (g_grp, j_grp) if x}

    g_oh = _OH_KR.get(hp["oh"]["gan"]["element"], "")
    j_oh = _OH_KR.get(hp["oh"]["ji"]["element"], "")
    hour_ohs = {x for x in (g_oh, j_oh) if x}

    un12 = hp.get("un12", "")
    sinsal_day = (hp.get("sinsal12") or {}).get("by_day", "")
    sinsal_yr = (hp.get("sinsal12") or {}).get("by_year", "")
    sinsals = {sinsal_day, sinsal_yr}

    h_ji = hp["ji"]
    d_ji = dp["ji"]
    hcp = hp.get("hap_chung_pa_hyung_hae") or {}
    has_day_hap = d_ji in (hcp.get("합") or [])
    has_day_chung = d_ji in (hcp.get("충") or [])

    return {
        "hour_ganji": hp["ganji"],
        "hour_ganji_kr": hp["ganji_kr"],
        "gan_sipsung": g_ss,
        "ji_sipsung": j_ss,
        "groups": groups,
        "hour_ohs": hour_ohs,
        "un12": un12,
        "is_active_un12": un12 in _STRONG_UN12,
        "is_calm_un12": un12 in _CALM_UN12,
        "has_yeokma_dohwa": any(k in "".join(sinsals) for k in ("역마", "도화", "장성")),
        "has_hwagae": any("화개" in s for s in sinsals),
        "has_day_hap": has_day_hap,
        "has_day_chung": has_day_chung,
    }


def _build_candidates(
    year: int,
    month: int,
    day: int,
    gender: str,
    is_lunar: bool,
    is_leap_month: bool,
    approx_period: str = "all",
    apply_dst: bool = True,
) -> tuple[list[dict[str, Any]], int]:
    """12시진(또는 대략 시간대 필터) 후보 사주와 대표 대운 전환 나이를 산출."""
    rows = [s for s in SIJIN_TABLE if approx_period == "all" or s["period"] == approx_period]
    if not rows:
        rows = list(SIJIN_TABLE)

    candidates: list[dict[str, Any]] = []
    turn_age = 30
    for s in rows:
        saju = calculate_saju(
            year=year,
            month=month,
            day=day,
            hour=s["hour"],
            minute=s["minute"],
            gender=gender,
            is_lunar=is_lunar,
            is_leap_month=is_leap_month,
            use_yajasi=True,
            apply_dst=apply_dst,
        )
        if not candidates:
            daeun_p = (saju.get("daeun") or {}).get("pillars") or []
            if len(daeun_p) >= 3:
                turn_age = int(daeun_p[2].get("start_age") or 30)
            elif daeun_p:
                turn_age = int(daeun_p[0].get("start_age") or 25)
        feats = _extract_candidate_features(saju)
        candidates.append({**s, "features": feats})
    return candidates, turn_age


def _score_option_for_candidate(q_id: str, opt_key: str, feats: dict[str, Any]) -> float:
    """질문-선택지별 후보 적합도 가중치 (+1.5~+2.0 일치, -0.5 불일치, 0 중립)."""
    if opt_key in ("unknown", "neutral"):
        return 0.0
    grps = feats["groups"]
    ohs = feats["hour_ohs"]

    if q_id == "q1_energy":
        if opt_key == "solo":
            return 2.0 if ("인성" in grps or feats["has_hwagae"]) else (-0.4 if "식상" in grps or "비겁" in grps else 0.0)
        if opt_key == "social":
            return 2.0 if ("식상" in grps or "비겁" in grps or feats["has_yeokma_dohwa"]) else (-0.4 if "인성" in grps else 0.0)

    elif q_id == "q2_career":
        if opt_key == "org":
            return 2.0 if ("관성" in grps or "인성" in grps) else (-0.5 if "식상" in grps or "재성" in grps else 0.0)
        if opt_key == "indep":
            return 2.0 if ("식상" in grps or "재성" in grps or "비겁" in grps) else (-0.5 if "관성" in grps else 0.0)

    elif q_id == "q3_money":
        if opt_key == "save":
            return 2.0 if ("재성" in grps or "관성" in grps) else (-0.4 if "식상" in grps else 0.0)
        if opt_key == "spend":
            return 2.0 if ("식상" in grps or "비겁" in grps) else (-0.4 if "재성" in grps else 0.0)

    elif q_id == "q4_turning":
        if opt_key == "smooth":
            return 1.6 if (feats["is_active_un12"] or feats["has_day_hap"]) else (-0.4 if feats["has_day_chung"] else 0.0)
        if opt_key == "endure":
            return 1.6 if (feats["has_day_chung"] or feats["is_calm_un12"]) else (-0.4 if feats["has_day_hap"] else 0.0)

    elif q_id == "q5_body":
        if opt_key == "digest":
            return 1.8 if "토" in ohs else (-0.3 if "목" in ohs else 0.0)
        if opt_key == "sleep":
            return 1.8 if ("화" in ohs or "수" in ohs) else (-0.3 if "토" in ohs else 0.0)
        if opt_key == "muscle":
            return 1.8 if ("목" in ohs or "금" in ohs) else (-0.3 if "수" in ohs else 0.0)

    elif q_id == "q6_relation":
        if opt_key == "care":
            return 1.5 if ("식상" in grps or "재성" in grps) else (-0.2 if "인성" in grps else 0.0)
        if opt_key == "rely":
            return 1.5 if ("인성" in grps or feats["has_day_hap"]) else (-0.2 if "비겁" in grps else 0.0)
        if opt_key == "space":
            return 1.5 if ("비겁" in grps or "관성" in grps or feats["has_day_chung"]) else 0.0

    elif q_id == "q7_late_life":
        if opt_key == "active":
            return 2.0 if (feats["is_active_un12"] or feats["has_yeokma_dohwa"] or "재성" in grps) else (-0.4 if feats["is_calm_un12"] else 0.0)
        if opt_key == "calm":
            return 2.0 if (feats["is_calm_un12"] or feats["has_hwagae"] or "인성" in grps) else (-0.4 if feats["is_active_un12"] else 0.0)

    elif q_id == "q8_start":
        if opt_key == "plan":
            return 1.8 if ("인성" in grps or "관성" in grps or "토" in ohs or "금" in ohs) else (-0.4 if "화" in ohs else 0.0)
        if opt_key == "action":
            return 1.8 if ("식상" in grps or "비겁" in grps or "목" in ohs or "화" in ohs) else (-0.4 if "인성" in grps else 0.0)

    return 0.0


def _build_question_pool(turn_age: int) -> list[dict[str, Any]]:
    """BIRTH-TIME-FINDER-SPEC 4.4 기준 8개 균형 질문 풀."""
    return [
        {
            "id": "q1_energy",
            "category": "성향",
            "guide": "평소의 나를 떠올리며 골라 주세요. 어느 쪽이 더 좋은 답은 없어요.",
            "question": "혼자 있는 시간과 사람들과 있는 시간 중, 어느 쪽에서 에너지가 차오르나요?",
            "options": [
                {"key": "solo", "label": "혼자 깊이 파고들 때"},
                {"key": "social", "label": "사람들과 어울릴 때"},
                {"key": "neutral", "label": "상황에 따라 달라요"},
                {"key": "unknown", "label": "모르겠어요"},
            ],
        },
        {
            "id": "q2_career",
            "category": "성향",
            "guide": "평소의 나를 떠올리며 골라 주세요. 어느 쪽이 더 좋은 답은 없어요.",
            "question": "지금까지 해온 일은 어느 쪽에 가까웠나요?",
            "options": [
                {"key": "org", "label": "조직 안에서 맡은 역할을 해내는 일"},
                {"key": "indep", "label": "내 이름으로 하는 일 (사업·프리랜서·전문직)"},
                {"key": "neutral", "label": "둘 다 해봤어요"},
                {"key": "unknown", "label": "모르겠어요"},
            ],
        },
        {
            "id": "q3_money",
            "category": "성향",
            "guide": "평소의 나를 떠올리며 골라 주세요. 어느 쪽이 더 좋은 답은 없어요.",
            "question": "돈이 생기면 먼저 하는 쪽은 어느 쪽인가요?",
            "options": [
                {"key": "save", "label": "모아두는 편이에요"},
                {"key": "spend", "label": "경험이나 사람에게 쓰는 편이에요"},
                {"key": "neutral", "label": "그때그때 달라요"},
                {"key": "unknown", "label": "모르겠어요"},
            ],
        },
        {
            "id": "q4_turning",
            "category": "사건",
            "guide": "기억나는 범위에서 골라 주세요. 정확하지 않아도 괜찮아요.",
            "question": f"{turn_age}세 무렵을 떠올려 보세요. 그때의 삶은 어느 쪽에 가까웠나요?",
            "options": [
                {"key": "smooth", "label": "일이 풀리고 자리가 잡히던 시기"},
                {"key": "endure", "label": "버티고 정리하던 시기"},
                {"key": "neutral", "label": "특별히 기억나는 게 없어요"},
                {"key": "unknown", "label": "모르겠어요"},
            ],
        },
        {
            "id": "q5_body",
            "category": "건강 경향",
            "guide": "병을 맞히는 질문이 아니에요. 평소 몸의 경향만 여쭤보는 거예요.",
            "question": "평소 몸에서 먼저 신호가 오는 쪽은 어디인가요?",
            "options": [
                {"key": "digest", "label": "소화·속이 예민한 편"},
                {"key": "sleep", "label": "잠·신경이 예민한 편"},
                {"key": "muscle", "label": "근육·관절이 먼저 뻐근한 편"},
                {"key": "unknown", "label": "모르겠어요"},
            ],
        },
        {
            "id": "q6_relation",
            "category": "가족·관계",
            "guide": "답하기 어려우시면 건너뛰셔도 돼요. 이 질문은 결과에 조금만 반영돼요.",
            "question": "가까운 사람들과의 관계에서 나는 어느 쪽인가요?",
            "options": [
                {"key": "care", "label": "챙기고 보살피는 쪽"},
                {"key": "rely", "label": "기대고 의지하는 쪽"},
                {"key": "space", "label": "적당한 거리를 두는 쪽"},
                {"key": "unknown", "label": "답하지 않을게요"},
            ],
        },
        {
            "id": "q7_late_life",
            "category": "성향",
            "guide": "평소의 나를 떠올리며 골라 주세요. 어느 쪽이 더 좋은 답은 없어요.",
            "question": "나이 들어서의 모습을 그려보면 어느 쪽이 마음에 드나요?",
            "options": [
                {"key": "active", "label": "일이나 활동과 연결돼 있는 모습"},
                {"key": "calm", "label": "조용히 정리하며 지내는 모습"},
                {"key": "unknown", "label": "아직 잘 모르겠어요"},
            ],
        },
        {
            "id": "q8_start",
            "category": "성향",
            "guide": "평소의 나를 떠올리며 골라 주세요. 어느 쪽이 더 좋은 답은 없어요.",
            "question": "새로운 일을 시작할 때 나는 어느 쪽인가요?",
            "options": [
                {"key": "plan", "label": "준비를 갖추고 천천히 시작해요"},
                {"key": "action", "label": "일단 부딪히며 배워요"},
                {"key": "unknown", "label": "모르겠어요"},
            ],
        },
    ]


def _question_discrimination_score(q: dict[str, Any], candidates: list[dict[str, Any]]) -> float:
    """후보들을 얼마나 균형 있게 가르는지 변별력 점수 계산."""
    active_opts = [o["key"] for o in q["options"] if o["key"] not in ("unknown", "neutral")]
    total_spread = 0.0
    for opt_k in active_opts:
        vals = [_score_option_for_candidate(q["id"], opt_k, c["features"]) for c in candidates]
        if vals:
            pos = sum(1 for v in vals if v > 0)
            neg_or_zero = len(vals) - pos
            # 후보를 반반에 가깝게 나눌수록 변별력이 높음
            total_spread += min(pos, neg_or_zero)
    return total_spread


def prepare_birth_time_finder(
    year: int,
    month: int,
    day: int,
    gender: str = "남",
    is_lunar: bool = False,
    is_leap_month: bool = False,
    approx_period: str = "all",
    apply_dst: bool = True,
) -> dict[str, Any]:
    """후보 시진 생성 후 변별력 순으로 정렬된 8개 질문 반환."""
    candidates, turn_age = _build_candidates(
        year, month, day, gender, is_lunar, is_leap_month, approx_period, apply_dst
    )
    pool = _build_question_pool(turn_age)
    pool.sort(key=lambda q: _question_discrimination_score(q, candidates), reverse=True)
    return {
        "candidate_count": len(candidates),
        "approx_period": approx_period,
        "questions": pool,
    }


def evaluate_birth_time_finder(
    year: int,
    month: int,
    day: int,
    gender: str = "남",
    is_lunar: bool = False,
    is_leap_month: bool = False,
    approx_period: str = "all",
    apply_dst: bool = True,
    answers: dict[str, str] | None = None,
) -> dict[str, Any]:
    """사용자 답변으로 후보 시진 채점 → 상위 1~2개 후보 + 확신도(높음/보통/낮음) 반환."""
    answers = answers or {}
    candidates, _ = _build_candidates(
        year, month, day, gender, is_lunar, is_leap_month, approx_period, apply_dst
    )

    meaningful_answers = [
        (qid, opt) for qid, opt in answers.items()
        if opt and opt not in ("unknown", "neutral")
    ]

    scored: list[tuple[float, dict[str, Any]]] = []
    for c in candidates:
        sc = 0.0
        for qid, opt in meaningful_answers:
            sc += _score_option_for_candidate(qid, opt, c["features"])
        scored.append((round(sc, 3), c))

    # 동점 시 입력 순서를 유지하되, 모두 0점이면 낮음으로 중립 처리
    scored.sort(key=lambda x: x[0], reverse=True)
    top1_score, top1 = scored[0]
    top2_score, top2 = scored[1] if len(scored) > 1 else (-999.0, top1)
    gap = round(top1_score - top2_score, 3)

    if len(meaningful_answers) < 3 or top1_score <= 0.5 or (len(scored) > 1 and top1_score == scored[-1][0]):
        confidence = "낮음"
        headline = "답하신 내용만으로는 시간대를 하나로 좁히기 어려웠어요"
        message = (
            "답하신 내용만으로는 시간대를 하나로 좁히기 어려웠어요. "
            "억지로 시간을 채우면 풀이가 오히려 빗나갈 수 있어서, 이번에는 생년월일만으로 보는 풀이를 권해요. "
            "가족에게 출생 시간대를 여쭤보실 수 있다면, 그 정보로 다시 보시는 게 가장 정확해요."
        )
        top_list = []
    elif gap >= 1.5 and len(meaningful_answers) >= 4:
        confidence = "높음"
        headline = f"{top1['label']} ({top1['range']})일 가능성이 상대적으로 높게 나왔어요"
        message = (
            f"답하신 내용으로는 {top1['label']}({top1['range']})에 태어나셨을 가능성이 가장 높게 나왔어요. "
            "이 시간대로 풀이를 보면 자녀·말년·직업의 결까지 채워서 볼 수 있어요. "
            "다만 이 결과는 질문 답변으로 좁힌 추정이라 실제 출생 시간과 다를 수 있으니, "
            "부모님이나 출생 기록으로 확인이 가능하시다면 한 번 더 맞춰 보시는 걸 권해요."
        )
        top_list = [top1]
    else:
        confidence = "보통"
        headline = f"{top1['label']}과 {top2['label']} 두 후보가 비슷하게 나왔어요"
        message = (
            f"{top1['label']}({top1['range']})과 {top2['label']}({top2['range']}) 두 후보가 비슷하게 나왔어요. "
            "어느 한쪽으로 단정하기는 어려워서, 두 시간대 풀이를 각각 보시고 더 와닿는 쪽을 고르시는 방법을 권해요. "
            "그래도 고르기 어려우시면 생년월일만으로 보는 풀이가 더 솔직할 수 있어요."
        )
        top_list = [top1, top2]

    is_jasi_top = bool(top_list and top_list[0]["id"] == "자시")
    jasi_notice = (
        "자시는 날짜가 바뀌는 경계에 걸친 시간대예요. "
        "태어난 날짜가 전날 밤인지 당일 새벽인지에 따라 사주가 달라질 수 있으니, 이 부분은 가족 확인이 특히 도움이 돼요."
        if is_jasi_top else ""
    )

    return {
        "confidence": confidence,
        "answered_count": len(meaningful_answers),
        "headline": headline,
        "message": message,
        "is_jasi_top": is_jasi_top,
        "jasi_notice": jasi_notice,
        "top_candidates": [
            {
                "id": c["id"],
                "label": c["label"],
                "range": c["range"],
                "hour": c["hour"],
                "minute": c["minute"],
                "hour_ganji": c["features"]["hour_ganji"],
                "hour_ganji_kr": c["features"]["hour_ganji_kr"],
            }
            for c in top_list
        ],
        "ranked_ids": [c["id"] for _, c in scored],
        "common_notices": [
            "이 결과는 참고용 추정이에요. 확정된 출생 시간이 아니에요.",
            "답을 바꾸면 결과가 달라질 수 있어요. 다시 해보셔도 돼요.",
        ],
    }
