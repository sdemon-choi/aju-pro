(() => {
  const STEM_META = {
    "甲": { kr: "갑", oh: "木" }, "乙": { kr: "을", oh: "木" },
    "丙": { kr: "병", oh: "火" }, "丁": { kr: "정", oh: "火" },
    "戊": { kr: "무", oh: "土" }, "己": { kr: "기", oh: "土" },
    "庚": { kr: "경", oh: "金" }, "辛": { kr: "신", oh: "金" },
    "壬": { kr: "임", oh: "水" }, "癸": { kr: "계", oh: "水" },
  };
  const BRANCH_KR = {
    "子": "자", "丑": "축", "寅": "인", "卯": "묘", "辰": "진", "巳": "사",
    "午": "오", "未": "미", "申": "신", "酉": "유", "戌": "술", "亥": "해",
  };
  const PROFILE_STORAGE_KEY = "saju_pro_profiles_v1";

  let currentManseryeokData = null;
  let currentInterpretData = null;
  let currentSections = [];
  let currentTone = "modern";
  let currentEngineMode = "local";
  let currentCompatRel = "romance";
  let currentRequestSeq = 0;
  let chatHistory = [];

  const $ = (id) => document.getElementById(id);

  function escapeHtml(val) {
    return String(val ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function isReducedMotion() {
    return (
      document.body.classList.contains("reduce-motion") ||
      Boolean($("reduceMotionToggle")?.checked)
    );
  }

  // 모든 콘텐츠 연출 타이밍 상수 (ANIMATION-TIMING-SPEC.md)
  const ANIM_TIMING = {
    // 타로 (1장 10~14초, 3장 12~16초)
    tarotCalmMs: 2500,
    tarotShuffleRounds: 3,
    tarotShuffleRoundMs: 1000,
    tarotSpreadStepMs: 120,
    tarotConfirmMs: 1000,
    tarotFlipStepMs: 1200,
    tarotFlipDurMs: 800,
    tarotInterpStepMs: 600,
    tarotSkipMinMs: 800,
    // 주역 (수동 6회 14초+, 자동 8초+, 시각점 2.5초+)
    ichingGuideMs: 2000,
    ichingCoinThrowMs: 1600,
    ichingLineRevealMs: 600,
    ichingAutoStepMs: 950,
    ichingCompleteMs: 1500,
    ichingInterpStepMs: 600,
    ichingTimeMinMs: 2500,
    // 사주 리포트 (최소 5초, 4단계 문구)
    sajuStageStepMs: 1250,
    sajuSectionStepMs: 300,
    // 궁합 (최소 4초)
    compatMinLoadMs: 1600,
    compatCountUpMs: 2000,
    compatOhStepMs: 250,
    compatSectionStepMs: 350,
    // 심리테스트 (마지막 답변 후 2.5초)
    psychAnalyzeMs: 2500,
    // 오늘·월운, 기문둔갑, 대육임, 택일 (최소 2.5초)
    otherMinLoadMs: 2500,
  };

  // JS 상수와 CSS 애니메이션 지속시간 동기화
  document.documentElement.style.setProperty("--anim-tarot-shuffle", `${ANIM_TIMING.tarotShuffleRoundMs}ms`);
  document.documentElement.style.setProperty("--anim-tarot-flip", `${ANIM_TIMING.tarotFlipDurMs}ms`);
  document.documentElement.style.setProperty("--anim-coin-spin", `${ANIM_TIMING.ichingCoinThrowMs}ms`);

  function createCancellableWait() {
    let activeResolve = null;
    let activeTimer = null;
    let skipped = false;
    return {
      get isSkipped() { return skipped; },
      wait(ms) {
        if (isReducedMotion() || skipped || ms <= 0) return Promise.resolve();
        return new Promise((resolve) => {
          activeResolve = resolve;
          activeTimer = setTimeout(() => {
            activeTimer = null;
            activeResolve = null;
            resolve();
          }, ms);
        });
      },
      skip() {
        skipped = true;
        if (activeTimer) { clearTimeout(activeTimer); activeTimer = null; }
        if (activeResolve) { const r = activeResolve; activeResolve = null; r(); }
      },
      reset() {
        skipped = false;
      },
    };
  }

  function animateCountUp(el, target, suffix = "점", durationMs = 650) {
    if (!el) return;
    const end = Number(target) || 0;
    if (isReducedMotion()) {
      el.textContent = `${end}${suffix}`;
      return;
    }
    const startTs = performance.now();
    const tick = (now) => {
      const p = Math.min(1, (now - startTs) / durationMs);
      const val = Math.round(end * (1 - Math.pow(1 - p, 3)));
      el.textContent = `${val}${suffix}`;
      if (p < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }

  if ($("reduceMotionToggle")) {
    $("reduceMotionToggle").addEventListener("change", (e) => {
      document.body.classList.toggle("reduce-motion", e.target.checked);
    });
  }

  function showToast(msg) {
    const t = $("toast");
    t.textContent = msg;
    t.classList.add("show");
    setTimeout(() => t.classList.remove("show"), 2200);
  }

  function normalizeOhClass(el) {
    if (!el) return "oh-미상";
    if (el === "金" || el === "金") return "oh-金";
    return `oh-${el}`;
  }

  function fmtDt(obj) {
    if (!obj || !obj.year) return "-";
    const p2 = (n) => String(n ?? 0).padStart(2, "0");
    return `${obj.year}-${p2(obj.month)}-${p2(obj.day)} ${p2(obj.hour)}:${p2(obj.minute)}`;
  }

  function fmtBranch(hj) {
    if (!hj) return "-";
    return BRANCH_KR[hj] ? `${hj}(${BRANCH_KR[hj]})` : hj;
  }

  // -------------------------------------------------------------------------
  // Main Nav Tabs
  // -------------------------------------------------------------------------
  $("mainNav").addEventListener("click", (e) => {
    const btn = e.target.closest(".main-nav-btn");
    if (!btn) return;
    const panelId = btn.dataset.panel;
    $("mainNav").querySelectorAll(".main-nav-btn").forEach((b) => b.classList.toggle("active", b === btn));
    ["panelPersonal", "panelTimeline", "panelDivination", "panelPsych", "panelTools"].forEach((id) => {
      if ($(id)) $(id).classList.toggle("hidden", id !== panelId);
    });
    if (panelId === "panelPsych" && !psychTestsCache) {
      loadPsychTests();
    }
    window.scrollTo({ top: 0, behavior: "smooth" });
  });

  // 점술 허브 서브 탭 (타로 · 주역 · 기문 · 육임)
  if ($("divSubNav")) {
    $("divSubNav").addEventListener("click", (e) => {
      const btn = e.target.closest(".sub-pill-btn");
      if (!btn) return;
      const subId = btn.dataset.sub;
      $("divSubNav").querySelectorAll(".sub-pill-btn").forEach((b) => b.classList.toggle("active", b === btn));
      ["divTarot", "divIching", "divQimen", "divLiuren"].forEach((id) => {
        if ($(id)) $(id).classList.toggle("hidden", id !== subId);
      });
    });
  }

  // 궁합·택일 서브 탭
  if ($("toolsSubNav")) {
    $("toolsSubNav").addEventListener("click", (e) => {
      const btn = e.target.closest(".sub-pill-btn");
      if (!btn) return;
      const toolId = btn.dataset.tool;
      $("toolsSubNav").querySelectorAll(".sub-pill-btn").forEach((b) => b.classList.toggle("active", b === btn));
      ["panelCompat", "panelAuspicious"].forEach((id) => {
        if ($(id)) $(id).classList.toggle("hidden", id !== toolId);
      });
    });
  }

  // Engine Mode Toggle (로컬 DB 정밀 풀이 vs Gemini AI)
  $("engineToggle").addEventListener("click", (e) => {
    const btn = e.target.closest(".tone-btn");
    if (!btn) return;
    currentEngineMode = btn.dataset.engine;
    $("engineToggle").querySelectorAll(".tone-btn").forEach((b) => b.classList.toggle("active", b === btn));
    if (currentManseryeokData) {
      const seq = ++currentRequestSeq;
      runInterpretation(currentManseryeokData, seq);
    }
  });

  // Tone Toggle (쉬운 현대어 vs 정통 명리 전문가)
  $("toneToggle").addEventListener("click", (e) => {
    const btn = e.target.closest(".tone-btn");
    if (!btn) return;
    currentTone = btn.dataset.tone;
    $("toneToggle").querySelectorAll(".tone-btn").forEach((b) => b.classList.toggle("active", b === btn));
    if (currentManseryeokData) {
      const seq = ++currentRequestSeq;
      runInterpretation(currentManseryeokData, seq);
    }
  });

  // Compat Relation Toggle
  $("compatTypeToggle").addEventListener("click", (e) => {
    const btn = e.target.closest(".tone-btn");
    if (!btn) return;
    currentCompatRel = btn.dataset.rel;
    $("compatTypeToggle").querySelectorAll(".tone-btn").forEach((b) => b.classList.toggle("active", b === btn));
  });

  $("unknownTime").addEventListener("change", () => {
    const dis = $("unknownTime").checked;
    $("hour").disabled = dis;
    $("minute").disabled = dis;
  });

  // -------------------------------------------------------------------------
  // Multi-Profile Vault (localStorage)
  // -------------------------------------------------------------------------
  function loadProfiles() {
    try {
      return JSON.parse(localStorage.getItem(PROFILE_STORAGE_KEY) || "[]");
    } catch {
      return [];
    }
  }

  function saveProfiles(list) {
    localStorage.setItem(PROFILE_STORAGE_KEY, JSON.stringify(list));
    renderProfiles();
  }

  function getPersonalFormPayload() {
    const unk = $("unknownTime").checked;
    return {
      name: $("name").value.trim(),
      gender: $("gender").value,
      calendar_type: $("calendarType").value,
      year: Number($("year").value),
      month: Number($("month").value),
      day: Number($("day").value),
      hour: unk ? null : Number($("hour").value),
      minute: unk ? null : Number($("minute").value),
      unknown_time: unk,
      birth_city: unk ? "" : ($("birthCity")?.value.trim() || ""),
      use_yajasi: $("useYajasi") ? $("useYajasi").checked : true,
      apply_eot: $("applyEot") ? $("applyEot").checked : false,
    };
  }

  function applyProfileToPersonal(p) {
    $("name").value = p.name || "";
    $("gender").value = p.gender || "남";
    $("calendarType").value = p.calendar_type || "solar";
    $("year").value = p.year;
    $("month").value = p.month;
    $("day").value = p.day;
    $("unknownTime").checked = !!p.unknown_time;
    $("hour").disabled = !!p.unknown_time;
    $("minute").disabled = !!p.unknown_time;
    if ($("birthCity")) $("birthCity").value = p.birth_city || "";
    if ($("useYajasi")) $("useYajasi").checked = p.use_yajasi !== false;
    if ($("applyEot")) $("applyEot").checked = !!p.apply_eot;
    if (!p.unknown_time) {
      $("hour").value = p.hour ?? 12;
      $("minute").value = p.minute ?? 0;
    }
    showToast(`'${p.name || p.year + "년생"}' 프로필을 불러왔습니다.`);
  }

  // 전국 162개 시군구 진태양시 자동완성 목록 로드
  fetch("/api/cities")
    .then((r) => (r.ok ? r.json() : null))
    .then((d) => {
      const dl = $("koreaCityList");
      if (!dl || !d?.cities) return;
      dl.innerHTML = d.cities
        .map((c) => `<option value="${c.name}">${c.name} (동경 ${c.longitude.toFixed(1)}°, ${c.offset_min >= 0 ? "+" : ""}${c.offset_min}분)</option>`)
        .join("");
    })
    .catch(() => {});

  function applyProfileToCompat(prefix, p) {
    $(`${prefix}Name`).value = p.name || "";
    $(`${prefix}Gender`).value = p.gender || "남";
    $(`${prefix}Cal`).value = p.calendar_type || "solar";
    $(`${prefix}Year`).value = p.year;
    $(`${prefix}Month`).value = p.month;
    $(`${prefix}Day`).value = p.day;
    $(`${prefix}Hour`).value = p.hour ?? 12;
    $(`${prefix}Min`).value = p.minute ?? 0;
    showToast(`궁합 ${prefix.toUpperCase()}에 '${p.name || p.year + "년생"}' 적용됨`);
  }

  function renderProfiles() {
    const list = loadProfiles();
    const wrap = $("profileList");
    if (!list.length) {
      wrap.innerHTML = `<span style="color:var(--muted); font-size:0.8rem;">저장된 프로필이 없습니다. (가족·지인·동료 사주를 저장해 원클릭 조회/궁합 가능)</span>`;
      return;
    }
    wrap.innerHTML = list.map((p, idx) => `
      <span class="profile-chip">
        <span>${escapeHtml(p.name || "무명")} (${escapeHtml(p.year)}.${escapeHtml(p.month)}.${escapeHtml(p.day)} ${escapeHtml(p.gender)})</span>
        <button type="button" data-act="load" data-idx="${idx}" title="개인 조회에 불러오기">불러오기</button>
        <button type="button" data-act="toA" data-idx="${idx}" title="궁합 A에 넣기">A</button>
        <button type="button" data-act="toB" data-idx="${idx}" title="궁합 B에 넣기">B</button>
        <button type="button" class="del-btn" data-act="del" data-idx="${idx}" title="삭제">×</button>
      </span>
    `).join("");
  }

  $("btnSaveProfile").addEventListener("click", () => {
    const p = getPersonalFormPayload();
    if (!p.name) p.name = `${p.year}년생`;
    const list = loadProfiles();
    list.unshift(p);
    saveProfiles(list.slice(0, 12));
    showToast(`'${p.name}' 프로필이 보관함에 저장되었습니다.`);
  });

  $("profileList").addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-act]");
    if (!btn) return;
    const idx = Number(btn.dataset.idx);
    const list = loadProfiles();
    const item = list[idx];
    if (!item) return;
    if (btn.dataset.act === "load") applyProfileToPersonal(item);
    else if (btn.dataset.act === "toA") applyProfileToCompat("a", item);
    else if (btn.dataset.act === "toB") applyProfileToCompat("b", item);
    else if (btn.dataset.act === "del") {
      list.splice(idx, 1);
      saveProfiles(list);
    }
  });

  $("btnFillAFromPersonal").addEventListener("click", () => {
    applyProfileToCompat("a", getPersonalFormPayload());
  });

  // -------------------------------------------------------------------------
  // Stage 1: Traditional Manseryeok Rendering
  // -------------------------------------------------------------------------
  function renderManseryeok(data, elapsedMs) {
    $("manseryeokSection").classList.remove("hidden");
    $("elapsedBadge").textContent = `계산 ${elapsedMs}ms`;

    const inp = data.input;
    const sol = inp.solar;
    const lun = inp.lunar;
    const timeText = inp.unknown_time
      ? "시간 모름"
      : `${String(sol.hour).padStart(2, "0")}:${String(sol.minute).padStart(2, "0")}`;
    const tgLabel = data.tonggeun_summary?.label || "";
    const tcLabel = data.tuchul_summary?.label || "";
    const gkLabel = data.gyeokguk_summary?.label || "";
    const ssLabel = data.sipsung_profile?.label || "";
    const constLabel = data.constitution_summary?.label || "";
    const luckHealthNotes = data.constitution_summary?.luck_health_notes || [];
    const extGilsin = data.extended_shinsal?.gilsin_labels || [];
    const extSpecial = data.extended_shinsal?.special_labels || [];
    const genderYukchin = (data.sipsung_profile?.gender_yukchin || []).map(
      (g) => `${g.role}: ${g.sipsung}${g.present ? "" : "(무)"}`
    );
    const cgMatches = (data.cheongan_hap_summary?.matches || []).map((m) => m.label);
    const shMatches = (data.samhap_summary?.matches || []).map((m) => m.label);
    const amMatches = (data.amhap_summary?.matches || []).map((m) => m.label);
    const spMatches = (data.special_adjacency_summary?.matches || []).map((m) => m.label);
    const hcpMatches = (data.hap_chung_pa_hyung_hae_summary?.matches || []).map((m) => m.label);
    const tc = data.time_correction || {};
    const dstBanner = tc.is_dst
      ? `<div style="width:100%; padding:9px 12px; border-radius:9px; background:#e8f5e9; border:1px solid #a5d6a7; color:#1b5e20; font-weight:700;">
          ⏱ 서머타임 자동 보정(-1시간) 적용됨 [${tc.dst_period || "서머타임"}] · 입력 ${fmtDt(tc.original_solar)} → 보정 표준시 ${fmtDt(tc.adjusted_solar)}
        </div>`
      : "";
    const utc830Banner = tc.is_utc830
      ? `<div style="width:100%; padding:8px 12px; border-radius:9px; background:#e8f0fe; border:1px solid #aecbfa; color:#174ea6; font-weight:600;">
          🧭 동경 127.5도 표준시 기간(1954.3.21~1961.8.9) 자동 감지: 30분 시차 보정 미적용(정시 경계 적용)
        </div>`
      : "";
    const yajasiBanner = tc.is_yajasi
      ? `<div style="width:100%; padding:8px 12px; border-radius:9px; background:#f4f1ff; border:1px solid #dcd3fa; color:#5236ab; font-weight:600;">
          🌙 야자시(夜子時) 적용됨: 자정(00:00) 이전 자시로 금일 일진 유지
        </div>`
      : "";

    $("infoStrip").innerHTML = `
      ${dstBanner}
      ${utc830Banner}
      ${yajasiBanner}
      <div><strong>성명/성별:</strong> ${inp.name || "미입력"} (${inp.gender})</div>
      <div><strong>양력:</strong> ${sol.year}-${String(sol.month).padStart(2, "0")}-${String(sol.day).padStart(2, "0")} ${timeText} (${inp.weekday})</div>
      <div><strong>음력:</strong> ${lun.year}-${String(lun.month).padStart(2, "0")}-${String(lun.day).padStart(2, "0")}${lun.is_leap_month ? " (윤달)" : ""} · ${lun.is_large_month ? "대월(30일)" : "소월(29일)"}</div>
      <div><strong>28수:</strong> ${inp.s28_day || "-"}</div>
      <div><strong>표준시 기준:</strong> ${tc.meridian || "동경 135도 (UTC+9:00)"}${tc.solar_term_offset_minutes ? " · 절입시 +30분 자연시 보정" : ""}</div>
      ${tgLabel ? `<div style="width:100%;"><strong>일간 통근·강약:</strong> <span class="badge" style="background:#e8f0fe;color:#174ea6;border-color:#aecbfa;">${tgLabel}</span></div>` : ""}
      ${tcLabel ? `<div style="width:100%;"><strong>월령 투출(격국 단서):</strong> <span class="badge" style="background:#f3e8fd;color:#6b21a8;border-color:#d8b4fe;">${tcLabel}</span>${gkLabel ? ` <span class="badge" style="background:#eef2ff;color:#3730a3;border-color:#a5b4fc;">자평진전: ${gkLabel}</span>` : ""}</div>` : ""}
      ${ssLabel ? `<div style="width:100%;"><strong>십성 분포·주도 십성:</strong> <span class="badge" style="background:#e0f2fe;color:#075985;border-color:#7dd3fc;">${ssLabel}</span></div>` : ""}
      ${constLabel ? `<div style="width:100%;"><strong>오행 오장 · 한열 체질:</strong> <span class="badge" style="background:#ecfdf5;color:#065f46;border-color:#6ee7b7;">${constLabel}</span>${luckHealthNotes.length ? ` <span class="badge" style="background:#f0fdfa;color:#115e59;border-color:#99f6e4;">${luckHealthNotes[0]}</span>` : ""}</div>` : ""}
      ${genderYukchin.length ? `<div style="width:100%;"><strong>성별 핵심 육친:</strong> ${genderYukchin.map((g) => `<span class="badge" style="background:#f8fafc;color:#334155;border-color:#cbd5e1;">${g}</span>`).join(" ")}</div>` : ""}
      ${cgMatches.length ? `<div style="width:100%;"><strong>원국 천간합:</strong> ${cgMatches.map((l) => `<span class="badge badge-citation">${l}</span>`).join(" ")}</div>` : ""}
      ${shMatches.length ? `<div style="width:100%;"><strong>원국 삼합·반합:</strong> ${shMatches.map((l) => `<span class="badge" style="background:#e8f5e9;color:#1b5e20;border-color:#a5d6a7;">${l}</span>`).join(" ")}</div>` : ""}
      ${amMatches.length ? `<div style="width:100%;"><strong>원국 암합(숨은 결합):</strong> ${amMatches.map((l) => `<span class="badge" style="background:#fff3e0;color:#8a4b08;border-color:#f6c88f;">${l}</span>`).join(" ")}</div>` : ""}
      ${spMatches.length ? `<div style="width:100%;"><strong>원국 특수배열(선전·상순·복음):</strong> ${spMatches.map((l) => `<span class="badge" style="background:#fce8e6;color:#b42318;border-color:#f5b7b1;">${l}</span>`).join(" ")}</div>` : ""}
      ${hcpMatches.length ? `<div style="width:100%;"><strong>원국 지지 합충파형해:</strong> ${hcpMatches.map((l) => `<span class="badge">${l}</span>`).join(" ")}</div>` : ""}
      ${extGilsin.length ? `<div style="width:100%;"><strong>길신(귀인·록):</strong> ${extGilsin.map((l) => `<span class="badge" style="background:#ecfdf5;color:#047857;border-color:#6ee7b7;">${l}</span>`).join(" ")}</div>` : ""}
      ${extSpecial.length ? `<div style="width:100%;"><strong>주요 신살(특수살):</strong> ${extSpecial.map((l) => `<span class="badge" style="background:#fff7ed;color:#9a3412;border-color:#fdba74;">${l}</span>`).join(" ")}</div>` : ""}
      ${inp.warning ? `<div style="width:100%; color:#b25900;"><strong>안내:</strong> ${inp.warning}</div>` : ""}
    `;

    const st = data.solar_terms || {};
    const lp = data.lunar_phases || {};
    $("astroGrid").innerHTML = `
      <div class="astro-box">
        <div class="astro-box-title">24절기 시각 (입기 · 중기 · 출기)</div>
        <div class="astro-row"><span>입기 (${st.ingi?.name || "-"})</span><span>${fmtDt(st.ingi)}</span></div>
        <div class="astro-row"><span>중기 (${st.mid?.name || "-"})</span><span>${fmtDt(st.mid)}</span></div>
        <div class="astro-row"><span>출기 (${st.outgi?.name || "-"})</span><span>${fmtDt(st.outgi)}</span></div>
      </div>
      <div class="astro-box">
        <div class="astro-box-title">태음 천문 일시 (합삭 · 망)</div>
        <div class="astro-row"><span>이번달 합삭</span><span>${fmtDt(lp.start_new_moon)}</span></div>
        <div class="astro-row"><span>이번달 망(보름)</span><span>${fmtDt(lp.full_moon)}</span></div>
        <div class="astro-row"><span>다음달 합삭</span><span>${fmtDt(lp.next_new_moon)}</span></div>
      </div>
    `;

    const order = ["hour", "day", "month", "year"];
    const ps = order.map((k) => data.pillars[k]);
    const hcpActive = data.hap_chung_pa_hyung_hae_summary?.active_by_pillar || {};
    const row = (label, cellsHtml) => `<tr><th>${label}</th>${cellsHtml.join("")}</tr>`;

    const ganSipsungRow = row("천간십성", ps.map((p, idx) =>
      idx === 1
        ? `<td><span class="sipsung-tag sipsung-ilgan">일간(나)</span></td>`
        : `<td><span class="sipsung-tag">${p.sipsung?.gan || "-"}</span></td>`
    ));
    const ganRow = row("천간", ps.map((p) => {
      const oh = p.oh?.gan?.element || "미상";
      const pol = p.oh?.gan?.polarity || "";
      return `<td><div class="oh-tile ${normalizeOhClass(oh)}"><span class="hanja">${p.gan}</span><span class="kr">${p.gan_kr} (${oh}${pol})</span></div></td>`;
    }));
    const jiRow = row("지지", ps.map((p) => {
      const oh = p.oh?.ji?.element || "미상";
      const pol = p.oh?.ji?.polarity || "";
      return `<td><div class="oh-tile ${normalizeOhClass(oh)}"><span class="hanja">${p.ji}</span><span class="kr">${p.ji_kr} (${oh}${pol})</span></div></td>`;
    }));
    const jiSipsungRow = row("지지십성", ps.map((p) => `<td><span class="sipsung-tag">${p.sipsung?.ji || "-"}</span></td>`));

    const jjgStageLabels = ["초", "중", "정"];
    const jijangganRow = row("지장간<br/><span style='font-weight:500;font-size:0.71rem;'>(월지 사령 강조)</span>", ps.map((p, colIdx) => {
      if (p.unknown) return `<td>-</td>`;
      const stems = p.jijanggan?.stems || [];
      const domIdx = p.jijanggan?.dominant_index;
      const isMonth = order[colIdx] === "month";
      const chips = stems.map((st, idx) => {
        if (!st || st === "-") return "";
        const meta = STEM_META[st] || { kr: "", oh: "미상" };
        const isSaryeong = isMonth && idx === domIdx;
        const stage = jjgStageLabels[idx] || "";
        return `<span class="jjg-chip ${normalizeOhClass(meta.oh)} ${isSaryeong ? "saryeong" : ""}" title="${stage}기${isSaryeong ? " (월령 사령)" : ""}"><span class="jjg-label">${stage}</span>${st}${meta.kr}${isSaryeong ? "★" : ""}</span>`;
      }).filter(Boolean);
      return `<td><div class="jjg-wrap">${chips.join("") || "-"}</div></td>`;
    }));

    const un12Row = row("12운성", ps.map((p) => `<td>${p.un12 || "-"}</td>`));
    const shinsalRow = row("12신살", ps.map((p) => {
      const byY = p.sinsal12?.by_year || "-";
      const byD = p.sinsal12?.by_day || "-";
      return (byY === "-" && byD === "-") ? `<td class="shinsal-cell">-</td>` : `<td class="shinsal-cell">년: ${byY}<br/>일: ${byD}</td>`;
    }));
    const relKeys = ["합", "충", "파", "형", "해"];
    const hcpRow = row("합충파형해", order.map((k) => {
      const flags = hcpActive[k] || {};
      return `<td><div class="hcp-chips">${relKeys.map((r) => `<span class="hcp-chip ${flags[r] ? `active-${r}` : ""}">${r}</span>`).join("")}</div></td>`;
    }));

    const palaceShortMap = {
      hour: { title: "자식·말년궁", sub: "시(편인)·지(상관)" },
      day: { title: "본인·배우자궁", sub: "일(주체)·지(배우자)" },
      month: { title: "부모·직업궁", sub: "월(식신)·지(정관)" },
      year: { title: "조상·사회궁", sub: "년(편재)·지(정인)" },
    };
    const palaceRow = row("육친궁<br/><span style='font-weight:500;font-size:0.71rem;'>(17장 궁성)</span>", order.map((k) => {
      const pm = palaceShortMap[k] || { title: "-", sub: "" };
      return `<td style="font-size:0.76rem;line-height:1.3;"><strong>${pm.title}</strong><br/><span style="color:#64748b;font-size:0.69rem;">${pm.sub}</span></td>`;
    }));

    $("pillarsBody").innerHTML = palaceRow + ganSipsungRow + ganRow + jiRow + jiSipsungRow + jijangganRow + un12Row + shinsalRow + hcpRow;

    const ex = data.extra || {};
    const gongmangStr = (ex.gongmang || []).map(fmtBranch).join(", ") || "-";
    const mgStr = ex.muyng_goong ? `${ex.muyng_goong}${ex.muyng_goong_kr ? `(${ex.muyng_goong_kr})` : ""}` : "-";
    const twStr = ex.taewon ? `${ex.taewon}${ex.taewon_kr ? `(${ex.taewon_kr})` : ""}` : "-";
    $("extraBar").innerHTML = `
      <div class="extra-item"><span>공망 (空亡)</span><strong>${gongmangStr}</strong></div>
      <div class="extra-item"><span>양인 (羊刃)</span><strong>${fmtBranch(ex.yangin)}</strong></div>
      <div class="extra-item"><span>원진 (怨嗔)</span><strong>${fmtBranch(ex.wonjin)}</strong></div>
      <div class="extra-item"><span>명궁 (命宮)</span><strong>${mgStr}</strong></div>
      <div class="extra-item"><span>태원 (胎元)</span><strong>${twStr}</strong></div>
    `;

    const ohSummary = data.oh_summary || {};
    const ohDefs = [
      { key: "木", label: "목 (木)", fill: "fill-木" },
      { key: "火", label: "화 (火)", fill: "fill-火" },
      { key: "土", label: "토 (土)", fill: "fill-土" },
      { key: "金", label: "금 (金)", fill: "fill-金" },
      { key: "水", label: "수 (水)", fill: "fill-水" },
    ];
    const totalOh = ohDefs.reduce((acc, d) => acc + (ohSummary[d.key] || 0), 0) || 8;
    $("ohengBars").innerHTML = ohDefs.map((d) => {
      const cnt = ohSummary[d.key] || 0;
      const pct = Math.round((cnt / totalOh) * 100);
      return `<div class="oheng-bar-item"><div class="oheng-bar-head"><span>${d.label}</span><span>${cnt}개 (${pct}%)</span></div><div class="oheng-track"><div class="oheng-fill ${d.fill}" style="width:${pct}%"></div></div></div>`;
    }).join("");

    const daeun = data.daeun || {};
    const initP = daeun.initial_pillar ? ` · 초운(월주 ${daeun.initial_pillar.ganji} ${daeun.initial_pillar.age_range}세)` : "";
    $("daeunSummaryBadge").textContent = `${daeun.direction || ""} · 대운수 ${daeun.start_age ?? "-"} (입절 ${daeun.diff_days ?? "-"}일)${initP}`;
    const daeunPillars = (daeun.pillars || []).slice(0, 8);
    $("daeunStrip").innerHTML = daeunPillars.map((item) => `
      <div class="daeun-card">
        <div class="daeun-age">${item.age_range}세</div>
        <div class="daeun-mini-pair">
          <div class="daeun-mini-tile ${normalizeOhClass(item.oh?.gan?.element)}">${item.gan}</div>
          <div class="daeun-mini-tile ${normalizeOhClass(item.oh?.ji?.element)}">${item.ji}</div>
        </div>
        <div class="daeun-meta"><strong>${item.gan_kr || ""}${item.ji_kr || ""}</strong><br/>${item.sipsung || "초운"} · ${item.un12 || "-"}<br/><span style="font-size:0.7rem;">${item.sinsal12 || ""}</span></div>
      </div>
    `).join("");

    const saeun = data.saeun_80;
    if (saeun && saeun.columns && saeun.columns.length) {
      const thisYear = new Date().getFullYear();
      const saeunByYear = {};
      const headerCols = daeunPillars.map((d) => `<th>${d.age_range}세<br/>(${d.ganji})</th>`).join("");
      const bodyRows = saeun.age_digits.map((digit, rowIdx) => {
        const cells = saeun.columns.map((col) => {
          const it = col[rowIdx];
          if (!it) return `<td>-</td>`;
          saeunByYear[it.solar_year] = it;
          const isHighRisk = it.detail?.risk_level === "중대 위기 경보";
          const cls = ["saeun-cell", it.is_before_birth ? "before-birth" : "", it.solar_year === thisYear ? "current-year" : "", isHighRisk ? "risk-high" : ""].filter(Boolean).join(" ");
          const s12Short = (it.sinsal12_day || it.sinsal12_year || "-").replace("살", "");
          return `<td class="${cls}" data-saeun-year="${it.solar_year}">
            <div class="saeun-yr">${it.solar_year} (${it.korean_age}세)${isHighRisk ? `<span class="saeun-risk-dot" title="중대 위기 경보">⚠</span>` : ""}</div>
            <div class="saeun-gj">${it.ganji}</div>
            <div class="saeun-ss">${it.sipsung} / ${it.sipsung_ji || "-"}</div>
            <div class="saeun-sub">${it.un12 || "-"} · ${s12Short}</div>
          </td>`;
        }).join("");
        return `<tr><th>${digit}</th>${cells}</tr>`;
      }).join("");
      $("saeunWrap").innerHTML = `<table class="saeun-table"><thead><tr><th>나이</th>${headerCols}</tr></thead><tbody>${bodyRows}</tbody></table>`;

      const renderSaeunDetail = (yr) => {
        const it = saeunByYear[yr];
        const panel = $("saeunDetailPanel");
        if (!it || !it.detail || !panel) return;
        const d = it.detail;
        $("saeunWrap").querySelectorAll(".saeun-cell").forEach((td) => {
          td.classList.toggle("selected-year", Number(td.dataset.saeunYear) === Number(yr));
        });
        const interTags = [...(d.cheongan_hap || []), ...(d.samhap || []), ...(d.banghap || []), ...(d.amhap || []), ...(d.hcp || [])];
        const riskLvl = d.risk_level || "안정·순조";
        const riskBg = riskLvl === "중대 위기 경보" ? "background:#fee2e2;color:#b42318;border-color:#fca5a5;" : (riskLvl === "주의·점검 시기" ? "background:#fef3c7;color:#92400e;border-color:#fcd34d;" : "background:#ecfdf5;color:#047857;border-color:#6ee7b7;");
        const crisisTags = [...(d.double_events || []), ...(d.crisis_signals || [])];
        panel.classList.remove("hidden");
        panel.innerHTML = `
          <div class="saeun-detail-head">
            <div>
              <strong style="font-size:0.96rem; color:var(--primary);">${it.solar_year}년 (${it.korean_age}세) 세운 ${it.ganji}(${it.ganji_kr}) 상세 분석</strong>
              <span class="badge" style="margin-left:8px; ${riskBg}">${riskLvl} (${d.risk_score ?? 0}점)</span>
            </div>
            <div class="badge-list">
              <span class="badge">천간 ${it.sipsung}</span>
              <span class="badge">지지 ${it.sipsung_ji || "-"}</span>
              <span class="badge">12운성: ${d.un12 || "-"}</span>
              <span class="badge">12신살(년/일): ${d.sinsal12_year || "-"} / ${d.sinsal12_day || "-"}</span>
            </div>
          </div>
          ${d.risk_summary ? `<div style="margin-bottom:10px; font-size:0.82rem; color:${riskLvl === "중대 위기 경보" ? "#b42318" : "#334155"}; font-weight:600;">${d.risk_summary}</div>` : ""}
          <div class="saeun-detail-grid">
            <div class="saeun-detail-box">
              <h4>합 · 충 · 형 · 파 · 해 (원국 대조)</h4>
              <div class="badge-list">
                ${interTags.length ? interTags.map((t) => `<span class="badge">${t}</span>`).join("") : `<span class="saeun-ok">특이 합·충·형·파·해 없음</span>`}
              </div>
              ${crisisTags.length ? `<div style="margin-top:8px;"><strong style="font-size:0.75rem; color:#b42318;">대운·세운 중첩 &amp; 위기 시그널:</strong><div class="badge-list" style="margin-top:3px;">${crisisTags.map((c) => `<span class="badge" style="background:#fee2e2;color:#b42318;border-color:#fca5a5;">${c}</span>`).join("")}</div></div>` : ""}
            </div>
            <div class="saeun-detail-box">
              <h4>세운 특수신살 (길신 · 흉살)</h4>
              <div style="margin-bottom:6px;">
                <strong style="font-size:0.75rem; color:#047857;">길신(귀인·록):</strong>
                <div class="badge-list" style="margin-top:3px;">
                  ${(d.gilsin || []).length ? d.gilsin.map((g) => `<span class="badge" style="background:#ecfdf5;color:#047857;border-color:#6ee7b7;">${g}</span>`).join("") : `<span class="saeun-ok">해당 없음</span>`}
                </div>
              </div>
              <div>
                <strong style="font-size:0.75rem; color:#9a3412;">특수살(변동·흉살):</strong>
                <div class="badge-list" style="margin-top:3px;">
                  ${(d.special_sal || []).length ? d.special_sal.map((s) => `<span class="badge" style="background:#fff7ed;color:#9a3412;border-color:#fdba74;">${s}</span>`).join("") : `<span class="saeun-ok">해당 없음</span>`}
                </div>
              </div>
            </div>
            <div class="saeun-detail-box">
              <h4>공망 · 양인 · 원진 · 명궁 · 태원 해당 여부</h4>
              <div class="saeun-kv"><span>공망 (空亡)</span><span class="${d.is_gongmang ? "saeun-hit" : "saeun-ok"}">${d.gongmang}</span></div>
              <div class="saeun-kv"><span>양인 (羊刃)</span><span class="${d.is_yangin ? "saeun-hit" : "saeun-ok"}">${d.yangin}</span></div>
              <div class="saeun-kv"><span>원진 (怨嗔)</span><span class="${d.is_wonjin ? "saeun-hit" : "saeun-ok"}">${d.wonjin}</span></div>
              <div class="saeun-kv"><span>명궁 (${d.myunggung_gj})</span><span class="${d.myunggung !== "해당 없음" ? "saeun-hit" : "saeun-ok"}">${d.myunggung}</span></div>
              <div class="saeun-kv"><span>태원 (${d.taewon_gj})</span><span class="${d.taewon !== "해당 없음" ? "saeun-hit" : "saeun-ok"}">${d.taewon}</span></div>
            </div>
          </div>
        `;
      };

      // 올해·내년 2년 먼저 보기 요약 카드
      const previewEl = $("saeunTwoYearPreview");
      if (previewEl) {
        const twoYears = [saeunByYear[thisYear], saeunByYear[thisYear + 1]].filter(Boolean);
        previewEl.innerHTML = twoYears.map((it, i) => {
          const d = it.detail || {};
          const rl = d.risk_level || "안정·순조";
          const isHigh = rl === "중대 위기 경보";
          return `
            <div class="saeun-mini-card" data-saeun-year="${it.solar_year}">
              <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;">
                <strong style="color:var(--primary); font-size:0.92rem;">${i === 0 ? "올해" : "내년"} · ${it.solar_year}년 (${it.korean_age}세)</strong>
                <span class="badge" style="${isHigh ? "background:#fee2e2;color:#b42318;border-color:#fca5a5;" : ""}">${isHigh ? "⚠ " : ""}${rl}</span>
              </div>
              <div style="font-size:0.84rem; color:#1e293b; font-weight:600;">${it.ganji}(${it.ganji_kr})년 · ${it.sipsung} / ${it.sipsung_ji || "-"} · ${it.un12 || "-"}</div>
              <div style="font-size:0.78rem; color:#475569; margin-top:4px;">${d.risk_summary || "눌러서 상세 분석을 확인하세요."}</div>
            </div>
          `;
        }).join("");
        previewEl.onclick = (ev) => {
          const card = ev.target.closest(".saeun-mini-card[data-saeun-year]");
          if (card) renderSaeunDetail(Number(card.dataset.saeunYear));
        };
      }

      $("saeunWrap").onclick = (ev) => {
        const td = ev.target.closest(".saeun-cell[data-saeun-year]");
        if (td) renderSaeunDetail(Number(td.dataset.saeunYear));
      };
      const defaultYr = saeunByYear[thisYear] ? thisYear : Number(Object.keys(saeunByYear)[0]);
      if (defaultYr) renderSaeunDetail(defaultYr);
    }

    $("btnCopyJson").disabled = false;
    $("btnReinterpret").disabled = false;
    $("btnPrint").disabled = false;
    $("chatCard").classList.remove("hidden");
    $("timelineEmpty").classList.add("hidden");
    $("timelineContent").classList.remove("hidden");
    $("auspEmpty").classList.add("hidden");
    $("auspContent").classList.remove("hidden");
  }

  // -------------------------------------------------------------------------
  // Stage 2: 10-Section Interpretation + Power Modes + Citations
  // -------------------------------------------------------------------------
  function renderSectionsByGroup(group) {
    $("tabBar").querySelectorAll(".tab-btn").forEach((btn) => btn.classList.toggle("active", btn.dataset.group === group));
    const list = group === "all" ? currentSections : currentSections.filter((s) => s.group === group);
    $("interpretGrid").innerHTML = list.map((sec, idx) => {
      const showBasis = currentTone === "expert"
        ? (sec.basis || [])
        : (sec.plain_basis || []);
      const healthDisclaimer = sec.id === "health"
        ? `<div class="health-disclaimer">※ 건강 관련 내용은 참고용이며, 불편한 증상이 있으면 반드시 전문가와 상담하세요.</div>`
        : "";
      const curStageBadge = sec.is_current_stage
        ? `<span class="badge" style="background:#dbeafe; color:#1d4ed8; border-color:#93c5fd;">지금 이 시기</span>`
        : "";
      return `
      <article class="interpret-section anim-fade-up ${group === "all" && idx === 0 ? "full-span" : ""}" style="animation-delay:${isReducedMotion() ? 0 : idx * ANIM_TIMING.sajuSectionStepMs}ms;">
        <div class="section-head"><span>${escapeHtml(sec.number || "")}</span><span>${escapeHtml(sec.title)}</span>${curStageBadge}</div>
        ${sec.headline ? `<div class="section-headline">${escapeHtml(sec.headline)}</div>` : ""}
        ${showBasis.length ? `<div class="badge-list">${showBasis.map((b) => `<span class="badge badge-citation">${escapeHtml(b)}</span>`).join("")}</div>` : ""}
        <p class="section-content">${escapeHtml(sec.content || "")}</p>
        ${sec.highlights && sec.highlights.length ? `<ul class="section-highlights">${sec.highlights.map((h) => `<li>${escapeHtml(h)}</li>`).join("")}</ul>` : ""}
        ${sec.action_tip ? `<div class="action-tip-box"><strong>${sec.is_past_stage ? "이 시기의 패턴:" : "실천 팁:"}</strong> ${escapeHtml(sec.action_tip)}</div>` : ""}
        ${healthDisclaimer}
      </article>
      `;
    }).join("");
  }

  $("tabBar").addEventListener("click", (e) => {
    const btn = e.target.closest(".tab-btn");
    if (btn) renderSectionsByGroup(btn.dataset.group);
  });

  async function runInterpretation(sajuData, seq) {
    $("interpretSection").classList.remove("hidden");
    $("interpretLoading").classList.remove("hidden");
    $("interpretNotice").classList.add("hidden");
    $("personaHero").classList.add("hidden");
    $("powerModes").classList.add("hidden");
    $("scoreGrid").classList.add("hidden");
    $("luckyGrid").classList.add("hidden");
    $("tabBar").classList.add("hidden");
    $("interpretGrid").innerHTML = "";
    if ($("matchedCardBadges")) $("matchedCardBadges").innerHTML = "";
    $("interpretModelBadge").textContent = currentTone === "expert" ? "정통 명리 전문가 모드 생성 중..." : "10대 심층 리포트 생성 중...";
    $("btnReinterpret").disabled = true;

    try {
      const loadFlow = createCancellableWait();
      if ($("btnSkipInterpretLoading")) {
        $("btnSkipInterpretLoading").onclick = () => loadFlow.skip();
      }
      const fetchPromise = fetch("/api/interpret", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ saju_data: sajuData, tone: currentTone, engine_mode: currentEngineMode }),
      }).then(async (res) => {
        if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail || "풀이 생성 실패");
        return res.json();
      });

      // 사주 리포트 4단계 로딩 연출 (최소 5초 보장 · 건너뛰기/애니메이션 끄기 지원)
      const sajuStages = [
        { title: "만세력을 계산하고 있어요...", sub: "생년월일시와 절기·진태양시 기준 원국을 세우는 중입니다.", pct: 25 },
        { title: "오행과 십성을 살피고 있어요...", sub: "목·화·토·금·수 균형과 타고난 성향·강점을 읽는 중입니다.", pct: 52 },
        { title: "대운과 올해 세운의 흐름을 읽고 있어요...", sub: "초년·중년·말년 흐름과 올해의 핵심 변곡점을 짚는 중입니다.", pct: 78 },
        { title: "맞춤 심층 풀이를 정리하고 있어요...", sub: "명리 원서 18권과 실제 상담 사례를 바탕으로 문장을 다듬고 있습니다.", pct: 96 },
      ];
      const stagedLoadingPromise = (async () => {
        for (const st of sajuStages) {
          if (seq !== currentRequestSeq) return;
          if ($("interpretLoadingTitle")) $("interpretLoadingTitle").textContent = st.title;
          if ($("interpretLoadingSub")) $("interpretLoadingSub").textContent = st.sub;
          if ($("interpretLoadingBar")) $("interpretLoadingBar").style.width = `${st.pct}%`;
          await loadFlow.wait(ANIM_TIMING.sajuStageStepMs);
        }
      })();

      const [data] = await Promise.all([fetchPromise, stagedLoadingPromise]);
      if (seq !== currentRequestSeq) return;

      currentInterpretData = data;
      $("btnCopySummary").disabled = false;
      if ($("btnCopyAiPrompt")) $("btnCopyAiPrompt").disabled = false;
      $("interpretModelBadge").textContent = currentTone === "expert"
        ? "명리 원서 18권 · 전문가 용어 기준"
        : "명리 원서 18권 · 실제 상담 사례 기반";

      if (data.notice) {
        $("interpretNotice").textContent = data.notice;
        $("interpretNotice").classList.remove("hidden");
      }

      const psn = data.persona || {};
      const tm = data.timing || {};
      if (psn.title) {
        const timingLine = currentTone === "expert"
          ? [
              tm.current_daeun ? `현재 대운 ${tm.current_daeun.age_range}세 ${tm.current_daeun.ganji}(${tm.current_daeun.sipsung})` : "",
              tm.current_saeun ? `${tm.current_saeun.year}년 세운 ${tm.current_saeun.ganji}(${tm.current_saeun.sipsung})` : "",
            ].filter(Boolean).join(" · ")
          : [
              tm.current_daeun ? `현재 10년 흐름(${tm.current_daeun.age_range}세)` : "",
              tm.current_saeun ? `${tm.current_saeun.year}년 올해 흐름` : "",
            ].filter(Boolean).join(" · ");
        $("personaHero").className = "persona-hero";
        $("personaHero").innerHTML = `
          <div class="persona-eyebrow">한눈에 보는 내 사주 요약 ${timingLine ? `· ${timingLine}` : ""}</div>
          <h2 class="persona-title">${escapeHtml(psn.title)}</h2>
          ${psn.subtitle ? `<p class="persona-sub">${escapeHtml(psn.subtitle)}</p>` : ""}
        `;
      }

      // 고사양 vs 저사양 모드 매뉴얼
      const pm = data.power_modes || {};
      if (pm.high_spec || pm.low_spec) {
        $("powerModes").classList.remove("hidden");
        $("powerModes").innerHTML = `
          <div class="power-card high">
            <div class="power-head">⚡ ${escapeHtml(pm.high_spec?.title || "나의 고사양 모드")}</div>
            <div class="power-trigger">${escapeHtml(pm.high_spec?.trigger || "")}</div>
            <ul class="power-list">${(pm.high_spec?.traits || []).map((t) => `<li>${escapeHtml(t)}</li>`).join("")}</ul>
          </div>
          <div class="power-card low">
            <div class="power-head">🔋 ${escapeHtml(pm.low_spec?.title || "나의 저사양 모드")}</div>
            <div class="power-trigger">${escapeHtml(pm.low_spec?.trigger || "")}</div>
            <ul class="power-list">${(pm.low_spec?.traits || []).map((t) => `<li>${escapeHtml(t)}</li>`).join("")}</ul>
          </div>
        `;
      }

      const scores = data.scores || [];
      if (scores.length) {
        $("scoreGrid").classList.remove("hidden");
        $("scoreGrid").innerHTML = scores.map((sc, idx) => {
          const val = Math.max(0, Math.min(100, Number(sc.score) || 75));
          const boostHtml = sc.boost_tip ? `<div class="score-boost">보완 방법: ${escapeHtml(sc.boost_tip)}</div>` : "";
          return `<div class="score-card anim-fade-up" style="animation-delay:${isReducedMotion() ? 0 : idx * 70}ms;"><div class="score-head"><span class="score-label">${escapeHtml(sc.label)}</span><span class="score-val">${val}점</span></div><div class="score-bar"><div class="score-fill anim-bar-grow" style="width:${val}%; animation-delay:${isReducedMotion() ? 0 : idx * 70}ms;"></div></div><div class="score-comment">${escapeHtml(sc.comment || "")}</div>${boostHtml}</div>`;
        }).join("");
      }

      const lk = data.lucky_profile || {};
      if (lk.color || lk.space || lk.habit || lk.avoid) {
        $("luckyGrid").classList.remove("hidden");
        $("luckyGrid").innerHTML = `
          <div class="lucky-card"><div class="lucky-label">어울리는 컬러</div>${escapeHtml(lk.color || "-")}</div>
          <div class="lucky-card"><div class="lucky-label">운을 여는 공간·환경</div>${escapeHtml(lk.space || "-")}</div>
          <div class="lucky-card"><div class="lucky-label">추천 일상 습관</div>${escapeHtml(lk.habit || "-")}</div>
          <div class="lucky-card avoid"><div class="lucky-label">줄이면 좋은 습관</div>${escapeHtml(lk.avoid || "-")}</div>
        `;
      }

      const uniqueKeys = [...new Set((data.matched_cards || []).map((c) => c.target_key))];
      if ($("matchedCardBadges")) {
        $("matchedCardBadges").innerHTML = uniqueKeys.map((k) => `<span class="badge">${escapeHtml(k)}</span>`).join("");
      }

      currentSections = data.sections || [];
      $("tabBar").classList.remove("hidden");
      const initGroup = pendingThemeGroup || "all";
      pendingThemeGroup = null;
      renderSectionsByGroup(initGroup);

      const closing = data.closing_summary;
      const closingEl = $("reportClosingBox");
      if (closingEl && closing && (closing.paragraph || (closing.tips && closing.tips.length))) {
        closingEl.classList.remove("hidden");
        closingEl.innerHTML = `
          <h3>${escapeHtml(closing.title || "마무리 · 올해 꼭 챙겨야 할 핵심 조언 3가지")}</h3>
          ${closing.paragraph ? `<p>${escapeHtml(closing.paragraph)}</p>` : ""}
          ${closing.tips && closing.tips.length ? `<ul>${closing.tips.map((t) => `<li>${escapeHtml(t)}</li>`).join("")}</ul>` : ""}
        `;
      } else if (closingEl) {
        closingEl.classList.add("hidden");
      }
      if ($("reportCrossSellBox")) $("reportCrossSellBox").classList.remove("hidden");
      if (initGroup !== "all") {
        $("tabBar").scrollIntoView({ behavior: isReducedMotion() ? "auto" : "smooth", block: "start" });
      }
    } catch (err) {
      if (seq !== currentRequestSeq) return;
      $("interpretModelBadge").textContent = "오류";
      $("interpretNotice").textContent = `심층 풀이 생성 중 오류: ${err.message}`;
      $("interpretNotice").classList.remove("hidden");
    } finally {
      if (seq === currentRequestSeq) {
        $("interpretLoading").classList.add("hidden");
        $("btnReinterpret").disabled = false;
      }
    }
  }

  // -------------------------------------------------------------------------
  // Today + Period Fortunes (일운/주간운/달운) + Fortune Calendar + 12-Month Chart
  // -------------------------------------------------------------------------
  let currentPeriodData = null;
  let currentDaeunDetails = [];
  let currentSelectedDaeunIdx = 0;
  let currentSelectedYear = new Date().getFullYear();
  let currentActivePeriod = "daily";
  let currentFourLayersHtml = "";
  let currentCalYear = new Date().getFullYear();
  let currentCalMonth = new Date().getMonth() + 1;
  let currentSelectedCalDate = "";

  function renderPeriodSubControls() {
    const ctrl = $("periodSubControls");
    if (!ctrl) return;
    if (currentActivePeriod === "yearly") {
      ctrl.classList.remove("hidden");
      const baseY = currentSelectedYear || new Date().getFullYear();
      const quickYears = [baseY - 1, baseY, baseY + 1, baseY + 2, baseY + 3];
      ctrl.innerHTML = `
        <div style="display:flex; align-items:center; gap:6px; flex-wrap:wrap; background:#f8fafc; border:1px solid #e2e8f0; border-radius:10px; padding:8px 10px;">
          <span style="font-size:0.8rem; font-weight:700; color:#475569;">연도 선택:</span>
          <button type="button" id="btnYearPrev" class="btn btn-sm">◀</button>
          <input id="yearlyPickInput" type="number" min="1950" max="2100" value="${baseY}" style="width:82px; height:32px; padding:0 8px; border:1px solid var(--border); border-radius:7px; font-weight:700;" />
          <button type="button" id="btnYearNext" class="btn btn-sm">▶</button>
          <button type="button" id="btnYearLoad" class="btn btn-primary btn-sm">조회</button>
          ${quickYears.map((y) => `<button type="button" class="btn btn-sm quick-year-btn ${y === baseY ? "active" : ""}" data-year="${y}" style="${y === baseY ? "background:#dbeafe; border-color:#2563eb; color:#1d4ed8;" : ""}">${y}년</button>`).join("")}
        </div>
      `;
      const loadYr = async (yVal) => {
        if (!currentManseryeokData) return;
        const yr = Math.max(1950, Math.min(2100, Number(yVal) || new Date().getFullYear()));
        currentSelectedYear = yr;
        try {
          const res = await fetch("/api/yearly-fortune", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ saju_data: currentManseryeokData, year: yr }),
          });
          if (!res.ok) return;
          if (!currentPeriodData) currentPeriodData = {};
          currentPeriodData.yearly = await res.json();
          renderActivePeriodFortune();
        } catch (err) {
          showToast(`년운 조회 오류: ${err.message}`);
        }
      };
      if ($("btnYearPrev")) $("btnYearPrev").addEventListener("click", () => loadYr(baseY - 1));
      if ($("btnYearNext")) $("btnYearNext").addEventListener("click", () => loadYr(baseY + 1));
      if ($("btnYearLoad")) $("btnYearLoad").addEventListener("click", () => loadYr($("yearlyPickInput")?.value));
      ctrl.querySelectorAll(".quick-year-btn").forEach((b) => b.addEventListener("click", () => loadYr(b.dataset.year)));
    } else if (currentActivePeriod === "daeun" && currentDaeunDetails.length) {
      ctrl.classList.remove("hidden");
      ctrl.innerHTML = `
        <div style="display:flex; gap:6px; flex-wrap:wrap; background:#f8fafc; border:1px solid #e2e8f0; border-radius:10px; padding:8px 10px;">
          ${currentDaeunDetails.map((d, idx) => `
            <button type="button" class="btn btn-sm daeun-pick-btn" data-didx="${idx}" style="${idx === currentSelectedDaeunIdx ? "background:#1d4ed8; color:#ffffff; border-color:#1d4ed8;" : (d.is_current ? "background:#eff6ff; color:#1d4ed8; border-color:#93c5fd;" : "")}">
              ${escapeHtml(d.age_range)}세 ${escapeHtml(d.ganji)}${d.is_current ? " ★현재" : ""}
            </button>
          `).join("")}
        </div>
      `;
      ctrl.querySelectorAll(".daeun-pick-btn").forEach((b) => {
        b.addEventListener("click", () => {
          currentSelectedDaeunIdx = Number(b.dataset.didx) || 0;
          renderActivePeriodFortune();
        });
      });
    } else {
      ctrl.classList.add("hidden");
      ctrl.innerHTML = "";
    }
  }

  function renderActivePeriodFortune() {
    if (!currentPeriodData || !$("todayFortuneBox")) return;
    renderPeriodSubControls();
    const item = currentActivePeriod === "daeun"
      ? (currentDaeunDetails[currentSelectedDaeunIdx] || currentDaeunDetails[0] || currentPeriodData.daily)
      : (currentPeriodData[currentActivePeriod] || currentPeriodData.daily);
    if (!item) return;

    const isDaily = currentActivePeriod === "daily";
    const isDaeun = currentActivePeriod === "daeun";
    const cats = item.category_details || [];
    const luckyNums = (item.lucky_numbers || []).join(", ");
    const colorHex = item.lucky_color_hex || "#334155";
    const diff = Number(item.score_diff ?? 0);
    const diffBadgeText = item.yesterday_compare || "";
    const auspTags = item.daily_auspicious_tags || [];
    const daeunHalfBadge = isDaeun
      ? `<div class="today-delta-pill">앞 5년(${escapeHtml(item.first_half_age_range || "")}세): ${Number(item.first_half_score || 0)}점 → 뒤 5년(${escapeHtml(item.second_half_age_range || "")}세): ${Number(item.second_half_score || 0)}점 · ${escapeHtml(item.trend_label || "")}</div>`
      : "";

    const headerEyebrow = isDaily
      ? `${escapeHtml(item.date)} · 선택일 일운`
      : escapeHtml(item.period_label || "기간별 운세");
    const headerTitle = isDaily
      ? `${escapeHtml(item.iljin?.ganji || "")}(${escapeHtml(item.iljin?.ganji_kr || "")})일 · ${escapeHtml(item.sipsung || "")}의 날`
      : escapeHtml(item.period_label || "기간별 운세");

    if (isDaily && item.iljin) {
      $("todayDateBadge").textContent = `${item.date} · 일진 ${item.iljin.ganji}(${item.iljin.ganji_kr}) · 100점 만점에 ${item.overall_score}점`;
    } else {
      $("todayDateBadge").textContent = `${item.period_label || ""} · 100점 만점에 ${item.overall_score}점`;
    }

    $("todayFortuneBox").innerHTML = `
      ${isDaily ? currentFourLayersHtml : ""}
      <div class="persona-hero anim-fade-up" style="padding:20px 22px; margin-bottom:14px;">
        <div class="today-hero-top">
          <div>
            <div class="persona-eyebrow">${headerEyebrow}</div>
            <div class="today-iljin-big">${headerTitle}</div>
          </div>
          <div style="text-align:right;">
            <div style="font-size:0.74rem; color:#c7d2fe; font-weight:700;">100점 만점 기준</div>
            <div class="today-score-big"><span id="todayScoreCount">0점</span></div>
          </div>
        </div>
        <div class="today-gauge-track">
          <div class="today-gauge-fill anim-bar-grow" style="width:${Number(item.overall_score || 0)}%;"></div>
        </div>
        ${isDaily && diffBadgeText ? `<div class="today-delta-pill">${diff > 0 ? "▲" : diff < 0 ? "▼" : "•"} ${escapeHtml(diffBadgeText)}</div>` : ""}
        ${daeunHalfBadge}
        <p class="persona-sub" style="margin-bottom:8px;">${escapeHtml(item.summary || "")}</p>
        ${auspTags.length ? `<div class="persona-keywords">${auspTags.map((t) => `<span class="persona-kw">📌 ${escapeHtml(t)}</span>`).join("")}</div>` : ""}
      </div>

      <div style="font-size:0.86rem; font-weight:800; color:#0f172a; margin-bottom:6px;">분야별 운세 차트 &amp; 짧은 풀이 (100점 만점)</div>
      <div class="period-cat-grid">
        ${cats.map((c, idx) => `
          <div class="period-cat-card anim-fade-up" style="animation-delay:${isReducedMotion() ? 0 : idx * 60}ms;">
            <div class="score-head">
              <span class="score-label">${escapeHtml(c.label)}</span>
              <span class="score-val">${escapeHtml(c.score_text || `100점 만점에 ${c.score}점`)}</span>
            </div>
            <div class="score-bar"><div class="score-fill anim-bar-grow" style="width:${Number(c.score)}%; animation-delay:${isReducedMotion() ? 0 : idx * 60}ms;"></div></div>
            <div class="period-cat-reading">${escapeHtml(c.reading || "")}</div>
          </div>
        `).join("")}
      </div>

      <div class="lucky-grid" style="margin-top:10px;">
        ${isDaily ? `
          <div class="lucky-card anim-fade-up">
            <div class="lucky-icon-head"><span class="lucky-icon-emoji">⏰</span><span>오늘의 길시 (추천 시간)</span></div>
            <div style="font-weight:700; color:#0f172a;">${escapeHtml(item.lucky_time || "-")}</div>
          </div>
          <div class="lucky-card anim-fade-up">
            <div class="lucky-icon-head"><span class="lucky-icon-emoji">🎨</span><span>행운 컬러</span></div>
            <div style="font-weight:700; color:#0f172a;"><span class="color-swatch" style="background:${escapeHtml(colorHex)};"></span>${escapeHtml(item.lucky_color || "-")}</div>
          </div>
        ` : ""}
        <div class="lucky-card anim-fade-up">
          <div class="lucky-icon-head"><span class="lucky-icon-emoji">🔢</span><span>행운 숫자</span></div>
          <div style="font-weight:800; color:#1d4ed8;">${escapeHtml(luckyNums || "3, 8")}</div>
        </div>
        <div class="lucky-card anim-fade-up">
          <div class="lucky-icon-head"><span class="lucky-icon-emoji">⚠</span><span>주의할 점</span></div>
          <div style="font-size:0.82rem; color:#334155; line-height:1.5;">${escapeHtml(item.caution_tip || "")}</div>
        </div>
      </div>
      <div class="action-tip-box" style="margin-top:10px;">
        <strong>실천 팁:</strong> ${escapeHtml(item.action_tip || item.lucky_action || "")}
      </div>
    `;
    animateCountUp($("todayScoreCount"), Number(item.overall_score || 0), "점", 1100);
  }

  function getCalendarWeatherIcon(score, month) {
    const s = Number(score) || 0;
    const isWinter = month === 12 || month === 1 || month === 2;
    if (s >= 82) return { icon: "☀️", label: "맑음(좋은 흐름)" };
    if (s >= 70) return { icon: "⛅", label: "구름 조금(무난한 흐름)" };
    if (s >= 60) return { icon: "☁️", label: "흐림(차분한 흐름)" };
    return isWinter
      ? { icon: "❄️", label: "눈(휴식·점검 권장)" }
      : { icon: "🌧️", label: "비(휴식·점검 권장)" };
  }

  function formatCalendarTagWithIcon(tag) {
    if (tag.includes("이사")) return `🚚 ${tag}`;
    if (tag.includes("이발")) return `✂️ ${tag}`;
    if (tag.includes("미팅")) return `🤝 ${tag}`;
    return `📌 ${tag}`;
  }

  const KR_FIXED_HOLIDAYS = {
    "01-01": "신정", "03-01": "삼일절", "05-05": "어린이날", "06-06": "현충일",
    "08-15": "광복절", "10-03": "개천절", "10-09": "한글날", "12-25": "성탄절",
  };
  const KR_VARIABLE_HOLIDAYS = {
    // 2025
    "2025-01-28": "설날연휴", "2025-01-29": "설날", "2025-01-30": "설날연휴",
    "2025-03-03": "대체공휴일", "2025-05-06": "대체공휴일",
    "2025-10-05": "추석연휴", "2025-10-06": "추석", "2025-10-07": "추석연휴", "2025-10-08": "대체공휴일",
    // 2026
    "2026-02-16": "설날연휴", "2026-02-17": "설날", "2026-02-18": "설날연휴",
    "2026-03-02": "대체공휴일", "2026-05-24": "부처님오신날", "2026-05-25": "대체공휴일",
    "2026-08-17": "대체공휴일", "2026-09-24": "추석연휴", "2026-09-25": "추석", "2026-09-26": "추석연휴",
    "2026-10-05": "대체공휴일",
    // 2027
    "2027-02-06": "설날연휴", "2027-02-07": "설날", "2027-02-08": "설날연휴", "2027-02-09": "대체공휴일",
    "2027-05-13": "부처님오신날", "2027-08-16": "대체공휴일",
    "2027-09-14": "추석연휴", "2027-09-15": "추석", "2027-09-16": "추석연휴",
    "2027-10-04": "대체공휴일", "2027-10-11": "대체공휴일", "2027-12-27": "대체공휴일",
  };
  function getKoreanHolidayName(dateStr) {
    if (!dateStr || dateStr.length < 10) return "";
    return KR_VARIABLE_HOLIDAYS[dateStr] || KR_FIXED_HOLIDAYS[dateStr.slice(5)] || "";
  }

  function renderFortuneCalendar(cal) {
    const grid = $("fortuneCalendarGrid");
    if (!grid || !cal) return;
    currentCalYear = cal.year;
    currentCalMonth = cal.month;
    if ($("calMonthLabel")) $("calMonthLabel").textContent = `${cal.year}년 ${cal.month}월`;
    const isWinter = cal.month === 12 || cal.month === 1 || cal.month === 2;
    if ($("calGuideText")) {
      $("calGuideText").innerHTML = `${escapeHtml(cal.guide_text || "날짜를 눌러 그날의 운세를 확인해 보세요.")}<br/><span style="font-size:0.76rem; color:#64748b;">☀️ 82점+ · ⛅ 70점+ · ☁️ 60점+ · ${isWinter ? "❄️" : "🌧️"} 60점 미만 &nbsp;|&nbsp; 🚚 이사 무난 · ✂️ 이발 무난 · 🤝 미팅 무난</span>`;
    }

    const dows = ["일", "월", "화", "수", "목", "금", "토"];
    const dowHtml = dows.map((d, i) => `<div class="cal-dow" style="${i === 0 ? "color:#dc2626;" : i === 6 ? "color:#2563eb;" : ""}">${d}</div>`).join("");
    const blanks = Array.from({ length: cal.start_offset_sun || 0 }, () => `<div class="cal-cell empty"></div>`).join("");
    const daysHtml = (cal.days || []).map((dayObj) => {
      const scCls = dayObj.grade === "좋음" ? "cal-score-good" : dayObj.grade === "차분" ? "cal-score-low" : "cal-score-mid";
      const isSelected = currentSelectedCalDate === dayObj.date;
      const w = getCalendarWeatherIcon(dayObj.score, cal.month);
      const holidayName = getKoreanHolidayName(dayObj.date);
      const isSun = dayObj.weekday === "일";
      const isSat = dayObj.weekday === "토";
      const dayColor = (isSun || holidayName) ? "#dc2626" : (isSat ? "#2563eb" : "#0f172a");
      return `
        <button type="button" class="cal-cell ${dayObj.is_today ? "today" : ""} ${isSelected ? "active" : ""}" data-date="${escapeHtml(dayObj.date)}" title="${escapeHtml(dayObj.date)}${holidayName ? ` (${holidayName})` : ""} · ${w.label} (${dayObj.score}점)">
          <div class="cal-day-row">
            <span style="color:${dayColor};">${dayObj.day}${holidayName ? `<span style="font-size:0.62rem; font-weight:700; margin-left:3px;">${escapeHtml(holidayName)}</span>` : ""}</span>
            <span class="${scCls}">${w.icon} ${dayObj.score}점</span>
          </div>
          ${(dayObj.tags || []).map((t) => `<span class="cal-tag">${escapeHtml(formatCalendarTagWithIcon(t))}</span>`).join("")}
        </button>
      `;
    }).join("");
    grid.innerHTML = dowHtml + blanks + daysHtml;

    grid.querySelectorAll(".cal-cell[data-date]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        if (!currentManseryeokData) return;
        const pickedDate = btn.dataset.date;
        currentSelectedCalDate = pickedDate;
        grid.querySelectorAll(".cal-cell").forEach((c) => c.classList.toggle("active", c.dataset.date === pickedDate));
        try {
          const res = await fetch("/api/daily-fortune", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ saju_data: currentManseryeokData, date: pickedDate }),
          });
          if (!res.ok) return;
          const dayFortune = await res.json();
          if (!currentPeriodData) currentPeriodData = {};
          currentPeriodData.daily = dayFortune;
          currentActivePeriod = "daily";
          if ($("periodTabBar")) {
            $("periodTabBar").querySelectorAll(".sub-pill-btn").forEach((b) => b.classList.toggle("active", b.dataset.period === "daily"));
          }
          renderActivePeriodFortune();
          $("todayFortuneBox").scrollIntoView({ behavior: isReducedMotion() ? "auto" : "smooth", block: "nearest" });
        } catch (err) {
          showToast(`선택일 운세 조회 오류: ${err.message}`);
        }
      });
    });
  }

  async function loadFortuneCalendarMonth(y, m) {
    if (!currentManseryeokData) return;
    try {
      const res = await fetch("/api/fortune-calendar", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ saju_data: currentManseryeokData, year: y, month: m }),
      });
      if (!res.ok) return;
      renderFortuneCalendar(await res.json());
    } catch (err) {
      showToast(`달력 이동 오류: ${err.message}`);
    }
  }

  if ($("periodTabBar")) {
    $("periodTabBar").addEventListener("click", (e) => {
      const btn = e.target.closest(".sub-pill-btn");
      if (!btn || !btn.dataset.period) return;
      currentActivePeriod = btn.dataset.period;
      $("periodTabBar").querySelectorAll(".sub-pill-btn").forEach((b) => b.classList.toggle("active", b === btn));
      renderActivePeriodFortune();
    });
  }
  if ($("btnCalPrev")) {
    $("btnCalPrev").addEventListener("click", () => {
      let y = currentCalYear, m = currentCalMonth - 1;
      if (m < 1) { m = 12; y -= 1; }
      loadFortuneCalendarMonth(y, m);
    });
  }
  if ($("btnCalNext")) {
    $("btnCalNext").addEventListener("click", () => {
      let y = currentCalYear, m = currentCalMonth + 1;
      if (m > 12) { m = 1; y += 1; }
      loadFortuneCalendarMonth(y, m);
    });
  }

  async function loadTodayAndMonthly(sajuData, year = null) {
    const flow = createCancellableWait();
    if (year !== null && $("monthlyChart")) {
      $("monthlyChart").innerHTML = `<div style="grid-column:1/-1; text-align:center; padding:24px 8px; color:var(--muted); font-size:0.86rem;">${Number(year)}년 12개월 월운 흐름을 읽고 있어요...</div>`;
    }
    const fetchPromise = fetch("/api/today-and-monthly", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ saju_data: sajuData, year }),
    });
    const [res] = year !== null
      ? await Promise.all([fetchPromise, flow.wait(ANIM_TIMING.otherMinLoadMs)])
      : [await fetchPromise];
    if (!res.ok) return;
    const data = await res.json();

    // Today + 4중 행운(대운·년운·월운·일운) 원국 대조 상호작용
    const td = data.today;
    const fl = data.four_luck_layers || {};
    const layerDefs = [
      {
        title: "현재 대운 (10년)",
        item: fl.current_daeun,
        sub: fl.current_daeun
          ? `${fl.current_daeun.age_range}세 · ${fl.current_daeun.phase || ""}(${fl.current_daeun.year_in_daeun || "-"}년차)`
          : "-",
      },
      { title: "올해 년운 (세운)", item: fl.current_saeun, sub: fl.current_saeun ? `${fl.current_saeun.year}년` : "-" },
      { title: "이번달 월운", item: fl.current_wolun, sub: fl.current_wolun ? `${fl.current_wolun.month}월` : "-" },
      { title: "오늘 일운 (일진)", item: fl.current_ilun, sub: fl.current_ilun ? fl.current_ilun.date : "-" },
    ];
    currentFourLayersHtml = `
      <div class="lucky-grid" style="margin-bottom:14px;">
        ${layerDefs.map((ld) => {
          const it = ld.item;
          const tags = it?.interactions?.all_tags || [];
          return `
            <div class="lucky-card">
              <div class="lucky-label">${escapeHtml(ld.title)} · ${escapeHtml(ld.sub)}</div>
              <div style="font-weight:800; color:var(--primary); margin-bottom:5px;">
                ${it ? `${escapeHtml(it.ganji)}(${escapeHtml(it.ganji_kr)}) · ${escapeHtml(it.sipsung)}` : "-"}
              </div>
              <div class="badge-list">
                ${tags.length ? tags.map((t) => `<span class="badge" style="font-size:0.72rem;">${escapeHtml(t)}</span>`).join("") : `<span style="font-size:0.76rem;color:var(--muted);">특이 합충·살 없음</span>`}
              </div>
            </div>
          `;
        }).join("")}
      </div>
    `;

    currentPeriodData = data.periods || { daily: td };
    if (data.yearly) currentPeriodData.yearly = data.yearly;
    currentSelectedYear = data.yearly?.year || new Date().getFullYear();
    currentDaeunDetails = data.daeun_details || [];
    const curDaeunPos = currentDaeunDetails.findIndex((d) => d.is_current);
    currentSelectedDaeunIdx = curDaeunPos >= 0 ? curDaeunPos : 0;
    currentSelectedCalDate = td.date;
    renderActivePeriodFortune();
    if (data.calendar) renderFortuneCalendar(data.calendar);

    // Monthly 12-bar chart (순서대로 자라는 애니메이션)
    const mo = data.monthly;
    $("monthlyYearInput").value = mo.year;
    const bestSet = new Set(mo.best_months.map((x) => x.month));
    const cautionSet = new Set(mo.caution_months.map((x) => x.month));
    $("monthlyChart").innerHTML = mo.months.map((m, idx) => {
      const cls = bestSet.has(m.month) ? "best" : (cautionSet.has(m.month) ? "caution" : "");
      return `
        <div class="m-col" title="${escapeHtml(m.label)} ${escapeHtml(m.ganji)}(${escapeHtml(m.sipsung)}) ${Number(m.score)}점 - ${escapeHtml((m.reasons || []).join(", "))}">
          <div class="m-score">${Number(m.score)}</div>
          <div class="m-bar-wrap"><div class="m-bar anim-col-grow ${cls}" style="height:${Number(m.score)}%; animation-delay:${isReducedMotion() ? 0 : idx * 45}ms;"></div></div>
          <div class="m-label">${escapeHtml(m.label)}</div>
          <div class="m-gj">${escapeHtml(m.ganji)}</div>
        </div>
      `;
    }).join("");

    $("bestMonthsList").innerHTML = mo.best_months.map((x) => `
      <div class="list-item-card good">
        <div><strong>${Number(x.month)}월 (${escapeHtml(x.ganji)})</strong><div style="font-size:0.8rem; color:var(--muted);">${escapeHtml(x.reason)}</div></div>
        <strong style="color:#1d6f36; font-size:1.05rem;">${Number(x.score)}점</strong>
      </div>
    `).join("");

    $("cautionMonthsList").innerHTML = mo.caution_months.map((x) => `
      <div class="list-item-card bad">
        <div><strong>${Number(x.month)}월 (${escapeHtml(x.ganji)})</strong><div style="font-size:0.8rem; color:var(--muted);">${escapeHtml(x.reason)}</div></div>
        <strong style="color:#b42318; font-size:1.05rem;">${Number(x.score)}점</strong>
      </div>
    `).join("");

    // Daeun Timeline (상·하반기 5년 7:3 배분 포함 · 클릭 시 대운별 운세 탭으로 이동)
    const dtList = data.daeun_timeline || [];
    const maxScore = Math.max(...dtList.map((d) => d.score), 0);
    $("daeunTimelineChart").innerHTML = dtList.map((d, idx) => `
      <div class="m-col daeun-bar-click" data-didx="${idx}" style="cursor:pointer;" title="클릭해서 ${escapeHtml(d.age_range)}세 ${escapeHtml(d.ganji)} 대운 상세 보기 | 상반기 ${Number(d.first_half_score)}점 → 하반기 ${Number(d.second_half_score)}점">
        <div class="m-score">${Number(d.score)}</div>
        <div class="m-bar-wrap"><div class="m-bar anim-col-grow ${d.score === maxScore ? "best" : ""}" style="height:${Number(d.score)}%; animation-delay:${isReducedMotion() ? 0 : idx * 55}ms;"></div></div>
        <div class="m-label">${escapeHtml(d.age_range)}세</div>
        <div class="m-gj">${escapeHtml(d.ganji)} · ${escapeHtml(d.sipsung)}</div>
        <div style="font-size:0.68rem; color:var(--muted); margin-top:2px;">상${Number(d.first_half_score)} / 하${Number(d.second_half_score)}</div>
      </div>
    `).join("");
    $("daeunTimelineChart").querySelectorAll(".daeun-bar-click").forEach((col) => {
      col.addEventListener("click", () => {
        currentSelectedDaeunIdx = Number(col.dataset.didx) || 0;
        currentActivePeriod = "daeun";
        if ($("periodTabBar")) {
          $("periodTabBar").querySelectorAll(".sub-pill-btn").forEach((b) => b.classList.toggle("active", b.dataset.period === "daeun"));
        }
        renderActivePeriodFortune();
        $("todayFortuneBox").scrollIntoView({ behavior: isReducedMotion() ? "auto" : "smooth", block: "nearest" });
      });
    });
  }

  $("btnReloadMonthly").addEventListener("click", () => {
    if (!currentManseryeokData) return;
    loadTodayAndMonthly(currentManseryeokData, Number($("monthlyYearInput").value));
  });

  // -------------------------------------------------------------------------
  // 1:1 AI Saju Chatbot
  // -------------------------------------------------------------------------
  function appendChatMsg(role, text) {
    const div = document.createElement("div");
    div.className = `chat-msg ${role}`;
    div.textContent = text;
    $("chatMessages").appendChild(div);
    $("chatMessages").scrollTop = $("chatMessages").scrollHeight;
  }

  async function sendChat(question) {
    if (!currentManseryeokData || !question.trim()) return;
    appendChatMsg("user", question);
    $("chatInput").value = "";
    $("btnSendChat").disabled = true;

    const pending = document.createElement("div");
    pending.className = "chat-msg assistant";
    pending.textContent = "원국과 대운·지식카드를 대조하며 답변을 작성 중입니다...";
    $("chatMessages").appendChild(pending);
    $("chatMessages").scrollTop = $("chatMessages").scrollHeight;

    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          saju_data: currentManseryeokData,
          message: question,
          history: chatHistory,
          tone: currentTone,
        }),
      });
      if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail || "상담 응답 오류");
      const data = await res.json();
      pending.textContent = data.reply;
      chatHistory.push({ role: "user", content: question });
      chatHistory.push({ role: "assistant", content: data.reply });
    } catch (err) {
      pending.textContent = `오류가 발생했습니다: ${err.message}`;
    } finally {
      $("btnSendChat").disabled = false;
      $("chatMessages").scrollTop = $("chatMessages").scrollHeight;
    }
  }

  $("chatForm").addEventListener("submit", (e) => {
    e.preventDefault();
    sendChat($("chatInput").value);
  });
  $("chatSuggestions").addEventListener("click", (e) => {
    const chip = e.target.closest(".chat-chip");
    if (chip) sendChat(chip.textContent);
  });

  // -------------------------------------------------------------------------
  // 2-Person Compatibility (Romance & Business)
  // -------------------------------------------------------------------------
  $("compatForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    $("compatResultCard").classList.remove("hidden");
    $("compatLoading").classList.remove("hidden");
    $("compatResultBody").innerHTML = "";
    $("btnRunCompat").disabled = true;

    const payload = {
      relation_type: currentCompatRel,
      person_a: {
        name: $("aName").value.trim() || "A",
        gender: $("aGender").value,
        calendar_type: $("aCal").value,
        year: Number($("aYear").value),
        month: Number($("aMonth").value),
        day: Number($("aDay").value),
        hour: Number($("aHour").value),
        minute: Number($("aMin").value),
        unknown_time: false,
      },
      person_b: {
        name: $("bName").value.trim() || "B",
        gender: $("bGender").value,
        calendar_type: $("bCal").value,
        year: Number($("bYear").value),
        month: Number($("bMonth").value),
        day: Number($("bDay").value),
        hour: Number($("bHour").value),
        minute: Number($("bMin").value),
        unknown_time: false,
      },
    };

    try {
      const flow = createCancellableWait();
      const fetchPromise = fetch("/api/compatibility", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }).then(async (res) => {
        if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail || "궁합 계산 실패");
        return res.json();
      });
      const [data] = await Promise.all([fetchPromise, flow.wait(ANIM_TIMING.compatMinLoadMs)]);
      const m = data.metrics;
      const modeTitle = data.metrics.relation_type === "business" ? "직장 · 동업 파트너 궁합" : "연인 · 배우자 애정 궁합";
      const relIcon = data.metrics.relation_type === "business" ? "🤝" : "💞";
      const ohA = data.person_a.oh_summary?.counts || {};
      const ohB = data.person_b.oh_summary?.counts || {};
      const ohKeys = ["목", "화", "토", "금", "수"];
      const sectionsOrdered = m.overall_score < 70
        ? [...(data.report?.sections || [])].sort((a, b) => (a.title.includes("갈등") || a.title.includes("보완") ? -1 : 1))
        : (data.report?.sections || []);

      const ohStartMs = isReducedMotion() ? 0 : 700;
      const secStartMs = isReducedMotion() ? 0 : ohStartMs + ohKeys.length * ANIM_TIMING.compatOhStepMs + 300;
      $("compatResultBody").innerHTML = `
        <div class="persona-hero anim-fade-up">
          <div class="persona-eyebrow">${modeTitle} · ${escapeHtml(data.model)}</div>
          <h2 class="persona-title">${escapeHtml(data.person_a.name)} ${relIcon} ${escapeHtml(data.person_b.name)} — 종합 <span id="compatScoreCount">0점</span></h2>
          <p class="persona-sub">${escapeHtml(data.report?.headline || "")}</p>
          <div class="persona-keywords">
            <span class="persona-kw">A 원국: ${escapeHtml(data.person_a.pillars_text)}</span>
            <span class="persona-kw">B 원국: ${escapeHtml(data.person_b.pillars_text)}</span>
            <span class="persona-kw">A→B: ${escapeHtml(m.a_to_b_sipsung)} / B→A: ${escapeHtml(m.b_to_a_sipsung)}</span>
          </div>
        </div>
        <div class="anim-fade-up" style="font-size:0.82rem; color:#475569; background:#f8fafc; border:1px solid #e2e8f0; border-radius:10px; padding:9px 12px; margin-bottom:12px; animation-delay:${isReducedMotion() ? 0 : 250}ms;">
          ※ 궁합 점수는 두 사람의 기본 호흡을 보여주는 참고 지표예요. 서로의 차이를 이해하고 맞춰갈수록 관계는 훨씬 깊어집니다.
        </div>
        <div class="score-grid">
          ${m.sub_scores.map((sc, idx) => `
            <div class="score-card anim-fade-up" style="animation-delay:${isReducedMotion() ? 0 : 350 + idx * 140}ms;">
              <div class="score-head"><span class="score-label">${escapeHtml(sc.label)}</span><span class="score-val">${sc.score}점</span></div>
              <div class="score-bar"><div class="score-fill anim-bar-grow" style="width:${sc.score}%; animation-delay:${isReducedMotion() ? 0 : 350 + idx * 140}ms;"></div></div>
            </div>
          `).join("")}
        </div>
        <div style="font-size:0.82rem; font-weight:800; color:#1e293b; margin:6px 0 4px;">두 사람의 오행(목·화·토·금·수) 상호 보완 비교</div>
        <div class="compat-oh-compare">
          ${ohKeys.map((k, idx) => `
            <div class="compat-oh-col anim-fade-up" style="animation-delay:${isReducedMotion() ? 0 : ohStartMs + idx * ANIM_TIMING.compatOhStepMs}ms;">
              <div style="font-weight:800; color:#0f172a; margin-bottom:3px;">${k}</div>
              <div style="color:#1d4ed8; font-weight:700;">A ${ohA[k] ?? 0}</div>
              <div style="color:#0f766e; font-weight:700;">B ${ohB[k] ?? 0}</div>
            </div>
          `).join("")}
        </div>
        <div class="info-strip anim-fade-up" style="animation-delay:${isReducedMotion() ? 0 : secStartMs - 150}ms;">
          <div style="width:100%;"><strong>핵심 상호작용:</strong> ${escapeHtml(m.core_notes.join(" / "))}</div>
          <div style="width:100%;"><strong>오행 상호 보완:</strong> ${escapeHtml(m.complement_notes.join(" / "))}</div>
        </div>
        <div class="interpret-grid">
          ${sectionsOrdered.map((s, idx) => `
            <article class="interpret-section anim-fade-up" style="animation-delay:${isReducedMotion() ? 0 : secStartMs + idx * ANIM_TIMING.compatSectionStepMs}ms;">
              <div class="section-head">${escapeHtml(s.title)}</div>
              <p class="section-content">${escapeHtml(s.content)}</p>
            </article>
          `).join("")}
        </div>
      `;
      animateCountUp($("compatScoreCount"), m.overall_score, "점", ANIM_TIMING.compatCountUpMs);
    } catch (err) {
      $("compatResultBody").innerHTML = `<div class="notice-banner">궁합 분석 오류: ${escapeHtml(err.message)}</div>`;
    } finally {
      $("compatLoading").classList.add("hidden");
      $("btnRunCompat").disabled = false;
    }
  });

  // -------------------------------------------------------------------------
  // Auspicious Dates Simulator (택일)
  // -------------------------------------------------------------------------
  $("auspStart").value = new Date().toISOString().slice(0, 10);
  $("auspForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!currentManseryeokData) return;
    $("auspResultCard").classList.remove("hidden");
    $("auspBestList").innerHTML = `<div style="color:var(--muted); font-size:0.85rem;">좋은 날의 기운을 날짜별로 살펴보고 있어요...</div>`;
    $("auspAvoidList").innerHTML = "";
    const flow = createCancellableWait();
    const fetchPromise = fetch("/api/auspicious-dates", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        saju_data: currentManseryeokData,
        start_date: $("auspStart").value || null,
        days: Number($("auspDays").value),
        purpose: $("auspPurpose").value,
      }),
    });
    const [res] = await Promise.all([fetchPromise, flow.wait(ANIM_TIMING.otherMinLoadMs)]);
    if (!res.ok) {
      alert("택일 계산 중 오류가 발생했습니다.");
      return;
    }
    const data = await res.json();
    $("auspBestList").innerHTML = data.recommended_dates.map((d, i) => `
      <div class="list-item-card good anim-fade-up" style="animation-delay:${isReducedMotion() ? 0 : i * 110}ms;">
        <div>
          <strong>${i + 1}위 · ${escapeHtml(d.date)} (${escapeHtml(d.weekday)}) — ${escapeHtml(d.ganji)}(${escapeHtml(d.ganji_kr)}, ${escapeHtml(d.sipsung)})</strong>
          <div style="font-size:0.8rem; color:var(--muted);">${escapeHtml((d.reasons || []).join(" · "))}</div>
        </div>
        <strong style="color:#1d6f36; font-size:1.05rem;">${d.score}점</strong>
      </div>
    `).join("");
    $("auspAvoidList").innerHTML = data.avoid_dates.map((d) => `
      <div class="list-item-card bad">
        <div>
          <strong>${d.date} (${d.weekday}) — ${d.ganji}(${d.ganji_kr}, ${d.sipsung})</strong>
          <div style="font-size:0.8rem; color:var(--muted);">${d.reasons.join(" · ")}</div>
        </div>
        <strong style="color:#b42318; font-size:1.05rem;">${d.score}점</strong>
      </div>
    `).join("");
  });

  // -------------------------------------------------------------------------
  // Personal Form Submit & Header Actions
  // -------------------------------------------------------------------------
  $("sajuForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const seq = ++currentRequestSeq;
    chatHistory = [];
    $("chatMessages").innerHTML = `<div class="chat-msg assistant">조회하신 만세력 원국과 정통 사주 지식 카드를 바탕으로 무엇이든 구체적으로 질문해 주세요.</div>`;

    const payload = getPersonalFormPayload();
    const t0 = performance.now();
    try {
      const res = await fetch("/api/manseryeok", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail || "만세력 조회 실패");
      const sajuData = await res.json();
      const elapsedMs = Math.max(1, Math.round(performance.now() - t0));
      currentManseryeokData = sajuData;
      renderManseryeok(sajuData, elapsedMs);

      // 결과가 나오면 상단 액션 바 표시 + 미리보기 목차 숨김 + 입력 폼 자동 접기(1줄 요약)
      if ($("resultActionsBar")) $("resultActionsBar").classList.remove("hidden");
      if ($("magazinePreviewShelf")) $("magazinePreviewShelf").classList.add("hidden");
      const formDet = $("inputFormDetails");
      if (formDet) {
        const nm = payload.name ? `${payload.name} · ` : "";
        const tmTxt = payload.unknown_time ? "시간 모름" : `${String(payload.hour).padStart(2, "0")}:${String(payload.minute).padStart(2, "0")}`;
        const cityTxt = payload.birth_city ? ` · ${payload.birth_city}` : "";
        if ($("inputSummaryTitle")) {
          $("inputSummaryTitle").textContent = `${nm}${payload.year}.${String(payload.month).padStart(2, "0")}.${String(payload.day).padStart(2, "0")} ${tmTxt} (${payload.gender}${cityTxt})`;
        }
        if ($("inputToggleHint")) $("inputToggleHint").textContent = "다시 입력하기 ▾";
        formDet.open = false;
      }

      // 비동기 병렬 실행: (1) 오늘·월별·대운 운세 즉시 로드 + (2) AI 10대 심층 리포트 생성
      loadTodayAndMonthly(sajuData);
      runInterpretation(sajuData, seq);
    } catch (err) {
      alert(err.message);
    }
  });

  $("btnCopyJson").addEventListener("click", async () => {
    if (!currentManseryeokData) return;
    await navigator.clipboard.writeText(JSON.stringify(currentManseryeokData, null, 2));
    showToast("만세력 JSON이 클립보드에 복사되었습니다.");
  });

  $("btnCopySummary").addEventListener("click", async () => {
    if (!currentManseryeokData || !currentInterpretData) return;
    const p = currentManseryeokData.pillars;
    const psn = currentInterpretData.persona || {};
    const txt = [
      `[사주 시그니처 요약] ${currentManseryeokData.input.name || "당신"} (${currentManseryeokData.input.gender})`,
      `원국: ${p.year.ganji}년 ${p.month.ganji}월 ${p.day.ganji}일 ${p.hour.ganji}시`,
      `페르소나: ${psn.title || "-"}`,
      `핵심 점수: ${(currentInterpretData.scores || []).map((s) => `${s.label} ${s.score}점`).join(" / ")}`,
    ].join("\n");
    await navigator.clipboard.writeText(txt);
    showToast("SNS/카톡 공유용 요약 카드가 복사되었습니다.");
  });

  if ($("btnCopyAiPrompt")) {
    $("btnCopyAiPrompt").addEventListener("click", async () => {
      if (!currentManseryeokData) return;
      const m = currentManseryeokData;
      const p = m.pillars;
      const sol = m.input?.solar || {};
      const tc = m.time_correction || {};
      const oh = m.oh_summary?.counts || {};
      const tm = currentInterpretData?.timing || {};
      const cd = tm.current_daeun;
      const cs = tm.current_saeun;
      const cityNote = tc.birth_city ? ` · ${tc.birth_city} 진태양시(${tc.longitude_offset_minutes >= 0 ? "+" : ""}${tc.longitude_offset_minutes}분)` : "";
      const timeStr = m.input?.unknown_time ? "시간 모름" : `${String(sol.hour ?? 0).padStart(2, "0")}:${String(sol.minute ?? 0).padStart(2, "0")}`;
      const promptText = [
        "당신은 정통 자평명리학 상담사입니다. 아래 정확히 계산된 만세력 데이터를 바탕으로 쉬운 존댓말로 실전적인 조언을 해 주세요.",
        "(어려운 한자나 전문용어는 일상어로 풀고, 부정적인 내용은 반드시 대처법을 함께 알려 주세요.)",
        "",
        `[기본 정보] ${sol.year}년 ${sol.month}월 ${sol.day}일 ${timeStr} (${m.input?.gender || ""}${cityNote})`,
        `[사주 원국] 년주 ${p.year.ganji}(${p.year.ganji_kr}) / 월주 ${p.month.ganji}(${p.month.ganji_kr}) / 일주 ${p.day.ganji}(${p.day.ganji_kr}) / 시주 ${m.input?.unknown_time ? "미상" : `${p.hour.ganji}(${p.hour.ganji_kr})`}`,
        `[오행 분포] 목 ${oh["목"] ?? 0} · 화 ${oh["화"] ?? 0} · 토 ${oh["토"] ?? 0} · 금 ${oh["금"] ?? 0} · 수 ${oh["수"] ?? 0}`,
        m.gyeokguk_summary?.gyeok_name ? `[격국] ${m.gyeokguk_summary.gyeok_name}` : "",
        cd ? `[현재 대운] ${cd.age_range}세 ${cd.ganji}(${cd.ganji_kr}, ${cd.phase} ${cd.year_in_daeun}년 차 · 천간 ${cd.sipsung} / 지지 ${cd.branch_sipsung || "-"})` : "",
        cs ? `[올해 세운] ${cs.year}년 ${cs.ganji}(${cs.ganji_kr} · 천간 ${cs.sipsung})` : "",
        "",
        "[추가 질문] 올해 내가 가장 집중해야 할 일(직업·재물·관계·건강)과 피해야 할 선택을 구체적으로 알려 주세요.",
      ].filter(Boolean).join("\n");
      await navigator.clipboard.writeText(promptText);
      showToast("AI 질문용 프롬프트가 복사되었습니다! ChatGPT·Gemini·Claude에 그대로 붙여넣어 보세요.");
    });
  }

  $("btnReinterpret").addEventListener("click", () => {
    if (!currentManseryeokData) return;
    const seq = ++currentRequestSeq;
    runInterpretation(currentManseryeokData, seq);
  });

  let pendingThemeGroup = null;

  function openMainPanel(panelId) {
    const navBtn = document.querySelector(`.main-nav-btn[data-panel="${panelId}"]`);
    if (navBtn) navBtn.click();
  }

  // 테마별 사주관 퀵 입구 (3x2)
  document.querySelectorAll(".theme-hall-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.dataset.shortcut || "";
      if (target.startsWith("group:")) {
        const grp = target.slice(6);
        if (currentSections && currentSections.length) {
          renderSectionsByGroup(grp);
          $("tabBar").scrollIntoView({ behavior: isReducedMotion() ? "auto" : "smooth", block: "start" });
        } else {
          pendingThemeGroup = grp;
          if ($("inputFormDetails")) $("inputFormDetails").open = true;
          if ($("name")) $("name").focus();
          showToast("생년월일을 입력하고 조회하시면 선택한 테마 풀이로 바로 안내해 드려요!");
        }
      } else if (target === "panel:timeline_yearly") {
        openMainPanel("panelTimeline");
        const yrBtn = document.querySelector('#periodTabBar .sub-pill-btn[data-period="yearly"]');
        if (yrBtn) yrBtn.click();
      } else if (target === "panel:compat") {
        openMainPanel("panelTools");
        const cBtn = document.querySelector('#toolsSubNav .sub-pill-btn[data-tool="panelCompat"]');
        if (cBtn) cBtn.click();
        if (currentManseryeokData && $("btnFillAFromPersonal")) $("btnFillAFromPersonal").click();
      } else if (target === "panel:divination") {
        openMainPanel("panelDivination");
      }
    });
  });

  // 리포트 최하단 연관 콘텐츠 추천 카드 (Cross-sell 동선)
  document.querySelectorAll(".cross-sell-card").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.dataset.cross || "";
      if (target === "compat") {
        openMainPanel("panelTools");
        const cBtn = document.querySelector('#toolsSubNav .sub-pill-btn[data-tool="panelCompat"]');
        if (cBtn) cBtn.click();
        if (currentManseryeokData && $("btnFillAFromPersonal")) $("btnFillAFromPersonal").click();
      } else if (target === "timeline") {
        openMainPanel("panelTimeline");
      } else if (target === "tarot") {
        openMainPanel("panelDivination");
        const tBtn = document.querySelector('#divSubNav .sub-pill-btn[data-sub="divTarot"]');
        if (tBtn) tBtn.click();
      } else if (target === "psych") {
        openMainPanel("panelPsych");
      }
      window.scrollTo({ top: 0, behavior: isReducedMotion() ? "auto" : "smooth" });
    });
  });

  // 소장용 PDF 저장 / 인쇄 (표지 헤더 생성 + 전체 13개 섹션 포함 출력)
  $("btnPrint").addEventListener("click", () => {
    if (currentSections && currentSections.length) {
      renderSectionsByGroup("all");
    }
    const cover = $("printCoverHeader");
    if (cover && currentManseryeokData) {
      const m = currentManseryeokData;
      const p = m.pillars || {};
      const sol = m.solar || {};
      const userName = (m.input?.name || "").trim();
      const titleName = userName ? `${userName}님의 정통 사주 심층 리포트` : "정통 사주 심층 리포트";
      const timeStr = m.input?.unknown_time ? "시간 모름" : `${String(sol.hour ?? 0).padStart(2, "0")}:${String(sol.minute ?? 0).padStart(2, "0")}`;
      const todayStr = new Date().toISOString().slice(0, 10);
      cover.innerHTML = `
        <div style="font-size:1.35rem; font-weight:900; color:#1e3a8a;">${escapeHtml(titleName)}</div>
        <div style="font-size:0.84rem; color:#475569; margin-top:4px;">
          생년월일: 양력 ${sol.year}년 ${sol.month}월 ${sol.day}일 ${timeStr} (${escapeHtml(m.input?.gender || "")})
          &nbsp;·&nbsp; 사주 원국: ${escapeHtml(p.year?.ganji || "")} / ${escapeHtml(p.month?.ganji || "")} / ${escapeHtml(p.day?.ganji || "")} / ${m.input?.unknown_time ? "시주 미상" : escapeHtml(p.hour?.ganji || "")}
          &nbsp;·&nbsp; 발급일: ${todayStr}
        </div>
      `;
    }
    window.print();
  });

  if ($("inputFormDetails")) {
    $("inputFormDetails").addEventListener("toggle", () => {
      const open = $("inputFormDetails").open;
      if ($("inputToggleHint")) {
        $("inputToggleHint").textContent = open ? "접기 ▴" : "다시 입력하기 ▾";
      }
    });
  }

  // -------------------------------------------------------------------------
  // 타로점(5단계) · 주역 64괘(엽전 6회) · 기문둔갑 · 대육임 · 심리테스트 인터랙션
  // -------------------------------------------------------------------------
  let psychTestsCache = null;

  // 1) 타로점 7단계 인터랙티브 흐름 (안내 2.5s → 섞기 3s → 펼치기 1.5s → 직접 선택 → 확정 1s → 제자리 3D 뒤집기 1.2s/장 → 해석 순차 0.6s/문단)
  let tarotBusy = false;

  async function revealTarotResult(spread, question, selectedIndices, deckSeed, skipFlow = false) {
    const stageBox = $("tarotStageBox");
    const box = $("tarotResultBox");
    if (!box) return;
    const flow = createCancellableWait();
    const fetchPromise = fetch("/api/tarot", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ spread, question, selected_indices: selectedIndices, deck_seed: deckSeed }),
    }).then((r) => r.json());

    try {
      if (isReducedMotion()) {
        if (stageBox) stageBox.innerHTML = "";
        const d = await fetchPromise;
        renderTarotFinalImmediate(d, box);
        return;
      }

      if (skipFlow) {
        if (stageBox) stageBox.innerHTML = "";
        box.innerHTML = `
          <div class="tarot-stage-box" style="padding:16px;">
            <div class="tarot-guide-msg" style="margin-bottom:4px;">선택하신 카드의 메시지를 읽고 있어요...</div>
            <div style="font-size:0.78rem; color:#c7d2fe;">잠시만 기다려 주세요.</div>
          </div>
        `;
        const [d] = await Promise.all([fetchPromise, flow.wait(ANIM_TIMING.tarotSkipMinMs)]);
        renderTarotFinalImmediate(d, box);
        return;
      }

      // 5단계: 선택 확정 (고른 카드만 남기고 나머지 페이드아웃 1.0초)
      if (stageBox) {
        const pickedSet = new Set(selectedIndices);
        stageBox.querySelectorAll(".tarot-back").forEach((b) => {
          if (!pickedSet.has(Number(b.dataset.slot))) b.classList.add("dimmed");
        });
        const guideEl = stageBox.querySelector(".tarot-guide-msg");
        if (guideEl) guideEl.innerHTML = `선택한 카드 <strong>${selectedIndices.length}장</strong>을 정성껏 열겠습니다...`;
        const btnRev = $("btnTarotReveal");
        if (btnRev) btnRev.disabled = true;
      }
      const [d] = await Promise.all([fetchPromise, flow.wait(ANIM_TIMING.tarotConfirmMs)]);

      // 6단계: 고른 카드 제자리 3D 뒤집기 (장당 1.2초 · 탭 또는 자동 진행 · 건너뛰기 가능)
      if (stageBox) stageBox.innerHTML = "";
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:10px; flex-wrap:wrap;">
          <div style="font-size:0.86rem; font-weight:800; color:#1e1b4b;">선택하신 카드를 한 장씩 뒤집고 있어요...</div>
          <button type="button" id="btnTarotSkipReveal" class="btn btn-sm">건너뛰기</button>
        </div>
        <div class="tarot-flip-grid" id="tarotFlipGrid">
          ${d.cards.map((c, idx) => `
            <div class="tarot-flip-card" data-idx="${idx}" title="카드를 눌러 바로 뒤집을 수 있어요">
              <div class="tarot-flip-inner">
                <div class="tarot-flip-face tarot-flip-back">
                  <div style="font-size:1.7rem;">✦</div>
                  <div style="font-size:0.8rem; font-weight:800;">${escapeHtml(c.position)}</div>
                  <div style="font-size:0.74rem; opacity:0.85;">${c.chosen_slot || idx + 1}번 카드</div>
                </div>
                <div class="tarot-flip-face tarot-flip-front">
                  <div class="tarot-pos">${escapeHtml(c.position)} · ${c.chosen_slot || idx + 1}번 카드</div>
                  <div class="tarot-head">
                    <span class="tarot-symbol-wrap ${c.is_reversed ? "reversed" : ""}" title="${escapeHtml(c.orientation)}">${escapeHtml(c.symbol)}</span>
                    <div>
                      <div style="font-weight:800;">${escapeHtml(c.num)}. ${escapeHtml(c.name)}</div>
                      <span class="tarot-ori">${escapeHtml(c.orientation)}</span>
                    </div>
                  </div>
                  <div style="font-size:0.74rem; color:#c7d2fe;">#${c.keywords.map(escapeHtml).join(" #")}</div>
                </div>
              </div>
            </div>
          `).join("")}
        </div>
        <div id="tarotInterpWrap"></div>
      `;

      const flipCards = Array.from(box.querySelectorAll(".tarot-flip-card"));
      flipCards.forEach((fc) => fc.addEventListener("click", () => fc.classList.add("flipped")));
      if ($("btnTarotSkipReveal")) {
        $("btnTarotSkipReveal").addEventListener("click", () => {
          flow.skip();
          flipCards.forEach((fc) => fc.classList.add("flipped"));
        });
      }

      for (let i = 0; i < flipCards.length; i++) {
        await flow.wait(i === 0 ? 350 : ANIM_TIMING.tarotFlipStepMs);
        flipCards[i].classList.add("flipped");
      }
      await flow.wait(ANIM_TIMING.tarotFlipDurMs);

      // 7단계: 요약 → 카드별 해석 → 오늘의 행동 순차 페이드인 (0.6초 간격, 1장 기준 1.8초 이상)
      const interpWrap = $("tarotInterpWrap");
      if (interpWrap) {
        const blocks = [
          `<div class="tarot-interp-block" style="font-size:0.86rem; color:#1e293b; background:#f8fafc; border:1px solid #e2e8f0; border-radius:12px; padding:12px 14px; margin-bottom:10px;">
            <strong>${escapeHtml(d.spread_title)}</strong> · 질문: ${escapeHtml(d.question)}<br/>
            <div style="margin-top:6px; line-height:1.6;">${escapeHtml(d.summary)}</div>
          </div>`,
          ...d.cards.map((c) => `
            <div class="tarot-interp-block" style="background:#ffffff; border:1px solid #cbd5e1; border-radius:12px; padding:13px 15px; margin-bottom:9px;">
              <div style="font-size:0.84rem; font-weight:800; color:#312e81; margin-bottom:5px;">
                ${escapeHtml(c.position)} — ${escapeHtml(c.num)}. ${escapeHtml(c.name)} (${escapeHtml(c.orientation)})
              </div>
              <div style="font-size:0.86rem; color:#0f172a; line-height:1.62;">${escapeHtml(c.meaning)}</div>
            </div>
          `),
          `<div class="tarot-interp-block action-tip-box">
            <strong>오늘의 행동 조언:</strong> ${d.cards.map((c) => `${escapeHtml(c.name)} — ${escapeHtml(c.advice)}`).join(" / ")}
          </div>`,
        ];
        interpWrap.innerHTML = blocks.join("");
        const blockEls = Array.from(interpWrap.querySelectorAll(".tarot-interp-block"));
        for (let i = 0; i < blockEls.length; i++) {
          await flow.wait(ANIM_TIMING.tarotInterpStepMs);
          blockEls[i].classList.add("visible");
        }
      }
      if ($("btnTarotSkipReveal")) $("btnTarotSkipReveal").classList.add("hidden");
      box.scrollIntoView({ behavior: isReducedMotion() ? "auto" : "smooth", block: "nearest" });
    } catch (err) {
      box.innerHTML = `<div class="notice-banner">타로 조회 오류: ${escapeHtml(err.message)}</div>`;
    }
  }

  function renderTarotFinalImmediate(d, box) {
    box.innerHTML = `
      <div class="anim-fade-up" style="font-size:0.86rem; color:#1e293b; background:#f8fafc; border:1px solid #e2e8f0; border-radius:12px; padding:12px 14px; margin-bottom:10px;">
        <strong>${escapeHtml(d.spread_title)}</strong> · 질문: ${escapeHtml(d.question)}<br/>
        <div style="margin-top:6px; line-height:1.55;">${escapeHtml(d.summary)}</div>
      </div>
      <div class="tarot-grid">
        ${d.cards.map((c, idx) => `
          <div class="tarot-card">
            <div class="tarot-pos">${escapeHtml(c.position)} · ${c.chosen_slot || idx + 1}번 카드</div>
            <div class="tarot-head">
              <span class="tarot-symbol-wrap ${c.is_reversed ? "reversed" : ""}" title="${escapeHtml(c.orientation)}">${escapeHtml(c.symbol)}</span>
              <div>
                <div>${escapeHtml(c.num)}. ${escapeHtml(c.name)}</div>
                <span class="tarot-ori">${escapeHtml(c.orientation)}</span>
              </div>
            </div>
            <div style="font-size:0.75rem; color:#c7d2fe;">#${c.keywords.map(escapeHtml).join(" #")}</div>
            <div class="tarot-body">${escapeHtml(c.meaning)}</div>
            <div class="tarot-adv">오늘의 행동: ${escapeHtml(c.advice)}</div>
          </div>
        `).join("")}
      </div>
    `;
    box.scrollIntoView({ behavior: isReducedMotion() ? "auto" : "smooth", block: "nearest" });
  }

  document.querySelectorAll(".tarot-draw-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      if (tarotBusy) return;
      const spread = btn.dataset.spread || "one";
      const needCount = spread === "one" ? 1 : 3;
      const question = $("tarotQuestion")?.value.trim() || "";
      const stageBox = $("tarotStageBox");
      const resultBox = $("tarotResultBox");
      const deckSeed = Math.floor(Math.random() * 2_000_000_000) + 1;
      if (resultBox) resultBox.innerHTML = "";
      if (!stageBox || isReducedMotion()) {
        await revealTarotResult(spread, question, Array.from({ length: needCount }, (_, i) => i), deckSeed, false);
        return;
      }

      tarotBusy = true;
      document.querySelectorAll(".tarot-draw-btn").forEach((b) => { b.disabled = true; });
      const flow = createCancellableWait();

      try {
        // 1단계: 안내 문구 + 호흡 고르기 (2.5초)
        stageBox.innerHTML = `
          <div class="tarot-stage-box">
            <div class="tarot-twinkle" style="font-size:2rem; margin-bottom:8px;">🌙 ✦</div>
            <div class="tarot-guide-msg anim-fade-up">진심으로 알고 싶은 부분을 생각하면서,<br/>잠시 호흡을 고르세요...</div>
            <div class="anim-fade-up" style="font-size:0.82rem; color:#c7d2fe; animation-delay:450ms; margin-bottom:12px;">마음이 차분해지면 12장의 카드를 정성껏 섞어 펼칩니다.</div>
            <button type="button" id="btnTarotSkipCalm" class="btn btn-sm" style="background:rgba(255,255,255,0.16); color:#fff; border-color:rgba(255,255,255,0.35);">건너뛰기</button>
          </div>
        `;
        if ($("btnTarotSkipCalm")) $("btnTarotSkipCalm").addEventListener("click", () => flow.skip());
        await flow.wait(ANIM_TIMING.tarotCalmMs);

        // 2단계: 카드 섞기 3회 (좌우 갈라져 교차 섞기 + 실제 슬롯 순서 재배치 = 3.0초)
        flow.reset();
        let slotOrder = Array.from({ length: 12 }, (_, i) => i);
        stageBox.innerHTML = `
          <div class="tarot-stage-box">
            <div class="tarot-guide-msg" id="tarotShuffleMsg">카드를 정성껏 섞고 있어요... (1 / ${ANIM_TIMING.tarotShuffleRounds})</div>
            <div class="tarot-deck" id="tarotShuffleGrid"></div>
            <button type="button" id="btnTarotSkipShuffle" class="btn btn-sm" style="background:rgba(255,255,255,0.16); color:#fff; border-color:rgba(255,255,255,0.35);">섞기 건너뛰기</button>
          </div>
        `;
        if ($("btnTarotSkipShuffle")) $("btnTarotSkipShuffle").addEventListener("click", () => flow.skip());
        for (let round = 1; round <= ANIM_TIMING.tarotShuffleRounds; round++) {
          if (flow.isSkipped) break;
          if ($("tarotShuffleMsg")) $("tarotShuffleMsg").textContent = `카드를 정성껏 섞고 있어요... (${round} / ${ANIM_TIMING.tarotShuffleRounds})`;
          // 실제 자리 섞기 (Fisher-Yates)
          for (let i = slotOrder.length - 1; i > 0; i--) {
            const j = Math.floor(Math.random() * (i + 1));
            [slotOrder[i], slotOrder[j]] = [slotOrder[j], slotOrder[i]];
          }
          const grid = $("tarotShuffleGrid");
          if (grid) {
            grid.innerHTML = slotOrder.map((slotId, pos) => `
              <div class="tarot-back ${pos % 2 === 0 ? "shuffle-left" : "shuffle-right"}" style="pointer-events:none; animation-delay:${(pos % 6) * 45}ms;">
                <span>✦</span>
                <span style="font-size:0.68rem; opacity:0.8;">${slotId + 1}</span>
              </div>
            `).join("");
          }
          await flow.wait(ANIM_TIMING.tarotShuffleRoundMs);
        }

        // 3단계 + 4단계: 12장 순차 펼치기 (1.5초) → 사용자 직접 선택 대기
        flow.reset();
        const picked = [];
        stageBox.innerHTML = `
          <div class="tarot-stage-box">
            <div class="tarot-guide-msg">마음이 가는 카드 <strong>${needCount}장</strong>을 직접 선택하세요. (<span id="tarotPickCount">0</span>/${needCount})</div>
            <div class="tarot-deck" id="tarotDeckGrid">
              ${slotOrder.map((slotId, pos) => `
                <button type="button" class="tarot-back spreading" data-slot="${slotId}" style="animation-delay:${pos * ANIM_TIMING.tarotSpreadStepMs}ms;" aria-label="${slotId + 1}번 타로 카드 선택">
                  <span>✦</span>
                  <span style="font-size:0.68rem; opacity:0.8;">${slotId + 1}</span>
                </button>
              `).join("")}
            </div>
            <div style="display:flex; justify-content:center; gap:8px; flex-wrap:wrap;">
              <button type="button" id="btnTarotReveal" class="btn btn-primary" disabled style="min-height:44px;">선택한 카드 열기 ✦</button>
              <button type="button" id="btnTarotQuick" class="btn" style="background:rgba(255,255,255,0.14); color:#fff; border-color:rgba(255,255,255,0.35); min-height:44px;">건너뛰고 바로 보기</button>
            </div>
          </div>
        `;
        await flow.wait(slotOrder.length * ANIM_TIMING.tarotSpreadStepMs);

        $("btnTarotQuick").addEventListener("click", async () => {
          tarotBusy = true;
          document.querySelectorAll(".tarot-draw-btn").forEach((b) => { b.disabled = true; });
          try {
            await revealTarotResult(spread, question, slotOrder.slice(0, needCount), deckSeed, true);
          } finally {
            tarotBusy = false;
            document.querySelectorAll(".tarot-draw-btn").forEach((b) => { b.disabled = false; });
          }
        });
        $("btnTarotReveal").addEventListener("click", async () => {
          if (picked.length !== needCount) return;
          tarotBusy = true;
          document.querySelectorAll(".tarot-draw-btn").forEach((b) => { b.disabled = true; });
          try {
            await revealTarotResult(spread, question, picked, deckSeed, false);
          } finally {
            tarotBusy = false;
            document.querySelectorAll(".tarot-draw-btn").forEach((b) => { b.disabled = false; });
          }
        });
        stageBox.querySelectorAll(".tarot-back").forEach((cardBtn) => {
          cardBtn.addEventListener("click", () => {
            const slot = Number(cardBtn.dataset.slot);
            const existing = picked.indexOf(slot);
            if (existing >= 0) {
              picked.splice(existing, 1);
            } else if (picked.length < needCount) {
              picked.push(slot);
            }
            stageBox.querySelectorAll(".tarot-back").forEach((b) => {
              const s = Number(b.dataset.slot);
              const order = picked.indexOf(s);
              b.classList.toggle("selected", order >= 0);
              const oldBadge = b.querySelector(".tarot-pick-num");
              if (oldBadge) oldBadge.remove();
              if (order >= 0) {
                const badge = document.createElement("span");
                badge.className = "tarot-pick-num";
                badge.textContent = String(order + 1);
                b.appendChild(badge);
              }
            });
            if ($("tarotPickCount")) $("tarotPickCount").textContent = String(picked.length);
            $("btnTarotReveal").disabled = picked.length !== needCount;
          });
        });
      } finally {
        tarotBusy = false;
        document.querySelectorAll(".tarot-draw-btn").forEach((b) => { b.disabled = false; });
      }
    });
  });

  // 2) 주역 64괘 (안내 2s → 엽전 3개 솟구침/낙하 1.6s + 효 확정 0.6s × 6 → 괘 완성 1.5s → 해석 순차 2.4s)
  let ichingBusy = false;

  async function fetchAndRenderIching(method, question, linesVal = null, revealMode = "normal") {
    const box = $("ichingResultBox");
    if (!box) return;
    const flow = createCancellableWait();
    const payload = { method, question };
    if (linesVal && linesVal.length === 6) payload.lines_val = linesVal;
    const fetchPromise = fetch("/api/iching", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }).then((r) => r.json());

    try {
      if (revealMode === "skip" || isReducedMotion()) {
        box.innerHTML = `<div style="color:var(--muted); font-size:0.86rem;">완성된 6효의 괘를 읽고 있어요...</div>`;
        const d = await fetchPromise;
        await renderIchingProgressive(d, box, true);
        return;
      }

      if (revealMode === "time") {
        box.innerHTML = `
          <div class="coin-stage anim-fade-up">
            <div style="font-size:0.9rem; font-weight:800; color:#78510d;">현재 시각의 기운을 읽고 있어요...</div>
            <div class="stage-progress-track"><div class="stage-progress-fill" style="width:72%;"></div></div>
            <button type="button" id="btnIchingSkipTime" class="btn btn-sm" style="margin-top:10px;">건너뛰기</button>
          </div>
        `;
        if ($("btnIchingSkipTime")) $("btnIchingSkipTime").addEventListener("click", () => flow.skip());
        const [d] = await Promise.all([fetchPromise, flow.wait(ANIM_TIMING.ichingTimeMinMs)]);
        await renderIchingProgressive(d, box, flow.isSkipped);
        return;
      }

      box.innerHTML = `
        <div class="coin-stage anim-fade-up">
          <div style="font-size:0.9rem; font-weight:800; color:#78510d;">6효가 모두 완성되었습니다. 본괘와 변효를 연결하고 있어요...</div>
          <button type="button" id="btnIchingSkipComplete" class="btn btn-sm" style="margin-top:10px;">건너뛰기</button>
        </div>
      `;
      if ($("btnIchingSkipComplete")) $("btnIchingSkipComplete").addEventListener("click", () => flow.skip());
      const [d] = await Promise.all([fetchPromise, flow.wait(ANIM_TIMING.ichingCompleteMs)]);
      await renderIchingProgressive(d, box, flow.isSkipped);
    } catch (err) {
      box.innerHTML = `<div class="notice-banner">주역 계산 오류: ${escapeHtml(err.message)}</div>`;
    }
  }

  async function renderIchingProgressive(d, box, immediate = false) {
    const o = d.original;
    const c = d.changed;
    const flow = createCancellableWait();
    if (immediate || isReducedMotion()) flow.skip();

    const linesHtml = d.lines.map((l) => `
      <div class="hex-line ${l.is_moving ? "moving" : ""}" title="${escapeHtml(l.label)}">
        ${l.is_yang
          ? `<span class="hex-bar yang"></span>`
          : `<span class="hex-bar yin"></span><span class="hex-bar yin"></span>`}
      </div>
    `).join("");

    box.innerHTML = `
      <div class="tarot-interp-block" style="font-size:0.82rem; color:#475569; background:#f8fafc; border:1px solid #e2e8f0; border-radius:10px; padding:9px 12px; margin-bottom:10px; display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap;">
        <span><strong>${escapeHtml(d.method_note || "")}</strong> · ${escapeHtml(d.term_guide || "")}</span>
        ${!flow.isSkipped ? `<button type="button" id="btnIchingSkipInterp" class="btn btn-sm">건너뛰기</button>` : ""}
      </div>
      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(230px, 1fr)); gap:12px;">
        <div class="tarot-interp-block" style="background:#f8fafc; border:1px solid #cbd5e1; border-radius:14px; padding:16px; text-align:center;">
          <div style="font-size:0.76rem; color:#475569; font-weight:700;">본괘 (현재 흐름) · 제${o.number}괘</div>
          <div style="font-size:1.25rem; font-weight:800; color:#0f172a; margin:4px 0;">${escapeHtml(o.name)} (${escapeHtml(o.hanja)}) <span class="badge">${escapeHtml(o.grade)}</span></div>
          <div style="font-size:0.78rem; color:#475569;">상괘 ${escapeHtml(o.upper_trigram)} / 하괘 ${escapeHtml(o.lower_trigram)}</div>
          <div class="hex-lines">${linesHtml}</div>
          <div style="font-size:0.75rem; color:#dc2626; font-weight:700;">${d.moving_lines.length ? `변효(빨간 선): ${d.moving_lines.join(", ")}효` : "변효 없음 (본괘 그대로 유지)"}</div>
        </div>
        <div style="background:#ffffff; border:1px solid #cbd5e1; border-radius:14px; padding:16px; display:flex; flex-direction:column; gap:10px;">
          <div class="tarot-interp-block">
            <div style="font-size:0.86rem; font-weight:800; color:#1d4ed8;">본괘 풀이</div>
            <div style="font-size:0.88rem; color:#0f172a; line-height:1.6; margin-top:4px;">${escapeHtml(o.meaning)}</div>
          </div>
          <div class="tarot-interp-block" style="font-size:0.82rem; color:#475569;">${escapeHtml(d.moving_note || "")}</div>
          ${c ? `
            <div class="tarot-interp-block" style="margin-top:2px; padding-top:8px; border-top:1px dashed #cbd5e1;">
              <div style="font-size:0.84rem; font-weight:800; color:#0f766e;">지괘 (변화 후 결과): 제${c.number}괘 ${escapeHtml(c.name)} (${escapeHtml(c.hanja)}) · ${escapeHtml(c.grade)}</div>
              <div style="font-size:0.84rem; color:#1e293b; margin-top:4px; line-height:1.55;">${escapeHtml(c.meaning)}</div>
            </div>
          ` : ""}
          <div class="tarot-interp-block action-tip-box"><strong>행동 조언:</strong> ${escapeHtml(o.advice)}</div>
        </div>
      </div>
    `;

    if ($("btnIchingSkipInterp")) {
      $("btnIchingSkipInterp").addEventListener("click", () => flow.skip());
    }
    const blocks = Array.from(box.querySelectorAll(".tarot-interp-block"));
    for (let i = 0; i < blocks.length; i++) {
      blocks[i].classList.add("visible");
      if (i < blocks.length - 1) await flow.wait(ANIM_TIMING.ichingInterpStepMs);
    }
    if ($("btnIchingSkipInterp")) $("btnIchingSkipInterp").classList.add("hidden");
    box.scrollIntoView({ behavior: isReducedMotion() ? "auto" : "smooth", block: "nearest" });
  }

  document.querySelectorAll(".iching-cast-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      if (ichingBusy) return;
      const method = btn.dataset.method || "coin";
      const question = $("ichingQuestion")?.value.trim() || "";
      const stageBox = $("ichingStageBox");
      const resultBox = $("ichingResultBox");
      if (resultBox) resultBox.innerHTML = "";

      if (method === "time" || !stageBox || isReducedMotion()) {
        if (stageBox) stageBox.innerHTML = "";
        ichingBusy = true;
        document.querySelectorAll(".iching-cast-btn").forEach((b) => { b.disabled = true; });
        try {
          await fetchAndRenderIching(method === "time" ? "time" : "coin", question, null, method === "time" ? "time" : "skip");
        } finally {
          ichingBusy = false;
          document.querySelectorAll(".iching-cast-btn").forEach((b) => { b.disabled = false; });
        }
        return;
      }

      // 엽전 3개 6회 던지기 연출 (수동 / 자동 모두 연출 포함 · 건너뛰기 시 1초 이내 즉시 완료)
      const thrownLines = [];
      let spinning = false;
      const guideFlow = createCancellableWait();
      const autoFlow = createCancellableWait();

      const renderCoinStage = (
        lastCoins = [3, 3, 2],
        lastNote = "엽전 앞면(통보)=양(3), 뒷면=음(2) · 합이 6(노음)·9(노양)이면 변효예요.",
        isSpinningNow = false,
        justAddedIdx = -1,
        autoRunning = false,
      ) => {
        const stepNum = thrownLines.length;
        const builtHtml = thrownLines.map((v, i) => {
          const isYang = v === 7 || v === 9;
          const isMov = v === 6 || v === 9;
          return `<div class="hex-line ${isMov ? "moving" : ""} ${i === justAddedIdx ? "newly-drawn" : ""}" title="${i + 1}효">${isYang ? `<span class="hex-bar yang"></span>` : `<span class="hex-bar yin"></span><span class="hex-bar yin"></span>`}</div>`;
        }).join("");

        stageBox.innerHTML = `
          <div class="coin-stage">
            <div style="font-size:0.88rem; font-weight:800; color:#78510d;">
              ${stepNum < 6 ? `제 ${stepNum + 1}효를 뽑을 차례입니다 (${stepNum} / 6 완료)` : "6효가 모두 완성되었습니다!"}
            </div>
            <div class="coin-row" id="coinRow">
              ${lastCoins.map((cv, cIdx) => `
                <div class="brass-coin ${cv === 2 ? "back" : ""} ${isSpinningNow ? "spinning" : ""}" style="${isSpinningNow ? `animation-delay:${cIdx * 150}ms;` : ""}">
                  <span>${cv === 3 ? "앞면" : "뒷면"}</span>
                  <span style="font-size:0.68rem;">${cv === 3 ? "양(3)" : "음(2)"}</span>
                </div>
              `).join("")}
            </div>
            <div style="font-size:0.78rem; color:#57534e; margin-bottom:10px;">${escapeHtml(lastNote)}</div>
            ${thrownLines.length ? `<div class="hex-lines" style="min-height:20px;">${builtHtml}</div>` : ""}
            <div style="display:flex; justify-content:center; gap:8px; flex-wrap:wrap; margin-top:10px;">
              ${stepNum < 6 ? `<button type="button" id="btnTossCoin" class="btn btn-primary" ${spinning || autoRunning ? "disabled" : ""} style="min-height:44px;">◎ 엽전 던지기 (${stepNum + 1}/6)</button>` : ""}
              ${stepNum < 6 ? `<button type="button" id="btnTossAuto" class="btn" ${spinning || autoRunning ? "disabled" : ""} style="min-height:44px;">⚡ 나머지 자동 던지기</button>` : ""}
              ${stepNum < 6 ? `<button type="button" id="btnTossInstantSkip" class="btn btn-sm" style="min-height:44px;">건너뛰기</button>` : ""}
            </div>
          </div>
        `;

        const runOneToss = async (throwMs = ANIM_TIMING.ichingCoinThrowMs, revealMs = ANIM_TIMING.ichingLineRevealMs) => {
          spinning = true;
          renderCoinStage(lastCoins, `${thrownLines.length + 1}효 엽전을 던지고 있어요...`, true, -1, autoRunning);
          await new Promise((r) => setTimeout(r, throwMs));
          const coins = [0, 1, 2].map(() => (Math.random() < 0.5 ? 3 : 2));
          const sum = coins[0] + coins[1] + coins[2];
          thrownLines.push(sum);
          const lbl = sum === 9 ? "노양(변효 · 양→음)" : sum === 6 ? "노음(변효 · 음→양)" : sum === 7 ? "소양(양효)" : "소음(음효)";
          spinning = false;
          renderCoinStage(coins, `${thrownLines.length}효 확정: 합 ${sum} → ${lbl}`, false, thrownLines.length - 1, autoRunning);
          await new Promise((r) => setTimeout(r, revealMs));
        };

        if ($("btnTossCoin")) {
          $("btnTossCoin").addEventListener("click", async () => {
            if (spinning || thrownLines.length >= 6) return;
            await runOneToss(ANIM_TIMING.ichingCoinThrowMs, ANIM_TIMING.ichingLineRevealMs);
            if (thrownLines.length === 6) {
              await fetchAndRenderIching("coin", question, thrownLines, "normal");
            }
          });
        }
        if ($("btnTossAuto")) {
          $("btnTossAuto").addEventListener("click", async () => {
            if (spinning || thrownLines.length >= 6) return;
            while (thrownLines.length < 6 && !autoFlow.isSkipped) {
              spinning = true;
              const coins = [0, 1, 2].map(() => (Math.random() < 0.5 ? 3 : 2));
              renderCoinStage(coins, `${thrownLines.length + 1}효 엽전을 던지고 있어요...`, true, -1, true);
              await autoFlow.wait(Math.round(ANIM_TIMING.ichingAutoStepMs * 0.68));
              if (autoFlow.isSkipped) break;
              const sum = coins[0] + coins[1] + coins[2];
              thrownLines.push(sum);
              const lbl = sum === 9 ? "노양(변효 · 양→음)" : sum === 6 ? "노음(변효 · 음→양)" : sum === 7 ? "소양(양효)" : "소음(음효)";
              spinning = false;
              renderCoinStage(coins, `${thrownLines.length}효 확정: 합 ${sum} → ${lbl}`, false, thrownLines.length - 1, true);
              await autoFlow.wait(Math.round(ANIM_TIMING.ichingAutoStepMs * 0.32));
            }
            spinning = false;
            if (!autoFlow.isSkipped && thrownLines.length === 6) {
              await fetchAndRenderIching("coin", question, thrownLines, "normal");
            }
          });
        }
        if ($("btnTossInstantSkip")) {
          $("btnTossInstantSkip").addEventListener("click", async () => {
            autoFlow.skip();
            spinning = false;
            while (thrownLines.length < 6) {
              thrownLines.push([0, 1, 2].reduce((acc) => acc + (Math.random() < 0.5 ? 3 : 2), 0));
            }
            renderCoinStage([3, 2, 3], "6효를 모두 완성했습니다!", false, 5, false);
            await fetchAndRenderIching("coin", question, thrownLines, "skip");
          });
        }
      };

      // 1단계: 안내 문구 (2.0초, 건너뛰기 가능)
      ichingBusy = true;
      document.querySelectorAll(".iching-cast-btn").forEach((b) => { b.disabled = true; });
      try {
        stageBox.innerHTML = `
          <div class="coin-stage anim-fade-up">
            <div style="font-size:1.5rem; margin-bottom:6px;">☯</div>
            <div style="font-size:0.92rem; font-weight:800; color:#78510d; margin-bottom:6px;">질문을 마음에 떠올리며 엽전을 던지세요.</div>
            <div style="font-size:0.8rem; color:#57534e; margin-bottom:10px;">앞면(통보)=양(3), 뒷면=음(2) · 여섯 번 던져 아래(1효)부터 괘를 완성합니다.</div>
            <button type="button" id="btnIchingSkipGuide" class="btn btn-sm">건너뛰기</button>
          </div>
        `;
        if ($("btnIchingSkipGuide")) $("btnIchingSkipGuide").addEventListener("click", () => guideFlow.skip());
        await guideFlow.wait(ANIM_TIMING.ichingGuideMs);

        renderCoinStage();
        if (method === "instant") {
          // "한 번에 6회 던지기"도 0.95초 간격 자동 연출 재생 (합계 8초 이상 · 건너뛰기 시 즉시 중단)
          while (thrownLines.length < 6 && !autoFlow.isSkipped) {
            const coins = [0, 1, 2].map(() => (Math.random() < 0.5 ? 3 : 2));
            renderCoinStage(coins, `${thrownLines.length + 1}효 엽전을 던지고 있어요...`, true, -1, true);
            await autoFlow.wait(Math.round(ANIM_TIMING.ichingAutoStepMs * 0.68));
            if (autoFlow.isSkipped) break;
            const sum = coins[0] + coins[1] + coins[2];
            thrownLines.push(sum);
            const lbl = sum === 9 ? "노양(변효 · 양→음)" : sum === 6 ? "노음(변효 · 음→양)" : sum === 7 ? "소양(양효)" : "소음(음효)";
            renderCoinStage(coins, `${thrownLines.length}효 확정: 합 ${sum} → ${lbl}`, false, thrownLines.length - 1, true);
            await autoFlow.wait(Math.round(ANIM_TIMING.ichingAutoStepMs * 0.32));
          }
          if (!autoFlow.isSkipped && thrownLines.length === 6) {
            await fetchAndRenderIching("coin", question, thrownLines, "normal");
          }
        }
      } finally {
        ichingBusy = false;
        document.querySelectorAll(".iching-cast-btn").forEach((b) => { b.disabled = false; });
      }
    });
  });

  // 기문·대육임 점시 입력 헬퍼 (한국 시간 기본값 + 사주 일간 자동 연결)
  function getLocalDatetimeInputValue() {
    const now = new Date();
    const pad = (n) => String(n).padStart(2, "0");
    return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}T${pad(now.getHours())}:${pad(now.getMinutes())}`;
  }
  function parseHoraryDateTime(inputEl) {
    const val = inputEl?.value;
    if (!val || !val.includes("T")) return {};
    const [dPart, tPart] = val.split("T");
    const [y, m, d] = dPart.split("-").map(Number);
    const [h, mi] = tPart.split(":").map(Number);
    if (!y || !m || !d || Number.isNaN(h) || Number.isNaN(mi)) return {};
    return { year: y, month: m, day: d, hour: h, minute: mi };
  }
  function getPersonalDayGan(linkCheckboxEl) {
    if (!linkCheckboxEl?.checked) return null;
    const gan = currentManseryeokData?.pillars?.day?.gan;
    return gan || null;
  }
  if ($("qimenDateTime") && !$("qimenDateTime").value) $("qimenDateTime").value = getLocalDatetimeInputValue();
  if ($("liurenDateTime") && !$("liurenDateTime").value) $("liurenDateTime").value = getLocalDatetimeInputValue();
  if ($("btnQimenNow")) $("btnQimenNow").addEventListener("click", () => { if ($("qimenDateTime")) $("qimenDateTime").value = getLocalDatetimeInputValue(); });
  if ($("btnLiurenNow")) $("btnLiurenNow").addEventListener("click", () => { if ($("liurenDateTime")) $("liurenDateTime").value = getLocalDatetimeInputValue(); });

  // 3) 기문둔갑 9궁 포국
  if ($("btnRunQimen")) {
    $("btnRunQimen").addEventListener("click", async () => {
      const question = $("qimenQuestion")?.value.trim() || "";
      const category = $("qimenCategory")?.value || "general";
      const dtPayload = parseHoraryDateTime($("qimenDateTime"));
      const personalDayGan = getPersonalDayGan($("qimenLinkSaju"));
      const box = $("qimenResultBox");
      if (!box) return;
      const flow = createCancellableWait();
      box.innerHTML = `<div class="coin-stage anim-fade-up"><div style="color:#1e293b; font-weight:700; font-size:0.86rem;">선택하신 시각의 9궁 기문 방위와 용신을 읽고 있어요...</div><div class="stage-progress-track"><div class="stage-progress-fill" style="width:76%;"></div></div></div>`;
      try {
        const fetchPromise = fetch("/api/qimen", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ ...dtPayload, question, category, personal_day_gan: personalDayGan }),
        }).then((r) => r.json());
        const [d] = await Promise.all([fetchPromise, flow.wait(ANIM_TIMING.otherMinLoadMs)]);
        const sp = d.self_palace || {};
        const yp = d.yongshen_palace || {};
        box.innerHTML = `
          <div class="anim-fade-up" style="background:#f8fafc; border:1px solid #cbd5e1; border-radius:12px; padding:12px 14px; font-size:0.83rem; margin-bottom:10px;">
            <div style="font-size:0.75rem; color:#475569; margin-bottom:4px;"><strong>포국 기준:</strong> ${escapeHtml(d.basis_label || d.datetime)}</div>
            <div style="font-size:0.76rem; color:#1d4ed8; font-weight:700; margin-bottom:6px;">
              ${escapeHtml(d.personal_basis || "")} · 순공(${escapeHtml((d.xunkong || []).join("·"))}) · 마성(${escapeHtml(d.maxing || "-")})
            </div>
            <div style="margin-top:4px; color:#0f172a; line-height:1.6; font-weight:600;">${escapeHtml(d.overall_advice)}</div>
            <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(210px, 1fr)); gap:8px; margin-top:10px;">
              <div style="background:#ffffff; border:1px solid #e2e8f0; border-radius:10px; padding:9px 11px;">
                <div style="font-size:0.74rem; color:#475569; font-weight:700;">본인 궁 (${d.personal_connected ? "내 사주 연결됨" : "점시 일간 기준"})</div>
                <div style="font-weight:800; color:#0f172a; margin-top:2px;">${escapeHtml(sp.name || "-")} · ${escapeHtml(sp.direction || "")} <span class="badge">${escapeHtml(sp.grade || "")}</span></div>
                <div style="font-size:0.76rem; color:#475569; margin-top:2px;">${escapeHtml(sp.door || "")} · ${escapeHtml(sp.star || "")} · ${escapeHtml(sp.god || "")}</div>
              </div>
              <div style="background:#ffffff; border:1px solid #bfdbfe; border-radius:10px; padding:9px 11px;">
                <div style="font-size:0.74rem; color:#1d4ed8; font-weight:700;">질문 용신 · ${escapeHtml(d.category_label || "일반")}</div>
                <div style="font-weight:800; color:#0f172a; margin-top:2px;">${escapeHtml(yp.name || "-")} · ${escapeHtml(yp.direction || "")} <span class="badge">${escapeHtml(yp.grade || "")}</span></div>
                <div style="font-size:0.76rem; color:#475569; margin-top:2px;">${escapeHtml(yp.door || "")} · ${escapeHtml(yp.star || "")} · ${escapeHtml(yp.god || "")}</div>
              </div>
            </div>
            <div style="margin-top:8px; font-size:0.78rem; color:#15803d; font-weight:700;">길방: ${escapeHtml((d.good_directions || []).join(", ") || "중립 흐름")}</div>
            <div style="font-size:0.78rem; color:#b91c1c; font-weight:600;">주의 방위: ${escapeHtml((d.caution_directions || []).join(", ") || "특이 주의 방위 없음")}</div>
          </div>
          <div class="qimen-grid anim-fade-up">
            ${(d.grid || []).map((cell) => {
              const cls = cell.palace === 5 ? "center" : (cell.grade === "대길" || cell.grade === "길") ? "good" : cell.grade === "주의" ? "caution" : "";
              const tags = [
                cell.palace === sp.palace ? "본인" : "",
                cell.palace === yp.palace ? "용신" : "",
                cell.is_xunkong ? "공망" : "",
                cell.is_maxing ? "마성" : "",
                cell.is_menpo ? "문박" : "",
                cell.pattern ? cell.pattern.split("(")[0] : "",
              ].filter(Boolean);
              return `
                <div class="qimen-cell ${cls}">
                  <div class="qimen-head"><span>${escapeHtml(cell.direction)}</span><span>${escapeHtml(cell.grade)}</span></div>
                  <div><strong>${escapeHtml(cell.door)}</strong> · ${escapeHtml(cell.star)}</div>
                  <div style="color:#475569;">${escapeHtml(cell.god)} · 천${escapeHtml(cell.heaven_stem)}/지${escapeHtml(cell.earth_stem)}</div>
                  ${tags.length ? `<div style="margin-top:3px; display:flex; gap:3px; flex-wrap:wrap;">${tags.map((t) => `<span class="badge" style="font-size:0.65rem; padding:1px 5px;">${escapeHtml(t)}</span>`).join("")}</div>` : ""}
                  <div style="margin-top:4px; color:#1e293b;">${escapeHtml(cell.summary)}</div>
                </div>
              `;
            }).join("")}
          </div>
          <div style="font-size:0.75rem; color:var(--muted); margin-top:8px;">※ ${escapeHtml(d.disclaimer || "")}</div>
        `;
      } catch (err) {
        box.innerHTML = `<div class="notice-banner">기문둔갑 포국 오류: ${escapeHtml(err.message)}</div>`;
      }
    });
  }

  // 4) 대육임 사과·삼전 포국 (구종법 전체)
  if ($("btnRunLiuren")) {
    $("btnRunLiuren").addEventListener("click", async () => {
      const question = $("liurenQuestion")?.value.trim() || "";
      const category = $("liurenCategory")?.value || "general";
      const dtPayload = parseHoraryDateTime($("liurenDateTime"));
      const personalDayGan = getPersonalDayGan($("liurenLinkSaju"));
      const box = $("liurenResultBox");
      if (!box) return;
      const flow = createCancellableWait();
      box.innerHTML = `<div class="coin-stage anim-fade-up"><div style="color:#1e293b; font-weight:700; font-size:0.86rem;">월장가시 사과와 구종법 삼전의 흐름을 풀고 있어요...</div><div class="stage-progress-track"><div class="stage-progress-fill" style="width:76%;"></div></div></div>`;
      try {
        const fetchPromise = fetch("/api/liuren", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ ...dtPayload, question, category, personal_day_gan: personalDayGan }),
        }).then((r) => r.json());
        const [d] = await Promise.all([fetchPromise, flow.wait(ANIM_TIMING.otherMinLoadMs)]);
        box.innerHTML = `
          <div class="anim-fade-up" style="background:#f8fafc; border:1px solid #cbd5e1; border-radius:12px; padding:12px 14px; font-size:0.83rem; margin-bottom:12px;">
            <div style="font-size:0.75rem; color:#475569; margin-bottom:4px;"><strong>포국 기준:</strong> ${escapeHtml(d.basis_label || d.datetime)}</div>
            <div style="font-size:0.76rem; color:#1d4ed8; font-weight:700; margin-bottom:6px;">
              ${escapeHtml(d.personal_basis || "")} · 일진 ${escapeHtml(d.day_pillar)} · ${escapeHtml(d.hour_branch)} · 공망(${escapeHtml((d.kongwang || []).join("·"))})
            </div>
            <span class="badge" style="margin-top:2px;">${escapeHtml(d.keti)}</span>
            <div style="margin-top:8px; color:#0f172a; font-weight:600; line-height:1.6;">${escapeHtml(d.verdict)}</div>
          </div>
          <div style="font-size:0.84rem; font-weight:800; color:#1d4ed8; margin-bottom:6px;">삼전 (사건의 시작 → 진행 → 결말)</div>
          <div class="anim-fade-up" style="display:grid; grid-template-columns:repeat(auto-fit, minmax(200px, 1fr)); gap:10px; margin-bottom:12px;">
            ${(d.transmissions || []).map((t) => `
              <div style="background:#ffffff; border:1px solid #cbd5e1; border-radius:12px; padding:12px;">
                <div style="font-size:0.76rem; color:#475569; font-weight:700;">${escapeHtml(t.stage)} · ${escapeHtml(t.liuqin || "")}</div>
                <div style="font-size:0.98rem; font-weight:800; color:#0f172a; margin:3px 0;">
                  ${escapeHtml(t.ji)} · ${escapeHtml(t.general)}
                  <span class="badge">${escapeHtml(t.grade)}</span>
                  ${t.is_kongwang ? `<span class="badge" style="background:#fef2f2; color:#b91c1c; border-color:#fecaca;">공망</span>` : ""}
                </div>
                <div style="font-size:0.81rem; color:#1e293b; line-height:1.55;">${escapeHtml(t.desc)}</div>
              </div>
            `).join("")}
          </div>
          <div style="font-size:0.84rem; font-weight:800; color:#1e293b; margin-bottom:6px;">사과 (나와 상대의 입장)</div>
          <div class="anim-fade-up" style="display:grid; grid-template-columns:repeat(auto-fit, minmax(150px, 1fr)); gap:8px;">
            ${(d.lessons || []).map((l) => `
              <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:10px; padding:9px 11px; font-size:0.8rem;">
                <div style="color:#475569; font-weight:700;">${escapeHtml(l.name)}</div>
                <div style="font-weight:800; color:#0f172a; margin-top:2px;">상 ${escapeHtml(l.top)} / 하 ${escapeHtml(l.bottom)}</div>
                <div style="color:#1d4ed8; font-size:0.75rem;">${escapeHtml(l.general)} (${escapeHtml(l.grade)})</div>
              </div>
            `).join("")}
          </div>
          <div style="font-size:0.75rem; color:var(--muted); margin-top:8px;">※ ${escapeHtml(d.disclaimer || "")}</div>
        `;
      } catch (err) {
        box.innerHTML = `<div class="notice-banner">대육임 포국 오류: ${escapeHtml(err.message)}</div>`;
      }
    });
  }

  // 5) 심리테스트 3종 (문항 전환 애니메이션 · 뒤로가기 · 결과 공유 카드 복사)
  async function loadPsychTests() {
    const listEl = $("psychTestList");
    if (!listEl) return;
    try {
      const res = await fetch("/api/psych/tests");
      const d = await res.json();
      psychTestsCache = d.tests || [];
      renderPsychList();
    } catch (err) {
      listEl.innerHTML = `<div class="notice-banner">심리테스트 로드 오류: ${escapeHtml(err.message)}</div>`;
    }
  }

  function renderPsychList() {
    const listEl = $("psychTestList");
    if (!listEl || !psychTestsCache) return;
    $("psychRunner").classList.add("hidden");
    $("psychResult").classList.add("hidden");
    listEl.classList.remove("hidden");
    listEl.innerHTML = psychTestsCache.map((t) => `
      <div class="psych-card anim-fade-up" data-tid="${escapeHtml(t.id)}">
        <div style="display:flex; justify-content:space-between; align-items:center; gap:8px;">
          <strong style="font-size:0.98rem; color:#0f172a;">${escapeHtml(t.title)}</strong>
          <span class="badge">${escapeHtml(t.duration)}</span>
        </div>
        <div style="font-size:0.84rem; color:#4b5563; margin-top:5px;">${escapeHtml(t.subtitle)}</div>
      </div>
    `).join("");
    listEl.querySelectorAll(".psych-card").forEach((card) => {
      card.addEventListener("click", () => startPsychTest(card.dataset.tid));
    });
  }

  function startPsychTest(testId) {
    const test = (psychTestsCache || []).find((t) => t.id === testId);
    if (!test) return;
    const answers = [];
    let qIdx = 0;
    $("psychTestList").classList.add("hidden");
    $("psychResult").classList.add("hidden");
    const runner = $("psychRunner");
    runner.classList.remove("hidden");

    const renderQ = () => {
      const q = test.questions[qIdx];
      const pct = Math.round(((qIdx + 1) / test.questions.length) * 100);
      runner.innerHTML = `
        <div class="anim-fade-up">
          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px; gap:8px;">
            <strong style="font-size:0.9rem; color:#1d4ed8;">${escapeHtml(test.title)} (${qIdx + 1} / ${test.questions.length})</strong>
            <div style="display:flex; gap:6px;">
              ${qIdx > 0 ? `<button type="button" id="btnPsychPrev" class="btn btn-sm">← 이전</button>` : ""}
              <button type="button" id="btnPsychBack" class="btn btn-sm">목록</button>
            </div>
          </div>
          <div class="score-bar" style="margin-bottom:14px;"><div class="score-fill" style="width:${pct}%;"></div></div>
          <div style="font-size:1.02rem; font-weight:800; color:#0f172a; margin-bottom:12px;">Q${qIdx + 1}. ${escapeHtml(q.q)}</div>
          <div>
            ${q.options.map((o, idx) => `<button type="button" class="psych-opt-btn" data-idx="${idx}">${escapeHtml(o.label)}</button>`).join("")}
          </div>
        </div>
      `;
      $("btnPsychBack").addEventListener("click", renderPsychList);
      if ($("btnPsychPrev")) {
        $("btnPsychPrev").addEventListener("click", () => {
          if (qIdx > 0) {
            answers.pop();
            qIdx -= 1;
            renderQ();
          }
        });
      }
      runner.querySelectorAll(".psych-opt-btn").forEach((b) => {
        b.addEventListener("click", async () => {
          b.classList.add("picked");
          answers.push(q.options[Number(b.dataset.idx)].key);
          qIdx += 1;
          const goNext = async () => {
            if (qIdx < test.questions.length) {
              renderQ();
            } else {
              const flow = createCancellableWait();
              const fetchPromise = fetch("/api/psych/score", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ test_id: test.id, answers }),
              }).then((r) => r.json());

              if (!isReducedMotion()) {
                runner.innerHTML = `
                  <div class="coin-stage anim-fade-up" style="padding:24px 16px;">
                    <div style="font-size:0.96rem; font-weight:800; color:#1e3a8a; margin-bottom:6px;">답변을 모아 성향을 읽고 있어요...</div>
                    <div style="font-size:0.8rem; color:#475569;">선택하신 패턴과 기질 균형을 정리하는 중입니다.</div>
                    <div class="stage-progress-track"><div class="stage-progress-fill anim-bar-grow" style="width:100%; animation-duration:${ANIM_TIMING.psychAnalyzeMs}ms;"></div></div>
                    <button type="button" id="btnPsychSkipAnalyze" class="btn btn-sm" style="margin-top:12px;">건너뛰기</button>
                  </div>
                `;
                if ($("btnPsychSkipAnalyze")) $("btnPsychSkipAnalyze").addEventListener("click", () => flow.skip());
              }

              const [data] = await Promise.all([fetchPromise, flow.wait(ANIM_TIMING.psychAnalyzeMs)]);
              runner.classList.add("hidden");
              const rBox = $("psychResult");
              rBox.classList.remove("hidden");
              rBox.innerHTML = `
                <div class="anim-flip-in">
                  <div class="persona-hero" style="margin-bottom:14px;">
                    <div class="persona-eyebrow">${escapeHtml(data.test_title)} 결과 카드</div>
                    <h2 class="persona-title">${escapeHtml(data.result.name)}</h2>
                    <p class="persona-sub">${escapeHtml(data.result.soft_headline || data.result.badge)}</p>
                  </div>
                  <div style="font-size:0.92rem; color:#0f172a; line-height:1.65; margin-bottom:12px;">${escapeHtml(data.result.desc)}</div>
                  <div class="action-tip-box" style="margin-bottom:14px;"><strong>맞춤 행동 팁:</strong> ${escapeHtml(data.result.tip)}</div>
                  <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(150px, 1fr)); gap:8px; margin-bottom:14px;">
                    ${data.breakdown.map((b) => `
                      <div class="score-card">
                        <div class="score-head"><span class="score-label">${escapeHtml(b.name)}</span><span class="score-val">${b.percent}%</span></div>
                        <div class="score-bar"><div class="score-fill anim-bar-grow" style="width:${b.percent}%;"></div></div>
                      </div>
                    `).join("")}
                  </div>
                  <div style="display:flex; gap:8px; flex-wrap:wrap;">
                    <button type="button" id="btnPsychCopy" class="btn btn-primary" style="min-height:44px;">📋 결과 복사하기</button>
                    <button type="button" id="btnPsychRestart" class="btn" style="min-height:44px;">다른 심리테스트 해보기</button>
                  </div>
                </div>
              `;
              $("btnPsychCopy").addEventListener("click", async () => {
                const shareTxt = `[${data.test_title} 결과]\n${data.result.name} (${data.result.badge})\n${data.result.desc}\n실천 팁: ${data.result.tip}`;
                await navigator.clipboard.writeText(shareTxt);
                showToast("심리테스트 결과 카드가 복사되었습니다!");
              });
              $("btnPsychRestart").addEventListener("click", renderPsychList);
            }
          };
          if (isReducedMotion()) goNext();
          else setTimeout(goNext, 160);
        });
      });
    };
    renderQ();
  }

  let currentEstimatedSijin = null;

  function showEstimatedBadge(sijinObj) {
    const badge = $("estimatedTimeBadge");
    if (!badge) return;
    if (!sijinObj) {
      badge.classList.add("hidden");
      badge.innerHTML = "";
      return;
    }
    badge.classList.remove("hidden");
    badge.innerHTML = `
      <span>이 풀이는 태어난 시간 찾기 결과(<strong>${escapeHtml(sijinObj.label)} 추정</strong>)를 적용해 본 거예요. 실제 출생 시간과 다르면 시주 관련 내용(자녀·말년 등)은 달라질 수 있어요.</span>
      <button type="button" id="btnRevertThreePillar" class="btn btn-sm" style="background:#ffffff; border-color:#f59e0b; color:#92400e;">생년월일만으로 다시 보기</button>
    `;
    $("btnRevertThreePillar").addEventListener("click", () => {
      currentEstimatedSijin = null;
      showEstimatedBadge(null);
      $("unknownTime").checked = true;
      $("hour").disabled = true;
      $("minute").disabled = true;
      $("sajuForm").dispatchEvent(new Event("submit", { cancelable: true }));
    });
  }

  $("unknownTime").addEventListener("change", () => {
    const unk = $("unknownTime").checked;
    if ($("unknownTimeGuide")) $("unknownTimeGuide").classList.toggle("hidden", !unk);
    if (unk) {
      currentEstimatedSijin = null;
      showEstimatedBadge(null);
    }
  });

  if ($("btnRunThreePillar")) {
    $("btnRunThreePillar").addEventListener("click", () => {
      currentEstimatedSijin = null;
      showEstimatedBadge(null);
      if ($("birthTimeFinderCard")) $("birthTimeFinderCard").classList.add("hidden");
      $("unknownTime").checked = true;
      $("hour").disabled = true;
      $("minute").disabled = true;
      $("sajuForm").dispatchEvent(new Event("submit", { cancelable: true }));
    });
  }

  function openBirthTimeFinder() {
    const card = $("birthTimeFinderCard");
    if (!card) return;
    card.classList.remove("hidden");
    let approxPeriod = "all";
    let questions = [];
    let answers = {};
    let qIdx = 0;

    const getBaseBirthPayload = () => ({
      year: Number($("year").value),
      month: Number($("month").value),
      day: Number($("day").value),
      gender: $("gender").value,
      calendar_type: $("calendarType").value,
      approx_period: approxPeriod,
      apply_dst: true,
    });

    const renderStart = () => {
      const periods = [
        { k: "all", label: "전혀 모르겠어요" },
        { k: "dawn", label: "새벽 (23~05시)" },
        { k: "morning", label: "아침 (05~09시)" },
        { k: "day", label: "낮 (09~17시)" },
        { k: "evening", label: "저녁·밤 (17~23시)" },
      ];
      card.innerHTML = `
        <div class="anim-fade-up">
          <div class="card-title">
            <span>🔍 태어난 시간 찾기</span>
            <span class="badge">약 2분 · 8문항</span>
          </div>
          <div style="font-size:0.88rem; color:#1e293b; line-height:1.65; margin-bottom:12px;">
            사주에서 태어난 시간은 자녀·말년·직업의 결을 보는 자리예요. 12개 시간대 후보마다 달라지는 성향과 삶의 모습을 여쭤보고, 답하신 내용과 가장 잘 맞는 시간대를 좁혀 드릴게요.
          </div>
          <ul style="margin:0 0 14px; padding-left:18px; font-size:0.83rem; color:#475569; line-height:1.6;">
            <li>정답이 있는 질문이 아니에요. 평소의 나와 가깝다고 느끼는 쪽을 고르시면 돼요.</li>
            <li>모르겠거나 해당이 없으면 "모르겠어요"를 고르셔도 괜찮아요. 그 질문은 계산에서 빼고 넘어가요.</li>
            <li>결과는 확정된 출생 시간이 아니라 추정이에요. 가능하시면 부모님이나 출생 기록으로 한 번 더 확인해 보시는 걸 권해요.</li>
          </ul>
          <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:12px; padding:12px 14px; margin-bottom:14px;">
            <div style="font-size:0.83rem; font-weight:700; color:#0f172a; margin-bottom:8px;">혹시 대략의 시간대라도 기억나시나요? (선택)</div>
            <div style="display:flex; gap:6px; flex-wrap:wrap;" id="approxPeriodRow">
              ${periods.map((p) => `<button type="button" class="btn btn-sm approx-btn ${p.k === approxPeriod ? "btn-primary" : ""}" data-period="${p.k}">${p.label}</button>`).join("")}
            </div>
          </div>
          <div style="display:flex; gap:8px; flex-wrap:wrap;">
            <button type="button" id="btnFinderStart" class="btn btn-primary" style="min-height:44px;">시작하기</button>
            <button type="button" id="btnFinderCancel" class="btn" style="min-height:44px;">그만두고 생년월일만으로 보기</button>
          </div>
        </div>
      `;
      card.querySelectorAll(".approx-btn").forEach((b) => {
        b.addEventListener("click", () => {
          approxPeriod = b.dataset.period;
          card.querySelectorAll(".approx-btn").forEach((x) => x.classList.toggle("btn-primary", x === b));
        });
      });
      $("btnFinderCancel").addEventListener("click", () => {
        card.classList.add("hidden");
        $("unknownTime").checked = true;
        $("hour").disabled = true;
        $("minute").disabled = true;
        $("sajuForm").dispatchEvent(new Event("submit", { cancelable: true }));
      });
      $("btnFinderStart").addEventListener("click", async () => {
        card.innerHTML = `<div style="color:var(--muted); font-size:0.88rem;">12개 시간대 후보의 차이를 분석하고 있어요...</div>`;
        try {
          const res = await fetch("/api/birth-time-finder/prepare", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(getBaseBirthPayload()),
          });
          const d = await res.json();
          if (!res.ok) throw new Error(d.detail || "준비 오류");
          questions = d.questions || [];
          answers = {};
          qIdx = 0;
          renderQuestion();
        } catch (err) {
          card.innerHTML = `<div class="notice-banner">태어난 시간 찾기 준비 오류: ${escapeHtml(err.message)}</div>`;
        }
      });
      card.scrollIntoView({ behavior: isReducedMotion() ? "auto" : "smooth", block: "nearest" });
    };

    const evaluateAndRender = async () => {
      card.innerHTML = `<div style="color:var(--muted); font-size:0.88rem;">답하신 내용으로 가장 잘 맞는 시간대를 정리하고 있어요...</div>`;
      try {
        const res = await fetch("/api/birth-time-finder/evaluate", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ ...getBaseBirthPayload(), answers }),
        });
        const d = await res.json();
        if (!res.ok) throw new Error(d.detail || "채점 오류");
        const confColor = d.confidence === "높음" ? "#15803d" : d.confidence === "보통" ? "#b45309" : "#475569";
        card.innerHTML = `
          <div class="anim-fade-up">
            <div class="card-title">
              <span>찾은 시간대 후보</span>
              <span class="badge" style="color:${confColor};">확신도: ${escapeHtml(d.confidence)}</span>
            </div>
            <div style="font-size:1.05rem; font-weight:800; color:#0f172a; margin-bottom:8px;">${escapeHtml(d.headline)}</div>
            <div style="font-size:0.89rem; color:#1e293b; line-height:1.65; margin-bottom:12px;">${escapeHtml(d.message)}</div>
            ${d.jasi_notice ? `<div style="background:#fffbeb; border:1px solid #fcd34d; border-radius:10px; padding:10px 12px; font-size:0.83rem; color:#92400e; margin-bottom:12px;">${escapeHtml(d.jasi_notice)}</div>` : ""}
            <ul style="margin:0 0 14px; padding-left:18px; font-size:0.8rem; color:#475569; line-height:1.55;">
              ${(d.common_notices || []).map((n) => `<li>${escapeHtml(n)}</li>`).join("")}
            </ul>
            <div style="display:flex; gap:8px; flex-wrap:wrap;">
              ${(d.top_candidates || []).map((c, idx) => `
                <button type="button" class="btn ${idx === 0 ? "btn-primary" : ""} apply-sijin-btn" data-idx="${idx}" style="min-height:44px;">${escapeHtml(c.label)}으로 풀이 보기</button>
              `).join("")}
              <button type="button" id="btnFinderResultThree" class="btn" style="min-height:44px;">생년월일만으로 풀이 보기</button>
              <button type="button" id="btnFinderRetry" class="btn" style="min-height:44px;">질문 다시 하기</button>
            </div>
          </div>
        `;
        card.querySelectorAll(".apply-sijin-btn").forEach((b) => {
          b.addEventListener("click", () => {
            const chosen = d.top_candidates[Number(b.dataset.idx)];
            if (!chosen) return;
            currentEstimatedSijin = chosen;
            $("unknownTime").checked = false;
            $("hour").disabled = false;
            $("minute").disabled = false;
            $("hour").value = chosen.hour;
            $("minute").value = chosen.minute;
            if ($("unknownTimeGuide")) $("unknownTimeGuide").classList.add("hidden");
            card.classList.add("hidden");
            showEstimatedBadge(chosen);
            $("sajuForm").dispatchEvent(new Event("submit", { cancelable: true }));
          });
        });
        $("btnFinderResultThree").addEventListener("click", () => {
          currentEstimatedSijin = null;
          showEstimatedBadge(null);
          card.classList.add("hidden");
          $("unknownTime").checked = true;
          $("hour").disabled = true;
          $("minute").disabled = true;
          $("sajuForm").dispatchEvent(new Event("submit", { cancelable: true }));
        });
        $("btnFinderRetry").addEventListener("click", renderStart);
      } catch (err) {
        const msg = err.message === "Failed to fetch"
          ? "서버와 일시적으로 연결이 끊어졌어요. 아래 버튼을 누르면 답하신 내용 그대로 다시 채점합니다."
          : `채점 오류: ${err.message}`;
        card.innerHTML = `
          <div class="notice-banner" style="margin-bottom:10px;">${escapeHtml(msg)}</div>
          <div style="display:flex; gap:8px; flex-wrap:wrap;">
            <button type="button" id="btnFinderRetryEval" class="btn btn-primary" style="min-height:44px;">다시 채점하기</button>
            <button type="button" id="btnFinderErrBack" class="btn" style="min-height:44px;">처음으로</button>
          </div>
        `;
        if ($("btnFinderRetryEval")) $("btnFinderRetryEval").addEventListener("click", evaluateAndRender);
        if ($("btnFinderErrBack")) $("btnFinderErrBack").addEventListener("click", renderStart);
      }
    };

    const renderStopConfirm = () => {
      card.innerHTML = `
        <div class="anim-fade-up">
          <div class="card-title"><span>잠시 멈추시겠어요?</span></div>
          <div style="font-size:0.89rem; color:#1e293b; margin-bottom:14px;">여기까지 답하신 내용으로도 후보를 좁혀 볼 수 있어요. 결과를 보시겠어요, 아니면 생년월일만으로 풀이를 보시겠어요?</div>
          <div style="display:flex; gap:8px; flex-wrap:wrap;">
            <button type="button" id="btnStopEval" class="btn btn-primary" style="min-height:44px;">지금까지 답으로 결과 보기</button>
            <button type="button" id="btnStopThree" class="btn" style="min-height:44px;">생년월일만으로 풀이 보기</button>
            <button type="button" id="btnStopResume" class="btn" style="min-height:44px;">계속 답하기</button>
          </div>
        </div>
      `;
      $("btnStopEval").addEventListener("click", evaluateAndRender);
      $("btnStopThree").addEventListener("click", () => {
        card.classList.add("hidden");
        $("unknownTime").checked = true;
        $("hour").disabled = true;
        $("minute").disabled = true;
        $("sajuForm").dispatchEvent(new Event("submit", { cancelable: true }));
      });
      $("btnStopResume").addEventListener("click", renderQuestion);
    };

    const renderQuestion = () => {
      const q = questions[qIdx];
      const answeredCount = Object.keys(answers).length;
      const pct = Math.round(((qIdx + 1) / questions.length) * 100);
      card.innerHTML = `
        <div class="anim-fade-up">
          <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:6px; flex-wrap:wrap;">
            <strong style="font-size:0.86rem; color:#1d4ed8;">질문 ${qIdx + 1} / ${questions.length} · 지금까지 답하신 내용으로 후보가 좁혀지고 있어요.</strong>
            <div style="display:flex; gap:6px;">
              ${qIdx > 0 ? `<button type="button" id="btnFinderPrev" class="btn btn-sm">← 이전 질문</button>` : ""}
              <button type="button" id="btnFinderStop" class="btn btn-sm">그만두기</button>
            </div>
          </div>
          <div class="score-bar" style="margin-bottom:12px;"><div class="score-fill" style="width:${pct}%;"></div></div>
          ${qIdx === 4 ? `<div style="font-size:0.8rem; color:#0f766e; font-weight:700; margin-bottom:8px;">✦ 절반쯤 왔어요. 답이 쌓일수록 후보가 또렷해지고 있어요.</div>` : ""}
          <div style="font-size:0.79rem; color:#57534e; margin-bottom:6px;">${escapeHtml(q.guide)}</div>
          <div style="font-size:1.02rem; font-weight:800; color:#0f172a; margin-bottom:12px;">${escapeHtml(q.question)}</div>
          <div>
            ${q.options.map((o) => `<button type="button" class="psych-opt-btn finder-opt-btn ${answers[q.id] === o.key ? "picked" : ""}" data-key="${escapeHtml(o.key)}">${escapeHtml(o.label)}</button>`).join("")}
          </div>
          ${answeredCount >= 4 ? `<div style="margin-top:8px; text-align:right;"><button type="button" id="btnFinderEarly" class="btn btn-sm">여기서 그만하고 결과 보기</button></div>` : ""}
        </div>
      `;
      if ($("btnFinderPrev")) {
        $("btnFinderPrev").addEventListener("click", () => {
          qIdx = Math.max(0, qIdx - 1);
          renderQuestion();
        });
      }
      $("btnFinderStop").addEventListener("click", renderStopConfirm);
      if ($("btnFinderEarly")) $("btnFinderEarly").addEventListener("click", evaluateAndRender);
      card.querySelectorAll(".finder-opt-btn").forEach((b) => {
        b.addEventListener("click", () => {
          answers[q.id] = b.dataset.key;
          if (qIdx + 1 < questions.length) {
            qIdx += 1;
            renderQuestion();
          } else {
            evaluateAndRender();
          }
        });
      });
    };

    renderStart();
  }

  if ($("btnOpenTimeFinder")) $("btnOpenTimeFinder").addEventListener("click", openBirthTimeFinder);
  if ($("btnOpenTimeFinderLink")) $("btnOpenTimeFinderLink").addEventListener("click", openBirthTimeFinder);

  renderProfiles();
})();
