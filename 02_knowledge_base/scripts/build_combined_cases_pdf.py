"""1권~6권 통합 실전 사주풀이 사례(총 40건) 비교 & AI 학습 리포트 PDF 생성 스크립트."""
from __future__ import annotations

import html
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STRUCTURED_DIR = ROOT / "structured"
HTML_OUT = ROOT / "book_01_to_18_case_studies_report.html"
PDF_OUT = ROOT / "book_01_to_18_case_studies_report.pdf"
CHROME_EXE = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")

BOOK_SPECS = [
    ("1권", "알기쉬운 사주유틸리티", ROOT / "book_01" / "book_01_case_studies.json"),
    ("2권", "초보자를 위한 역학 입문", ROOT / "book_02" / "book_02_case_studies.json"),
    ("3권", "왕초보 사주학(心理篇)", ROOT / "book_03" / "book_03_case_studies.json"),
    ("4권", "왕초보 사주학(연구편)", ROOT / "book_04" / "book_04_case_studies.json"),
    ("5권", "陰陽五行篇 (순수 이론서)", ROOT / "book_05" / "book_05_case_studies.json"),
    ("6권", "알기쉬운 天干地支", ROOT / "book_06" / "book_06_case_studies.json"),
    ("7권", "알기쉬운 용신분석", ROOT / "book_07" / "book_07_case_studies.json"),
    ("8권", "왕초보사주학-입문편", ROOT / "book_08" / "book_08_case_studies.json"),
    ("9권", "녹현사주 (녹현방정식)", ROOT / "book_09" / "book_09_case_studies.json"),
    ("10권", "녹현실례 (임상 사례집)", ROOT / "book_10" / "book_10_case_studies.json"),
    ("11권", "명리신론-홍정 (실전 간명론)", ROOT / "book_11" / "book_11_case_studies.json"),
    ("12권", "자평진전 (고전 정팔격 명조)", ROOT / "book_12" / "book_12_case_studies.json"),
    ("13권", "사주정설 (백영관 실전 명조)", ROOT / "book_13" / "book_13_case_studies.json"),
    ("14권", "명리학교실 (일석 홍정 실전감정)", ROOT / "book_14" / "book_14_case_studies.json"),
    ("15권", "술술 읽다 보면 통달하는 사주학 (임상편)", ROOT / "book_15" / "book_15_case_studies.json"),
    ("17권", "해람강의록 (12지지·합충 실증)", ROOT / "book_17" / "book_17_case_studies.json"),
    ("18권", "특성사주연구 (육신 편중 예문)", ROOT / "book_18" / "book_18_case_studies.json"),
]


def esc(val: object) -> str:
    return html.escape(str(val or ""))


def render_case_blocks(cases: list[dict], book_tag: str) -> str:
    if not cases:
        return '<p style="color:#64748b;font-size:9pt;">(본 권은 순수 음양오행 이론서로 구체적인 4주 임상 사례가 수록되어 있지 않습니다.)</p>'
    blocks: list[str] = []
    for i, item in enumerate(cases, 1):
        verdict = item.get("comparison_verdict", "")
        v_cls = "v-learn" if "학습" in verdict else ("v-ok" if "완벽" in verdict or "일치" in verdict else "v-note")
        mkeys = " ".join(f'<span class="dom-tag">#{esc(k)}</span>' for k in item.get("match_keys", []))
        ba = item.get("book_analysis", {})
        pa = item.get("program_analysis", {})
        blocks.append(
            f"""
            <div class="case-card">
              <div class="case-head">
                <div>
                  <span class="case-no">{esc(book_tag)} 사례 {i}</span>
                  <span class="case-type">{esc(item.get('case_type', ''))}</span>
                  <strong class="case-title">{esc(item.get('title', ''))}</strong>
                </div>
                <span class="verdict {v_cls}">{esc(verdict)}</span>
              </div>
              <div class="case-meta">출처: {esc(item.get('chapter', ''))} · ID: <code>{esc(item.get('case_id', ''))}</code></div>
              <table class="cmp-table">
                <thead>
                  <tr><th style="width:15%;">비교 항목</th><th style="width:42.5%;">서적 원문 풀이</th><th style="width:42.5%;">우리 사주 프로그램 분석</th></tr>
                </thead>
                <tbody>
                  <tr><td><strong>명식 / 결과</strong></td><td>{esc(ba.get('pillars', '-'))}</td><td>{esc(pa.get('pillars', '-'))}</td></tr>
                  <tr><td><strong>대운 / 흐름</strong></td><td>{esc(ba.get('daeun', '-'))}</td><td>{esc(pa.get('daeun', '-'))}</td></tr>
                  <tr><td><strong>핵심 해석</strong></td><td>{esc(ba.get('key_points', '-'))}</td><td>{esc(pa.get('key_points', '-'))}</td></tr>
                </tbody>
              </table>
              <div class="ai-rule">
                <strong>🤖 AI 실전 학습 규칙 (DB 연동 완료):</strong> {esc(item.get('ai_learning_rule', ''))}
                <div class="case-keys">{mkeys}</div>
              </div>
            </div>
            """
        )
    return "\n".join(blocks)


