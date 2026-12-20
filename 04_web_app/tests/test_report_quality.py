"""사주프로 13대 심층 리포트 문장 품질 + 초·중·말년운 회귀 테스트 (REVIEW-2026-12-17/19 + LIFE-STAGE-SECTIONS-SPEC)."""

from __future__ import annotations

import asyncio
import re
import sys
from pathlib import Path

WEB_DIR = Path(__file__).resolve().parent.parent
if str(WEB_DIR) not in sys.path:
    sys.path.insert(0, str(WEB_DIR))

import main as app_main  # noqa: E402


# 연령대별(20대 · 40대 · 50대 · 60대 이상 · 시간모름) 5개 샘플
SAMPLE_CHARTS = [
    ("20대_여성_2001", app_main.SajuRequest(name="박수빈", gender="여", calendar_type="solar", year=2001, month=5, day=30, hour=10, minute=20), "early_life"),
    ("40대_남성_1984", app_main.SajuRequest(name="이준호", gender="남", calendar_type="solar", year=1984, month=6, day=15, hour=9, minute=0), "middle_life"),
    ("50대_남성_1974", app_main.SajuRequest(name="김철수", gender="남", calendar_type="solar", year=1974, month=3, day=15, hour=6, minute=30), "middle_life"),
    ("60대_여성_1960", app_main.SajuRequest(name="최영희", gender="여", calendar_type="solar", year=1960, month=3, day=15, hour=10, minute=0), "late_life"),
    ("30대_남성_시간모름", app_main.SajuRequest(name="", gender="남", calendar_type="solar", year=1990, month=5, day=15, unknown_time=True), "middle_life"),
]

FEMALE_ONLY_RE = re.compile(r"부인과|자궁|유방|임신|난소|생리|출산|산후|월경|불임")
MALE_ONLY_RE = re.compile(r"전립선|고환|발기")
BROKEN_JOSA_RE = re.compile(r"구도이\s|구도과\s|두십|기운가\s|환경와|계획와|극제\(도식\)|쉬고 싶어지는 흐름·쉬고 싶어지는 흐름")
IMPOLITE_RE = re.compile(r"(?:하라|해라|마라|하십시오|할\s*것|이다|한다|된다|하다|있다|없다|는다)(?=[.!?]|$)")
DANGLING_LEAD_RE = re.compile(r"^(?:은|는|이|가|을|를|에|에서|에는|에서는|의|와|과|로|으로)\s+")
DIET_PHRASE_RE = re.compile(r"(?:신맛|쓴맛|단맛|매운맛|짠맛)\s*음식\([^)]+\)")


def _run_report(req: app_main.SajuRequest) -> tuple[dict, dict]:
    saju = asyncio.run(app_main.api_calculate_manseryeok(req))
    report = asyncio.run(
        app_main.api_interpret_saju(
            app_main.InterpretRequest(saju_data=saju, tone="modern", engine_mode="local")
        )
    )
    return saju, report


def _collect_all_strings(report: dict) -> list[str]:
    out: list[str] = []
    psn = report.get("persona", {})
    out.extend([psn.get("title", ""), psn.get("subtitle", "")])
    pm = report.get("power_modes", {})
    for k in ("high_spec", "low_spec"):
        m = pm.get(k, {})
        out.extend([m.get("title", ""), m.get("trigger", ""), *m.get("traits", [])])
    for sc in report.get("scores", []):
        out.extend([sc.get("comment", ""), sc.get("boost_tip", "")])
    lp = report.get("lucky_profile", {})
    out.extend([lp.get("color", ""), lp.get("space", ""), lp.get("habit", ""), lp.get("avoid", "")])
    cs = report.get("closing_summary", {})
    out.extend([cs.get("title", ""), cs.get("paragraph", ""), *cs.get("tips", [])])
    for sec in report.get("sections", []):
        out.extend([sec.get("headline", ""), sec.get("content", ""), *sec.get("highlights", []), sec.get("action_tip", "")])
    return [x for x in out if x]


