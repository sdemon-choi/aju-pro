"""사주 명리 계산 및 통합 API 모듈 (VB6 `modSaju.bas` + `frmSaju.frm` 순수 로직 변환).

UI 의존성(라벨 출력 등)을 완전히 제거하고 순수 계산 함수와
JSON 직렬화 가능한 `dict`를 반환하는 `calculate_saju()` 함수를 제공합니다.
"""

from __future__ import annotations

import datetime
from typing import Any

from .calendar_calc import (
    apply_korean_time_correction,
    disp2days,
    get28sday,
    getminbytime,
    getweekday,
    lunar_to_solar,
    solor_to_lunar,
    solor_to_so24,
    sydtoso24yd,
    vb_round,
)
from .data import (
    GAN,
    GAN_KR,
    GAN_OH,
    GANJI,
    HAP_CHUNG_PA_HYUNG_HAE,
    JI,
    JI_KR,
    JI_OH,
    JIJANGGAN_TABLE,
    MONTH_ST,
    MUYNG_GOONG_OFFSET,
    S28_DAY,
    SIJU_START_GAN,
    SINSAL12_NAMES,
    SINSAL12_START_BY_JI,
    SIPSUNG_TABLE,
    UN12_NAMES,
    UN12_START,
    WEEKDAY,
    WONJIN_FEMALE,
    WONJIN_MALE,
    YANGIN_TABLE,
)


# ---------------------------------------------------------------------------
# 개별 사주 명리 계산 함수 (modSaju.bas 변환)
# ---------------------------------------------------------------------------
def get_siju(day_gan_idx: int) -> int:
    """일간 인덱스(0~9) 기준 자시(子時) 시작 천간 인덱스(0~9) 반환 (오서둔법)."""
    return SIJU_START_GAN[day_gan_idx % 10]


def get_ganji_no(char: str) -> int:
    """천간 또는 지지 한자 1글자 -> 0-based 인덱스 반환 (미일치 시 -1)."""
    if char in GAN:
        return GAN.index(char)
    if char in JI:
        return JI.index(char)
    return -1


def get_oh(ganji_idx: int, is_gan: bool) -> dict[str, str]:
    """천간(is_gan=True) 또는 지지(is_gan=False)의 음양오행 반환."""
    element, polarity = GAN_OH[ganji_idx % 10] if is_gan else JI_OH[ganji_idx % 12]
    return {
        "element": element,
        "polarity": polarity,
        "label": f"{element} {polarity}",
    }


def get_sipsung(day_gan_idx: int, target_gan_idx: int) -> str:
    """일간(0~9) 기준 대상 천간(0~9)의 십성 반환 (`월의심천_천간`)."""
    if target_gan_idx < 0:
        return ""
    return SIPSUNG_TABLE[day_gan_idx % 10][target_gan_idx % 10]


def get_un12(day_gan_idx: int, ji_idx: int) -> str:
    """일간(0~9) 기준 지지(0~11)의 12운성 반환 (`Un12`)."""
    start_ji, direction = UN12_START[day_gan_idx % 10]
    offset = ((ji_idx - start_ji) * direction) % 12
    return UN12_NAMES[offset]


def get_sinsal12(ref_ji_idx: int, target_ji_idx: int) -> str:
    """기준 지지(년지 또는 일지, 0~11) 대비 대상 지지(0~11)의 12신살 반환 (`Sinsal12`)."""
    start_ji = SINSAL12_START_BY_JI[ref_ji_idx % 12]
    offset = (target_ji_idx - start_ji) % 12
    return SINSAL12_NAMES[offset]


def get_un_dir(year_gan_idx: int, is_male: bool) -> bool:
    """년간(0~9)과 성별(True=남, False=여)로 대운 순행(True)/역행(False) 판별 (`UnDir`)."""
    is_yang_year = (year_gan_idx % 2) == 0  # 甲(0), 丙(2), 戊(4), 庚(6), 壬(8)
    return is_male if is_yang_year else (not is_male)