def main() -> None:
    loaded: list[tuple[str, str, list[dict]]] = []
    total_cases = 0
    for tag, title, src in BOOK_SPECS:
        if src.exists():
            shutil.copy2(src, STRUCTURED_DIR / src.name)
            cases = json.loads(src.read_text(encoding="utf-8")).get("cases", [])
        else:
            cases = []
        loaded.append((tag, title, cases))
        total_cases += len(cases)

    pills = "".join(f'<span class="pill">{esc(tag)}: {len(cs)}건</span>' for tag, _, cs in loaded)
    summary_rows = "".join(
        f"<tr><td class='tc'>{esc(tag)}</td><td><strong>{esc(it['title'])}</strong></td>"
        f"<td>{esc(it['case_type'])}</td><td class='tc'>{esc(it['comparison_verdict'])}</td></tr>"
        for tag, _, lst in loaded
        for it in lst
    )
    book_sections = "".join(
        f"""
        <div class="page-break"></div>
        <h2 class="sec-title">{esc(tag)} 『{esc(title)}』 실전 사례 비교 ({len(cs)}건)</h2>
        {render_case_blocks(cs, tag)}
        """
        for tag, title, cs in loaded
    )

    doc = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<title>1권~18권 통합 실전 사주풀이 사례 비교 &amp; AI 학습 리포트</title>
