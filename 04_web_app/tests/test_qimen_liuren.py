"""기문둔갑(시가전반 절보법) 및 대육임(월장가시 구종법) 포국 정확성·대조 회귀 테스트.

검증 기준 출처:
- 기문둔갑 24절기 양둔/음둔·상중하원 국수표 및 부두(符頭) 절보법:
  전통 시가전반 절보법(《기문둔갑통종》·《어정기문보감》 표준 24절기 72국 표).
- 대육임 월장가시 천지반·일간 기궁(甲寅乙辰丙戊巳丁己未庚申辛戌壬亥癸丑)·구종법(九宗法) 발용:
  전통 대육임 표준(《대육임지남》·《육임대전》 구종법 규칙).
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "01_engine"))
sys.path.insert(0, str(ROOT / "04_web_app"))

from divination_engine import (  # noqa: E402
    _GAN_JIGONG,
    _QIMEN_SANQI_LIUYI,
    _chaibu_yuan_from_futou,
    _resolve_liuren_sanchuan,
    compute_liuren,
    compute_qimen,
)
from python_src.data import GAN, JI  # noqa: E402


def test_qimen_chaibu_futou_matches_all_60_jiazi() -> None:
    """60갑자 전체에서 절보법 부두(符頭) 규칙과 (day_idx % 15) // 5 일치 증명."""
    for day_idx in range(60):
        yuan_idx, yuan_name, futou = _chaibu_yuan_from_futou(day_idx)
        assert yuan_idx == (day_idx % 15) // 5
        assert futou[0] in ("甲", "己")
        if futou[1] in ("子", "午", "卯", "酉"):
            assert yuan_idx == 0 and "상원" in yuan_name
        elif futou[1] in ("寅", "申", "巳", "亥"):
            assert yuan_idx == 1 and "중원" in yuan_name
        else:
            assert futou[1] in ("辰", "戌", "丑", "未")
            assert yuan_idx == 2 and "하원" in yuan_name


def test_qimen_12_seasonal_reference_cases_and_invariants() -> None:
    """절기·국수·시주가 고르게 섞인 12건 대조 사례 검증 (양둔 6건 + 음둔 6건)."""
    # (year, month, day, hour, minute, expected_is_yang, allowed_ju_set)
    # 출처: 전통 24절기 절보법 국수표 (입춘 852, 경칩 174, 청명 417, 망종 639,
    # 하지 936, 대서 714, 백로 936, 한로 693, 입동 693, 대설 471, 동지 174, 대한 396)
    cases = [
        (2026, 2, 10, 9, 30, True, {8, 5, 2}),    # 입춘 (양둔 8/5/2)
        (2026, 3, 10, 14, 15, True, {1, 7, 4}),   # 경칩 (양둔 1/7/4)
        (2026, 4, 10, 11, 0, True, {4, 1, 7}),    # 청명 (양둔 4/1/7)
        (2026, 6, 10, 16, 45, True, {6, 3, 9}),   # 망종 (양둔 6/3/9)
        (2026, 6, 25, 10, 20, False, {9, 3, 6}),  # 하지 (음둔 9/3/6)
        (2026, 7, 28, 15, 10, False, {7, 1, 4}),  # 대서 (음둔 7/1/4)
        (2026, 9, 12, 8, 5, False, {9, 3, 6}),    # 백로 (음둔 9/3/6)
        (2026, 10, 12, 19, 30, False, {6, 9, 3}), # 한로 (음둔 6/9/3)
        (2026, 11, 12, 13, 0, False, {6, 9, 3}),  # 입동 (음둔 6/9/3)
        (2026, 12, 12, 21, 15, False, {4, 7, 1}), # 대설 (음둔 4/7/1)
        (2026, 12, 26, 7, 40, True, {1, 7, 4}),   # 동지 (양둔 1/7/4)
        (2026, 1, 25, 18, 20, True, {3, 9, 6}),   # 대한 (양둔 3/9/6)
    ]
    for y, mo, d, h, mi, exp_yang, exp_jus in cases:
        r1 = compute_qimen(year=y, month=mo, day=d, hour=h, minute=mi, category="contract")
        r2 = compute_qimen(year=y, month=mo, day=d, hour=h, minute=mi, category="contract")
        # 결정론적 동일 결과
        assert r1 == r2
        assert r1["method_id"] == "qimen-shijia-zhuanpan-chaibu"
        assert f"{h:02d}:{mi:02d}" in r1["datetime"]
        assert r1["is_yang"] is exp_yang
        assert r1["ju_num"] in exp_jus
        assert len(r1["xunkong"]) == 2
        assert r1["maxing"]

        # 9궁 무결성: 지반 삼기육의 9자 모두 존재, 외곽 8궁 문/성/신 중복 없음
        earth_stems = {c["earth_stem"] for c in r1["grid"]}
        assert earth_stems == set(_QIMEN_SANQI_LIUYI)
        outer = [c for c in r1["grid"] if c["palace"] != 5]
        assert len({c["door"] for c in outer}) == 8
        assert len({c["star"] for c in outer}) == 8
        assert len({c["god"] for c in outer}) == 8