def get_jijanggan(ji_idx: int, elapsed_minutes: int) -> dict[str, Any]:
    """지지(0~11)와 입절 경과 분(`elapsed_minutes`)으로 지장간 및 사령 지장간 계산 (`jIJANGGAN`).

    원본 VB6의 1-based 반환값(1/2/3)을 Python 0-based 인덱스(0/1/2)로 보정했습니다.
    """
    ref = ji_idx % 12
    # 0=초기, 1=중기, 2=정기
    if ref in (0, 3, 9):  # 子, 卯, 酉 (중기 없음)
        if (ref == 0 and elapsed_minutes < (10 * 24 + 1) * 60) or elapsed_minutes < (10 * 24 + 3) * 60:
            dominant_idx = 0
        else:
            dominant_idx = 2
    elif ref in (1, 4, 7, 10):  # 丑, 辰, 未, 戌
        if elapsed_minutes < (9 * 24 + 3) * 60:
            dominant_idx = 0
        elif elapsed_minutes < (12 * 24 + 1) * 60:
            dominant_idx = 1
        else:
            dominant_idx = 2
    elif ref in (2, 5, 8, 11):  # 寅, 巳, 申, 亥
        if elapsed_minutes < (7 * 24 + 2) * 60:
            dominant_idx = 0
        elif (
            (ref in (2, 8) and elapsed_minutes < (14 * 24 + 2) * 60)
            or (ref == 11 and elapsed_minutes < (14 * 24 + 1) * 60)
            or (ref == 5 and elapsed_minutes < (14 * 24 + 3) * 60)
        ):
            dominant_idx = 1
        else:
            dominant_idx = 2
    else:  # 午(6)
        if elapsed_minutes < (10 * 24) * 60:
            dominant_idx = 0
        elif elapsed_minutes < (20 * 24 + 1) * 60:
            dominant_idx = 1
        else:
            dominant_idx = 2

    stems = JIJANGGAN_TABLE[ref]
    dominant_stem = stems[dominant_idx]
    return {
        "stems": list(stems),
        "dominant_index": dominant_idx,
        "dominant_stem": dominant_stem,
    }


def get_gongmang(gan_idx: int, ji_idx: int) -> list[str]:
    """일주 간지(0~9, 0~11) 기준 공망 지지 2개 반환 (`GongMang`).

    원본 VB6의 `z1 - 11` 오프바이원 버그를 12진법 모듈러로 정확히 보정했습니다.
    """
    first = (ji_idx - gan_idx + 10) % 12
    second = (first + 1) % 12
    return [JI[first], JI[second]]


def get_yangin(day_gan_idx: int) -> str:
    """일간(0~9) 기준 양인살 지지 반환 (`YangIn`)."""
    return JI[YANGIN_TABLE[day_gan_idx % 10]]


def get_wonjin(year_ji_idx: int, is_male: bool) -> str:
    """년지(0~11)와 성별 기준 원진살 지지 반환 (`WonJin`)."""
    table = WONJIN_MALE if is_male else WONJIN_FEMALE
    return JI[table[year_ji_idx % 12]]


def get_muyng_goong(
    hour_ji_idx: int,
    month_ji_idx: int,
    year_gan_idx: int | None = None,
    *,
    after_mid_term: bool = True,
) -> str:
    """시지(0~11)와 중기(中氣) 기준 월지(0~11), 생년간(오호둔)으로 명궁 간지 반환 (1권 기준).

    - 출생 시각이 해당 월의 중기(우수·춘분·곡우 등) 이전이면 전월 월장을 사용합니다.
    - year_gan_idx가 주어지면 생년간 오호둔 공식으로 천간을 붙여 2글자 간지(예: 己巳)를 반환합니다.
    """
    effective_month_ji = month_ji_idx if after_mid_term else (month_ji_idx - 1) % 12
    mg_ji = (MUYNG_GOONG_OFFSET - hour_ji_idx - effective_month_ji) % 12
    if year_gan_idx is None:
        return JI[mg_ji]
    # 생년간 오호둔법: 寅(2)월 시작 천간 = ((year_gan % 5) * 2 + 2) % 10
    start_in_gan = ((year_gan_idx % 5) * 2 + 2) % 10
    mg_gan = (start_in_gan + ((mg_ji - 2) % 12)) % 10
    return GAN[mg_gan] + JI[mg_ji]


