"""만세력 핵심 역법·천문·간지 계산 모듈 (VB6 `modCalendar.bas` 변환).

VB6의 음수 산술 동작(`Int`, `Fix`, `Mod`, `Round`)을 Python 3에서 정확히 재현하기 위해
`vb_int`, `vb_fix`, `vb_mod`, `vb_round` 헬퍼를 사용합니다.
"""

from __future__ import annotations

import datetime
import math
from dataclasses import dataclass
from typing import Any

from .data import (
    DISP2DAYS_JUMP_MIN_END_YEAR,
    DISP2DAYS_JUMP_TABLE,
    DISP2DAYS_JUMP_TARGET_YEAR,
    LUNAR_EPOCH_DAY,
    LUNAR_EPOCH_MONTH,
    LUNAR_EPOCH_YEAR,
    MONTH_ARRAY,
    PI,
    UNIT_DAY,
    UNIT_HOUR,
    UNIT_MIN,
    UNIT_MONTH,
    UNIT_YEAR,
    YEAR_MINUTES,
)


# ---------------------------------------------------------------------------
# VB6 산술 호환 헬퍼
# ---------------------------------------------------------------------------
def vb_int(x: float) -> int:
    """VB6 Int(x): x보다 작거나 같은 최대 정수 (음수에서도 -∞ 방향 내림)."""
    return math.floor(x)


def vb_fix(x: float) -> int:
    """VB6 Fix(x): 0 방향으로 소수부 절삭."""
    return math.trunc(x)


def vb_mod(a: int, b: int) -> int:
    """VB6 Mod 연산자: 피제수(a)의 부호를 따르는 절삭 나머지."""
    r = abs(a) % abs(b)
    return -r if a < 0 else r


def vb_round(x: float) -> int:
    """VB6 Round(x) 및 Integer/Long 대입 시 반올림(은행원 반올림)."""
    return int(round(x))


# ---------------------------------------------------------------------------
# 반환용 데이터 구조
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class DateTimeTuple:
    year: int
    month: int
    day: int
    hour: int
    minute: int

    def to_dict(self) -> dict[str, int]:
        return {
            "year": self.year,
            "month": self.month,
            "day": self.day,
            "hour": self.hour,
            "minute": self.minute,
        }


@dataclass(frozen=True)
class So24PillarResult:
    so24: int
    year_idx: int   # 0..59 (60간지)
    month_idx: int  # 0..59 (60간지)
    day_idx: int    # 0..59 (60간지)
    hour_idx: int   # 0..59 (60간지)


@dataclass(frozen=True)
class SolarTermsResult:
    ingi_idx: int
    ingi_dt: DateTimeTuple
    mid_idx: int
    mid_dt: DateTimeTuple
    outgi_idx: int
    outgi_dt: DateTimeTuple


@dataclass(frozen=True)
class LunarPhaseResult:
    start_new_moon: DateTimeTuple
    full_moon: DateTimeTuple
    next_new_moon: DateTimeTuple


@dataclass(frozen=True)
class LunarDateResult:
    year: int
    month: int
    day: int
    is_leap_month: bool
    is_large_month: bool


# ---------------------------------------------------------------------------
# 기본 일수 / 시간 차이 및 역산
# ---------------------------------------------------------------------------
def disptimeday(nyear: int, nmonth: int, nday: int) -> int:
    """해당 연도 1월 1일부터 (nmonth, nday)까지의 경과 일수 계산."""
    e = 0
    for i in range(1, nmonth):
        e += 31
        if i in (2, 4, 6, 9, 11):
            e -= 1
        if i == 2:
            e -= 2
            if vb_mod(nyear, 4) == 0:
                e += 1
            if vb_mod(nyear, 100) == 0:
                e -= 1
            if vb_mod(nyear, 400) == 0:
                e += 1
            if vb_mod(nyear, 4000) == 0:
                e -= 1
    return e + nday


