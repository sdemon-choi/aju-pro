"""사주프로 10대 심층 리포트 문장 품질 회귀 테스트 (REVIEW-2026-12-17 P0 #1~#5 + P2 #12)."""

from __future__ import annotations

import asyncio
import re
import sys
from pathlib import Path

WEB_DIR = Path(__file__).resolve().parent.parent
if str(WEB_DIR) not in sys.path:
    sys.path.insert(0, str(WEB_DIR))

import main as app_main  # noqa: E402


SAMPLE_CHARTS = [
    ("남성_1974", app_main.SajuRequest(name="김철수", gender="남", calendar_type="solar", year=1974, month=3, day=15, hour=6, minute=30)),
    ("여성_1988", app_main.SajuRequest(name="김지연", gender="여", calendar_type="solar", year=1988, month=11, day=22, hour=14, minute=10)),
    ("남성_시간모름", app_main.SajuRequest(name="", gender="남", calendar_type="solar", year=1990, month=5, day=15, unknown_time=True)),
    ("여성_1995", app_main.SajuRequest(name="이지은", gender="여", calendar_type="solar", year=1995, month=7, day=4, hour=21, minute=45)),
    ("남성_1966", app_main.SajuRequest(name="박성훈", gender="남", calendar_type="solar", year=1966, month=1, day=19, hour=9, minute=0)),
]

FEMALE_ONLY_RE = re.compile(r"부인과|자궁|유방|임신|난소|생리|출산|산후|월경|불임")
MALE_ONLY_RE = re.compile(r"전립선|고환|발기")
BROKEN_JOSA_RE = re.compile(r"구도이\s|구도과\s|두십|기운가\s|환경와|계획와|극제\(도식\)|쉬고 싶어지는 흐름·쉬고 싶어지는 흐름")
IMPOLITE_RE = re.compile(r"(?:하라|해라|마라|하십시오|할\s*것|이다|한다|된다|하다|있다|없다|는다)(?=[.!?]|$)")
DANGLING_LEAD_RE = re.compile(r"^(?:은|는|이|가|을|를|에|에서|에는|에서는|의|와|과|로|으로)\s+")
DIET_PHRASE_RE = re.compile(r"(?:신맛|쓴맛|단맛|매운맛|짠맛)\s*음식\([^)]+\)")


def _run_report(req: app_main.SajuRequest) -> dict:
    saju = asyncio.run(app_main.api_calculate_manseryeok(req))
    return asyncio.run(
        app_main.api_interpret_saju(
            app_main.InterpretRequest(saju_data=saju, tone="modern", engine_mode="local")
        )
    )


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


def test_p0_report_quality_all_samples() -> None:
    for label, req in SAMPLE_CHARTS:
        report = _run_report(req)
        all_texts = _collect_all_strings(report)
        joined = "\n".join(all_texts)

        # P0 #1: 성별 불일치 건강 문구 0건
        if req.gender in ("남", "M"):
            assert not FEMALE_ONLY_RE.search(joined), f"[{label}] 남성 리포트에 여성 전용 건강 문구 발견"
        else:
            assert not MALE_ONLY_RE.search(joined), f"[{label}] 여성 리포트에 남성 전용 건강 문구 발견"

        # P0 #2: 동일 식단 추천 문구(l_diet) 전체 리포트 1회 이하
        diet_hits = DIET_PHRASE_RE.findall(joined)
        assert len(diet_hits) <= 1, f"[{label}] 식단 추천 중복({len(diet_hits)}회): {diet_hits}"

        # P0 #3 & #5: 10개 섹션 모두 최소 3문장 이상 & 이론 설명 문구 배제
        sections = report.get("sections", [])
        assert len(sections) == 10, f"[{label}] 섹션 수 부족: {len(sections)}"
        for sec in sections:
            sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", sec["content"]) if s.strip()]
            assert len(sents) >= 3, f"[{label}][{sec['id']}] 문장 수 부족({len(sents)}): {sec['content']}"
            assert "천간합은" not in sec["content"], f"[{label}][{sec['id']}] 교과서 이론 문구 혼입"

        # P0 #4: 깨진 조사·오타·반말·주어 탈락 0건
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