def get_taewon(month_gan_idx: int, month_ji_idx: int) -> dict[str, str]:
    """1권 태원(胎元) 공식: 월주 천간 +1위, 지지 +3위 전진 (예: 丙申 -> 丁亥)."""
    tw_gan = (month_gan_idx + 1) % 10
    tw_ji = (month_ji_idx + 3) % 12
    return {
        "ganji": GAN[tw_gan] + JI[tw_ji],
        "ganji_kr": GAN_KR[tw_gan] + JI_KR[tw_ji],
    }


def get_hap_chung_pa_hyung_hae(ji_idx: int) -> dict[str, str]:
    """지지(0~11) 기준 합·충·파·형·해 대상 지지 반환 (`합충파형해`, UI 의존 제거)."""
    mapping = HAP_CHUNG_PA_HYUNG_HAE[ji_idx % 12]
    return {rel: JI[target_idx] for rel, target_idx in mapping.items()}


# ---------------------------------------------------------------------------
# 대운 계산 (frmSaju.frm ShowData 순수 로직 추출)
# ---------------------------------------------------------------------------
def calculate_daeun(
    year_gan_idx: int,
    month_gan_idx: int,
    month_ji_idx: int,
    day_gan_idx: int,
    day_ji_idx: int,
    is_male: bool,
    birth_solar: tuple[int, int, int],
    ingi_solar: tuple[int, int, int],
    outgi_solar: tuple[int, int, int],
    count: int = 8,
) -> dict[str, Any]:
    """대운 방향, 대운수, 대운 목록 계산."""
    is_forward = get_un_dir(year_gan_idx, is_male)
    target = outgi_solar if is_forward else ingi_solar

    diff_days = abs(disp2days(birth_solar[0], birth_solar[1], birth_solar[2], target[0], target[1], target[2]))
    start_age = max(1, vb_round(diff_days / 3.0))

    step = 1 if is_forward else -1

    # 초운(0 ~ 대운수-1세): 월주 별도 보관 (1권 기준: 월주는 첫 대운에 포함하지 않음)
    initial_pillar: dict[str, Any] = {
        "order": 0,
        "ganji": GAN[month_gan_idx] + JI[month_ji_idx],
        "gan": GAN[month_gan_idx],
        "ji": JI[month_ji_idx],
        "gan_kr": GAN_KR[month_gan_idx],
        "ji_kr": JI_KR[month_ji_idx],
        "start_age": 0,
        "end_age": max(0, start_age - 1),
        "age_range": f"0 ~ {max(0, start_age - 1)}",
        "sipsung": get_sipsung(day_gan_idx, month_gan_idx),
        "un12": get_un12(day_gan_idx, month_ji_idx),
        "sinsal12": get_sinsal12(day_ji_idx, month_ji_idx),
    }

    # 1대운부터 시작: 월주의 다음(순행) 또는 이전(역행) 간지
    cur_gan = (month_gan_idx + step) % 10
    cur_ji = (month_ji_idx + step) % 12
    st_age = start_age
    en_age = start_age + 9

    pillars: list[dict[str, Any]] = []
    for i in range(1, count + 1):
        gan_char = GAN[cur_gan]
        ji_char = JI[cur_ji]
        item: dict[str, Any] = {
            "order": i,
            "ganji": gan_char + ji_char,
            "gan": gan_char,
            "ji": ji_char,
            "gan_kr": GAN_KR[cur_gan],
            "ji_kr": JI_KR[cur_ji],
            "start_age": st_age,
            "end_age": en_age,
            "age_range": f"{st_age} ~ {en_age}",
            "sipsung": get_sipsung(day_gan_idx, cur_gan),
            "un12": get_un12(day_gan_idx, cur_ji),
            "sinsal12": get_sinsal12(day_ji_idx, cur_ji),
        }
        pillars.append(item)

        cur_gan = (cur_gan + step) % 10
        cur_ji = (cur_ji + step) % 12
        st_age = en_age + 1
        en_age = st_age + 9

    return {
        "direction": "순행" if is_forward else "역행",
        "is_forward": is_forward,
        "start_age": start_age,
        "diff_days": diff_days,
        "initial_pillar": initial_pillar,
        "pillars": pillars,
    }