def disp2days(y1: int, m1: int, d1: int, y2: int, m2: int, d2: int) -> int:
    """두 그레고리력 날짜 (y1, m1, d1) - (y2, m2, d2)의 일수 차이(부호 포함)."""
    if y2 > y1:
        p2 = disptimeday(y2, m2, d2)
        p1 = disptimeday(y1, m1, d1)
        p1n = disptimeday(y1, 12, 31)
        pp1, pp2 = y1, y2
        pr = -1
    else:
        p1 = disptimeday(y2, m2, d2)
        p1n = disptimeday(y2, 12, 31)
        p2 = disptimeday(y1, m1, d1)
        pp1, pp2 = y2, y1
        pr = 1

    if y2 == y1:
        return p2 - p1

    dis = p1n - p1
    ppp1 = pp1 + 1
    ppp2 = pp2 - 1
    acc = dis

    while ppp1 <= ppp2:
        if ppp2 > DISP2DAYS_JUMP_MIN_END_YEAR and ppp1 in DISP2DAYS_JUMP_TABLE:
            acc += DISP2DAYS_JUMP_TABLE[ppp1]
            ppp1 = DISP2DAYS_JUMP_TARGET_YEAR

        acc += disptimeday(ppp1, 12, 31)
        ppp1 += 1

    return (acc + p2) * pr


def getminbytime(
    uy: int,
    umm: int,
    ud: int,
    uh: int,
    umin: int,
    y1: int,
    mo1: int,
    d1: int,
    h1: int,
    mm1: int,
) -> int:
    """두 시점 (uy..umin) - (y1..mm1) 사이의 시간 차이(분 단위)."""
    dispday = disp2days(uy, umm, ud, y1, mo1, d1)
    return dispday * 24 * 60 + (uh - h1) * 60 + (umin - mm1)


def getdatebymin(
    tmin: int,
    uyear: int,
    umonth: int,
    uday: int,
    uhour: int,
    umin: int,
) -> DateTimeTuple:
    """기준 시점(uyear..umin)에서 tmin분 떨어진 태양력 일시 역산.

    tmin > 0 이면 기준 시점 이전(과거), tmin < 0 이면 기준 시점 이후(미래).
    """
    y1 = vb_round(uyear - tmin / YEAR_MINUTES)

    if tmin >= 0:
        y1 += 2
        while True:
            y1 -= 1
            t = getminbytime(uyear, umonth, uday, uhour, umin, y1, 1, 1, 0, 0)
            if t >= tmin:
                break

        mo1 = 13
        while True:
            mo1 -= 1
            t = getminbytime(uyear, umonth, uday, uhour, umin, y1, mo1, 1, 0, 0)
            if t >= tmin:
                break

        d1 = 32
        while True:
            d1 -= 1
            t = getminbytime(uyear, umonth, uday, uhour, umin, y1, mo1, d1, 0, 0)
            if t >= tmin:
                break

        h1 = 24
        while True:
            h1 -= 1
            t = getminbytime(uyear, umonth, uday, uhour, umin, y1, mo1, d1, h1, 0)
            if t >= tmin:
                break

        t = getminbytime(uyear, umonth, uday, uhour, umin, y1, mo1, d1, h1, 0)
        mi1 = t - tmin
    else:
        y1 -= 2
        while True:
            y1 += 1
            t = getminbytime(uyear, umonth, uday, uhour, umin, y1, 1, 1, 0, 0)
            if t < tmin:
                break
        y1 -= 1

        mo1 = 0
        while True:
            mo1 += 1
            t = getminbytime(uyear, umonth, uday, uhour, umin, y1, mo1, 1, 0, 0)
            if t < tmin:
                break
        mo1 -= 1

        d1 = 0
        while True:
            d1 += 1
            t = getminbytime(uyear, umonth, uday, uhour, umin, y1, mo1, d1, 0, 0)
            if t < tmin:
                break
        d1 -= 1

        h1 = -1
        while True:
            h1 += 1
            t = getminbytime(uyear, umonth, uday, uhour, umin, y1, mo1, d1, h1, 0)
            if t < tmin:
                break
        h1 -= 1

        t = getminbytime(uyear, umonth, uday, uhour, umin, y1, mo1, d1, h1, 0)
        mi1 = t - tmin

    return DateTimeTuple(y1, mo1, d1, h1, mi1)


