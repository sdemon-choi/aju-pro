"""Book 2 (초보자를 위한 역학 입문) 지식 카드 정리 + 실전 사주풀이 사례 비교 PDF 생성 스크립트."""
from __future__ import annotations

import html
import json
import shutil
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK_DIR = ROOT / "book_02"
MERGED_JSON = BOOK_DIR / "book_02_merged.json"
CASES_JSON = BOOK_DIR / "book_02_case_studies.json"
STRUCTURED_CASES_DST = ROOT / "structured" / "book_02_case_studies.json"
HTML_OUT = BOOK_DIR / "book_02_summary_and_cases.html"
PDF_OUT = BOOK_DIR / "book_02_summary_and_cases.pdf"
CHROME_EXE = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")

CAT_LABELS = {
    "oheng": ("오행·음양·조후", "#0f766e", "#f0fdfa", "#99f6e4"),
    "ilgan": ("일간 성정", "#1d4ed8", "#eff6ff", "#bfdbfe"),
    "shinsal": ("신살론", "#b91c1c", "#fef2f2", "#fecaca"),
    "interaction": ("합·충·형·파·해", "#7e22ce", "#faf5ff", "#e9d5ff"),
    "daewoon": ("대운·행운", "#b45309", "#fffbeb", "#fde68a"),
    "unsung": ("십이운성", "#0369a1", "#f0f9ff", "#bae6fd"),
    "sipsung": ("십성·육친", "#4338ca", "#eef2ff", "#c7d2fe"),
}


def esc(val: object) -> str:
    return html.escape(str(val or ""))


def badge(cat: str) -> str:
    label, fg, bg, bd = CAT_LABELS.get(cat, (cat, "#334155", "#f8fafc", "#cbd5e1"))
    return f'<span class="cat-badge" style="color:{fg};background:{bg};border-color:{bd};">{esc(label)}</span>'


