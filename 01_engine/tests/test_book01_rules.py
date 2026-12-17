"""1권(알기쉬운 사주유틸리티 제1부 명식작성법) 6대 기준 검증 테스트."""

from __future__ import annotations

from python_src import calculate_saju


def test_01_yajasi_keeps_same_day_pillar() -> None:
    """1) 야자시(23:30~23:59) 기본 적용 시 금일 일진 유지, 조자시(False) 시 익일 일진 전환."""
    base = calculate_saju(1990, 5, 15, 22, 0, gender="남")
    yajasi = calculate_saju(1990, 5, 15, 23, 40, gender="남", use_yajasi=True)
    jojasi = calculate_saju(1990, 5, 15, 23, 40, gender="남", use_yajasi=False)

    assert yajasi["time_correction"]["is_yajasi"] is True
    assert yajasi["pillars"]["day"]["ganji"] == base["pillars"]["day"]["ganji"]
    assert yajasi["pillars"]["hour"]["ji"] == "子"
    assert jojasi["pillars"]["day"]["ganji"] != base["pillars"]["day"]["ganji"]


def test_02_branch_sipsung_uses_main_stem() -> None:
    """2) 지지 십성은 사령 지장간이 아니라 각 지지의 본기(정기) 기준으로 산출."""
    # 1990-05-15 14:30 남: 일간 庚(금), 일지 辰(본기 戊토 -> 편인), 시지 未(본기 己토 -> 정인)
    res = calculate_saju(1990, 5, 15, 14, 30, gender="남")
    assert res["pillars"]["day"]["gan"] == "庚"
    assert res["pillars"]["day"]["ji"] == "辰"
    assert res["pillars"]["day"]["sipsung"]["ji"] == "편인"
    assert res["pillars"]["hour"]["ji"] == "未"
    assert res["pillars"]["hour"]["sipsung"]["ji"] == "정인"
    # 월지 사령 십성은 지장간에 별도 보관
    assert "dominant_sipsung" in res["pillars"]["month"]["jijanggan"]


def test_03_solar_term_30min_korea_offset() -> None:
    """3) 동경 135도 기간에는 절입시각 +30분(한국 자연 절입시각)이 반영됨."""
    # 1996년 입춘 기준 시각은 22:08 -> +30분 지연 시 22:38이 실제 절입시각
    before_kor_ipchun = calculate_saju(1996, 2, 4, 22, 20, gender="남")
    after_kor_ipchun = calculate_saju(1996, 2, 4, 22, 45, gender="남")

    assert before_kor_ipchun["time_correction"]["solar_term_offset_minutes"] == 30
    assert before_kor_ipchun["pillars"]["year"]["ganji"] == "乙亥"
    assert after_kor_ipchun["pillars"]["year"]["ganji"] == "丙子"


def test_04_dst_and_utc830_correction() -> None:
    """4) 대한민국 서머타임(-1시간) 및 동경 127.5도(1954~1961) 자동 감지·보정."""
    # 1988-07-15 14:00 (서머타임 기간): -1시간 보정 -> 13:00 (오시 午, 보정 전이면 14:00 미시 未)
    dst_1988 = calculate_saju(1988, 7, 15, 14, 0, gender="남", apply_dst=True)
    nodst_1988 = calculate_saju(1988, 7, 15, 14, 0, gender="남", apply_dst=False)

    assert dst_1988["time_correction"]["is_dst"] is True
    assert dst_1988["time_correction"]["dst_minutes"] == -60
    assert dst_1988["time_correction"]["adjusted_solar"]["hour"] == 13
    assert dst_1988["pillars"]["hour"]["ji"] == "午"
    assert nodst_1988["pillars"]["hour"]["ji"] == "未"

    # 1957-07-15 14:15: 서머타임(-1시간 -> 13:15) + 동경 127.5도(정시 경계 -> 13:15는 미시 未)
    dst_1957 = calculate_saju(1957, 7, 15, 14, 15, gender="여", apply_dst=True)
    assert dst_1957["time_correction"]["is_dst"] is True
    assert dst_1957["time_correction"]["is_utc830"] is True
    assert dst_1957["time_correction"]["solar_term_offset_minutes"] == 0
    assert dst_1957["pillars"]["hour"]["ji"] == "未"


def test_05_daeun_starts_after_month_pillar() -> None:
    """5) 대운 pillars[0]은 월주 자체가 아니라 월주 다음/이전 간지(1대운)부터 시작."""
    res = calculate_saju(1990, 5, 15, 14, 30, gender="남")
    month_gj = res["pillars"]["month"]["ganji"]  # 辛巳
    daeun = res["daeun"]

    assert daeun["initial_pillar"]["ganji"] == month_gj
    assert daeun["pillars"][0]["order"] == 1
    assert daeun["pillars"][0]["ganji"] != month_gj  # 순행 -> 壬午
    assert daeun["pillars"][0]["ganji"] == "壬午"
    assert daeun["pillars"][0]["start_age"] == daeun["start_age"]


def test_06_muyng_goong_changes_at_mid_term() -> None:
    """6) 명궁은 중기(中氣) 전후로 월장이 전환되며, 생년간 오호둔 천간 포함 2글자 간지로 반환됨."""
    before_mid = calculate_saju(1990, 5, 15, 14, 30, gender="남")
    after_mid = calculate_saju(1990, 5, 25, 14, 30, gender="남")

    assert before_mid["pillars"]["month"]["ji"] == after_mid["pillars"]["month"]["ji"] == "巳"
    assert before_mid["pillars"]["hour"]["ji"] == after_mid["pillars"]["hour"]["ji"] == "未"
    assert len(before_mid["extra"]["muyng_goong"]) == 2
    assert len(after_mid["extra"]["muyng_goong"]) == 2
    assert before_mid["extra"]["muyng_goong"] != after_mid["extra"]["muyng_goong"]


def test_07_taewon_and_standardized_names() -> None:
    """7) 태원(월간+1, 월지+3) 및 12신살(도화살·육해살)·12운성(제왕) 표준 명칭 검증."""
    from python_src.data import SINSAL12_NAMES, UN12_NAMES
    from python_src.saju_calc import get_taewon

    assert "도화살" in SINSAL12_NAMES and "년살" not in SINSAL12_NAMES
    assert "육해살" in SINSAL12_NAMES and "육화살" not in SINSAL12_NAMES
    assert "제왕" in UN12_NAMES and "상왕" not in UN12_NAMES

    # 1권 원문 예시: 丙(2)申(8)월 -> 丁(3)亥(11)
    assert get_taewon(2, 8) == {"ganji": "丁亥", "ganji_kr": "정해"}

    # 1990-05-15: 월주 辛(7)巳(5) -> 태원 壬(8)申(8)
    res = calculate_saju(1990, 5, 15, 14, 30, gender="남")
    assert res["extra"]["taewon"] == "壬申"
    assert res["extra"]["taewon_kr"] == "임신"