# ---------------------------------------------------------------------------
# 60간지 및 24절기 계산
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# 대한민국 역사적 서머타임(일광절약제) & 표준자오선(동경 127.5도) 보정 테이블
# ---------------------------------------------------------------------------
# (시작 시각 inclusive, 종료 시각 exclusive, 안내 라벨)
KOREAN_DST_PERIODS: tuple[tuple[datetime.datetime, datetime.datetime, str], ...] = (
    (datetime.datetime(1948, 6, 1, 0, 0), datetime.datetime(1948, 9, 13, 0, 0), "1948년 서머타임 (6/1~9/12)"),
    (datetime.datetime(1949, 4, 3, 0, 0), datetime.datetime(1949, 9, 11, 0, 0), "1949년 서머타임 (4/3~9/10)"),
    (datetime.datetime(1950, 4, 1, 0, 0), datetime.datetime(1950, 9, 10, 0, 0), "1950년 서머타임 (4/1~9/9)"),
    (datetime.datetime(1951, 5, 6, 0, 0), datetime.datetime(1951, 9, 9, 0, 0), "1951년 서머타임 (5/6~9/8)"),
    (datetime.datetime(1955, 5, 5, 0, 0), datetime.datetime(1955, 9, 9, 0, 0), "1955년 서머타임 (5/5~9/8)"),
    (datetime.datetime(1956, 5, 20, 0, 0), datetime.datetime(1956, 9, 30, 0, 0), "1956년 서머타임 (5/20~9/29)"),
    (datetime.datetime(1957, 5, 5, 0, 0), datetime.datetime(1957, 9, 22, 0, 0), "1957년 서머타임 (5/5~9/21)"),
    (datetime.datetime(1958, 5, 4, 0, 0), datetime.datetime(1958, 9, 21, 0, 0), "1958년 서머타임 (5/4~9/20)"),
    (datetime.datetime(1959, 5, 3, 0, 0), datetime.datetime(1959, 9, 20, 0, 0), "1959년 서머타임 (5/3~9/19)"),
    (datetime.datetime(1960, 5, 1, 0, 0), datetime.datetime(1960, 9, 18, 0, 0), "1960년 서머타임 (5/1~9/17)"),
    (datetime.datetime(1987, 5, 10, 2, 0), datetime.datetime(1987, 10, 11, 3, 0), "1987년 서머타임 (5/10~10/11)"),
    (datetime.datetime(1988, 5, 8, 2, 0), datetime.datetime(1988, 10, 9, 3, 0), "1988년 서머타임 (5/8~10/9)"),
)

UTC830_ERA1_START = datetime.datetime(1908, 4, 1, 0, 0)
UTC830_ERA1_END = datetime.datetime(1912, 1, 1, 0, 0)
UTC830_START = datetime.datetime(1954, 3, 21, 0, 0)
UTC830_END = datetime.datetime(1961, 8, 10, 0, 0)