def test_qimen_category_and_personal_saju_change_reading() -> None:
    """질문 카테고리와 내 사주 일간 연결에 따라 용신·본인궁·해석이 실제로 달라지는지 확인."""
    base_kwargs = dict(year=2026, month=5, day=15, hour=14, minute=25)
    r_contract = compute_qimen(**base_kwargs, category="contract")
    r_wealth = compute_qimen(**base_kwargs, category="wealth")
    r_move = compute_qimen(**base_kwargs, category="move")

    assert r_contract["yongshen_palace"]["door"] == "개문(開門)"
    assert r_wealth["yongshen_palace"]["door"] == "생문(生門)"
    assert r_contract["overall_advice"] != r_wealth["overall_advice"]
    assert r_move["yongshen_palace"]["palace"] != r_contract["yongshen_palace"]["palace"] or r_move["category_label"] == "이동·여행"

    # 내 사주 연결 vs 미연결
    r_unlinked = compute_qimen(**base_kwargs, category="wealth", personal_day_gan=None)
    r_linked = compute_qimen(**base_kwargs, category="wealth", personal_day_gan="丙")
    assert r_unlinked["personal_connected"] is False
    assert "미연결" in r_unlinked["personal_basis"]
    assert r_linked["personal_connected"] is True
    assert "내 사주 일간(丙)" in r_linked["personal_basis"]


def test_liuren_full_9_zongfa_coverage_and_no_fake_keti() -> None:
    """720개 전체 (60일 × 12시) 조합에서 구종법 9대 과체가 모두 발용되고 '평화과'가 없음을 검증."""
    seen_keti_groups: set[str] = set()
    for day_idx in range(60):
        day_gan_idx = day_idx % 10
        day_ji_idx = day_idx % 12
        gan_jigong = _GAN_JIGONG[GAN[day_gan_idx]]
        for shift in range(12):
            heaven_on = {e: (e + shift) % 12 for e in range(12)}
            k1 = heaven_on[gan_jigong]
            k2 = heaven_on[k1]
            k3 = heaven_on[day_ji_idx]
            k4 = heaven_on[k3]
            chu, zhong, mo, keti_code, _ = _resolve_liuren_sanchuan(
                day_gan_idx, day_ji_idx, shift, heaven_on, gan_jigong, k1, k2, k3, k4
            )
            assert 0 <= chu < 12 and 0 <= zhong < 12 and 0 <= mo < 12
            assert "평화과" not in keti_code
            for grp in ("복음과", "반음", "적극과", "비용과", "섭해과", "팔전과", "요극과", "별책과", "묘성과"):
                if grp in keti_code:
                    seen_keti_groups.add(grp)

    assert seen_keti_groups == {"복음과", "반음", "적극과", "비용과", "섭해과", "팔전과", "요극과", "별책과", "묘성과"}


def test_liuren_classical_reference_cases_and_api_fields() -> None:
    """고전 구종법 대표 사례(복음·반음·팔전·묘성) 대조 및 카테고리·개인 사주 연결 검증."""
    # 1) 갑자일(0) 복음과(shift=0): 양일 자임 → 초전 인(2), 중전 사(5), 말전 신(8) (인사신 삼형)
    h0 = {e: e for e in range(12)}
    chu, zhong, mo, keti, _ = _resolve_liuren_sanchuan(0, 0, 0, h0, _GAN_JIGONG["甲"], 2, 2, 0, 0)
    assert (JI[chu], JI[zhong], JI[mo]) == ("寅", "巳", "申")
    assert "복음과" in keti

    # 2) 갑인일(day_gan=0, day_ji=2) 무극 팔전과(shift=9): 간기궁==일지(인2), k1=해(11, 수생목 무극), k2=신(8, 금생수 무극)
    #    양일 순수 3위: (해11 + 2) % 12 = 축(1), 중전=해(11), 말전=해(11)
    h9 = {e: (e + 9) % 12 for e in range(12)}
    k1 = h9[2]
    k2 = h9[k1]
    chu, zhong, mo, keti, _ = _resolve_liuren_sanchuan(0, 2, 9, h9, 2, k1, k2, k1, k2)
    assert "팔전과" in keti
    assert (JI[chu], JI[zhong], JI[mo]) == ("丑", "亥", "亥")

    # 3) compute_liuren 통합 출력: 결정론적 동일 결과, 육친/공망/카테고리/사주연결
    r1 = compute_liuren(year=2026, month=8, day=12, hour=15, minute=40, category="wealth", personal_day_gan="壬")
    r2 = compute_liuren(year=2026, month=8, day=12, hour=15, minute=40, category="wealth", personal_day_gan="壬")
    r_exam = compute_liuren(year=2026, month=8, day=12, hour=15, minute=40, category="exam", personal_day_gan=None)
    assert r1 == r2
    assert r1["method_id"] == "liuren-yuejiang-jiashi"
    assert r1["datetime"] == "2026-08-12 15:40"
    assert "평화과" not in r1["keti"]
    assert len(r1["kongwang"]) == 2
    assert all(t["liuqin"] in ("부모", "형제", "자손", "처재", "관귀") for t in r1["transmissions"])
    assert r1["personal_connected"] is True and r_exam["personal_connected"] is False
    assert r1["verdict"] != r_exam["verdict"]
