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
  let currentCalendarMode = "computer";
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
  // Main Nav Tabs (홈 허브 포함 6탭)
  // -------------------------------------------------------------------------
  const ALL_MAIN_PANELS = ["panelHome", "panelPersonal", "panelTimeline", "panelDivination", "panelPsych", "panelTools"];

  $("mainNav").addEventListener("click", (e) => {
    const btn = e.target.closest(".main-nav-btn");
    if (!btn) return;
    const panelId = btn.dataset.panel;
    $("mainNav").querySelectorAll(".main-nav-btn").forEach((b) => b.classList.toggle("active", b === btn));
    ALL_MAIN_PANELS.forEach((id) => {
      if ($(id)) $(id).classList.toggle("hidden", id !== panelId);
    });
    if ($("resultActionsBar")) {
      $("resultActionsBar").classList.toggle("hidden", !currentManseryeokData || panelId === "panelHome");
    }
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
      calendar_mode: currentCalendarMode,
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

    // 두 가지 만세력(전통 vs 컴퓨터/자연시) 자동 감지 배너
    const dm = data.dual_manseryeok || {};
    const dmEl = $("dualManseryeokBar");
    if (dmEl) {
      if (dm.has_diff) {
        const curM = dm.current_mode || currentCalendarMode;
        const diffSet = new Set(dm.diff_pillars || []);
        const fmtP4 = (obj) => ["hour", "day", "month", "year"].map((k) => {
          const nm = { hour: "시", day: "일", month: "월", year: "년" }[k];
          const val = obj?.[k] || "-";
          return diffSet.has(k)
            ? `<span class="dual-ms-diff">${nm}:${escapeHtml(val)}</span>`
            : `<span>${nm}:${escapeHtml(val)}</span>`;
        }).join(" ");
        dmEl.classList.remove("hidden");
        dmEl.innerHTML = `
          <div class="dual-ms-head">
            <div class="dual-ms-title">⚠ 두 가지 만세력, 모두 확인하세요!</div>
            <div class="dual-ms-tabs">
              <button type="button" class="dual-ms-btn ${curM === "traditional" ? "active" : ""}" data-cal-mode="traditional">전통만세력 보기</button>
              <button type="button" class="dual-ms-btn ${curM === "computer" ? "active" : ""}" data-cal-mode="computer">컴퓨터(자연시)만세력 보기</button>
            </div>
          </div>
          <div class="dual-ms-desc">${escapeHtml(dm.reason || "")}</div>
          <div class="dual-ms-compare">
            <div class="dual-ms-box ${curM === "traditional" ? "is-current" : ""}">
              <div class="dual-ms-box-lbl">전통만세력 (표준시 정시 경계) ${curM === "traditional" ? "· 현재 표시중" : ""}</div>
              <div class="dual-ms-pillars">${fmtP4(dm.traditional)}</div>
            </div>
            <div class="dual-ms-box ${curM === "computer" ? "is-current" : ""}">
              <div class="dual-ms-box-lbl">컴퓨터만세력 (한국 자연시 -30분 보정) ${curM === "computer" ? "· 현재 표시중" : ""}</div>
              <div class="dual-ms-pillars">${fmtP4(dm.computer)}</div>
            </div>
          </div>
        `;
        dmEl.querySelectorAll("[data-cal-mode]").forEach((btn) => {
          btn.addEventListener("click", () => {
            const nextMode = btn.getAttribute("data-cal-mode");
            if (nextMode && nextMode !== currentCalendarMode) {
              currentCalendarMode = nextMode;
              $("sajuForm").dispatchEvent(new Event("submit", { cancelable: true, bubbles: true }));
            }
          });
        });
      } else {
        dmEl.classList.add("hidden");
        dmEl.innerHTML = "";
      }
    }

    const inp = data.input;
    const sol = inp.solar;
    const lun = inp.lunar;
    const timeText = inp.unknown_time
      ? "시간 모름"
      : `${String(sol.hour).padStart(2, "0")}:${String(sol.minute).padStart(2, "0")}`;
    const tgLabel = data.tonggeun_summary?.label || "";
    const gkLabel = data.gyeokguk_summary?.label || "";
    const tcLabel = data.tuchul_summary?.label || "";
    const constLabel = data.constitution_summary?.label || "";
    const cgMatches = (data.cheongan_hap_summary?.matches || []).map((m) => m.label);
    const shMatches = (data.samhap_summary?.matches || []).map((m) => m.label);
    const amMatches = (data.amhap_summary?.matches || []).map((m) => m.label);
    const hcpMatches = (data.hap_chung_pa_hyung_hae_summary?.matches || []).map((m) => m.label);
    const allRelMatches = [...cgMatches, ...shMatches, ...hcpMatches, ...amMatches];
    const tc = data.time_correction || {};
    const dstBanner = tc.is_dst
      ? `<div style="padding:8px 12px; border-radius:9px; background:#e8f5e9; border:1px solid #a5d6a7; color:#1b5e20; font-weight:700; font-size:0.82rem;">
          ⏱ 서머타임 자동 보정(-1시간) 적용됨 [${tc.dst_period || "서머타임"}] · 입력 ${fmtDt(tc.original_solar)} → 보정 표준시 ${fmtDt(tc.adjusted_solar)}
        </div>`
      : "";
    const utc830Banner = tc.is_utc830
      ? `<div style="padding:8px 12px; border-radius:9px; background:#e8f0fe; border:1px solid #aecbfa; color:#174ea6; font-weight:600; font-size:0.82rem;">
          🧭 동경 127.5도 표준시 기간(1954.3.21~1961.8.9) 자동 감지: 30분 시차 보정 미적용(정시 경계 적용)
        </div>`
      : "";
    const yajasiBanner = tc.is_yajasi
      ? `<div style="padding:8px 12px; border-radius:9px; background:#f4f1ff; border:1px solid #dcd3fa; color:#5236ab; font-weight:600; font-size:0.82rem;">
          🌙 야자시(夜子時) 적용됨: 자정(00:00) 이전 자시로 금일 일진 유지
        </div>`
      : "";

    const gyeokText = gkLabel || tcLabel || "보통격";
    const constShort = constLabel ? constLabel.split("· 관리 장기")[0].trim() : "";
    const kvCards = [
      tgLabel ? { label: "일간 강약 · 통근", val: tgLabel } : null,
      gyeokText ? { label: "격국 · 월령 기준", val: gyeokText } : null,
      constShort ? { label: "계절 · 한열 체질", val: constShort } : null,
      { label: "원국 주요 작용 (합·충·암합)", val: allRelMatches.length ? allRelMatches.join(" · ") : "특이 합·충 없이 안정적 구조" },
    ].filter(Boolean);

    $("infoStrip").innerHTML = `
      ${dstBanner}${utc830Banner}${yajasiBanner}
      <div class="info-meta-row">
        <div><strong>성명/성별:</strong> ${escapeHtml(inp.name || "미입력")} (${escapeHtml(inp.gender)})</div>
        <div><strong>양력:</strong> ${sol.year}-${String(sol.month).padStart(2, "0")}-${String(sol.day).padStart(2, "0")} ${timeText} (${inp.weekday})</div>
        <div><strong>음력:</strong> ${lun.year}-${String(lun.month).padStart(2, "0")}-${String(lun.day).padStart(2, "0")}${lun.is_leap_month ? " (윤달)" : ""} · ${lun.is_large_month ? "대월" : "소월"}</div>
        <div><strong>표준시:</strong> ${escapeHtml(tc.meridian || "동경 135도 (UTC+9:00)")}${tc.solar_term_offset_minutes ? " · 절입시 +30분 보정" : ""}</div>
      </div>
      <div class="info-summary-grid">
        ${kvCards.map((c) => `<div class="info-kv"><div class="info-kv-label">${escapeHtml(c.label)}</div><div class="info-kv-val">${escapeHtml(c.val)}</div></div>`).join("")}
      </div>
      ${inp.warning ? `<div style="color:#b25900; font-size:0.82rem;"><strong>안내:</strong> ${escapeHtml(inp.warning)}</div>` : ""}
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
    const salByPillar = data.extended_shinsal?.by_pillar || {};
    const termSpan = (termKey, labelText, extraClass = "") => {
      const txt = labelText || termKey;
      if (!txt || txt === "-") return "-";
      return `<span class="term-click ${extraClass}" data-term="${escapeHtml(termKey)}">${escapeHtml(txt)}</span>`;
    };
    const row = (thHtml, cellsHtml) => `<tr><th>${thHtml}</th>${cellsHtml.join("")}</tr>`;

    const palaceShortMap = {
      hour: { title: "자식·말년궁", sub: "시(편인)·지(상관)" },
      day: { title: "본인·배우자궁", sub: "일(주체)·지(배우자)" },
      month: { title: "부모·직업궁", sub: "월(식신)·지(정관)" },
      year: { title: "조상·사회궁", sub: "년(편재)·지(정인)" },
    };
    const palaceRow = row(
      `${termSpan("육친궁", "육친궁")}<br/><span style='font-weight:500;font-size:0.71rem;'>(궁성 자리)</span>`,
      order.map((k) => {
        const pm = palaceShortMap[k] || { title: "-", sub: "" };
        return `<td style="font-size:0.76rem;line-height:1.3;"><strong class="term-click" data-term="${k === "hour" ? "시주" : k === "day" ? "일주" : k === "month" ? "월주" : "년주"}">${pm.title}</strong><br/><span style="color:#64748b;font-size:0.69rem;">${pm.sub}</span></td>`;
      })
    );

    const ganSipsungRow = row(termSpan("천간십성", "천간십성"), ps.map((p, idx) => {
      if (idx === 1) {
        return `<td><span class="sipsung-tag sipsung-ilgan term-click" data-term="일간">일간(나)</span></td>`;
      }
      const ss = p.sipsung?.gan === "비겁" ? "겁재" : (p.sipsung?.gan || "-");
      return `<td><span class="sipsung-tag">${termSpan(ss, ss)}</span></td>`;
    }));

    const ganRow = row(termSpan("천간", "천간"), ps.map((p) => {
      const oh = p.oh?.gan?.element || "미상";
      const pol = p.oh?.gan?.polarity || "";
      const clickable = p.gan && p.gan !== "?" ? `term-tile" data-term="${escapeHtml(p.gan)}` : "";
      return `<td><div class="oh-tile ${normalizeOhClass(oh)} ${clickable}"><span class="hanja">${p.gan}</span><span class="kr">${p.gan_kr} (${oh}${pol})</span></div></td>`;
    }));

    const jiRow = row(termSpan("지지", "지지"), ps.map((p) => {
      const oh = p.oh?.ji?.element || "미상";
      const pol = p.oh?.ji?.polarity || "";
      const clickable = p.ji && p.ji !== "?" ? `term-tile" data-term="${escapeHtml(p.ji)}` : "";
      return `<td><div class="oh-tile ${normalizeOhClass(oh)} ${clickable}"><span class="hanja">${p.ji}</span><span class="kr">${p.ji_kr} (${oh}${pol})</span></div></td>`;
    }));

    const jiSipsungRow = row(termSpan("지지십성", "지지십성"), ps.map((p) => {
      const ss = p.sipsung?.ji === "비겁" ? "겁재" : (p.sipsung?.ji || "-");
      return `<td><span class="sipsung-tag">${termSpan(ss, ss)}</span></td>`;
    }));

    const jjgStageLabels = ["초", "중", "정"];
    const jijangganRow = row(
      `${termSpan("지장간", "지장간")}<br/><span style='font-weight:500;font-size:0.71rem;'>(숨은 기운·십성)</span>`,
      ps.map((p, colIdx) => {
        if (p.unknown) return `<td>-</td>`;
        const items = p.jijanggan?.items || [];
        if (items.length) {
          const rowsHtml = items.map((it) => {
            const ohCls = normalizeOhClass(it.oh || "미상");
            const star = it.dominant ? "★" : "";
            const titleTxt = `${it.stage}기 ${it.stem}(${it.kr}) · ${it.sipsung}${it.dominant ? " (월령 사령)" : ""}`;
            return `<div class="jjg-row">
              <span class="jjg-chip ${ohCls} ${it.dominant ? "saryeong" : ""}" data-term="${escapeHtml(it.stem)}" title="${escapeHtml(titleTxt)}"><span class="jjg-label">${escapeHtml(it.stage)}</span>${escapeHtml(it.stem)}${escapeHtml(it.kr)}${star}</span>
              <span class="jjg-ss term-click" data-term="${escapeHtml(it.sipsung)}">${escapeHtml(it.sipsung)}</span>
            </div>`;
          });
          return `<td><div class="jjg-wrap">${rowsHtml.join("")}</div></td>`;
        }
        const stems = p.jijanggan?.stems || [];
        const domIdx = p.jijanggan?.dominant_index;
        const isMonth = order[colIdx] === "month";
        const chips = stems.map((st, idx) => {
          if (!st || st === "-") return "";
          const meta = STEM_META[st] || { kr: "", oh: "미상" };
          const isSaryeong = isMonth && idx === domIdx;
          const stage = jjgStageLabels[idx] || "";
          return `<span class="jjg-chip ${normalizeOhClass(meta.oh)} ${isSaryeong ? "saryeong" : ""}" data-term="${escapeHtml(st)}"><span class="jjg-label">${stage}</span>${st}${meta.kr}${isSaryeong ? "★" : ""}</span>`;
        }).filter(Boolean);
        return `<td><div class="jjg-wrap">${chips.join("") || "-"}</div></td>`;
      })
    );

    const gilsinRow = row(
      `${termSpan("길신·특수신살", "길신·특수살")}<br/><span style='font-weight:500;font-size:0.71rem;'>(귀인 · 특징)</span>`,
      order.map((k, colIdx) => {
        if (ps[colIdx]?.unknown) return `<td>-</td>`;
        const bucket = salByPillar[k] || { gilsin: [], special: [] };
        const pills = [
          ...(bucket.gilsin || []).map((name) => `<span class="sal-pill sal-pill-gil" data-term="${escapeHtml(name)}">${escapeHtml(name)}</span>`),
          ...(bucket.special || []).map((name) => `<span class="sal-pill sal-pill-sp" data-term="${escapeHtml(name)}">${escapeHtml(name)}</span>`),
        ];
        return `<td><div class="pillar-sal-list">${pills.length ? pills.join("") : '<span style="color:#cbd5e1;">-</span>'}</div></td>`;
      })
    );

    const un12Row = row(
      `${termSpan("12운성", "12운성")}<br/><span style='font-weight:500;font-size:0.71rem;'>(일간 / 자좌)</span>`,
      ps.map((p) => {
        if (p.unknown || !p.un12 || p.un12 === "-") return `<td>-</td>`;
        const mainHtml = termSpan(p.un12, p.un12);
        const selfHtml = p.un12_self && p.un12_self !== "-"
          ? `<span class="un12-self">(${termSpan(p.un12_self, p.un12_self)})</span>`
          : "";
        return `<td>${mainHtml}${selfHtml}</td>`;
      })
    );

    const shinsalRow = row(termSpan("12신살", "12신살"), ps.map((p) => {
      const byY = p.sinsal12?.by_year || "-";
      const byD = p.sinsal12?.by_day || "-";
      return (byY === "-" && byD === "-")
        ? `<td class="shinsal-cell">-</td>`
        : `<td class="shinsal-cell">년: ${termSpan(byY, byY)}<br/>일: ${termSpan(byD, byD)}</td>`;
    }));

    const relKeys = ["합", "충", "파", "형", "해"];
    const hcpRow = row(termSpan("합충파형해", "합충파형해"), order.map((k) => {
      const flags = hcpActive[k] || {};
      return `<td><div class="hcp-chips">${relKeys.map((r) => `<span class="hcp-chip ${flags[r] ? `active-${r}` : ""}" style="cursor:pointer;" data-term="${r}">${r}</span>`).join("")}</div></td>`;
    }));

    const gmDetail = data.extra?.gongmang_detail || [];
    const gmChipsHtml = gmDetail.length
      ? gmDetail.map((g) => `<span class="gm-chip" data-term="공망">${escapeHtml(g.ji)}(${escapeHtml(g.kr)}) · ${escapeHtml(g.sipsung)}</span>`).join(" ")
      : ((data.extra?.gongmang || []).map(fmtBranch).join(", ") || "-");
    const gongmangRow = `<tr><th>${termSpan("공망", "공망 (空亡)")}</th><td colspan="4" class="gongmang-row-cell">${gmChipsHtml}</td></tr>`;

    $("pillarsBody").innerHTML = palaceRow + ganSipsungRow + ganRow + jiRow + jiSipsungRow + jijangganRow + gilsinRow + un12Row + shinsalRow + hcpRow + gongmangRow;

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
    renderOhengRadarChart(ohSummary, data.pillars?.day?.oh?.gan?.element || "木");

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
        ${String(sec.content || "").split(/\n\n+/).filter(Boolean).map((para) => `<p class="section-content">${escapeHtml(para)}</p>`).join("")}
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
    if ($("resolutionForecastCard")) $("resolutionForecastCard").classList.add("hidden");
    if ($("lifeEventsCard")) $("lifeEventsCard").classList.add("hidden");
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

      // 지금의 답답함 · 언제쯤 어떻게 풀릴까요? (현안 해소 타임라인)
      const rf = data.resolution_forecast;
      const rfEl = $("resolutionForecastCard");
      if (rf && rfEl && Array.isArray(rf.topics) && rf.topics.length) {
        const ms = rf.milestones || {};
        const renderRfTopic = (topicKey) => {
          const t = rf.topics.find((x) => x.key === topicKey) || rf.topics[0];
          rfEl.innerHTML = `
            <div class="resolution-head">
              <h3 class="resolution-title">⏳ 지금의 답답함, 언제쯤 어떻게 풀릴까요?</h3>
              <div class="resolution-milestones">
                ${ms.first_relief ? `<span class="resolution-ms-pill">첫 숨통: ${escapeHtml(ms.first_relief)}</span>` : ""}
                ${ms.peak_month ? `<span class="resolution-ms-pill ms-peak">본격 해소: ${escapeHtml(ms.peak_month)}</span>` : ""}
                ${ms.best_year ? `<span class="resolution-ms-pill ms-year">큰 전환: ${escapeHtml(ms.best_year)}</span>` : ""}
              </div>
            </div>
            <div class="resolution-topics">
              ${rf.topics.map((tp) => `<button type="button" class="resolution-topic-btn ${tp.key === t.key ? "active" : ""}" data-rf-topic="${escapeHtml(tp.key)}">${escapeHtml(tp.label)}</button>`).join("")}
            </div>
            <div class="resolution-qa-grid">
              <div class="resolution-qa-box">
                <div class="resolution-qa-label">1. 지금 답답하게 느껴지는 이유</div>
                <div class="resolution-qa-text">${escapeHtml(t.why_stuck)}</div>
              </div>
              <div class="resolution-qa-box box-when">
                <div class="resolution-qa-label">2. 언제쯤 풀리기 시작하나요?</div>
                <div class="resolution-qa-text">${escapeHtml(t.when_resolves)}</div>
              </div>
            </div>
            <div class="resolution-steps">
              ${(t.steps || []).map((st) => `
                <div class="resolution-step">
                  <div class="resolution-step-stage">${escapeHtml(st.stage)}</div>
                  <div class="resolution-step-text">${escapeHtml(st.text)}</div>
                </div>
              `).join("")}
            </div>
          `;
          rfEl.querySelectorAll("[data-rf-topic]").forEach((btn) => {
            btn.addEventListener("click", () => renderRfTopic(btn.getAttribute("data-rf-topic")));
          });
        };
        rfEl.classList.remove("hidden");
        renderRfTopic("overall");
      }

      // 내 사주 핵심 사건 · 경사 · 고비 연표 (과거 3년 ~ 향후 5년)
      const le = data.life_events;
      const leEl = $("lifeEventsCard");
      if (le && leEl && Array.isArray(le.cards) && le.cards.length) {
        leEl.classList.remove("hidden");
        leEl.innerHTML = `
          <div class="life-events-head">
            <h3 class="life-events-title">📜 내 사주 핵심 사건 · 경사 · 고비 연표</h3>
            <span class="badge">원국 × 최근 3년 · 향후 5년 세운 정밀 대조</span>
          </div>
          <div class="life-events-grid">
            ${le.cards.map((c) => `
              <div class="life-ev-card ev-${escapeHtml(c.kind || "past_hard")}">
                <span class="life-ev-badge">${escapeHtml(c.badge)}</span>
                <div class="life-ev-when">${escapeHtml(c.when)}</div>
                <div class="life-ev-sub">${escapeHtml(c.title)}</div>
                <div class="life-ev-detail">${escapeHtml(c.detail)}</div>
              </div>
            `).join("")}
          </div>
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

  const ALL_FORTUNE_SECTIONS = ["sectionYearlyReport", "sectionDaeunReport", "sectionDailyCalendar"];

  function openFortuneSection(secId) {
    ALL_FORTUNE_SECTIONS.forEach((id) => {
      if ($(id)) $(id).classList.toggle("hidden", id !== secId);
    });
    if ($("fortuneSectionBar")) {
      $("fortuneSectionBar").querySelectorAll(".sub-pill-btn").forEach((b) => {
        b.classList.toggle("active", b.dataset.fsec === secId);
      });
    }
  }

  if ($("fortuneSectionBar")) {
    $("fortuneSectionBar").addEventListener("click", (e) => {
      const btn = e.target.closest(".sub-pill-btn");
      if (!btn || !btn.dataset.fsec) return;
      openFortuneSection(btn.dataset.fsec);
    });
  }

  function renderDeepSectionCards(containerEl, sections) {
    if (!containerEl) return;
    if (!sections || !sections.length) {
      containerEl.innerHTML = "";
      return;
    }
    containerEl.innerHTML = sections.map((sec, idx) => `
      <article class="section-card anim-fade-up" style="animation-delay:${isReducedMotion() ? 0 : idx * 50}ms;">
        <div class="section-header">
          <div class="section-num">${escapeHtml(sec.number || String(idx + 1))}</div>
          <div>
            <h3 class="section-title">${escapeHtml(sec.title || "")}</h3>
            ${sec.headline ? `<div class="section-headline">${escapeHtml(sec.headline)}</div>` : ""}
          </div>
        </div>
        <div class="section-body">
          ${String(sec.content || "").split(/\n\n+/).filter(Boolean).map((p) => `<p class="section-content">${escapeHtml(p)}</p>`).join("")}
        </div>
        ${(sec.highlights || []).length ? `
          <ul class="section-highlights">
            ${sec.highlights.map((h) => `<li>${escapeHtml(h)}</li>`).join("")}
          </ul>
        ` : ""}
        ${sec.action_tip ? `<div class="action-tip-box"><strong>실천 팁:</strong> ${escapeHtml(sec.action_tip)}</div>` : ""}
      </article>
    `).join("");
  }

  function renderYearlyStandaloneSection() {
    const item = currentPeriodData?.yearly;
    if (!item || !$("yearlyHeroBox")) return;
    const baseY = Number(item.year || currentSelectedYear || new Date().getFullYear());
    currentSelectedYear = baseY;
    if ($("yearlyBadge")) $("yearlyBadge").textContent = `${baseY}년 (${item.age}세 · ${item.ganji}년) · 100점 만점에 ${item.overall_score}점`;

    if ($("yearlySubControls")) {
      const quickYears = [baseY - 1, baseY, baseY + 1, baseY + 2, baseY + 3];
      $("yearlySubControls").innerHTML = `
        <div style="display:flex; align-items:center; gap:6px; flex-wrap:wrap; background:#f8fafc; border:1px solid #e2e8f0; border-radius:10px; padding:8px 10px;">
          <span style="font-size:0.8rem; font-weight:700; color:#475569;">연도 선택:</span>
          <button type="button" id="btnYearPrev" class="btn btn-sm">◀</button>
          <input id="yearlyPickInput" type="number" min="1950" max="2100" value="${baseY}" style="width:82px; height:32px; padding:0 8px; border:1px solid var(--border); border-radius:7px; font-weight:700;" />
          <button type="button" id="btnYearNext" class="btn btn-sm">▶</button>
          <button type="button" id="btnYearLoad" class="btn btn-primary btn-sm">조회</button>
          ${quickYears.map((y) => `<button type="button" class="btn btn-sm quick-year-btn" data-year="${y}" style="${y === baseY ? "background:#dbeafe; border-color:#2563eb; color:#1d4ed8;" : ""}">${y}년</button>`).join("")}
        </div>
      `;
      const loadYr = async (yVal) => {
        if (!currentManseryeokData) return;
        const yr = Math.max(1950, Math.min(2100, Number(yVal) || new Date().getFullYear()));
        currentSelectedYear = yr;
        await loadTodayAndMonthly(currentManseryeokData, yr);
      };
      if ($("btnYearPrev")) $("btnYearPrev").addEventListener("click", () => loadYr(baseY - 1));
      if ($("btnYearNext")) $("btnYearNext").addEventListener("click", () => loadYr(baseY + 1));
      if ($("btnYearLoad")) $("btnYearLoad").addEventListener("click", () => loadYr($("yearlyPickInput")?.value));
      $("yearlySubControls").querySelectorAll(".quick-year-btn").forEach((b) => b.addEventListener("click", () => loadYr(b.dataset.year)));
    }

    const hf = item.half_year_flow;
    const opps = item.key_events?.opportunities || [];
    const risks = item.key_events?.risks || [];
    $("yearlyHeroBox").innerHTML = `
      <div class="persona-hero anim-fade-up" style="padding:20px 22px; margin-bottom:12px;">
        <div class="today-hero-top">
          <div>
            <div class="persona-eyebrow">${escapeHtml(item.period_label || "")}</div>
            <div class="today-iljin-big">${escapeHtml(item.year)}년 신년운세 (${escapeHtml(item.ganji)}년 · ${escapeHtml(item.sipsung)})</div>
          </div>
          <div style="text-align:right;">
            <div style="font-size:0.74rem; color:#c7d2fe; font-weight:700;">연간 종합 점수</div>
            <div class="today-score-big">${Number(item.overall_score || 0)}점</div>
          </div>
        </div>
        <div class="today-gauge-track"><div class="today-gauge-fill anim-bar-grow" style="width:${Number(item.overall_score || 0)}%;"></div></div>
        ${item.theme ? `<div class="today-delta-pill">✦ 올해 핵심 테마: ${escapeHtml(item.theme)}</div>` : ""}
        <p class="persona-sub" style="margin-bottom:0; line-height:1.68;">${escapeHtml(item.summary || "")}</p>
      </div>
      ${hf ? `
        <div class="deep-flow-grid anim-fade-up">
          <div class="deep-flow-card">
            <div class="deep-flow-head"><span>🌱 상반기 흐름 (1~6월)</span><span>평균 ${Number(hf.first_half_score)}점 · BEST ${Number(hf.first_half_best_month)}월</span></div>
            <div class="deep-flow-body">${escapeHtml(hf.first_half_detail || "")}</div>
          </div>
          <div class="deep-flow-card">
            <div class="deep-flow-head"><span>🍁 하반기 흐름 (7~12월)</span><span>평균 ${Number(hf.second_half_score)}점 · BEST ${Number(hf.second_half_best_month)}월</span></div>
            <div class="deep-flow-body">${escapeHtml(hf.second_half_detail || "")}</div>
          </div>
        </div>
      ` : ""}
      ${(opps.length || risks.length) ? `
        <div class="event-split-grid anim-fade-up">
          <div class="event-box good"><h4>✨ 올해 찾아올 경사 · 핵심 기회</h4><ul>${opps.map((o) => `<li>${escapeHtml(o)}</li>`).join("")}</ul></div>
          <div class="event-box risk"><h4>⚠ 올해 반드시 대비할 사건 · 고비</h4><ul>${risks.map((r) => `<li>${escapeHtml(r)}</li>`).join("")}</ul></div>
        </div>
      ` : ""}
    `;
    renderDeepSectionCards($("yearlyDeepSections"), item.deep_sections || []);
  }

  function renderDaeunStandaloneSection() {
    if (!currentDaeunDetails.length || !$("daeunHeroBox")) return;
    const item = currentDaeunDetails[currentSelectedDaeunIdx] || currentDaeunDetails[0];
    if (!item) return;
    if ($("daeunBadge")) $("daeunBadge").textContent = `${item.age_range}세 대운 (${item.ganji}) · 100점 만점에 ${item.overall_score}점`;

    if ($("daeunSubControls")) {
      $("daeunSubControls").innerHTML = `
        <div style="display:flex; gap:6px; flex-wrap:wrap; background:#f8fafc; border:1px solid #e2e8f0; border-radius:10px; padding:8px 10px;">
          ${currentDaeunDetails.map((d, idx) => `
            <button type="button" class="btn btn-sm daeun-pick-btn" data-didx="${idx}" style="${idx === currentSelectedDaeunIdx ? "background:#1d4ed8; color:#ffffff; border-color:#1d4ed8;" : (d.is_current ? "background:#eff6ff; color:#1d4ed8; border-color:#93c5fd;" : "")}">
              ${escapeHtml(d.age_range)}세 ${escapeHtml(d.ganji)}${d.is_current ? " ★현재" : ""}
            </button>
          `).join("")}
        </div>
      `;
      $("daeunSubControls").querySelectorAll(".daeun-pick-btn").forEach((b) => {
        b.addEventListener("click", () => {
          currentSelectedDaeunIdx = Number(b.dataset.didx) || 0;
          renderDaeunStandaloneSection();
        });
      });
    }

    const opps = item.key_events?.opportunities || [];
    const risks = item.key_events?.risks || [];
    $("daeunHeroBox").innerHTML = `
      <div class="persona-hero anim-fade-up" style="padding:20px 22px; margin-bottom:12px;">
        <div class="today-hero-top">
          <div>
            <div class="persona-eyebrow">${escapeHtml(item.period_label || "")}</div>
            <div class="today-iljin-big">${escapeHtml(item.age_range)}세 10년 대운 (${escapeHtml(item.ganji)} · ${escapeHtml(item.sipsung)}/${escapeHtml(item.branch_sipsung || "-")})</div>
          </div>
          <div style="text-align:right;">
            <div style="font-size:0.74rem; color:#c7d2fe; font-weight:700;">10년 종합 점수</div>
            <div class="today-score-big">${Number(item.overall_score || 0)}점</div>
          </div>
        </div>
        <div class="today-gauge-track"><div class="today-gauge-fill anim-bar-grow" style="width:${Number(item.overall_score || 0)}%;"></div></div>
        <div class="today-delta-pill">앞 5년(${escapeHtml(item.first_half_age_range || "")}세): ${Number(item.first_half_score || 0)}점 → 뒤 5년(${escapeHtml(item.second_half_age_range || "")}세): ${Number(item.second_half_score || 0)}점 · ${escapeHtml(item.trend_label || "")}</div>
        ${item.theme ? `<div class="today-delta-pill">✦ 핵심 테마: ${escapeHtml(item.theme)}</div>` : ""}
        <p class="persona-sub" style="margin-bottom:0; line-height:1.68;">${escapeHtml(item.summary || "")}</p>
      </div>
      <div class="deep-flow-grid anim-fade-up">
        <div class="deep-flow-card">
          <div class="deep-flow-head"><span>☀ 전반 5년 (${escapeHtml(item.first_half_age_range || "")}세)</span><span>${Number(item.first_half_score || 0)}점 · 천간 주도</span></div>
          <div class="deep-flow-body">${escapeHtml(item.first_half_detail || "")}</div>
        </div>
        <div class="deep-flow-card">
          <div class="deep-flow-head"><span>🌙 후반 5년 (${escapeHtml(item.second_half_age_range || "")}세)</span><span>${Number(item.second_half_score || 0)}점 · 지지 주도</span></div>
          <div class="deep-flow-body">${escapeHtml(item.second_half_detail || "")}</div>
        </div>
      </div>
      ${(opps.length || risks.length) ? `
        <div class="event-split-grid anim-fade-up">
          <div class="event-box good"><h4>✨ 이 10년의 대표 경사 · 핵심 기회</h4><ul>${opps.map((o) => `<li>${escapeHtml(o)}</li>`).join("")}</ul></div>
          <div class="event-box risk"><h4>⚠ 이 10년의 반드시 대비할 고비</h4><ul>${risks.map((r) => `<li>${escapeHtml(r)}</li>`).join("")}</ul></div>
        </div>
      ` : ""}
    `;
    renderDeepSectionCards($("daeunDeepSections"), item.deep_sections || []);
  }

  function renderPeriodSubControls() {
    const ctrl = $("periodSubControls");
    if (!ctrl) return;
    ctrl.classList.add("hidden");
    ctrl.innerHTML = "";
  }

  function renderActivePeriodFortune() {
    if (!currentPeriodData || !$("todayFortuneBox")) return;
    renderPeriodSubControls();
    const item = currentActivePeriod === "daeun"
      ? (currentDaeunDetails[currentSelectedDaeunIdx] || currentDaeunDetails[0] || currentPeriodData.daily)
      : (currentPeriodData[currentActivePeriod] || currentPeriodData.daily);
    if (!item) return;

    const isDaily = currentActivePeriod === "daily";
    const isYearly = currentActivePeriod === "yearly";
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
    const themeBadge = item.theme
      ? `<div class="today-delta-pill">✦ 핵심 테마: ${escapeHtml(item.theme)}</div>`
      : "";

    // 시간대별(일운) / 상·하반기(년운) / 전반·후반 5년(대운) 심층 흐름 카드
    let halfFlowHtml = "";
    if (isDaily && item.time_slot_flow) {
      const ts = item.time_slot_flow;
      halfFlowHtml = `
        <div class="deep-flow-grid anim-fade-up" style="grid-template-columns:repeat(auto-fit, minmax(210px, 1fr));">
          <div class="deep-flow-card">
            <div class="deep-flow-head"><span>🌅 오전 흐름 (06~12시)</span></div>
            <div class="deep-flow-body">${escapeHtml(ts.morning || "")}</div>
          </div>
          <div class="deep-flow-card">
            <div class="deep-flow-head"><span>☀ 오후 흐름 (12~18시)</span></div>
            <div class="deep-flow-body">${escapeHtml(ts.afternoon || "")}</div>
          </div>
          <div class="deep-flow-card">
            <div class="deep-flow-head"><span>🌙 저녁 흐름 (18~24시)</span></div>
            <div class="deep-flow-body">${escapeHtml(ts.evening || "")}</div>
          </div>
        </div>
      `;
    } else if (isYearly && item.half_year_flow) {
      const hf = item.half_year_flow;
      halfFlowHtml = `
        <div class="deep-flow-grid anim-fade-up">
          <div class="deep-flow-card">
            <div class="deep-flow-head"><span>🌱 상반기 흐름 (1~6월)</span><span>평균 ${Number(hf.first_half_score)}점 · BEST ${Number(hf.first_half_best_month)}월</span></div>
            <div class="deep-flow-body">${escapeHtml(hf.first_half_detail || "")}</div>
          </div>
          <div class="deep-flow-card">
            <div class="deep-flow-head"><span>🍁 하반기 흐름 (7~12월)</span><span>평균 ${Number(hf.second_half_score)}점 · BEST ${Number(hf.second_half_best_month)}월</span></div>
            <div class="deep-flow-body">${escapeHtml(hf.second_half_detail || "")}</div>
          </div>
        </div>
      `;
    } else if (isDaeun && (item.first_half_detail || item.second_half_detail)) {
      halfFlowHtml = `
        <div class="deep-flow-grid anim-fade-up">
          <div class="deep-flow-card">
            <div class="deep-flow-head"><span>☀ 전반 5년 (${escapeHtml(item.first_half_age_range || "")}세)</span><span>${Number(item.first_half_score || 0)}점 · 천간 주도</span></div>
            <div class="deep-flow-body">${escapeHtml(item.first_half_detail || "")}</div>
          </div>
          <div class="deep-flow-card">
            <div class="deep-flow-head"><span>🌙 후반 5년 (${escapeHtml(item.second_half_age_range || "")}세)</span><span>${Number(item.second_half_score || 0)}점 · 지지 주도</span></div>
            <div class="deep-flow-body">${escapeHtml(item.second_half_detail || "")}</div>
          </div>
        </div>
      `;
    }

    // 경사·기회 vs 주의할 사건·고비 2단 카드
    let keyEventsHtml = "";
    if (item.key_events && ((item.key_events.opportunities || []).length || (item.key_events.risks || []).length)) {
      const opps = item.key_events.opportunities || [];
      const risks = item.key_events.risks || [];
      keyEventsHtml = `
        <div class="event-split-grid anim-fade-up">
          <div class="event-box good">
            <h4>✨ 찾아올 경사 · 핵심 기회</h4>
            <ul>${opps.map((o) => `<li>${escapeHtml(o)}</li>`).join("")}</ul>
          </div>
          <div class="event-box risk">
            <h4>⚠ 반드시 대비할 사건 · 고비</h4>
            <ul>${risks.map((r) => `<li>${escapeHtml(r)}</li>`).join("")}</ul>
          </div>
        </div>
      `;
    }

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
        ${themeBadge}
        <p class="persona-sub" style="margin-bottom:8px; line-height:1.68;">${escapeHtml(item.summary || "")}</p>
        ${auspTags.length ? `<div class="persona-keywords">${auspTags.map((t) => `<span class="persona-kw">📌 ${escapeHtml(t)}</span>`).join("")}</div>` : ""}
      </div>

      ${halfFlowHtml}
      ${keyEventsHtml}

      <div style="font-size:0.88rem; font-weight:800; color:#0f172a; margin:12px 0 6px;">분야별 심층 풀이 (100점 만점)</div>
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
    renderYearlyStandaloneSection();
    renderDaeunStandaloneSection();
    renderActivePeriodFortune();
    if (data.calendar) renderFortuneCalendar(data.calendar);

    // Monthly 12-bar chart + 1~12월 전체 월별 상세 풀이 기본 펼침
    const mo = data.monthly;
    $("monthlyYearInput").value = mo.year;
    if ($("monthlyAllYearBadge")) $("monthlyAllYearBadge").textContent = `${mo.year}년 1~12월 상세 감정`;
    const bestSet = new Set(mo.best_months.map((x) => x.month));
    const cautionSet = new Set(mo.caution_months.map((x) => x.month));

    const renderMonthlyAllList = (filterMode = "all") => {
      const box = $("monthlyAllList");
      if (!box) return;
      const filtered = (mo.months || []).filter((m) => {
        if (filterMode === "h1") return m.month <= 6;
        if (filterMode === "h2") return m.month >= 7;
        if (filterMode === "best") return bestSet.has(m.month);
        if (filterMode === "caution") return cautionSet.has(m.month);
        return true;
      });
      box.innerHTML = filtered.map((m) => {
        const isBest = bestSet.has(m.month);
        const isCaut = cautionSet.has(m.month);
        const tagBadge = isBest
          ? `<span class="badge" style="background:#dcfce7; color:#15803d; border-color:#86efac;">✨ 기회 달 (BEST)</span>`
          : isCaut
          ? `<span class="badge" style="background:#fff7ed; color:#c2410c; border-color:#fed7aa;">⚠ 주의·점검 달</span>`
          : `<span class="badge">🌿 안정·실속 달</span>`;
        return `
          <article id="monthCard-${Number(m.month)}" class="section-card">
            <div class="section-header" style="justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:8px;">
              <div style="display:flex; align-items:center; gap:10px;">
                <div class="section-num">${Number(m.month)}월</div>
                <div>
                  <h3 class="section-title">${Number(mo.year)}년 ${Number(m.month)}월 월운 · ${escapeHtml(m.ganji)}(${escapeHtml(m.ganji_kr || "")}) · ${escapeHtml(m.sipsung)}</h3>
                  ${m.theme ? `<div class="section-headline">✦ ${escapeHtml(m.theme)}</div>` : ""}
                </div>
              </div>
              <div style="display:flex; align-items:center; gap:6px; flex-wrap:wrap;">
                ${tagBadge}
                <strong style="font-size:0.95rem; color:${isBest ? "#15803d" : isCaut ? "#c2410c" : "#1e3a8a"};">${Number(m.score)}점 / 100점</strong>
              </div>
            </div>
            <div class="section-body">
              ${String(m.detail_reading || m.hint || "").split(/\n\n+/).filter(Boolean).map((p) => `<p class="section-content">${escapeHtml(p)}</p>`).join("")}
            </div>
            ${((m.best_dates || []).length || (m.caution_dates || []).length) ? `
              <div class="event-split-grid" style="margin:8px 0;">
                <div class="event-box good" style="padding:10px 12px;">
                  <strong>☀️ ${Number(m.month)}월 추천 길일:</strong> ${escapeHtml((m.best_dates || []).join(", "))}
                </div>
                <div class="event-box risk" style="padding:10px 12px;">
                  <strong>⚠ ${Number(m.month)}월 조심할 날짜:</strong> ${escapeHtml((m.caution_dates || []).join(", "))}
                </div>
              </div>
            ` : ""}
            <div class="deep-flow-grid" style="margin:10px 0;">
              <div class="deep-flow-card">
                <div class="deep-flow-head"><span>💰 ${Number(m.month)}월 재물 · 소비운</span></div>
                <div class="deep-flow-body">${escapeHtml(m.wealth_tip || "")}</div>
              </div>
              <div class="deep-flow-card">
                <div class="deep-flow-head"><span>💼 ${Number(m.month)}월 사업 · 직장운</span></div>
                <div class="deep-flow-body">${escapeHtml(m.career_tip || "")}</div>
              </div>
              <div class="deep-flow-card">
                <div class="deep-flow-head"><span>💞 ${Number(m.month)}월 연애 · 가정운</span></div>
                <div class="deep-flow-body">${escapeHtml(m.love_tip || "")}</div>
              </div>
              <div class="deep-flow-card">
                <div class="deep-flow-head"><span>👶 ${Number(m.month)}월 자녀 · 가족운</span></div>
                <div class="deep-flow-body">${escapeHtml(m.children_tip || "")}</div>
              </div>
              <div class="deep-flow-card">
                <div class="deep-flow-head"><span>🩺 ${Number(m.month)}월 건강 · 컨디션운</span></div>
                <div class="deep-flow-body">${escapeHtml(m.health_tip || "")}</div>
              </div>
              <div class="deep-flow-card" style="background:#fff7ed; border-color:#fed7aa;">
                <div class="deep-flow-head" style="color:#9a3412;"><span>⚠ ${Number(m.month)}월 주의사항 · 전략</span></div>
                <div class="deep-flow-body" style="color:#7c2d12;">${escapeHtml(m.caution || "")}</div>
              </div>
            </div>
            ${m.gaeun_tip ? `<div class="action-tip-box"><strong>🍀 ${Number(m.month)}월 개운법:</strong> ${escapeHtml(m.gaeun_tip)}</div>` : ""}
          </article>
        `;
      }).join("");
    };

    if ($("monthlyFilterBar")) {
      $("monthlyFilterBar").querySelectorAll(".tab-btn").forEach((b) => {
        b.classList.toggle("active", b.dataset.mfilter === "all");
        b.onclick = () => {
          $("monthlyFilterBar").querySelectorAll(".tab-btn").forEach((x) => x.classList.toggle("active", x === b));
          renderMonthlyAllList(b.dataset.mfilter || "all");
        };
      });
    }
    renderMonthlyAllList("all");

    $("monthlyChart").innerHTML = mo.months.map((m, idx) => {
      const cls = bestSet.has(m.month) ? "best" : (cautionSet.has(m.month) ? "caution" : "");
      return `
        <div class="m-col month-click" data-month="${Number(m.month)}" title="클릭해서 ${escapeHtml(m.label)} ${escapeHtml(m.ganji)} 상세 월운으로 이동 (${Number(m.score)}점)">
          <div class="m-score">${Number(m.score)}</div>
          <div class="m-bar-wrap"><div class="m-bar anim-col-grow ${cls}" style="height:${Number(m.score)}%; animation-delay:${isReducedMotion() ? 0 : idx * 45}ms;"></div></div>
          <div class="m-label">${escapeHtml(m.label)}</div>
          <div class="m-gj">${escapeHtml(m.ganji)}</div>
        </div>
      `;
    }).join("");
    $("monthlyChart").querySelectorAll(".month-click").forEach((col) => {
      col.addEventListener("click", () => {
        const mNum = Number(col.dataset.month);
        $("monthlyChart").querySelectorAll(".month-click").forEach((el) => el.classList.toggle("active", Number(el.dataset.month) === mNum));
        if ($("monthlyFilterBar")) {
          $("monthlyFilterBar").querySelectorAll(".tab-btn").forEach((x) => x.classList.toggle("active", x.dataset.mfilter === "all"));
        }
        renderMonthlyAllList("all");
        const targetCard = $(`monthCard-${mNum}`);
        if (targetCard) {
          targetCard.scrollIntoView({ behavior: isReducedMotion() ? "auto" : "smooth", block: "start" });
        }
      });
    });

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
        openFortuneSection("sectionDaeunReport");
        renderDaeunStandaloneSection();
        $("daeunHeroBox")?.scrollIntoView({ behavior: isReducedMotion() ? "auto" : "smooth", block: "nearest" });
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

      // 결과가 나오면 상단 프로필 칩 갱신 + 액션 바 표시 + 미리보기 목차 숨김 + 입력 폼 자동 접기(1줄 요약)
      if ($("resultActionsBar")) $("resultActionsBar").classList.remove("hidden");
      if ($("magazinePreviewShelf")) $("magazinePreviewShelf").classList.add("hidden");
      if ($("selectedContentBanner")) $("selectedContentBanner").classList.add("hidden");
      if ($("btnSubmit")) $("btnSubmit").textContent = "내 사주 바로 보기";
      const formDet = $("inputFormDetails");
      const nm = payload.name ? `${payload.name} · ` : "";
      const tmTxt = payload.unknown_time ? "시간 모름" : `${String(payload.hour).padStart(2, "0")}:${String(payload.minute).padStart(2, "0")}`;
      const cityTxt = payload.birth_city ? ` · ${payload.birth_city}` : "";
      const summaryLabel = `${nm}${payload.year}.${String(payload.month).padStart(2, "0")}.${String(payload.day).padStart(2, "0")} ${tmTxt} (${payload.gender}${cityTxt})`;
      if (formDet) {
        if ($("inputSummaryTitle")) $("inputSummaryTitle").textContent = summaryLabel;
        if ($("inputToggleHint")) $("inputToggleHint").textContent = "다시 입력하기 ▾";
        formDet.open = false;
      }
      if ($("topProfilePill")) {
        const shortName = payload.name || `${payload.year}.${String(payload.month).padStart(2, "0")}.${String(payload.day).padStart(2, "0")}`;
        $("topProfilePill").textContent = `👤 ${shortName} (${payload.gender}) · 변경`;
        $("topProfilePill").classList.add("registered");
      }

      // 비동기 병렬 실행: (1) 오늘·월별·대운 운세 즉시 로드 + (2) 13대 심층 리포트 생성
      const tmPromise = loadTodayAndMonthly(sajuData);
      runInterpretation(sajuData, seq);

      // 홈 허브에서 특정 콘텐츠(신년운세·10년 대운·운세 달력 등)를 골라 들어온 경우 즉시 해당 화면으로 안내
      if (pendingHubTarget) {
        const dest = pendingHubTarget;
        pendingHubTarget = null;
        if (dest === "yearly_fortune" || dest === "daeun_fortune" || dest === "today_calendar") {
          await tmPromise;
          routeToLoadedHubContent(dest);
        } else if (dest === "manseryeok_only") {
          if ($("expertManseryeokDetails")) $("expertManseryeokDetails").open = true;
          $("manseryeokSection")?.scrollIntoView({ behavior: isReducedMotion() ? "auto" : "smooth", block: "start" });
        }
      }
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
  let pendingHubTarget = null;

  const HUB_CONTENT_META = {
    saju_full: { title: "📜 정통 종합 사주 (14대 심층 감정)", sub: "생년월일을 입력하시면 사주 총평, 답답함 해소 시기, 재물·직업·결혼·자식운까지 14대 심층 리포트를 바로 보여드려요.", cta: "정통 종합 사주 바로 보기", needsSaju: true },
    yearly_fortune: { title: "📆 2026 · 2027 신년운세 (년운)", sub: "생년월일을 입력하시면 상·하반기 승부처, 올해의 경사·주의 사건, 12개월 상세 월운으로 바로 이동해요.", cta: "신년운세(년운) 바로 보기", needsSaju: true },
    daeun_fortune: { title: "⏳ 10년 대운별 평생 상세 풀이", sub: "생년월일을 입력하시면 앞 5년·뒤 5년 흐름과 10년 대운별 심층 풀이 화면으로 바로 이동해요.", cta: "10년 대운 풀이 바로 보기", needsSaju: true },
    today_calendar: { title: "🗓 오늘의 운세 · 월운 · 운세 달력", sub: "생년월일을 입력하시면 오늘 일진과 날씨·이사·이발·미팅 무난일 달력으로 바로 이동해요.", cta: "오늘의 운세 · 달력 보기", needsSaju: true },
    theme_career: { title: "💰 재물 · 사업 · 이직운 집중 풀이", sub: "생년월일을 입력하시면 돈이 모이는 공식과 직업·이직 타이밍 풀이로 바로 안내해 드려요.", cta: "재물·직업운 바로 보기", needsSaju: true, group: "career" },
    theme_relation: { title: "💞 연애 · 배우자 · 대인관계 풀이", sub: "생년월일을 입력하시면 인연의 흐름과 배우자궁 심층 풀이로 바로 안내해 드려요.", cta: "연애·배우자운 바로 보기", needsSaju: true, group: "relation" },
    theme_life_stage: { title: "🌱 초년 · 중년 · 말년 인생 3시기 풀이", sub: "생년월일을 입력하시면 0~30세 · 30~60세 · 60세 이후 큰 흐름으로 바로 안내해 드려요.", cta: "초·중·말년운 바로 보기", needsSaju: true, group: "life_stage" },
    theme_health: { title: "🩺 건강 체질 · 개운 플랜", sub: "생년월일을 입력하시면 오행 한열 체질과 생활 속 개운 루틴 풀이로 바로 안내해 드려요.", cta: "건강·개운 플랜 보기", needsSaju: true, group: "health" },
    manseryeok_only: { title: "🧭 정밀 만세력 조회 (전통·자연시 비교)", sub: "생년월일을 입력하시면 두 가지 만세력 자동 비교와 지장간·신살·오행 분포표를 바로 열어드려요.", cta: "정밀 만세력 바로 보기", needsSaju: true },
  };

  function openMainPanel(panelId) {
    const navBtn = document.querySelector(`.main-nav-btn[data-panel="${panelId}"]`);
    if (navBtn) navBtn.click();
  }

  function routeToLoadedHubContent(contentKey) {
    if (contentKey === "saju_full") {
      openMainPanel("panelPersonal");
      if (currentSections && currentSections.length) renderSectionsByGroup("all");
      return;
    }
    if (contentKey === "manseryeok_only") {
      openMainPanel("panelPersonal");
      if ($("expertManseryeokDetails")) $("expertManseryeokDetails").open = true;
      $("manseryeokSection")?.scrollIntoView({ behavior: isReducedMotion() ? "auto" : "smooth", block: "start" });
      return;
    }
    if (contentKey === "yearly_fortune") {
      openMainPanel("panelTimeline");
      openFortuneSection("sectionYearlyReport");
      renderYearlyStandaloneSection();
      return;
    }
    if (contentKey === "daeun_fortune") {
      openMainPanel("panelTimeline");
      openFortuneSection("sectionDaeunReport");
      renderDaeunStandaloneSection();
      return;
    }
    if (contentKey === "today_calendar") {
      openMainPanel("panelTimeline");
      openFortuneSection("sectionDailyCalendar");
      const dayBtn = document.querySelector('#periodTabBar .sub-pill-btn[data-period="daily"]');
      if (dayBtn) dayBtn.click();
      return;
    }
    const meta = HUB_CONTENT_META[contentKey];
    if (meta && meta.group) {
      openMainPanel("panelPersonal");
      if (currentSections && currentSections.length) {
        renderSectionsByGroup(meta.group);
        $("tabBar")?.scrollIntoView({ behavior: isReducedMotion() ? "auto" : "smooth", block: "start" });
      } else {
        pendingThemeGroup = meta.group;
      }
    }
  }

  function enterHubContent(contentKey) {
    // 1) 사주 입력 없이 바로 들어가는 독립 콘텐츠
    if (contentKey === "compat") {
      openMainPanel("panelTools");
      const cBtn = document.querySelector('#toolsSubNav .sub-pill-btn[data-tool="panelCompat"]');
      if (cBtn) cBtn.click();
      if (currentManseryeokData && $("btnFillAFromPersonal")) $("btnFillAFromPersonal").click();
      return;
    }
    if (contentKey === "auspicious") {
      openMainPanel("panelTools");
      const aBtn = document.querySelector('#toolsSubNav .sub-pill-btn[data-tool="panelAuspicious"]');
      if (aBtn) aBtn.click();
      return;
    }
    if (contentKey === "tarot" || contentKey === "iching" || contentKey === "qimen") {
      openMainPanel("panelDivination");
      const subMap = { tarot: "divTarot", iching: "divIching", qimen: "divQimen" };
      const sBtn = document.querySelector(`#divSubNav .sub-pill-btn[data-sub="${subMap[contentKey]}"]`);
      if (sBtn) sBtn.click();
      return;
    }
    if (contentKey === "psych") {
      openMainPanel("panelPsych");
      return;
    }
    if (contentKey === "time_finder") {
      openMainPanel("panelPersonal");
      if ($("inputFormDetails")) $("inputFormDetails").open = true;
      if ($("btnOpenTimeFinderLink")) $("btnOpenTimeFinderLink").click();
      return;
    }

    // 2) 내 사주 기반 콘텐츠: 이미 등록되어 있으면 즉시 결과로 이동, 미등록이면 선택한 콘텐츠 전용 Step-1 입력 열기
    if (currentManseryeokData) {
      routeToLoadedHubContent(contentKey);
      return;
    }

    const meta = HUB_CONTENT_META[contentKey] || HUB_CONTENT_META.saju_full;
    pendingHubTarget = contentKey;
    pendingThemeGroup = meta.group || null;
    openMainPanel("panelPersonal");
    if ($("magazinePreviewShelf")) $("magazinePreviewShelf").classList.add("hidden");
    if ($("selectedContentBanner")) {
      $("selectedContentBanner").classList.remove("hidden");
      if ($("selectedContentTitle")) $("selectedContentTitle").textContent = meta.title;
      if ($("selectedContentSub")) $("selectedContentSub").textContent = meta.sub;
    }
    if ($("btnSubmit")) $("btnSubmit").textContent = meta.cta;
    if ($("inputFormDetails")) $("inputFormDetails").open = true;
    if ($("name")) $("name").focus();
  }

  document.querySelectorAll("[data-hub-content]").forEach((btn) => {
    btn.addEventListener("click", () => enterHubContent(btn.dataset.hubContent));
  });

  if ($("btnBrandHome")) $("btnBrandHome").addEventListener("click", () => openMainPanel("panelHome"));
  if ($("btnGoHomeFromResult")) $("btnGoHomeFromResult").addEventListener("click", () => openMainPanel("panelHome"));
  if ($("btnBackToHome")) $("btnBackToHome").addEventListener("click", () => openMainPanel("panelHome"));
  if ($("btnTimelineGoInput")) {
    $("btnTimelineGoInput").addEventListener("click", () => enterHubContent("yearly_fortune"));
  }
  if ($("topProfilePill")) {
    $("topProfilePill").addEventListener("click", () => {
      openMainPanel("panelPersonal");
      if ($("inputFormDetails")) $("inputFormDetails").open = true;
      if ($("selectedContentBanner")) {
        $("selectedContentBanner").classList.remove("hidden");
        if ($("selectedContentTitle")) $("selectedContentTitle").textContent = currentManseryeokData ? "👤 내 사주 정보 변경" : "👤 내 사주 등록하기";
        if ($("selectedContentSub")) $("selectedContentSub").textContent = "한 번만 등록해 두면 정통사주·신년운세·10년 대운·월운·궁합·택일에서 자동으로 이어집니다.";
      }
      if ($("name")) $("name").focus();
    });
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

  // -------------------------------------------------------------------------
  // 사주 용어 클릭 해설 사전 & 5각 오행·십신 레이더 차트 (척척 만세력 참조)
  // -------------------------------------------------------------------------
  const SAJU_TERM_DICT = {
    // 기초 가이드 6종 & 기둥/행 설명
    "만세력 보는 법": {
      cat: "기초 가이드",
      title: "만세력 보는 법",
      desc: "만세력은 태어난 연·월·일·시 네 기둥(사주)의 여덟 글자(팔자)를 정리한 표입니다. 오른쪽 년주(초년·배경)에서 왼쪽 시주(말년·결실)로 읽으며, 가장 중요한 기준은 가운데 '일주'의 위 글자인 일간(나)입니다.",
      tip: "처음에는 일간(나)과 월지(태어난 달의 계절), 그리고 가장 많이 보이는 십성 1~2개만 확인하셔도 큰 그림이 잡힙니다.",
    },
    "일간": {
      cat: "기초 가이드",
      title: "일간 (日干 · 나 자신)",
      desc: "일주의 위쪽 글자로, 사주 전체에서 '나 자신'의 본질적인 기질과 생각의 중심을 뜻합니다. 사주의 모든 십성(육친)과 운의 흐름은 이 일간을 기준으로 계산됩니다.",
      tip: "일간은 타고난 성향의 출발점이며, 주변 글자들과 어울리며 입체적인 성격이 만들어집니다.",
    },
    "오행": {
      cat: "기초 가이드",
      title: "오행 (木·火·土·金·水 다섯 기운)",
      desc: "세상의 변화를 나무(성장·시작), 불(열정·표현), 흙(균형·신뢰), 쇠(결단·정리), 물(지혜·유연함) 다섯 가지 기운으로 나눈 개념입니다. 어느 한 기운이 많거나 적어도 좋고 나쁨이 아니라 개성과 보완 포인트로 봅니다.",
      tip: "부족한 오행은 색감·취미·생활 습관이나 잘 맞는 사람과의 협업으로 자연스럽게 채울 수 있어요.",
    },
    "천간지지": {
      cat: "기초 가이드",
      title: "천간 (天干) · 지지 (地支)",
      desc: "위 칸의 천간(10글자)은 겉으로 드러나는 생각·의지·사회적 모습을, 아래 칸의 지지(12글자)는 현실적인 환경·속마음·행동 기반을 나타냅니다.",
      tip: "천간은 '내가 지향하는 방향', 지지는 '실제로 발 딛고 서 있는 현실'로 이해하시면 쉽습니다.",
    },
    "십성": {
      cat: "기초 가이드",
      title: "십성 (十星 · 육친)",
      desc: "일간(나)과 다른 글자들의 관계를 10가지 역할로 분류한 것입니다. 비겁(주체성·동료), 식상(표현·재능), 재성(재물·현실감각), 관성(책임·명예), 인성(배움·지원) 5그룹으로 나뉩니다.",
      tip: "강하게 자리한 십성이 내가 주로 쓰는 무기와 삶의 관심 분야를 보여 줍니다.",
    },
    "대운세운": {
      cat: "기초 가이드",
      title: "대운 (10년 흐름) · 세운 (그해의 흐름)",
      desc: "사주 원국이 타고난 자동차라면, 대운은 10년마다 바뀌는 큰 도로(계절)이고, 세운은 해마다 달라지는 날씨입니다. 같은 사주라도 어떤 대운과 세운을 지나느냐에 따라 기회가 열리고 분위기가 달라집니다.",
      tip: "대운은 10년 단위의 큰 방향을, 세운은 올해의 구체적인 실천 타이밍을 살피는 데 활용하세요.",
    },
    "년주": { cat: "사주 기둥", title: "년주 (年柱 · 조상·사회궁)", desc: "태어난 해의 기둥으로 초년기(약 0~20세)의 환경, 가문·어린 시절 배경, 첫인상과 넓은 사회적 무대를 보여 줍니다." },
    "월주": { cat: "사주 기둥", title: "월주 (月柱 · 부모·직업궁)", desc: "태어난 달의 기둥으로 청년기(약 20~40세), 부모·형제와의 인연, 그리고 사회생활과 직업 적성의 핵심 무대가 됩니다." },
    "일주": { cat: "사주 기둥", title: "일주 (日柱 · 본인·배우자궁)", desc: "태어난 날의 기둥으로 중년기(약 40~60세)를 대표합니다. 위 글자(일간)는 나 자신, 아래 글자(일지)는 배우자·가까운 파트너와 내면의 안식처를 뜻합니다." },
    "시주": { cat: "사주 기둥", title: "시주 (時柱 · 자식·말년궁)", desc: "태어난 시간의 기둥으로 말년기(약 60세 이후), 자녀·후배·제자와의 인연, 그리고 인생 후반의 결실과 숨겨진 꿈을 보여 줍니다." },
    "육친궁": { cat: "원국 항목", title: "육친궁 (궁성 자리)", desc: "사주의 네 기둥이 각각 어떤 인생 시기와 가족·사회적 관계를 담당하는지 알려주는 자리 배치입니다." },
    "천간십성": { cat: "원국 항목", title: "천간십성", desc: "겉으로 드러난 천간 글자가 일간(나)과 어떤 관계(십성)인지 표시합니다. 주로 대외적인 성향과 활동 스타일을 보여 줍니다." },
    "천간": { cat: "원국 항목", title: "천간 (天干 · 하늘의 기운)", desc: "갑·을·병·정·무·기·경·신·임·계 10글자로, 생각·가치관·밖으로 드러나는 에너지와 방향성을 나타냅니다." },
    "지지": { cat: "원국 항목", title: "지지 (地支 · 땅의 기운)", desc: "자·축·인·묘·진·사·오·미·신·유·술·해 12띠 글자로, 계절·현실 환경·실제 행동력과 속마음을 나타냅니다." },
    "지지십성": { cat: "원국 항목", title: "지지십성", desc: "현실 기반인 지지 글자가 일간(나)과 어떤 십성 관계인지 보여 줍니다. 내면의 욕구와 실제 생활 방식을 읽는 데 중요합니다." },
    "지장간": {
      cat: "원국 항목",
      title: "지장간 (地藏干 · 지지 속 숨은 기운)",
      desc: "지지 글자 안에 숨어 있는 2~3개의 천간 기운입니다. 겉으로 보이지 않는 잠재력, 숨겨진 재능, 그리고 시간이 흐르며 드러나는 속마음을 보여 줍니다.",
      tip: "월지(태어난 달)의 별표(★)는 태어난 시점에 가장 강하게 작용하던 '사령' 기운을 뜻합니다.",
    },
    "길신·특수신살": {
      cat: "원국 항목",
      title: "길신 (귀인·록) · 특수신살",
      desc: "초록 배지(길신)는 주변의 도움·학업·재복처럼 든든한 뒷받침이 되는 기운을, 주황 배지(특수살)는 카리스마·전문성·개성처럼 강하게 도드라지는 특징을 뜻합니다.",
      tip: "특수살은 흉한 운명이 아니라 강한 에너지이므로, 잘 맞는 일과 태도로 쓰면 오히려 큰 무기가 됩니다.",
    },
    "12운성": {
      cat: "원국 항목",
      title: "12운성 (에너지의 12단계)",
      desc: "기운이 태어나고 자라고 절정에 이른 뒤 쉬어가는 12단계 흐름입니다. 앞은 일간(나) 기준, 괄호 안은 해당 기둥 스스로의 힘(자좌)을 나타냅니다.",
    },
    "12신살": {
      cat: "원국 항목",
      title: "12신살 (움직임과 환경의 색깔)",
      desc: "년지(태어난 해)와 일지(태어난 날)를 기준으로 각 자리가 어떤 활동성·매력·변화 성향을 띠는지 보여 주는 참고 지표입니다.",
    },
    "합충파형해": {
      cat: "원국 항목",
      title: "합 · 충 · 파 · 형 · 해",
      desc: "사주 글자들끼리 서로 끌어당기거나(합) 부딪히며 변화를 만드는(충·파·형·해) 상호작용입니다. 불이 켜진 항목은 해당 기둥이 다른 글자와 활발히 영향을 주고받고 있음을 뜻합니다.",
    },
    "공망": {
      cat: "원국 항목",
      title: "공망 (空亡 · 비어 있는 여백)",
      desc: "60갑자 순환에서 일주 기준으로 잠시 비워진 두 글자입니다. 해당 분야에서는 집착을 내려놓을수록 오히려 마음이 편해지고, 정신적·창의적 영역에서 깊은 통찰이 열리기도 합니다.",
      tip: "공망은 부족함이 아니라 '여백의 미'로 이해하시고, 무리한 욕심보다 유연한 태도를 유지하면 좋습니다.",
    },

    // 10 천간
    "甲": { cat: "천간 · 양목(木+)", title: "甲 (갑목 · 곧게 뻗는 큰 나무)", desc: "시작하는 힘, 자존감, 솔직함과 추진력이 돋보이는 기운입니다. 위로 성장하려는 의지가 강하고 리더십과 개척 정신이 좋습니다." },
    "乙": { cat: "천간 · 음목(木-)", title: "乙 (을목 · 유연한 덩굴·화초)", desc: "부드러운 적응력과 끈기, 섬세한 감각을 지닌 기운입니다. 어떤 환경에서도 유연하게 뿌리를 내리며 관계를 조율하는 힘이 강합니다." },
    "丙": { cat: "천간 · 양화(火+)", title: "丙 (병화 · 밝게 비추는 태양)", desc: "따뜻하고 시원시원한 표현력, 열정과 공정함이 돋보이는 기운입니다. 주변을 밝게 만들고 숨김없이 에너지를 나누는 매력이 있습니다." },
    "丁": { cat: "천간 · 음화(火-)", title: "丁 (정화 · 은은한 촛불·별빛)", desc: "집중력, 섬세한 배려, 깊은 감수성을 지닌 기운입니다. 겉은 차분해 보여도 속에는 단단한 열정과 전문성을 품고 있습니다." },
    "戊": { cat: "천간 · 양토(土+)", title: "戊 (무토 · 듬직한 큰 산)", desc: "묵직한 신뢰감, 포용력, 중심을 지키는 힘이 강한 기운입니다. 쉽게 흔들리지 않고 주변 사람들에게 안정감을 줍니다." },
    "己": { cat: "천간 · 음토(土-)", title: "己 (기토 · 비옥한 대지·텃밭)", desc: "실속 있고 꼼꼼하며, 사람을 품고 키워내는 실용적인 기운입니다. 섬세한 관리 능력과 현실 감각이 뛰어납니다." },
    "庚": { cat: "천간 · 양금(金+)", title: "庚 (경금 · 단단한 원석·강철)", desc: "결단력, 의리, 분명한 기준과 돌파력이 돋보이는 기운입니다. 옳고 그름이 명확하며 어려운 과제를 정면으로 해결하는 힘이 있습니다." },
    "辛": { cat: "천간 · 음금(金-)", title: "辛 (신금 · 정교한 보석·바늘)", desc: "섬세한 안목, 깔끔한 완성도, 자존심과 예리한 판단력을 지닌 기운입니다. 작은 디테일을 놓치지 않고 품격 있게 마무리합니다." },
    "壬": { cat: "천간 · 양수(水+)", title: "壬 (임수 · 넓게 흐르는 큰 바다)", desc: "스케일이 크고 지혜로우며, 변화에 유연하게 대처하는 기운입니다. 깊은 통찰력과 포용력으로 큰 흐름을 읽는 눈이 좋습니다." },
    "癸": { cat: "천간 · 음수(水-)", title: "癸 (계수 · 스며드는 단비·샘물)", desc: "맑은 직관력, 섬세한 공감 능력, 조용히 스며드는 지혜의 기운입니다. 상황 파악이 빠르고 아이디어를 유연하게 풀어냅니다." },

    // 12 지지
    "子": { cat: "지지 · 수(水) · 한겨울", title: "子 (자 · 쥐)", desc: "새로운 순환이 시작되는 지혜와 아이디어의 자리입니다. 눈치가 빠르고 실속을 잘 챙기며 은근한 집중력이 좋습니다." },
    "丑": { cat: "지지 · 토(土) · 늦겨울", title: "丑 (축 · 소)", desc: "차곡차곡 쌓아 올리는 성실함과 인내, 저장의 기운입니다. 느긋해 보여도 목표를 끝까지 밀고 가는 저력이 있습니다." },
    "寅": { cat: "지지 · 목(木) · 초봄", title: "寅 (인 · 호랑이)", desc: "봄이 열리는 역동적인 추진력과 도전 정신의 자리입니다. 스케일이 크고 새로운 일을 기획·시작하는 에너지가 강합니다." },
    "卯": { cat: "지지 · 목(木) · 한봄", title: "卯 (묘 · 토끼)", desc: "다정하고 센스 있으며, 창의력과 대인 매력이 돋보이는 자리입니다. 섬세한 감각과 빠른 순발력을 지녔습니다." },
    "辰": { cat: "지지 · 토(土) · 늦봄", title: "辰 (진 · 용)", desc: "큰 포부와 변화·조율의 기운을 품은 자리입니다. 이상과 현실을 연결하며 다양한 재능을 하나로 모으는 힘이 있습니다." },
    "巳": { cat: "지지 · 화(火) · 초여름", title: "巳 (사 · 뱀)", desc: "명석한 두뇌, 세련된 표현력, 활발한 활동성이 돋보이는 자리입니다. 상황 판단이 빠르고 멀티태스킹에 강합니다." },
    "午": { cat: "지지 · 화(火) · 한여름", title: "午 (오 · 말)", desc: "화려한 에너지, 솔직한 열정, 존재감이 뚜렷한 자리입니다. 사람들과 어울리며 무대 중심에서 빛나는 힘이 있습니다." },
    "未": { cat: "지지 · 토(土) · 늦여름", title: "未 (미 · 양)", desc: "따뜻한 배려심과 예술적 감수성, 결실을 숙성시키는 자리입니다. 겉은 부드러우나 속에는 자기만의 단단한 신념이 있습니다." },
    "申": { cat: "지지 · 금(金) · 초가을", title: "申 (신 · 원숭이)", desc: "재치 있고 실무 감각이 뛰어나며, 문제 해결과 이동·변화에 강한 자리입니다. 기술·전문성을 빠르게 익히는 재능이 있습니다." },
    "酉": { cat: "지지 · 금(金) · 한가을", title: "酉 (유 · 닭)", desc: "정확하고 깔끔하며, 완성도와 미적 감각이 뛰어난 자리입니다. 분석력이 좋아 전문 분야에서 신뢰를 얻기 쉽습니다." },
    "戌": { cat: "지지 · 토(土) · 늦가을", title: "戌 (술 · 개)", desc: "충직함과 책임감, 끝까지 지켜내는 신뢰의 자리입니다. 정신적 가치와 철학을 중시하며 묵직한 보호 본능이 있습니다." },
    "亥": { cat: "지지 · 수(水) · 초겨울", title: "亥 (해 · 돼지)", desc: "풍부한 지혜, 너그러운 포용력, 깊은 사색의 자리입니다. 아이디어를 저장하고 크게 확장하는 잠재력이 뛰어납니다." },

    // 10 십성
    "비견": { cat: "십성 · 비겁", title: "비견 (比肩 · 나와 나란한 주체성)", desc: "독립심, 자존감, 스스로 길을 개척하는 추진력을 뜻합니다. 동료·친구와 대등하게 협업할 때 시너지가 납니다." },
    "겁재": { cat: "십성 · 비겁", title: "겁재 (劫財 · 강한 승부욕과 추진력)", desc: "도전 정신, 과감한 결단, 경쟁 속에서 빛나는 돌파력을 뜻합니다. 다만 지출 관리와 역할 분담을 명확히 해두면 더욱 든든합니다." },
    "비겁": { cat: "십성 · 비겁", title: "겁재 (劫財 · 강한 승부욕과 추진력)", desc: "도전 정신, 과감한 결단, 경쟁 속에서 빛나는 돌파력을 뜻합니다. 목표가 분명할수록 강한 실행력으로 이어집니다." },
    "식신": { cat: "십성 · 식상", title: "식신 (食神 · 꾸준한 재능과 복록)", desc: "온화한 표현력, 연구·제작 능력, 의식주의 풍요를 뜻합니다. 한 분야를 꾸준히 파고들어 전문성을 쌓는 힘이 좋습니다." },
    "상관": { cat: "십성 · 식상", title: "상관 (傷官 · 번뜩이는 창의력과 언변)", desc: "남다른 아이디어, 뛰어난 말솜씨, 기존 틀을 깨는 혁신성을 뜻합니다. 기획·예술·콘텐츠·컨설팅 분야에서 매력이 크게 살아납니다." },
    "편재": { cat: "십성 · 재성", title: "편재 (偏財 · 넓은 시야와 사업·투자 감각)", desc: "빠른 기회 포착, 활발한 인맥, 큰 흐름을 다루는 재물 감각을 뜻합니다. 유통·비즈니스·프로젝트 확장에 강점이 있습니다." },
    "정재": { cat: "십성 · 재성", title: "정재 (正財 · 꼼꼼한 관리와 안정적 자산)", desc: "성실함, 신용, 차곡차곡 모으는 현실적인 자산 관리 능력을 뜻합니다. 계획적인 재무 운영과 안정적인 기반 구축에 강합니다." },
    "편관": { cat: "십성 · 관성", title: "편관 (偏官 · 카리스마와 위기 돌파력)", desc: "강한 책임감, 압박을 이겨내는 결단력, 리더십을 뜻합니다. 어려운 현장을 정리하고 조직을 이끄는 역할에서 빛납니다." },
    "정관": { cat: "십성 · 관성", title: "정관 (正官 · 신뢰와 질서, 바른 명예)", desc: "원칙을 지키는 품격, 안정적인 조직 적응력, 사회적 평판을 뜻합니다. 꾸준히 신뢰를 쌓아 명예와 지위를 얻는 기운입니다." },
    "편인": { cat: "십성 · 인성", title: "편인 (偏印 · 깊은 직관과 독창적 통찰)", desc: "남들이 보지 못하는 관점을 읽어내는 직관력, 철학·예술·전문 기술 습득 능력을 뜻합니다. 독자적인 전문 영역을 구축하기 좋습니다." },
    "정인": { cat: "십성 · 인성", title: "정인 (正印 · 따뜻한 배움과 든든한 지원)", desc: "학업·자격·문서운과 윗사람의 후원, 따뜻한 포용력을 뜻합니다. 배움을 통해 실력을 다지고 주변의 도움을 받기 좋은 기운입니다." },

    // 12운성
    "장생": { cat: "12운성", title: "장생 (長生 · 새싹이 돋는 시작의 힘)", desc: "막 태어나 주변의 축복과 도움을 받으며 성장하는 기운입니다. 배움이 빠르고 새로운 시작에 운이 잘 따릅니다." },
    "목욕": { cat: "12운성", title: "목욕 (沐浴 · 매력과 호기심, 감성)", desc: "세상에 호기심이 많고 꾸밈·표현·예술 감각이 살아나는 기운입니다. 다채로운 경험 속에서 매력이 빛납니다." },
    "관대": { cat: "12운성", title: "관대 (冠帶 · 사회로 나서는 당당함)", desc: "성인이 되어 옷을 갖춰 입듯 자신감과 자존심이 올라오는 시기입니다. 추진력과 자기주장이 분명해집니다." },
    "건록": { cat: "12운성 · 길신", title: "건록 (建祿 · 자립심과 탄탄한 실력)", desc: "스스로의 힘으로 자리 잡고 안정된 결실을 만들어내는 기운입니다. 성실한 노력과 직업적 자립 기반이 강합니다." },
    "제왕": { cat: "12운성", title: "제왕 (帝旺 · 정점에 오른 주도력)", desc: "에너지가 가장 왕성한 시기로 리더십과 독립심이 뛰어납니다. 주도적으로 이끌되 주변 의견도 함께 들으면 더욱 빛납니다." },
    "쇠": { cat: "12운성", title: "쇠 (衰 · 원숙한 판단과 노련미)", desc: "무리하게 나서기보다 경험과 지혜로 상황을 안정적으로 조율하는 기운입니다. 차분하고 실속 있는 판단력이 강점입니다." },
    "병": { cat: "12운성", title: "병 (病 · 섬세한 감수성과 기획력)", desc: "체력보다 감성·상상력·공감 능력이 예민하게 열리는 기운입니다. 예술·상담·기획처럼 세심한 분야에서 재능이 드러납니다." },
    "사": { cat: "12운성", title: "사 (死 · 고요한 집중과 깊은 탐구)", desc: "외부 소음을 줄이고 한 가지 주제에 깊이 몰입하는 기운입니다. 연구·분석·정신적 성숙에 강한 집중력을 보입니다." },
    "묘": { cat: "12운성", title: "묘 (墓 · 알뜰한 저장과 내실)", desc: "밖으로 과시하기보다 실속을 챙기고 차곡차곡 쌓아두는 기운입니다. 재물 관리나 기록·수집·전통 분야에서 안정감을 발휘합니다." },
    "절": { cat: "12운성", title: "절 (絕 · 깔끔한 전환과 새 출발)", desc: "낡은 흐름을 정리하고 완전히 새로운 판을 여는 전환의 기운입니다. 유연하게 방향을 바꿀 때 오히려 큰 기회가 옵니다." },
    "태": { cat: "12운성", title: "태 (胎 · 새로운 가능성의 잉태)", desc: "순수한 상상력과 새로운 아이디어가 싹트는 기운입니다. 기획·창작의 출발점이 되며 유연한 적응력이 좋습니다." },
    "양": { cat: "12운성", title: "양 (養 · 차분히 기르고 다지는 힘)", desc: "어머니 품에서 안전하게 자라듯 온화하고 안정적인 준비의 기운입니다. 주변의 보살핌을 받거나 누군가를 길러내는 역할과 잘 맞습니다." },

    // 12신살
    "겁살": { cat: "12신살", title: "겁살 (劫殺 · 과감한 돌파와 결단)", desc: "순간적인 판단력과 위기 대응력이 돋보이는 기운입니다. 큰 결정을 앞둘 때는 서두르지 말고 조건을 한 번 더 확인하세요." },
    "재살": { cat: "12신살", title: "재살 (災殺 · 치밀한 계산과 지략)", desc: "위기를 미리 감지하고 전략적으로 대처하는 눈치가 빠른 기운입니다. 계획과 대비를 철저히 할수록 강점이 됩니다." },
    "천살": { cat: "12신살", title: "천살 (天殺 · 높은 이상과 하늘의 흐름)", desc: "정신적 가치와 큰 명분을 중시하는 기운입니다. 스스로 통제하기 어려운 변수는 겸허히 받아들이고 기본을 지키면 평안합니다." },
    "지살": { cat: "12신살", title: "지살 (地殺 · 이동과 새로운 무대)", desc: "이사·출장·이직처럼 공간을 옮기며 새로운 기회를 만나는 활동적인 기운입니다." },
    "년살": { cat: "12신살", title: "년살 (도화살 · 시선을 끄는 매력)", desc: "자연스러운 인기와 세련된 감각, 사람들을 끌어당기는 매력의 기운입니다. 대인관계·브랜딩·방송·예술에 강점이 있습니다." },
    "도화살": { cat: "12신살", title: "도화살 (桃花殺 · 시선을 끄는 매력)", desc: "자연스러운 인기와 세련된 감각, 사람들을 끌어당기는 매력의 기운입니다." },
    "월살": { cat: "12신살", title: "월살 (月殺 · 어둠 속 등불 같은 지혜)", desc: "잠시 막힌 듯한 순간에도 차분히 길을 찾아내는 내면의 지혜와 인내의 기운입니다." },
    "망신살": { cat: "12신살", title: "망신살 (亡身殺 · 솔직한 개성과 노출)", desc: "속을 숨기지 않고 솔직하게 드러내는 기운입니다. 말과 행동의 품격을 지키면 오히려 진정성 있는 매력으로 인정받습니다." },
    "장성살": { cat: "12신살", title: "장성살 (將星殺 · 중심을 잡는 리더십)", desc: "조직이나 모임에서 자연스럽게 중심 역할을 맡는 당당하고 듬직한 리더십의 기운입니다." },
    "반안살": { cat: "12신살", title: "반안살 (攀鞍殺 · 안정된 자리와 승진)", desc: "말안장에 편안히 올라탄 듯 안정적인 기반과 지위 상승, 실속 있는 성취를 돕는 길한 기운입니다." },
    "역마살": { cat: "12신살", title: "역마살 (驛馬殺 · 활발한 이동과 글로벌 감각)", desc: "한곳에 머물기보다 넓게 움직이고 소통할수록 운이 트이는 기운입니다. 해외·무역·출장·온라인 확장에 유리합니다." },
    "육해살": { cat: "12신살", title: "육해살 (六害殺 · 섬세한 배려와 봉사)", desc: "주변을 세심하게 살피고 돕는 기운입니다. 컨디션 관리와 일정 여유를 챙기면서 움직이면 안정감이 높아집니다." },
    "화개살": { cat: "12신살", title: "화개살 (華蓋殺 · 깊은 예술성과 철학)", desc: "화려함을 덮고 내면을 갈고닦는 예술·학문·종교·전문 연구의 기운입니다. 혼자 몰입하는 시간에서 큰 성취가 나옵니다." },

    // 길신 (귀인·록)
    "천을귀인": { cat: "길신 · 대표 귀인", title: "천을귀인 (天乙貴人)", desc: "사주에서 가장 대표적인 길신으로, 꼭 필요한 순간에 도와주는 사람과 좋은 기회가 연결되는 든든한 복입니다." },
    "월덕귀인": { cat: "길신 · 귀인", title: "월덕귀인 (月德貴人)", desc: "마음이 따뜻하고 인덕이 있어 어려운 일이 생겨도 크게 번지지 않고 부드럽게 풀리는 기운입니다." },
    "천덕귀인": { cat: "길신 · 귀인", title: "천덕귀인 (天德貴人)", desc: "바른 성품과 선한 영향력으로 주변의 신뢰를 얻고, 위기에서 자연스럽게 보호받는 복덕의 기운입니다." },
    "문창귀인": { cat: "길신 · 학업/지혜", title: "문창귀인 (文昌貴人)", desc: "이해력과 글쓰기·시험·자격 운이 뛰어난 지혜의 별입니다. 기획·교육·문서 작업에서 실력을 발휘하기 좋습니다." },
    "문곡귀인": { cat: "길신 · 예술/언변", title: "문곡귀인 (文曲貴人)", desc: "창의적인 감각, 말솜씨, 예술·콘텐츠 표현력이 돋보이는 별입니다. 감성과 지성을 함께 살릴 때 빛납니다." },
    "학당귀인": { cat: "길신 · 학업", title: "학당귀인 (學堂貴人)", desc: "꾸준히 배우고 가르치는 인연이 깊은 별입니다. 전문 자격이나 학문·연구 분야에서 성취를 쌓기 좋습니다." },
    "태극귀인": { cat: "길신 · 귀인", title: "태극귀인 (太極貴人)", desc: "처음과 끝이 단단하고, 어려운 국면에서도 다시 균형을 되찾는 복원력과 통찰의 기운입니다." },
    "천주귀인": { cat: "길신 · 식복/재복", title: "천주귀인 (天廚貴人)", desc: "의식주가 풍요롭고 먹을 복·대접받을 복이 따르는 기운입니다. 외식·서비스·안정된 생활 기반과 인연이 좋습니다." },
    "복성귀인": { cat: "길신 · 수복", title: "복성귀인 (福星貴人)", desc: "삶에 큰 굴곡을 줄여 주고 마음의 평안과 소소한 행운이 꾸준히 따라 주는 복의 별입니다." },
    "금여록": { cat: "길신 · 재복/인연", title: "금여록 (金輿祿)", desc: "황금 수레를 탄다는 뜻으로, 좋은 배우자·귀인의 도움과 품격 있는 생활 기반을 돕는 길신입니다." },
    "암록": { cat: "길신 · 숨은 재복", title: "암록 (暗祿)", desc: "겉으로 요란하지 않아도 꼭 필요할 때 보이지 않는 재물이나 주변의 조력이 채워지는 숨은 복입니다." },
    "천의성": { cat: "길신 · 치유/상담", title: "천의성 (天醫星)", desc: "사람의 몸과 마음을 돌보고 치유하는 감각이 뛰어난 별입니다. 의료·상담·건강·웰니스 분야와 잘 어울립니다." },
    "천사일": { cat: "길신 · 귀인", title: "천사일 (天赦日)", desc: "실수나 어려움을 너그럽게 풀어 주고 새 출발의 기회를 열어 주는 길한 기운입니다." },
    "삼기귀인": { cat: "길신 · 특별한 재능", title: "삼기귀인 (三奇貴人)", desc: "세 글자가 특별한 순서로 이어져 남다른 안목과 독창적인 재능, 넓은 도량을 보여 주는 귀한 배열입니다." },

    // 특수신살 (비운명론적·현대적 해석)
    "백호대살": { cat: "특수신살 · 강한 에너지", title: "백호대살 (白虎大殺)", desc: "강력한 집중력과 폭발적인 실행력을 지닌 기운입니다. 전문 기술·의료·법조·경영처럼 강한 결단이 필요한 분야에서 큰 성취를 이루기 좋습니다.", tip: "에너지가 강한 만큼 운전·운동 등 일상 안전과 감정 템포 조절을 함께 챙겨 주세요." },
    "괴강살": { cat: "특수신살 · 카리스마", title: "괴강살 (魁罡殺)", desc: "총명하고 주관이 뚜렷하며 어려운 일도 밀어붙이는 강한 리더십의 기운입니다. 자기 분야의 정상에 오르려는 추진력이 돋보입니다.", tip: "주변 사람과 속도를 맞추며 부드럽게 소통하면 카리스마가 훨씬 빛납니다." },
    "귀문관살": { cat: "특수신살 · 예리한 직관", title: "귀문관살 (鬼門關殺)", desc: "남들이 놓치는 미세한 분위기까지 읽어내는 뛰어난 직관력과 천재적 몰입의 기운입니다. 예술·심리·연구·기획에 큰 강점이 됩니다.", tip: "생각이 깊어질 때는 가벼운 산책이나 휴식으로 머리를 환기해 주세요." },
    "홍염살": { cat: "특수신살 · 친화 매력", title: "홍염살 (紅艶殺)", desc: "다정하고 자연스럽게 호감을 얻는 매력의 기운입니다. 사람 마음을 여는 친화력이 좋아 대인·영업·브랜딩에 유리합니다." },
    "현침살": { cat: "특수신살 · 정밀함", title: "현침살 (懸針殺)", desc: "바늘처럼 예리하고 정교한 관찰력과 손재주를 뜻합니다. 의료·디자인·IT·분석·공예처럼 디테일이 중요한 일에 강점이 있습니다." },
    "고진살": { cat: "특수신살 · 독립성", title: "고진살 (孤辰殺)", desc: "혼자만의 시간에서 집중력과 내면의 깊이가 자라는 독립적인 기운입니다. 가까운 사람에게 마음을 조금 더 표현하면 관계가 한결 따뜻해집니다." },
    "과숙살": { cat: "특수신살 · 독립성", title: "과숙살 (寡宿殺)", desc: "스스로를 지키는 자립심이 강하고 혼자만의 공간을 소중히 여기는 기운입니다. 서운함이 쌓이기 전에 솔직하게 대화를 나누면 좋습니다." },
    "음착살": { cat: "특수신살 · 관계 조율", title: "음착살 (陰錯殺)", desc: "가까운 관계에서 기대치나 타이밍이 살짝 엇갈리기 쉬운 경향을 뜻합니다. 중요한 약속은 말로 분명히 확인하는 습관이 큰 도움이 됩니다." },
    "양차살": { cat: "특수신살 · 관계 조율", title: "양차살 (陽差殺)", desc: "주관이 뚜렷해 가까운 사이에서 의견 차가 생기기 쉬운 경향을 뜻합니다. 서로의 개인 영역을 존중하면 오히려 편안한 관계가 유지됩니다." },
    "천라지망": { cat: "특수신살 · 깊은 사색", title: "천라지망 (天羅地網)", desc: "정신적 깊이와 통찰력이 커지고, 남을 돕는 일(상담·교육·법·의료 등)에서 보람을 찾기 좋은 기운입니다." },
    "탕화살": { cat: "특수신살 · 열정 조절", title: "탕화살 (湯火殺)", desc: "감정과 열정이 빠르게 달아오르는 기운입니다. 중요한 결정이나 대화는 한 박자 쉬고 숨을 고른 뒤 진행하면 실수를 크게 줄일 수 있습니다." },
    "양인살": { cat: "특수신살 · 결단력", title: "양인살 (羊刃殺)", desc: "칼날처럼 예리한 결단력과 흔들리지 않는 승부욕을 뜻합니다. 위기 해결·수술·법·스포츠·경영처럼 과감함이 필요한 무대에서 강점이 됩니다." },
    "원진살": { cat: "특수신살 · 예민한 감각", title: "원진살 (怨嗔殺)", desc: "감수성이 섬세해 가까운 사람과의 미묘한 감정선을 민감하게 느끼는 기운입니다. 서로 적당한 거리와 배려를 두면 오히려 깊은 이해로 이어집니다." },

    // 합충파형해
    "합": { cat: "글자 작용", title: "합 (合 · 결합과 시너지)", desc: "서로 다른 기운이 만나 힘을 합치고 새로운 조화를 만들어내는 작용입니다. 인연·협업·타협이 잘 이루어지는 흐름을 뜻합니다." },
    "충": { cat: "글자 작용", title: "충 (沖 · 변화와 전환)", desc: "마주 보는 두 기운이 부딪히며 정체된 판을 흔들어 새로운 변화를 여는 작용입니다. 이동·이직·리셋의 계기가 되곤 합니다." },
    "파": { cat: "글자 작용", title: "파 (破 · 재정비와 수정)", desc: "기존 방식의 작은 틈을 발견해 새롭게 고치고 다듬는 작용입니다. 계약·일정·습관을 점검하는 신호로 보시면 좋습니다." },
    "형": { cat: "글자 작용", title: "형 (刑 · 단련과 기준 정비)", desc: "규칙과 기준을 엄격히 다듬어 완성도를 높이는 단련의 작용입니다. 전문성·자격·원칙을 세울 때 큰 힘이 됩니다." },
    "해": { cat: "글자 작용", title: "해 (害 · 섬세한 조율)", desc: "겉으로 드러나지 않는 작은 오해나 피로가 쌓이기 쉬운 작용입니다. 평소 소통을 부드럽게 하고 컨디션을 미리 챙기면 무난합니다." },
  };

  function openTermModal(termKey) {
    if (!termKey) return;
    const key = String(termKey).trim();
    const info = SAJU_TERM_DICT[key] || {
      cat: "사주 용어",
      title: key,
      desc: `'${key}'은(는) 사주 원국의 성향과 흐름을 읽어내는 명리 지표입니다. 전체 균형과 대운·세운의 흐름 속에서 함께 살펴보시면 더 정확합니다.`,
    };
    const modal = $("termModal");
    if (!modal) return;
    $("termModalCat").textContent = info.cat || "사주 용어";
    $("termModalTitle").textContent = info.title || key;
    $("termModalDesc").textContent = info.desc || "";
    const tipEl = $("termModalTip");
    if (info.tip) {
      tipEl.textContent = `💡 참고 팁: ${info.tip}`;
      tipEl.classList.remove("hidden");
    } else {
      tipEl.classList.add("hidden");
    }
    modal.classList.remove("hidden");
  }

  function closeTermModal() {
    const modal = $("termModal");
    if (modal) modal.classList.add("hidden");
  }

  if ($("termModalClose")) $("termModalClose").addEventListener("click", closeTermModal);
  if ($("termModal")) {
    $("termModal").addEventListener("click", (e) => {
      if (e.target === $("termModal")) closeTermModal();
    });
  }
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeTermModal();
  });
  document.addEventListener("click", (e) => {
    const el = e.target.closest("[data-term]");
    if (!el) return;
    const t = el.getAttribute("data-term");
    if (t) openTermModal(t);
  });

  function renderOhengRadarChart(ohSummary, dayEl) {
    const wrap = $("ohengRadarWrap");
    if (!wrap) return;
    const order = ["木", "火", "土", "金", "水"];
    const normDay = dayEl === "金" ? "金" : (order.includes(dayEl) ? dayEl : "木");
    const dayIdx = order.indexOf(normDay);
    const groupByOffset = ["비겁", "식상", "재성", "관성", "인성"];
    const krMap = { "木": "목", "火": "화", "土": "토", "金": "금", "水": "수" };
    const colorMap = { "木": "#2f855a", "火": "#c53030", "土": "#b7791f", "金": "#475569", "水": "#1d4ed8" };

    const vals = order.map((k) => Number(ohSummary[k] ?? (k === "金" ? ohSummary["金"] : 0) ?? 0));
    const maxV = Math.max(3, ...vals);
    const cx = 110, cy = 104, rMax = 66;

    const pt = (idx, ratio) => {
      const ang = (-Math.PI / 2) + (idx * 2 * Math.PI / 5);
      return [cx + Math.cos(ang) * rMax * ratio, cy + Math.sin(ang) * rMax * ratio];
    };
    const gridPolys = [0.33, 0.66, 1.0].map((lv) => {
      const pts = order.map((_, i) => pt(i, lv).map((v) => v.toFixed(1)).join(",")).join(" ");
      return `<polygon points="${pts}" fill="none" stroke="#dbe3ef" stroke-width="1"/>`;
    }).join("");

    const axesLines = order.map((_, i) => {
      const [x, y] = pt(i, 1.0);
      return `<line x1="${cx}" y1="${cy}" x2="${x.toFixed(1)}" y2="${y.toFixed(1)}" stroke="#e2e8f0" stroke-width="1"/>`;
    }).join("");

    const dataPts = vals.map((v, i) => pt(i, Math.max(0.14, v / maxV)));
    const dataPoly = `<polygon points="${dataPts.map((p) => `${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(" ")}" fill="rgba(37,99,235,0.18)" stroke="#2563eb" stroke-width="2"/>`;
    const dots = dataPts.map((p, i) => `<circle cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="3.8" fill="${colorMap[order[i]]}" stroke="#fff" stroke-width="1.2"/>`).join("");

    const labels = order.map((k, i) => {
      const [x, y] = pt(i, 1.29);
      const grp = groupByOffset[(i - dayIdx + 5) % 5];
      return `<text x="${x.toFixed(1)}" y="${(y - 2).toFixed(1)}" text-anchor="middle" font-size="10.5" font-weight="700" fill="${colorMap[k]}">${krMap[k]}·${grp}</text>
              <text x="${x.toFixed(1)}" y="${(y + 10).toFixed(1)}" text-anchor="middle" font-size="9.5" font-weight="600" fill="#64748b">${vals[i]}개</text>`;
    }).join("");

    wrap.innerHTML = `
      <svg viewBox="0 0 220 208" width="220" height="208" role="img" aria-label="오행 십신 5각 균형 차트">
        ${gridPolys}${axesLines}${dataPoly}${dots}${labels}
      </svg>
      <div class="oheng-radar-caption">일간(${krMap[normDay]}) 기준 오행·십신 균형</div>
    `;
  }

  renderProfiles();
})();