def apply_korean_time_correction(
    year: int,
    month: int,
    day: int,
    hour: int,
    minute: int,
    *,
    apply_dst: bool = True,
    birth_city: str | None = None,
    apply_eot: bool = False,
) -> dict[str, Any]:
    """대한민국 서머타임(-60분), 역사 표준시(1908~1911 · 1954~1961 동경 127.5도), 지역 경도 진태양시·균시차 보정."""
    from .korea_longitude import equation_of_time_minutes, get_city_longitude

    orig_dt = datetime.datetime(year, month, day, hour, minute)
    adj_dt = orig_dt
    is_dst = False
    dst_label: str | None = None
    notices: list[str] = []

    if apply_dst:
        for start_dt, end_dt, label in KOREAN_DST_PERIODS:
            if start_dt <= orig_dt < end_dt:
                is_dst = True
                dst_label = label
                adj_dt = orig_dt - datetime.timedelta(minutes=60)
                notices.append(
                    f"서머타임 자동 보정(-1시간) 적용 [{label}]: "
                    f"{orig_dt.strftime('%Y-%m-%d %H:%M')} → {adj_dt.strftime('%Y-%m-%d %H:%M')}"
                )
                break

    is_utc830_era1 = UTC830_ERA1_START <= adj_dt < UTC830_ERA1_END
    is_utc830_era2 = UTC830_START <= adj_dt < UTC830_END
    is_utc830 = is_utc830_era1 or is_utc830_era2
    if is_utc830:
        meridian = "동경 127.5도 (UTC+8:30)"
        use_30min_offset = False
        era_str = "1908.4.1~1911.12.31" if is_utc830_era1 else "1954.3.21~1961.8.9"
        notices.append(f"동경 127.5도 표준시 기간({era_str}): 30분 시차 보정 미적용(정시 경계)")
    else:
        meridian = "동경 135도 (UTC+9:00)"
        use_30min_offset = True

    # 전국 162개 시군구 진태양시(경도 + 선택 균시차 EoT) 보정
    city_info = get_city_longitude(birth_city)
    city_name: str | None = None
    city_lon: float | None = None
    lon_offset_min = 0
    eot_min = 0
    apparent_dt = adj_dt
    has_city_solar = False

    if city_info is not None:
        city_name, city_lon = city_info
        std_lon = 127.5 if is_utc830 else 135.0
        lon_offset_min = round((city_lon - std_lon) * 4.0)
        if apply_eot:
            utc_offset_min = 510 if is_utc830 else 540
            utc_dt = (adj_dt - datetime.timedelta(minutes=utc_offset_min)).replace(tzinfo=datetime.timezone.utc)
            eot_min = round(equation_of_time_minutes(utc_dt))
        total_solar_min = lon_offset_min + eot_min
        apparent_dt = adj_dt + datetime.timedelta(minutes=total_solar_min)
        has_city_solar = True
        eot_note = f" + 균시차 {eot_min:+d}분" if apply_eot else ""
        notices.append(
            f"지역 진태양시 보정 [{city_name} 동경 {city_lon:.2f}°]: "
            f"경도 {lon_offset_min:+d}분{eot_note} (합 {total_solar_min:+d}분) → "
            f"{apparent_dt.strftime('%Y-%m-%d %H:%M')}"
        )

    return {
        "is_dst": is_dst,
        "dst_minutes": -60 if is_dst else 0,
        "dst_period": dst_label,
        "is_utc830": is_utc830,
        "meridian": meridian,
        "use_30min_offset": use_30min_offset,
        "solar_term_offset_minutes": 30 if use_30min_offset else 0,
        "birth_city": city_name,
        "longitude": city_lon,
        "longitude_offset_minutes": lon_offset_min,
        "apply_eot": apply_eot,
        "eot_minutes": eot_min,
        "has_city_solar": has_city_solar,
        "original_solar": {
            "year": orig_dt.year, "month": orig_dt.month, "day": orig_dt.day,
            "hour": orig_dt.hour, "minute": orig_dt.minute,
        },
        "adjusted_solar": {
            "year": adj_dt.year, "month": adj_dt.month, "day": adj_dt.day,
            "hour": adj_dt.hour, "minute": adj_dt.minute,
        },
        "apparent_solar": {
            "year": apparent_dt.year, "month": apparent_dt.month, "day": apparent_dt.day,
            "hour": apparent_dt.hour, "minute": apparent_dt.minute,
        },
        "notices": notices,
    }