def build_html() -> str:
    kb = json.loads(MERGED_JSON.read_text(encoding="utf-8"))
    cs = json.loads(CASES_JSON.read_text(encoding="utf-8"))
    cards = kb["cards"]
    cases = cs["cards"] if "cards" in cs else cs["cases"]
    meta = kb["meta"]

    cat_counts = Counter(c["category"] for c in cards)
    by_chapter: dict[str, list[dict]] = defaultdict(list)
    for c in cards:
        by_chapter[c["chapter"]].append(c)

    # Category summary chips
    cat_summary_html = "".join(
        f"""
        <div class="stat-card">
          <div class="stat-num">{cat_counts.get(k, 0)}<span>장</span></div>
          <div class="stat-label">{esc(v[0])}</div>
          <div class="stat-code">{esc(k)}</div>
        </div>
        """
        for k, v in CAT_LABELS.items()
    )

    # Chapter overview table
    ch_rows = "".join(
        f"<tr><td>{i}</td><td><strong>{esc(ch)}</strong></td><td class='tc'>{len(clist)}장</td>"
        f"<td>{', '.join(esc(k) for k in dict.fromkeys(c['target_key'] for c in clist))[:90]}</td></tr>"
        for i, (ch, clist) in enumerate(by_chapter.items(), 1)
    )

    # Part 1: Structured knowledge cards grouped by chapter
    chapter_blocks: list[str] = []
    for ch, clist in by_chapter.items():
        card_items = []
        for c in clist:
            doms = " ".join(f'<span class="dom-tag">{esc(d)}</span>' for d in c.get("domains", []))
            cond = c.get("condition", "없음")
            cond_html = f'<span class="cond-tag">조건: {esc(cond)}</span>' if cond and cond != "없음" else ""
            strengths = ", ".join(c.get("strengths") or []) or "-"
            cautions = ", ".join(c.get("cautions") or []) or "-"
            card_items.append(
                f"""
                <div class="k-card">
                  <div class="k-head">
                    <div class="k-title-wrap">
                      <span class="k-id">{esc(c['id'])}</span>
                      {badge(c['category'])}
                      <strong class="k-key">{esc(c['target_key'])}</strong>
                      {cond_html}
                    </div>
                    <div class="k-doms">{doms}</div>
                  </div>
                  <p class="k-core">{esc(c.get('core_meaning', ''))}</p>
                  <div class="k-grid">
                    <div class="k-box k-good"><strong>강점·특징:</strong> {esc(strengths)}</div>
                    <div class="k-box k-warn"><strong>유의점:</strong> {esc(cautions)}</div>
                  </div>
                  <div class="k-advice"><strong>현대 실전 조언:</strong> {esc(c.get('modern_advice', ''))}</div>
                </div>
                """
            )
        chapter_blocks.append(
            f"""
            <div class="chapter-section">
              <h3 class="chapter-title">{esc(ch)} <span class="ch-count">({len(clist)}장)</span></h3>
              {"".join(card_items)}
            </div>
            """
        )

    # Part 2: Book 2 Case Studies vs Our Saju Program Comparison + AI Learning Rules
    case_blocks: list[str] = []
    for i, item in enumerate(cases, 1):
        verdict = item.get("comparison_verdict", "")
        v_cls = "v-ok" if "완벽" in verdict else ("v-learn" if "학습" in verdict else "v-note")
        mkeys = " ".join(f'<span class="dom-tag">#{esc(k)}</span>' for k in item.get("match_keys", []))
        ba = item.get("book_analysis", {})
        pa = item.get("program_analysis", {})
        case_blocks.append(
            f"""
            <div class="case-card">
              <div class="case-head">
                <div>
                  <span class="case-no">사례 {i}</span>
                  <span class="case-type">{esc(item.get('case_type', ''))}</span>
                  <strong class="case-title">{esc(item.get('title', ''))}</strong>
                </div>
                <span class="verdict {v_cls}">{esc(verdict)}</span>
              </div>
              <div class="case-meta">출처: {esc(item.get('chapter', ''))}</div>
              <table class="cmp-table">
                <thead>
                  <tr><th style="width:16%;">비교 항목</th><th style="width:42%;">2권 서적 원문 풀이</th><th style="width:42%;">우리 사주 프로그램 분석</th></tr>
                </thead>
                <tbody>
                  <tr>
                    <td><strong>명식 / 결과</strong></td>
                    <td>{esc(ba.get('pillars', '-'))}</td>
                    <td>{esc(pa.get('pillars', '-'))}</td>
                  </tr>
                  <tr>
                    <td><strong>대운 / 흐름</strong></td>
                    <td>{esc(ba.get('daeun', '-'))}</td>
                    <td>{esc(pa.get('daeun', '-'))}</td>
                  </tr>
                  <tr>
                    <td><strong>핵심 해석</strong></td>
                    <td>{esc(ba.get('key_points', '-'))}</td>
                    <td>{esc(pa.get('key_points', '-'))}</td>
                  </tr>
                </tbody>
              </table>
              <div class="ai-rule">
                <strong>🤖 AI 실전 학습 규칙 (DB 연동 완료):</strong> {esc(item.get('ai_learning_rule', ''))}
                <div class="case-keys">{mkeys}</div>
              </div>
            </div>
            """
        )

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<title>제2권 초보자를 위한 역학 입문 — 지식 카드 & 사주풀이 사례 비교 리포트</title>
<style>
  @page {{
    size: A4;
    margin: 16mm 14mm 16mm 14mm;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Malgun Gothic", "맑은 고딕", "Apple SD Gothic Neo", sans-serif;
    color: #1e293b;
    font-size: 9.2pt;
    line-height: 1.52;
    margin: 0;
  }}
  .cover {{
    background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 60%, #115e59 100%);
    color: #ffffff;
    border-radius: 12px;
    padding: 28px 30px;
    margin-bottom: 18px;
  }}
  .cover-eyebrow {{
    font-size: 8.5pt;
    letter-spacing: 1.2px;
    color: #99f6e4;
    font-weight: 700;
    margin-bottom: 8px;
  }}
  .cover h1 {{
    margin: 0 0 8px 0;
    font-size: 20pt;
    line-height: 1.25;
  }}
  .cover p {{
    margin: 0;
    color: #e2e8f0;
    font-size: 9.5pt;
  }}
  .cover-meta {{
    display: flex;
    gap: 14px;
    flex-wrap: wrap;
    margin-top: 16px;
    font-size: 8.5pt;
  }}
  .cover-pill {{
    background: rgba(255,255,255,0.14);
    border: 1px solid rgba(255,255,255,0.24);
    padding: 4px 10px;
    border-radius: 999px;
  }}
  .sec-title {{
    font-size: 13pt;
    color: #0f172a;
    border-left: 4px solid #0f766e;
    padding-left: 10px;
    margin: 18px 0 10px 0;
    page-break-after: avoid;
  }}
  .stat-grid {{
    display: grid;
    grid-template-columns: repeat(7, 1fr);
    gap: 8px;
    margin-bottom: 14px;
  }}
  .stat-card {{
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 8px 6px;
    text-align: center;
    background: #f8fafc;
  }}
  .stat-num {{
    font-size: 14pt;
    font-weight: 800;
    color: #0f172a;
  }}
  .stat-num span {{ font-size: 8.5pt; font-weight: 600; margin-left: 1px; }}
  .stat-label {{ font-size: 7.8pt; font-weight: 700; color: #334155; margin-top: 2px; }}
  .stat-code {{ font-size: 7pt; color: #64748b; }}

  table.overview-table, table.cmp-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 8.3pt;
    margin-bottom: 12px;
  }}
  table.overview-table th, table.overview-table td,
  table.cmp-table th, table.cmp-table td {{
    border: 1px solid #cbd5e1;
    padding: 5px 7px;
    vertical-align: top;
  }}
  table.overview-table th, table.cmp-table th {{
    background: #f1f5f9;
    color: #0f172a;
    font-weight: 700;
    text-align: left;
  }}
  .tc {{ text-align: center; }}

  .page-break {{ page-break-before: always; }}
  .chapter-title {{
    font-size: 10.8pt;
    color: #0f172a;
    background: #f1f5f9;
    border-left: 4px solid #1d4ed8;
    padding: 6px 10px;
    border-radius: 4px;
    margin: 14px 0 8px 0;
    page-break-after: avoid;
  }}
  .ch-count {{ color: #475569; font-weight: 500; font-size: 9pt; }}

  .k-card {{
    border: 1px solid #e2e8f0;
    border-radius: 7px;
    padding: 8px 10px;
    margin-bottom: 7px;
    background: #ffffff;
    page-break-inside: avoid;
  }}
  .k-head {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
    margin-bottom: 4px;
  }}
  .k-title-wrap {{ display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }}
  .k-id {{ font-size: 7.5pt; color: #64748b; font-family: Consolas, monospace; }}
  .cat-badge {{
    font-size: 7.4pt;
    font-weight: 700;
    padding: 1px 6px;
    border-radius: 999px;
    border: 1px solid;
  }}
  .k-key {{ font-size: 9.6pt; color: #0f172a; }}
  .cond-tag {{
    font-size: 7.6pt;
    color: #92400e;
    background: #fef3c7;
    border: 1px solid #fde68a;
    padding: 1px 6px;
    border-radius: 4px;
  }}
  .k-doms {{ display: flex; gap: 3px; flex-wrap: wrap; }}
  .dom-tag {{
    font-size: 7.2pt;
    color: #334155;
    background: #f1f5f9;
    border: 1px solid #cbd5e1;
    padding: 1px 5px;
    border-radius: 4px;
  }}
  .k-core {{ margin: 4px 0 5px 0; font-size: 8.7pt; color: #1e293b; }}
  .k-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
    margin-bottom: 5px;
  }}
  .k-box {{
    font-size: 8pt;
    padding: 4px 7px;
    border-radius: 5px;
  }}
  .k-good {{ background: #f0fdf4; border: 1px solid #bbf7d0; color: #166534; }}
  .k-warn {{ background: #fff7ed; border: 1px solid #fed7aa; color: #9a3412; }}
  .k-advice {{
    font-size: 8.2pt;
    background: #eff6ff;
    border-left: 3px solid #2563eb;
    padding: 4px 8px;
    border-radius: 0 5px 5px 0;
    color: #1e3a8a;
  }}

  .case-card {{
    border: 1.5px solid #cbd5e1;
    border-radius: 9px;
    padding: 11px 12px;
    margin-bottom: 12px;
    background: #ffffff;
    page-break-inside: avoid;
  }}
  .case-head {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
    margin-bottom: 3px;
  }}
  .case-no {{
    background: #0f172a;
    color: #ffffff;
    font-size: 7.8pt;
    font-weight: 700;
    padding: 2px 7px;
    border-radius: 4px;
    margin-right: 4px;
  }}
  .case-type {{
    background: #e0f2fe;
    color: #0369a1;
    font-size: 7.6pt;
    font-weight: 700;
    padding: 2px 6px;
    border-radius: 4px;
    margin-right: 5px;
  }}
  .case-title {{ font-size: 9.8pt; color: #0f172a; }}
  .case-meta {{ font-size: 7.8pt; color: #64748b; margin-bottom: 7px; }}
  .verdict {{
    font-size: 7.8pt;
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 999px;
  }}
  .v-ok {{ background: #dcfce7; color: #166534; border: 1px solid #86efac; }}
  .v-learn {{ background: #ede9fe; color: #5b21b6; border: 1px solid #c4b5fd; }}
  .v-note {{ background: #fef3c7; color: #92400e; border: 1px solid #fcd34d; }}
  .ai-rule {{
    background: #f0fdfa;
    border: 1px solid #99f6e4;
    border-left: 4px solid #0f766e;
    border-radius: 5px;
    padding: 6px 9px;
    font-size: 8.3pt;
    color: #134e4a;
  }}
  .case-keys {{ margin-top: 4px; display: flex; gap: 4px; flex-wrap: wrap; }}
</style>
</head>
<body>
  <div class="cover">
    <div class="cover-eyebrow">SAJU KNOWLEDGE ENGINEERING REPORT · BOOK 02</div>
    <h1>제2권 『초보자를 위한 역학 입문』<br/>지식 카드 총정리 &amp; 실전 사주풀이 사례 비교</h1>
    <p>원본 서적([박주현]역학 입문.txt / 정현우 박사)에서 잡설을 제거해 추출한 162장 핵심 지식 카드와 책 속 실전 사례 7건을 우리 만세력·사주 프로그램으로 검증·비교하고 AI 학습 DB에 통합한 종합 리포트입니다.</p>
    <div class="cover-meta">
      <span class="cover-pill">총 지식 카드: {meta['total_cards']}장 (30개 유효 챕터)</span>
      <span class="cover-pill">제외 수필·관상·풍수: {meta['excluded_essay_files']}개 챕터</span>
      <span class="cover-pill">실전 사례 비교: {len(cases)}건</span>
      <span class="cover-pill">통합 멀티북 DB: 1권(239) + 2권(162) = 401장</span>
    </div>
  </div>

  <h2 class="sec-title">1. 카테고리별 지식 카드 분포 (총 {meta['total_cards']}장)</h2>
  <div class="stat-grid">{cat_summary_html}</div>

  <h2 class="sec-title">2. 챕터별 추출 현황 목차 (30개 유효 챕터)</h2>
  <table class="overview-table">
    <thead>
      <tr><th style="width:6%;">#</th><th style="width:36%;">챕터명</th><th style="width:10%;" class="tc">카드 수</th><th style="width:48%;">주요 추출 키(target_key)</th></tr>
    </thead>
    <tbody>{ch_rows}</tbody>
  </table>

  <div class="page-break"></div>
  <h2 class="sec-title">3. 추가 섹션: 책 속 실전 사주풀이 사례 vs 우리 사주 프로그램 비교 &amp; AI 학습 규칙</h2>
  <p style="font-size:8.6pt;color:#475569;margin-top:0;">
    2권 본문에 수록된 구체적 생년월일시 명식(제3장 18절)과 일주 궁합·괴강 사례(제2장 9~10절) 총 <strong>{len(cases)}건</strong>을 우리 만세력 엔진(<code>01_engine</code>) 및 궁합 엔진(<code>saju_features.py</code>)으로 직접 실행해 대조했습니다.
    비교 과정에서 도출된 <strong>동일 일주 복음 궁합 양면성</strong>과 <strong>일주 천극지충 감지</strong> 규칙은 엔진 코드에 즉시 반영했고, 전체 사례 7건은 <code>book_02_case_studies.json</code>으로 저장해 AI 풀이·궁합 프롬프트가 실시간 학습·참조하도록 연동했습니다.
  </p>
  {"".join(case_blocks)}

  <div class="page-break"></div>
  <h2 class="sec-title">4. 챕터별 구조화 사주 지식 카드 전문 (162장)</h2>
  {"".join(chapter_blocks)}
</body>
</html>
"""


def main() -> None:
    shutil.copy2(CASES_JSON, STRUCTURED_CASES_DST)
    html_str = build_html()
    HTML_OUT.write_text(html_str, encoding="utf-8")

    cmd = [
        str(CHROME_EXE),
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_OUT}",
        HTML_OUT.as_uri(),
    ]
    subprocess.run(cmd, check=True, timeout=60)
    print(f"HTML saved: {HTML_OUT} ({HTML_OUT.stat().st_size:,} bytes)")
    print(f"PDF  saved: {PDF_OUT} ({PDF_OUT.stat().st_size:,} bytes)")
    print(f"Case DB   : {STRUCTURED_CASES_DST}")


if __name__ == "__main__":
    main()