# ---------------------------------------------------------------------------
# 통합 사주 계산 API
# ---------------------------------------------------------------------------
def _parse_gender(gender: str | bool) -> bool:
    """성별 입력 정규화 -> True(남자) / False(여자)."""
    if isinstance(gender, bool):
        return gender
    normalized = str(gender).strip().lower()
    if normalized in ("m", "male", "남", "남자", "남성", "1"):
        return True
    if normalized in ("f", "female", "여", "여자", "여성", "0"):
        return False
    raise ValueError(f"지원하지 않는 성별 값입니다: {gender!r} ('M'/'F', '남'/'여', True/False 사용)")


def _build_pillar_info(
    gan_idx: int,
    ji_idx: int,
    day_gan_idx: int,
    year_ji_idx: int,
    day_ji_idx: int,
    elapsed_minutes: int,
    is_day_pillar: bool = False,
) -> dict[str, Any]:
    gan_oh = get_oh(gan_idx, is_gan=True)
    ji_oh = get_oh(ji_idx, is_gan=False)
    jijanggan = get_jijanggan(ji_idx, elapsed_minutes)
    # 1권 기준: 지지 십성은 지지의 본기(정기, index=2) 기준 산출; 사령 십성은 별도 보관
    main_stem_idx = get_ganji_no(jijanggan["stems"][2])
    dom_gan_idx = get_ganji_no(jijanggan["dominant_stem"])
    jijanggan["dominant_sipsung"] = get_sipsung(day_gan_idx, dom_gan_idx)

    return {
        "ganji": GAN[gan_idx] + JI[ji_idx],
        "ganji_kr": GAN_KR[gan_idx] + JI_KR[ji_idx],
        "gan": GAN[gan_idx],
        "ji": JI[ji_idx],
        "gan_kr": GAN_KR[gan_idx],
        "ji_kr": JI_KR[ji_idx],
        "gan_idx": gan_idx,
        "ji_idx": ji_idx,
        "oh": {
            "gan": gan_oh,
            "ji": ji_oh,
        },
        "sipsung": {
            "gan": "일간" if is_day_pillar else get_sipsung(day_gan_idx, gan_idx),
            "ji": get_sipsung(day_gan_idx, main_stem_idx),
        },
        "jijanggan": jijanggan,
        "un12": get_un12(day_gan_idx, ji_idx),
        "sinsal12": {
            "by_year": get_sinsal12(year_ji_idx, ji_idx),
            "by_day": get_sinsal12(day_ji_idx, ji_idx),
        },
        "hap_chung_pa_hyung_hae": get_hap_chung_pa_hyung_hae(ji_idx),
    }