def test_p0_and_life_stages_all_samples() -> None:
    for label, req, expected_cur_stage in SAMPLE_CHARTS:
        saju, report = _run_report(req)
        all_texts = _collect_all_strings(report)
        joined = "\n".join(all_texts)

        # 1) 14개 섹션 구성(자식운 포함) 및 총평 바로 뒤 초년·중년·말년운 순서 검증
        sections = report.get("sections", [])
        assert len(sections) == 14, f"[{label}] 섹션 수 오류: {len(sections)}"
        assert [s["id"] for s in sections[:4]] == ["summary", "early_life", "middle_life", "late_life"], (
            f"[{label}] 앞 4개 섹션 순서 불일치: {[s['id'] for s in sections[:4]]}"
        )

        # 2) 현재 시기 표시 & 지난 시기 회고 관점 검증
        stage_secs = {s["id"]: s for s in sections[1:4]}
        for sid, sec in stage_secs.items():
            assert sec.get("is_current_stage") == (sid == expected_cur_stage), (
                f"[{label}][{sid}] 현재 시기 표시 오류 (expected={expected_cur_stage})"
            )
            if sec.get("is_past_stage"):
                assert "앞으로" not in sec["action_tip"], f"[{label}][{sid}] 지난 시기에 미래 조언 혼입: {sec['action_tip']}"

        # 3) 실제 대운 간지가 시기 섹션 basis에 일치하는지 확인
        actual_daeun_ganji = {p["ganji"] for p in (saju.get("daeun") or {}).get("pillars", [])}
        stage_basis_joined = " ".join(" ".join(s.get("basis", [])) for s in sections[1:4])
        matched_gj = [gj for gj in actual_daeun_ganji if gj in stage_basis_joined]
        assert len(matched_gj) >= 4, f"[{label}] 대운 간지 매칭 부족: {matched_gj}"

        # 4) 초·중·말년 시기 간 본문 문장 중복 0건
        stage_sents: list[str] = []
        for s in sections[1:4]:
            for sent in re.split(r"(?<=[.!?])\s+", s["content"]):
                norm = re.sub(r"\s+", "", sent)[:35]
                if norm:
                    assert norm not in stage_sents, f"[{label}] 시기 간 중복 문장: {sent}"
                    stage_sents.append(norm)

        # 5) 성별 불일치 건강 문구 0건
        if req.gender in ("남", "M"):
            assert not FEMALE_ONLY_RE.search(joined), f"[{label}] 남성 리포트에 여성 전용 건강 문구 발견"
        else:
            assert not MALE_ONLY_RE.search(joined), f"[{label}] 여성 리포트에 남성 전용 건강 문구 발견"

        # 6) 식단 추천 중복 1회 이하
        diet_hits = DIET_PHRASE_RE.findall(joined)
        assert len(diet_hits) <= 1, f"[{label}] 식단 추천 중복({len(diet_hits)}회): {diet_hits}"

        # 7) 13개 전 섹션 최소 3문장 이상 & 교과서 이론 혼입 0건
        for sec in sections:
            sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", sec["content"]) if s.strip()]
            assert len(sents) >= 3, f"[{label}][{sec['id']}] 문장 수 부족({len(sents)}): {sec['content']}"
            assert "천간합은" not in sec["content"], f"[{label}][{sec['id']}] 교과서 이론 문구 혼입"

        # 8) 깨진 조사·오타·반말·주어 탈락 0건
        broken = BROKEN_JOSA_RE.findall(joined)
        assert not broken, f"[{label}] 깨진 조사/오타 발견: {broken}"
        for txt in all_texts:
            for s in re.split(r"(?<=[.!?])\s+", txt.strip()):
                s = s.strip()
                if not s:
                    continue
                core = s.split(":", 1)[1].strip() if ":" in s[:20] else s
                assert not DANGLING_LEAD_RE.match(core), f"[{label}] 주어 탈락 문장: {s}"
                assert not IMPOLITE_RE.search(s), f"[{label}] 반말/명령조 잔존: {s}"


def test_empty_gender_blocks_both_gender_keywords() -> None:
    sample = "기본 체력은 양호합니다. 자궁 및 부인과 건강을 챙기세요. 전립선 관리도 중요합니다."
    out = app_main._filter_gender_sentences(sample, "")
    assert "자궁" not in out and "부인과" not in out and "전립선" not in out
    assert "기본 체력은 양호합니다." in out


def test_tarot_and_iching_interactive_payloads() -> None:
    from divination_engine import cast_iching, draw_tarot

    # 타로: 3카드 선택 인덱스 및 질문 반영 확인 (샘플 5건) + 같은 덱(deck_seed)·같은 자리 동일 카드 배정 확인
    for i, q in enumerate(["이직운", "재물 흐름", "연애 관계", "건강 관리", "올해 핵심"]):
        res = draw_tarot(spread="three", question=q, selected_indices=[1, 5, 10], deck_seed=1000 + i)
        res_same = draw_tarot(spread="three", question=q, selected_indices=[1, 5, 10], deck_seed=1000 + i)
        res_swapped = draw_tarot(spread="three", question=q, selected_indices=[10, 5, 1], deck_seed=1000 + i)
        assert len(res["cards"]) == 3
        assert [c["chosen_slot"] for c in res["cards"]] == [2, 6, 11]
        assert [(c["id"], c["is_reversed"]) for c in res["cards"]] == [
            (c["id"], c["is_reversed"]) for c in res_same["cards"]
        ]
        assert [(c["id"], c["is_reversed"]) for c in res["cards"]] == list(
            reversed([(c["id"], c["is_reversed"]) for c in res_swapped["cards"]])
        )
        assert q in res["summary"]
        assert q in res["cards"][0]["meaning"]

    # 주역: 사용자가 던진 6효(lines_val)와 서버 본괘·변효·지괘 일치 확인
    # [9, 7, 7, 7, 7, 7] -> 본괘 111111(중천건), 1효 변효 -> 지괘 011111(천택리)
    ic = cast_iching(method="coin", question="계약 성사", lines_val=[9, 7, 7, 7, 7, 7])
    assert ic["original"]["name"] == "중천건"
    assert ic["moving_lines"] == [1]
    assert ic["changed"] is not None and ic["changed"]["name"] == "천택리"
    assert "효(선 1개)" in ic["term_guide"]


