"""기존 VB6 만세력 프로그램 정답지 기준 pytest 검증 테스트."""

from __future__ import annotations

import pytest

from python_src import calculate_saju


@pytest.mark.parametrize(
    "year, month, day, hour, minute, gender, is_lunar, is_leap_month, expected_kr, expected_hanja",
    [
        (
            1974, 4, 5, 7, 0, "남", True, True,
            ("갑인", "기사", "정묘", "계묘"),
            ("甲寅", "己巳", "丁卯", "癸卯"),
        ),
        (
            1973, 1, 28, 18, 2, "여", True, False,
            ("계축", "갑인", "정유", "기유"),
            ("癸丑", "甲寅", "丁酉", "己酉"),
        ),
    ],
)
def test_vb6_ground_truth_pillars(
    year: int,
    month: int,
    day: int,
    hour: int,
    minute: int,
    gender: str,
    is_lunar: bool,
    is_leap_month: bool,
    expected_kr: tuple[str, str, str, str],
    expected_hanja: tuple[str, str, str, str],
) -> None:
    result = calculate_saju(
        year=year,
        month=month,
        day=day,
        hour=hour,
        minute=minute,
        gender=gender,
        is_lunar=is_lunar,
        is_leap_month=is_leap_month,
    )

    pillars = result["pillars"]
    actual_kr = (
        pillars["year"]["ganji_kr"],
        pillars["month"]["ganji_kr"],
        pillars["day"]["ganji_kr"],
        pillars["hour"]["ganji_kr"],
    )
    actual_hanja = (
        pillars["year"]["ganji"],
        pillars["month"]["ganji"],
        pillars["day"]["ganji"],
        pillars["hour"]["ganji"],
    )

    assert actual_kr == expected_kr, (
        f"한글 간지 불일치 (solar={result['input']['solar']}, lunar={result['input']['lunar']}): "
        f"actual={actual_kr}, expected={expected_kr}"
    )
    assert actual_hanja == expected_hanja, (
        f"한자 간지 불일치 (solar={result['input']['solar']}, lunar={result['input']['lunar']}): "
        f"actual={actual_hanja}, expected={expected_hanja}"
    )