def calculate_saju(
    year: int,
    month: int,
    day: int,
    hour: int,
    minute: int = 0,
    gender: str | bool = "M",
    is_lunar: bool = False,
    is_leap_month: bool = False,
    daeun_count: int = 8,
    *,
    use_yajasi: bool = True,
    apply_dst: bool = True,
    birth_city: str | None = None,
    apply_eot: bool = False,
    calendar_mode: str = "computer",
) -> dict[str, Any]:
    """생년월일시와 성별을 입력받아 연·월·일·시주, 오행, 십성, 대운 등을 JSON(dict)로 반환.

    1권 명식작성법 6대 기준 + 전국 162개 시군구 진태양시·역사 표준시 반영:
    1) 야자시(use_yajasi=True 기본): 자정 이전 자시 금일 일진 유지 (False 시 조자시)
    2) 지지 십성: 지지 본기(정기) 기준 산출 (+ 월지 사령 십성 별도 제공)
    3) 절입시 보정: 동경 135도 기간 한국 자연 절입시각 반영
    4) 서머타임(-1시간) 및 동경 127.5도(1908~1911 · 1954~1961) 자동 감지·보정
    5) 출생 지역(birth_city) 입력 시 국토지리정보원 경도 + 선택 균시차(EoT)로 지방 진태양시 일주·시주 계산
    6) 대운·명궁: 24절기 기준 산출
    """
    is_male = _parse_gender(gender)

    if is_lunar:
        syear, smonth, sday = lunar_to_solar(year, month, day, is_leap_month)
        if syear == 0:
            raise ValueError(f"유효하지 않은 음력 날짜입니다: {year}-{month}-{day} (윤달={is_leap_month})")
    else:
        syear, smonth, sday = year, month, day

    # 0) 대한민국 서머타임(-1시간), 역사 표준시(1908~1911 · 1954~1961), 지역 진태양시 보정
    tc = apply_korean_time_correction(
        syear, smonth, sday, hour, minute,
        apply_dst=apply_dst,
        birth_city=birth_city,
        apply_eot=apply_eot,
    )
    adj = tc["adjusted_solar"]
    ay, am, ad, ah, amin = adj["year"], adj["month"], adj["day"], adj["hour"], adj["minute"]
    use_30min_offset: bool = False if calendar_mode == "traditional" else tc["use_30min_offset"]
    has_city_solar: bool = False if calendar_mode == "traditional" else tc.get("has_city_solar", False)

    # 일주·시주 기준 시각: 지역 진태양시 지정 시 apparent_solar(정시 경계), 미지정 시 기존 adjusted_solar
    if has_city_solar:
        app_s = tc["apparent_solar"]
        dy, dm, dd, dh, dmin = app_s["year"], app_s["month"], app_s["day"], app_s["hour"], app_s["minute"]
        dh_use_30min = False
    else:
        dy, dm, dd, dh, dmin = ay, am, ad, ah, amin
        dh_use_30min = use_30min_offset

    # 야자시 구간 판별
    total_dh_min = dh * 60 + dmin
    is_yajasi_window = (
        (total_dh_min >= 23 * 60 + 30) if dh_use_30min else (total_dh_min >= 23 * 60)
    )
    tc["use_yajasi"] = use_yajasi
    tc["is_yajasi"] = is_yajasi_window
    if is_yajasi_window:
        if use_yajasi:
            tc["notices"].append("야자시(夜子時) 적용: 자정(00:00) 이전 자시로 금일 일진 유지")
        else:
            tc["notices"].append("조자시(朝子時) 적용: 다음 날 일진으로 전환")

    # 1) 역법·간지·절기 계산
    # 연주·월주(절기)는 절대 시각(adjusted_solar), 일주·시주는 지방 진태양시(apparent_solar) 기준
    lunar = solor_to_lunar(ay, am, ad)
    so24_ym = sydtoso24yd(
        ay, am, ad, ah, amin,
        use_yajasi=use_yajasi,
        use_30min_offset=use_30min_offset,
    )
    if has_city_solar:
        so24_dh = sydtoso24yd(
            dy, dm, dd, dh, dmin,
            use_yajasi=use_yajasi,
            use_30min_offset=False,
        )
    else:
        so24_dh = so24_ym
    terms = solor_to_so24(ay, am, ad, ah, amin, use_30min_offset=use_30min_offset)
    weekday_idx = getweekday(dy, dm, dd)
    s28_idx = get28sday(dy, dm, dd)

    # 60간지 인덱스 -> 천간(0..9), 지지(0..11)
    y_gan, y_ji = so24_ym.year_idx % 10, so24_ym.year_idx % 12
    m_gan, m_ji = so24_ym.month_idx % 10, so24_ym.month_idx % 12
    d_gan, d_ji = so24_dh.day_idx % 10, so24_dh.day_idx % 12
    h_gan, h_ji = so24_dh.hour_idx % 10, so24_dh.hour_idx % 12

    # 입절 시점으로부터 출생 시점까지의 경과 분 (사령 지장간 판별용)
    elapsed_min = abs(
        getminbytime(
            terms.ingi_dt.year,
            terms.ingi_dt.month,
            terms.ingi_dt.day,
            terms.ingi_dt.hour,
            terms.ingi_dt.minute,
            ay,
            am,
            ad,
            ah,
            amin,
        )
    )

    # 중기(中氣) 전/후 판별 (명궁 계산용)
    birth_dt = datetime.datetime(ay, am, ad, ah, amin)
    mid_dt = datetime.datetime(
        terms.mid_dt.year,
        terms.mid_dt.month,
        terms.mid_dt.day,
        terms.mid_dt.hour,
        terms.mid_dt.minute,
    )
    after_mid_term = birth_dt >= mid_dt

    # 2) 연·월·일·시주 구성
    pillars = {
        "year": _build_pillar_info(y_gan, y_ji, d_gan, y_ji, d_ji, elapsed_min),
        "month": _build_pillar_info(m_gan, m_ji, d_gan, y_ji, d_ji, elapsed_min),
        "day": _build_pillar_info(d_gan, d_ji, d_gan, y_ji, d_ji, elapsed_min, is_day_pillar=True),
        "hour": _build_pillar_info(h_gan, h_ji, d_gan, y_ji, d_ji, elapsed_min),
    }

    # 3) 오행 분포 집계 (사주 8글자)
    oh_counts: dict[str, int] = {"木": 0, "火": 0, "土": 0, "金": 0, "水": 0}
    for key in ("year", "month", "day", "hour"):
        oh_counts[pillars[key]["oh"]["gan"]["element"]] += 1
        oh_counts[pillars[key]["oh"]["ji"]["element"]] += 1

    # 4) 십성 요약
    sipsung_summary = {
        key: {
            "gan": pillars[key]["sipsung"]["gan"],
            "ji": pillars[key]["sipsung"]["ji"],
        }
        for key in ("year", "month", "day", "hour")
    }

    # 5) 대운 계산
    daeun = calculate_daeun(
        year_gan_idx=y_gan,
        month_gan_idx=m_gan,
        month_ji_idx=m_ji,
        day_gan_idx=d_gan,
        day_ji_idx=d_ji,
        is_male=is_male,
        birth_solar=(ay, am, ad),
        ingi_solar=(terms.ingi_dt.year, terms.ingi_dt.month, terms.ingi_dt.day),
        outgi_solar=(terms.outgi_dt.year, terms.outgi_dt.month, terms.outgi_dt.day),
        count=daeun_count,
    )

    mg_ganji = get_muyng_goong(h_ji, m_ji, y_gan, after_mid_term=after_mid_term)
    mg_ganji_kr = GAN_KR[GAN.index(mg_ganji[0])] + JI_KR[JI.index(mg_ganji[1])]
    taewon = get_taewon(m_gan, m_ji)

    return {
        "input": {
            "solar": {"year": syear, "month": smonth, "day": sday, "hour": hour, "minute": minute},
            "lunar": {
                "year": lunar.year,
                "month": lunar.month,
                "day": lunar.day,
                "is_leap_month": lunar.is_leap_month,
                "is_large_month": lunar.is_large_month,
            },
            "gender": "남" if is_male else "여",
            "weekday": WEEKDAY[weekday_idx],
            "s28_day": S28_DAY[s28_idx],
        },
        "time_correction": tc,
        "solar_terms": {
            "ingi": {"name": MONTH_ST[terms.ingi_idx], **terms.ingi_dt.to_dict()},
            "mid": {"name": MONTH_ST[terms.mid_idx], **terms.mid_dt.to_dict()},
            "outgi": {"name": MONTH_ST[terms.outgi_idx], **terms.outgi_dt.to_dict()},
        },
        "pillars": pillars,
        "oh_summary": oh_counts,
        "sipsung_summary": sipsung_summary,
        "daeun": daeun,
        "extra": {
            "gongmang": get_gongmang(d_gan, d_ji),
            "yangin": get_yangin(d_gan),
            "wonjin": get_wonjin(y_ji, is_male),
            "muyng_goong": mg_ganji,
            "muyng_goong_kr": mg_ganji_kr,
            "taewon": taewon["ganji"],
            "taewon_kr": taewon["ganji_kr"],
        },
    }