def test_today_fortune_includes_yesterday_delta_and_color_hex() -> None:
    from python_src import calculate_saju
    from saju_features import (
        compute_daeun_detail_list,
        compute_fortune_calendar,
        compute_period_fortunes,
        compute_today_fortune,
        compute_yearly_fortune,
    )

    chart = calculate_saju(year=1990, month=5, day=15, hour=14, minute=30, gender="남")
    td = compute_today_fortune(chart)
    assert isinstance(td["yesterday_score"], int)
    assert td["score_diff"] == td["overall_score"] - td["yesterday_score"]
    assert "어제(" in td["yesterday_compare"]
    assert td["lucky_color_hex"].startswith("#") and len(td["lucky_color_hex"]) == 7
    assert len(td["category_details"]) == 6
    assert all("100점 만점에" in c["score_text"] and len(c["reading"]) >= 10 for c in td["category_details"])
    assert len(td["lucky_numbers"]) == 2
    assert td["caution_tip"] and td["action_tip"] and td["daily_auspicious_tags"]

    periods = compute_period_fortunes(chart)
    for k in ("daily", "weekly", "monthly_current"):
        assert len(periods[k]["category_details"]) == 6
        assert "만점" in periods[k]["score_text"]
        assert periods[k]["summary"] and periods[k]["caution_tip"] and periods[k]["action_tip"]

    yr = compute_yearly_fortune(chart, year=2026)
    assert yr["year"] == 2026 and len(yr["category_details"]) == 6 and "만점" in yr["score_text"]
    daeuns = compute_daeun_detail_list(chart)
    assert len(daeuns) >= 8
    assert all(len(d["category_details"]) == 6 and "만점" in d["score_text"] for d in daeuns)

    cal = compute_fortune_calendar(chart, year=2026, month=12)
    assert cal["year"] == 2026 and cal["month"] == 12 and len(cal["days"]) == 31
    assert "날짜를 눌러" in cal["guide_text"]


def test_plain_language_spec_no_textbook_jargon_in_modern_sections() -> None:
    """PLAIN-LANGUAGE-SPEC.md 7절: 본문 금지어·등급 나열·월지 나열·단독 십성 잔존 검사."""
    forbidden_re = re.compile(r"(간지군|고근|자좌|생조|투출|통근(?!\s*\()|1급|2급|3급|준최강|[인사신해]·[묘오유자]·[진미술축]월)")
    standalone_sipsung_re = re.compile(r"(비견|겁재|식신|상관|편재|정재|편관|정관|편인|정인)(?!\s*\()")

    # 1) 사용자 지적 예시 문단 직접 변환 검증
    raw_example = (
        "앉은 자리 지지에서 매우 튼튼한 뿌리를 얻은 간지군입니다. "
        "1급 최강(30점)은 임자·을묘·신유(최강)의 7개입니다. "
        "2급 준최강(27점/26점)은 기미·경술(27점)과 고근 가산점을 받은 신축(21+5=26점)입니다. "
        "사·오·미월은 폭염의 계절이며, 자좌 통근과 생조가 강하고 편인 기운이 돋보입니다."
    )
    rewritten = app_main._plain_language_rewrite(raw_example, gender="남")
    assert not forbidden_re.search(rewritten), f"금지어 잔존: {rewritten}"
    assert "여름철(음력 4,5,6월, 양력 5월 중순~8월)" in rewritten
    assert "편인(어머니·후원자·공부)" in rewritten

    # 2) 샘플 5건(계절·성별·시간모름 혼합) 로컬 모던 모드 전 섹션 본문 검사
    for label, req, _ in SAMPLE_CHARTS:
        _, report = _run_report(req)
        for sec in report["sections"]:
            body = sec.get("content", "")
            assert not forbidden_re.search(body), f"[{label}/{sec['id']}] 금지어 잔존: {body}"
            assert not standalone_sipsung_re.search(body), f"[{label}/{sec['id']}] 단독 십성 잔존: {body}"

