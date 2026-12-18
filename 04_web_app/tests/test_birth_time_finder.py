"""태어난 시간 찾기 역검증(10건 Top-2 적중률 ≥ 60%) · 중립성 · 비단정 문구 테스트 (BIRTH-TIME-FINDER-SPEC.md)."""

from __future__ import annotations

import sys
from pathlib import Path

WEB_DIR = Path(__file__).resolve().parent.parent
if str(WEB_DIR) not in sys.path:
    sys.path.insert(0, str(WEB_DIR))

from birth_time_finder import (  # noqa: E402
    _build_candidates,
    _score_option_for_candidate,
    evaluate_birth_time_finder,
    prepare_birth_time_finder,
)


# 연령대·성별·실제 시진이 골고루 섞인 10개 역검증 샘플
REVERSE_SAMPLES = [
    (1974, 3, 15, "남", "묘시"),
    (1988, 11, 22, "여", "미시"),
    (1995, 7, 4, "여", "해시"),
    (1966, 1, 19, "남", "진시"),
    (2001, 5, 30, "여", "사시"),
    (1984, 6, 15, "남", "오시"),
    (1960, 3, 15, "여", "인시"),
    (1992, 10, 24, "남", "자시"),
    (1979, 8, 8, "여", "신시"),
    (2005, 12, 1, "남", "술시"),
]


def _simulate_true_answers(year: int, month: int, day: int, gender: str, true_sijin: str) -> dict[str, str]:
    """정답 시진의 실제 특징과 가장 잘 맞는 선택지를 골라 사용자가 답한 것처럼 시뮬레이션."""
    prep = prepare_birth_time_finder(year, month, day, gender=gender, approx_period="all")
    candidates, _ = _build_candidates(year, month, day, gender, False, False, "all", True)
    true_cand = next(c for c in candidates if c["id"] == true_sijin)
    feats = true_cand["features"]
    answers: dict[str, str] = {}
    for q in prep["questions"]:
        best_opt = "unknown"
        best_sc = 0.0
        for opt in q["options"]:
            k = opt["key"]
            if k in ("unknown", "neutral"):
                continue
            sc = _score_option_for_candidate(q["id"], k, feats)
            if sc > best_sc:
                best_sc = sc
                best_opt = k
        answers[q["id"]] = best_opt
    return answers


def test_reverse_validation_top2_accuracy_at_least_60_percent() -> None:
    hits_top2 = 0
    for y, m, d, g, true_sijin in REVERSE_SAMPLES:
        answers = _simulate_true_answers(y, m, d, g, true_sijin)
        res = evaluate_birth_time_finder(y, m, d, gender=g, approx_period="all", answers=answers)
        top2_ids = res["ranked_ids"][:2]
        if true_sijin in top2_ids:
            hits_top2 += 1
        # 단정 표현 금지 점검
        assert "에 태어났습니다" not in res["headline"]
        assert "에 태어났습니다" not in res["message"]
        assert res["confidence"] in ("높음", "보통", "낮음")

    accuracy = hits_top2 / len(REVERSE_SAMPLES)
    assert accuracy >= 0.60, f"역검증 Top-2 적중률 미달: {hits_top2}/{len(REVERSE_SAMPLES)} ({accuracy:.0%})"


def test_all_unknown_answers_is_neutral_and_low_confidence() -> None:
    prep = prepare_birth_time_finder(1990, 5, 15, gender="남")
    answers = {q["id"]: "unknown" for q in prep["questions"]}
    res = evaluate_birth_time_finder(1990, 5, 15, gender="남", answers=answers)
    assert res["confidence"] == "낮음"
    assert res["top_candidates"] == []
    assert "생년월일만으로" in res["message"]


def test_approx_period_reduces_candidates_and_jasi_notice() -> None:
    prep_dawn = prepare_birth_time_finder(1992, 10, 24, gender="남", approx_period="dawn")
    assert prep_dawn["candidate_count"] == 3  # 자·축·인

    answers = _simulate_true_answers(1992, 10, 24, "남", "자시")
    res = evaluate_birth_time_finder(1992, 10, 24, gender="남", approx_period="dawn", answers=answers)
    if res["top_candidates"] and res["top_candidates"][0]["id"] == "자시":
        assert res["is_jasi_top"] is True
        assert "경계" in res["jasi_notice"]