def sydtoso24yd(
    soloryear: int,
    solormonth: int,
    solorday: int,
    solorhour: int,
    solormin: int,
    *,
    use_yajasi: bool = True,
    use_30min_offset: bool = True,
) -> So24PillarResult:
    """그레고리력 일시 -> 경과년수(so24) 및 년·월·일·시 60간지 인덱스(0..59).

    1권 명식작성법 기준 반영:
    - use_30min_offset=True(동경 135도): 절입시각 +30분 지연(출생시각 -30분 자연시 기준) 및 시지 30분 경계
    - use_30min_offset=False(동경 127.5도): 절입시각 보정 없음 및 시지 정시 경계
    - use_yajasi=True: 23:30~23:59(또는 23:00~23:59)는 금일 일진 유지(야자시)
    - use_yajasi=False: 다음 날 일진으로 전환(조자시)
    """
    # 절기 판별용 자연 태양시 (동경 135도 기간에는 -30분 보정 = 절입시각 +30분 지연)
    if use_30min_offset:
        term_dt = datetime.datetime(soloryear, solormonth, solorday, solorhour, solormin) - datetime.timedelta(minutes=30)
        ty, tm, td, th, tmin = term_dt.year, term_dt.month, term_dt.day, term_dt.hour, term_dt.minute
    else:
        ty, tm, td, th, tmin = soloryear, solormonth, solorday, solorhour, solormin

    displ2min = getminbytime(
        UNIT_YEAR, UNIT_MONTH, UNIT_DAY, UNIT_HOUR, UNIT_MIN,
        ty, tm, td, th, tmin,
    )
    displ2day = disp2days(
        UNIT_YEAR, UNIT_MONTH, UNIT_DAY,
        soloryear, solormonth, solorday,
    )

    if displ2min > 0:
        so24 = vb_int(displ2min / YEAR_MINUTES)
    else:
        so24 = vb_int(displ2min / YEAR_MINUTES) + 1

    if displ2min >= 0:
        so24 += 1

    # 년주
    so24year = -1 * vb_mod(so24, 60) + 12
    if so24year < 0:
        so24year += 60
    if so24year > 59:
        so24year -= 60

    # 월주 (입춘 기준 경과 분으로 12절기 월 판별)
    monthmin100 = vb_mod(displ2min, YEAR_MINUTES)
    monthmin100 = YEAR_MINUTES - monthmin100
    if monthmin100 < 0:
        monthmin100 += YEAR_MINUTES
    if monthmin100 >= YEAR_MINUTES:
        monthmin100 -= YEAR_MINUTES

    so24month = 0
    for i in range(12):
        j = i * 2
        if MONTH_ARRAY[j] <= monthmin100 < MONTH_ARRAY[j + 2]:
            so24month = i

    t = vb_mod(vb_mod(so24year, 10), 5)
    so24month = t * 12 + 2 + so24month
    if so24month > 59:
        so24month -= 60

    # 일주
    so24day = -1 * vb_mod(displ2day, 60) + 7
    if so24day < 0:
        so24day += 60
    if so24day > 59:
        so24day -= 60

    # 시지 계산 (동경 135도: 30분 경계 / 동경 127.5도: 정시 경계)
    total_min = solorhour * 60 + solormin
    if use_30min_offset:
        if total_min >= 23 * 60 + 30:
            hour_ji = 0
            if not use_yajasi:
                so24day = (so24day + 1) % 60
        else:
            hour_ji = ((total_min + 30) // 120) % 12
    else:
        if total_min >= 23 * 60:
            hour_ji = 0
            if not use_yajasi:
                so24day = (so24day + 1) % 60
        else:
            hour_ji = ((total_min + 60) // 120) % 12

    t = vb_mod(vb_mod(so24day, 10), 5)
    so24hour = t * 12 + hour_ji

    return So24PillarResult(
        so24=so24,
        year_idx=so24year,
        month_idx=so24month,
        day_idx=so24day,
        hour_idx=so24hour,
    )


def solor_to_so24(
    soloryear: int,
    solormonth: int,
    solorday: int,
    solorhour: int,
    solormin: int,
    *,
    use_30min_offset: bool = True,
) -> SolarTermsResult:
    """그레고리력 일시가 속한 시작 절기(입기), 중기, 다음 절기(출기)의 번호와 일시 계산.

    use_30min_offset=True(동경 135도)일 때 한국 자연 절입시각(+30분 지연)을 반환합니다.
    """
    pillars = sydtoso24yd(
        soloryear, solormonth, solorday, solorhour, solormin,
        use_30min_offset=use_30min_offset,
    )
    if use_30min_offset:
        term_dt = datetime.datetime(soloryear, solormonth, solorday, solorhour, solormin) - datetime.timedelta(minutes=30)
        ty, tm, td, th, tmin = term_dt.year, term_dt.month, term_dt.day, term_dt.hour, term_dt.minute
    else:
        ty, tm, td, th, tmin = soloryear, solormonth, solorday, solorhour, solormin

    displ2min = getminbytime(
        UNIT_YEAR, UNIT_MONTH, UNIT_DAY, UNIT_HOUR, UNIT_MIN,
        ty, tm, td, th, tmin,
    )

    monthmin100 = vb_mod(displ2min, YEAR_MINUTES)
    monthmin100 = YEAR_MINUTES - monthmin100
    if monthmin100 < 0:
        monthmin100 += YEAR_MINUTES
    if monthmin100 >= YEAR_MINUTES:
        monthmin100 -= YEAR_MINUTES

    i = vb_mod(pillars.month_idx, 12) - 2
    if i == -2:
        i = 10
    if i == -1:
        i = 11

    inginame = i * 2
    midname = i * 2 + 1
    outginame = i * 2 + 2

    j = i * 2
    shift = -30 if use_30min_offset else 0  # getdatebymin은 음수 분이 미래(+30분 지연)

    tmin = displ2min + (monthmin100 - MONTH_ARRAY[j]) + shift
    ingi_dt = getdatebymin(tmin, UNIT_YEAR, UNIT_MONTH, UNIT_DAY, UNIT_HOUR, UNIT_MIN)

    tmin = displ2min + monthmin100 - MONTH_ARRAY[j + 1] + shift
    mid_dt = getdatebymin(tmin, UNIT_YEAR, UNIT_MONTH, UNIT_DAY, UNIT_HOUR, UNIT_MIN)

    tmin = displ2min + monthmin100 - MONTH_ARRAY[j + 2] + shift
    outgi_dt = getdatebymin(tmin, UNIT_YEAR, UNIT_MONTH, UNIT_DAY, UNIT_HOUR, UNIT_MIN)

    return SolarTermsResult(
        ingi_idx=inginame,
        ingi_dt=ingi_dt,
        mid_idx=midname,
        mid_dt=mid_dt,
        outgi_idx=outginame,
        outgi_dt=outgi_dt,
    )


# VB6 함수명 호환 별칭
SolortoSo24 = solor_to_so24


# ---------------------------------------------------------------------------
# 천문(태양·달 황경) 및 합삭/망 계산
# ---------------------------------------------------------------------------
def degreelow(d: float) -> float:
    """임의 각도를 [0, 360) 범위로 정규화."""
    di = d - 360.0 * math.floor(d / 360.0)
    while di >= 360.0 or di < 0.0:
        if di >= 360.0:
            di -= 360.0
        else:
            di += 360.0
    return di


def moonsundegree(day: float) -> float:
    """1995-12-31 기준 경과일 `day`의 달 진황경 - 태양 진황경 (0=합삭, 180=망)."""
    sl = day * 0.98564736 + 278.956807
    smin = 282.869498 + 0.00004708 * day
    sminangle = PI * (sl - smin) / 180.0
    sd = 1.919 * math.sin(sminangle) + 0.02 * math.sin(2.0 * sminangle)
    sreal = degreelow(sl + sd)

    ml = 27.836584 + 13.17639648 * day
    mmin = 280.425774 + 0.11140356 * day
    mminangle = PI * (ml - mmin) / 180.0
    msangle = 202.489407 - 0.05295377 * day
    msdangle = PI * (ml - msangle) / 180.0
    md = (
        5.068889 * math.sin(mminangle)
        + 0.146111 * math.sin(2.0 * mminangle)
        + 0.01 * math.sin(3.0 * mminangle)
        - 0.238056 * math.sin(sminangle)
        - 0.087778 * math.sin(mminangle + sminangle)
        + 0.048889 * math.sin(mminangle - sminangle)
        - 0.129722 * math.sin(2.0 * msdangle)
        - 0.011111 * math.sin(2.0 * msdangle - mminangle)
        - 0.012778 * math.sin(2.0 * msdangle + mminangle)
    )
    mreal = degreelow(ml + md)
    return degreelow(mreal - sreal)


def getlunarfirst(syear: int, smonth: int, sday: int) -> LunarPhaseResult:
    """양력 (syear, smonth, sday)가 속한 태음월의 시작 합삭, 망, 다음 합삭 일시 계산."""
    dm = float(disp2days(syear, smonth, sday, LUNAR_EPOCH_YEAR, LUNAR_EPOCH_MONTH, LUNAR_EPOCH_DAY))
    dem = moonsundegree(dm)

    # 1) 이전 합삭(초하루) 탐색
    d = dm
    de = dem
    while de > 13.5:
        d -= 1.0
        de = moonsundegree(d)
    while de > 1.0:
        d -= 0.04166666666
        de = moonsundegree(d)
    while de < 359.99:
        d -= 0.000694444
        de = moonsundegree(d)

    i = -1 * vb_round((d + 0.375) * 1440.0)
    start_nm = getdatebymin(i, LUNAR_EPOCH_YEAR, LUNAR_EPOCH_MONTH, LUNAR_EPOCH_DAY, 0, 0)

    # 2) 다음 합삭 탐색
    d = dm
    de = dem
    while de < 346.5:
        d += 1.0
        de = moonsundegree(d)
    while de < 359.0:
        d += 0.04166666666
        de = moonsundegree(d)
    while de > 0.01:
        d += 0.000694444
        de = moonsundegree(d)

    pd = d
    i = -1 * vb_round((d + 0.375) * 1440.0)
    next_nm = getdatebymin(i, LUNAR_EPOCH_YEAR, LUNAR_EPOCH_MONTH, LUNAR_EPOCH_DAY, 0, 0)

    # 당일이 합삭일인 경우 다음 합삭을 한 번 더 전진
    if smonth == next_nm.month and sday == next_nm.day:
        start_nm = next_nm
        d = pd
        while de < 347.0:
            d += 1.0
            de = moonsundegree(d)
        while de < 359.0:
            d += 0.04166666666
            de = moonsundegree(d)
        while de > 0.01:
            d += 0.000694444
            de = moonsundegree(d)

        i = -1 * vb_round((d + 0.375) * 1440.0)
        next_nm = getdatebymin(i, LUNAR_EPOCH_YEAR, LUNAR_EPOCH_MONTH, LUNAR_EPOCH_DAY, 0, 0)

    # 3) 망(보름) 탐색
    d = float(
        disp2days(
            start_nm.year, start_nm.month, start_nm.day,
            LUNAR_EPOCH_YEAR, LUNAR_EPOCH_MONTH, LUNAR_EPOCH_DAY,
        )
    ) + 12.0
    de = moonsundegree(d)
    while de < 166.5:
        d += 1.0
        de = moonsundegree(d)
    while de < 179.0:
        d += 0.04166666666
        de = moonsundegree(d)
    while de < 179.99:
        d += 0.000694444
        de = moonsundegree(d)

    i = -1 * vb_round((d + 0.375) * 1440.0)
    full_m = getdatebymin(i, LUNAR_EPOCH_YEAR, LUNAR_EPOCH_MONTH, LUNAR_EPOCH_DAY, 0, 0)

    return LunarPhaseResult(
        start_new_moon=start_nm,
        full_moon=full_m,
        next_new_moon=next_nm,
    )


# ---------------------------------------------------------------------------
# 양력 <-> 음력 변환
# ---------------------------------------------------------------------------
def solor_to_lunar(solyear: int, solmon: int, solday: int) -> LunarDateResult:
    """그레고리력 년·월·일 -> 음력 년·월·일, 윤달 여부, 대월/소월 여부."""
    phase = getlunarfirst(solyear, solmon, solday)
    smo = phase.start_new_moon
    nxt = phase.next_new_moon

    lday = disp2days(solyear, solmon, solday, smo.year, smo.month, smo.day) + 1
    month_days = abs(disp2days(smo.year, smo.month, smo.day, nxt.year, nxt.month, nxt.day))
    largemonth = month_days == 30

    terms = solor_to_so24(smo.year, smo.month, smo.day, smo.hour, smo.minute)
    midname1 = terms.mid_idx
    mid1 = terms.mid_dt

    midname2 = midname1 + 2
    if midname2 > 24:
        midname2 = 1
    s0 = MONTH_ARRAY[midname2] - MONTH_ARRAY[midname1]
    if s0 < 0:
        s0 += YEAR_MINUTES
    s0 = -1 * s0

    mid2 = getdatebymin(s0, mid1.year, mid1.month, mid1.day, mid1.hour, mid1.minute)

    if (mid1.month == smo.month and mid1.day >= smo.day) or (mid1.month == nxt.month and mid1.day < nxt.day):
        lmonth = (midname1 - 1) // 2 + 1
        lmoonyun = False
    elif (mid2.month == nxt.month and mid2.day < nxt.day) or (mid2.month == smo.month and mid2.day >= smo.day):
        lmonth = (midname2 - 1) // 2 + 1
        lmoonyun = False
    elif smo.month < mid2.month < nxt.month:
        lmonth = (midname2 - 1) // 2 + 1
        lmoonyun = False
    else:
        lmonth = (midname1 - 1) // 2 + 1
        lmoonyun = True

    lyear = smo.year
    if lmonth == 12 and smo.month == 1:
        lyear -= 1

    if (lmonth == 11 and lmoonyun) or lmonth == 12 or lmonth < 6:
        prev_dt = getdatebymin(2880, smo.year, smo.month, smo.day, smo.hour, smo.minute)
        prev_lunar = solor_to_lunar(prev_dt.year, prev_dt.month, prev_dt.day)

        expected_prev_month = lmonth - 1
        if expected_prev_month == 0:
            expected_prev_month = 12

        if expected_prev_month == prev_lunar.month:
            if lmoonyun:
                lmoonyun = False
        else:
            if lmoonyun:
                if lmonth != prev_lunar.month:
                    lmonth -= 1
                    if lmonth == 0:
                        lyear -= 1
                        lmonth = 12
                    lmoonyun = False
            else:
                if lmonth == prev_lunar.month:
                    lmoonyun = True
                else:
                    lmonth -= 1
                    if lmonth == 0:
                        lyear -= 1
                        lmonth = 12

    return LunarDateResult(
        year=lyear,
        month=lmonth,
        day=lday,
        is_leap_month=lmoonyun,
        is_large_month=largemonth,
    )


def lunar_to_solar(lyear: int, lmonth: int, lday: int, moonyun: bool = False) -> tuple[int, int, int]:
    """음력 년·월·일·윤달 여부 -> 양력 (year, month, day)."""
    terms = solor_to_so24(lyear, 2, 15, 0, 0)
    ingi = terms.ingi_dt

    midname = lmonth * 2 - 1
    tmin = -1 * MONTH_ARRAY[midname]
    mid_dt = getdatebymin(tmin, ingi.year, ingi.month, ingi.day, ingi.hour, ingi.minute)

    phase = getlunarfirst(mid_dt.year, mid_dt.month, mid_dt.day)
    outgi = phase.start_new_moon
    nxt = phase.next_new_moon

    check = solor_to_lunar(outgi.year, outgi.month, outgi.day)
    aaa = -1440

    syear, smonth, sday = 0, 0, 0
    if lyear == check.year and lmonth == check.month:
        tmin = aaa * lday + 10
        res = getdatebymin(tmin, outgi.year, outgi.month, outgi.day, 0, 0)
        syear, smonth, sday = res.year, res.month, res.day

        if moonyun:
            check_nxt = solor_to_lunar(nxt.year, nxt.month, nxt.day)
            if check_nxt.year == lyear and check_nxt.month == lmonth:
                tmin = aaa * lday + 10
                res = getdatebymin(tmin, nxt.year, nxt.month, nxt.day, 0, 0)
                syear, smonth, sday = res.year, res.month, res.day
    else:
        check_nxt = solor_to_lunar(nxt.year, nxt.month, nxt.day)
        if check_nxt.year == lyear and check_nxt.month == lmonth:
            tmin = aaa * lday + 10
            res = getdatebymin(tmin, nxt.year, nxt.month, nxt.day, 0, 0)
            syear, smonth, sday = res.year, res.month, res.day

    return syear, smonth, sday


# VB6 함수명 호환 별칭
solortolunar = solor_to_lunar
lunartosolar = lunar_to_solar


# ---------------------------------------------------------------------------
# 부가 역법 계산 (요일, 28수)
# ---------------------------------------------------------------------------
def getweekday(syear: int, smonth: int, sday: int) -> int:
    """그레고리력 날짜 -> 요일 인덱스 (0=일요일 .. 6=토요일)."""
    d = disp2days(syear, smonth, sday, UNIT_YEAR, UNIT_MONTH, UNIT_DAY)
    return d % 7


def get28sday(syear: int, smonth: int, sday: int) -> int:
    """그레고리력 날짜 -> 28수 인덱스 (0..27)."""
    d = disp2days(syear, smonth, sday, UNIT_YEAR, UNIT_MONTH, UNIT_DAY)
    d = d % 28
    d -= 11
    if d < 0:
        d += 28
    return d