<style>
  @page {{ size: A4; margin: 16mm 15mm 16mm 15mm; }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Malgun Gothic", "맑은 고딕", sans-serif;
    color: #1e293b;
    font-size: 9.4pt;
    line-height: 1.58;
    margin: 0;
  }}
  .cover {{
    background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 55%, #0f766e 100%);
    color: #ffffff;
    border-radius: 12px;
    padding: 28px 30px;
    margin-bottom: 16px;
  }}
  .cover-eyebrow {{ font-size: 8.6pt; letter-spacing: 1.3px; color: #99f6e4; font-weight: 700; margin-bottom: 6px; }}
  .cover h1 {{ margin: 0 0 8px 0; font-size: 20pt; line-height: 1.3; }}
  .cover p {{ margin: 0; color: #e2e8f0; font-size: 9.6pt; }}
  .pills {{ display: flex; gap: 8px; flex-wrap: wrap; margin-top: 14px; font-size: 8.4pt; }}
  .pill {{ background: rgba(255,255,255,0.14); border: 1px solid rgba(255,255,255,0.25); padding: 3px 10px; border-radius: 999px; }}
  .sec-title {{
    font-size: 13pt;
    color: #0f172a;
    border-left: 4px solid #0f766e;
    padding-left: 10px;
    margin: 16px 0 10px 0;
    page-break-after: avoid;
  }}
  table {{ width: 100%; border-collapse: collapse; font-size: 8.4pt; margin-bottom: 10px; }}
  th, td {{ border: 1px solid #cbd5e1; padding: 5px 7px; vertical-align: top; word-break: keep-all; }}
  th {{ background: #f1f5f9; text-align: left; font-weight: 700; }}
  .tc {{ text-align: center; }}
  .page-break {{ page-break-before: always; }}
  .case-card {{
    border: 1.5px solid #cbd5e1;
    border-radius: 9px;
    padding: 10px 12px;
    margin-bottom: 12px;
    background: #ffffff;
    page-break-inside: avoid;
  }}
  .case-head {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 3px; }}
  .case-no {{ background: #0f172a; color: #ffffff; font-size: 7.8pt; font-weight: 700; padding: 2px 7px; border-radius: 4px; margin-right: 4px; }}
  .case-type {{ background: #e0f2fe; color: #0369a1; font-size: 7.6pt; font-weight: 700; padding: 2px 6px; border-radius: 4px; margin-right: 5px; }}
  .case-title {{ font-size: 9.8pt; color: #0f172a; }}
  .case-meta {{ font-size: 7.8pt; color: #64748b; margin-bottom: 6px; }}
  .verdict {{ font-size: 7.8pt; font-weight: 700; padding: 2px 8px; border-radius: 999px; }}
  .v-ok {{ background: #dcfce7; color: #166534; border: 1px solid #86efac; }}
  .v-learn {{ background: #ede9fe; color: #5b21b6; border: 1px solid #c4b5fd; }}
  .v-note {{ background: #fef3c7; color: #92400e; border: 1px solid #fcd34d; }}
  .ai-rule {{
    background: #f0fdfa;
    border: 1px solid #99f6e4;
    border-left: 4px solid #0f766e;
    border-radius: 5px;
    padding: 6px 9px;
    font-size: 8.5pt;
    color: #134e4a;
  }}
  .case-keys {{ margin-top: 4px; display: flex; gap: 4px; flex-wrap: wrap; }}
  .dom-tag {{ font-size: 7.4pt; color: #334155; background: #f1f5f9; border: 1px solid #cbd5e1; padding: 1px 5px; border-radius: 4px; }}
</style>
</head>
<body>
  <div class="cover">
    <div class="cover-eyebrow">SAJU CLINICAL CASE BENCHMARK &amp; AI LEARNING DB · BOOKS 01 ~ 18</div>
    <h1>1권~18권 통합 실전 사주풀이 사례 비교<br/>&amp; AI 실전 학습 데이터베이스 (총 {total_cases}건)</h1>
    <p>1권~18권 서적에서 추출한 실전 사주풀이 사례 {total_cases}건을 우리 만세력·사주 프로그램과 대조 검증하고, 종합 풀이·궁합·1:1 AI 상담 프롬프트가 실시간으로 참조·학습하도록 통합 연동한 리포트입니다.</p>
    <div class="pills">{pills}<span class="pill">총합: {total_cases}건</span></div>
  </div>

  <h2 class="sec-title">전체 실전 사례 비교 요약 (총 {total_cases}건)</h2>
  <table>
    <thead>
      <tr><th style="width:7%;" class="tc">서적</th><th style="width:53%;">사례명</th><th style="width:18%;">유형</th><th style="width:22%;" class="tc">비교 판정</th></tr>
    </thead>
    <tbody>{summary_rows}</tbody>
  </table>

  {book_sections}
</body>
</html>
"""
    HTML_OUT.write_text(doc, encoding="utf-8")
    cmd = [
        str(CHROME_EXE),
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_OUT}",
        HTML_OUT.as_uri(),
    ]
    subprocess.run(cmd, check=True, timeout=90)
    print(f"[OK] Total clinical cases synced to structured/: {total_cases}")
    print(f"[OK] Combined PDF saved: {PDF_OUT} ({PDF_OUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
