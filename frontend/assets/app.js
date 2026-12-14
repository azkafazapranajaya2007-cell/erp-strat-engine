const STORAGE_KEY = "erp_strat_engine_v160_state";
const GENESIS = "0".repeat(64);
const PALETTE = ["#38bdf8", "#10b981", "#818cf8", "#f59e0b", "#ec4899", "#14b8a6"];

const CURRENCY_META = {
  USD: { locale: "en-US", decimals: 2, defaultRate: 1.0 },
  IDR: { locale: "id-ID", decimals: 0, defaultRate: 16250.0 },
  JPY: { locale: "ja-JP", decimals: 0, defaultRate: 154.5 },
  EUR: { locale: "de-DE", decimals: 2, defaultRate: 0.92 },
  SGD: { locale: "en-SG", decimals: 2, defaultRate: 1.34 },
  GBP: { locale: "en-GB", decimals: 2, defaultRate: 0.79 }
};

const I18N = {
  en: {
    btn_sim: "▶ Simulate", btn_seal: "🔒 Seal SHA-256", btn_settings: "⚙ Settings", btn_reset: "↺ Reset",
    lbl_rationale: "✍ Executive Rationale (Human Context sealed into SHA-256):",
    kpi_cap_title: "Working Capital Deployed", kpi_margin_title: "Calibrated Monthly Margin",
    kpi_twin_title: "6M Twin Survival Score", kpi_ledger_title: "SHA-256 Audit Chain",
    panel_controls_title: "Solver & Stress Controls", chip_live: "LIVE ENGINE",
    preset_normal: "Normal Ops", preset_supply: "Supply Shock", preset_stag: "Stagflation", preset_black: "Black Swan",
    lbl_budget: "Working Capital Ceiling", lbl_shock: "Monthly Cost Inflation Shock",
    lbl_drift: "Monthly Vendor Risk Drift", lbl_haircut: "Crisis Budget Haircut",
    lbl_weight: "Risk Aversion Weight (VaR + Vendor)", lbl_override: "CONTROLLER Override: Unlock RED Guardrail SKUs",
    lbl_dist: "Capital Distribution by SKU", panel_twin_title: "What-If Digital Twin — 6-Month Margin & Liquidity Trajectory",
    leg_base: "Baseline Margin (/mo)", leg_stress: "Stressed Margin (/mo)",
    leg_comp: "Margin Compression (<65%)", leg_breach: "Capital Floor Breach",
    panel_matrix_title: "Interactive SKU Portfolio & Multi-Objective Allocation Matrix",
    btn_import: "⬆ Import JSON", btn_export: "⬇ Export JSON", btn_add_sku: "+ Add SKU",
    th_sku: "SKU & Component", th_comp: "Component Name", th_guardrail: "Guardrail", th_cost: "Unit Cost",
    th_base: "Base Price", th_floor: "Floor Price", th_policy: "Policy Action", th_qty: "Solved Qty",
    th_cap: "Allocated Capital", th_util: "Utility / Cost", th_const: "Constraint", th_rem: "Remove",
    panel_ledger_title: "Cryptographic Hash-Chained Audit Ledger (SHA-256)",
    btn_tamper: "⚠ Simulate SQLite Tamper", btn_verify: "✓ Verify SHA-256 Chain",
    th_time: "Timestamp (UTC)", th_role: "Role", th_rationale: "Human Rationale", th_payload: "Sealed Metrics",
    modal_title: "⚙ Companion Profile, Language & Multi-Currency",
    set_name_lbl: "Decision Maker Name (Co-Pilot Greeting)",
    set_lang_lbl: "Interface Language", set_curr_lbl: "Display Currency",
    fx_rate_title: "Exchange Rate (1 USD → Selected Currency)", fx_custom_lbl: "Active Conversion Rate (Editable Override)",
    btn_done: "✓ Apply & Close"
  },
  id: {
    btn_sim: "▶ Simulasi", btn_seal: "🔒 Segel SHA-256", btn_settings: "⚙ Pengaturan", btn_reset: "↺ Reset",
    lbl_rationale: "✍ Alasan Eksekutif (Konteks Manusia ikut disegel ke SHA-256):",
    kpi_cap_title: "Modal Kerja Teralokasi", kpi_margin_title: "Margin Bulanan Terkalibrasi",
    kpi_twin_title: "Skor Ketahanan Twin 6B", kpi_ledger_title: "Rantai Audit SHA-256",
    panel_controls_title: "Kontrol Solver & Simulasi Krisis", chip_live: "MESIN AKTIF",
    preset_normal: "Operasi Normal", preset_supply: "Syok Pasokan", preset_stag: "Stagflasi", preset_black: "Krisis Ekstrem",
    lbl_budget: "Pagu Anggaran Modal Kerja", lbl_shock: "Syok Inflasi Biaya Bulanan",
    lbl_drift: "Kenaikan Risiko Vendor/Bln", lbl_haircut: "Pemotongan Anggaran Krisis",
    lbl_weight: "Bobot Penghindaran Risiko", lbl_override: "Override CONTROLLER: Buka Kunci SKU Zona RED",
    lbl_dist: "Distribusi Modal per SKU", panel_twin_title: "What-If Digital Twin — Proyeksi Margin & Likuiditas 6 Bulan",
    leg_base: "Margin Baseline (/bln)", leg_stress: "Margin Tertekan (/bln)",
    leg_comp: "Kompresi Margin (<65%)", leg_breach: "Defisit Pagu Modal",
    panel_matrix_title: "Portofolio SKU Interaktif & Matriks Alokasi Multi-Objektif",
    btn_import: "⬆ Impor JSON", btn_export: "⬇ Ekspor JSON", btn_add_sku: "+ Tambah SKU",
    th_sku: "SKU & Komponen", th_comp: "Nama Komponen", th_guardrail: "Guardrail", th_cost: "Biaya Unit",
    th_base: "Harga Awal", th_floor: "Harga Dasar", th_policy: "Kebijakan Harga", th_qty: "Jml Solusi",
    th_cap: "Modal Teralokasi", th_util: "Utilitas / Biaya", th_const: "Kendala Batas", th_rem: "Hapus",
    panel_ledger_title: "Buku Besar Audit Kriptografi Berantai (SHA-256)",
    btn_tamper: "⚠ Simulasi Manipulasi SQLite", btn_verify: "✓ Verifikasi Rantai SHA-256",
    th_time: "Waktu (UTC)", th_role: "Peran", th_rationale: "Pertimbangan Manusia", th_payload: "Metrik Tersegel",
    modal_title: "⚙ Profil Co-Pilot, Bahasa & Multi-Mata Uang",
    set_name_lbl: "Nama Pengambil Keputusan (Sapaan Co-Pilot)",
    set_lang_lbl: "Bahasa Antarmuka", set_curr_lbl: "Mata Uang Tampilan",
    fx_rate_title: "Kurs Tukar (1 USD → Mata Uang Terpilih)", fx_custom_lbl: "Nilai Kurs Aktif (Dapat Diedit Manual)",
    btn_done: "✓ Terapkan & Tutup"
  },
  ja: {
    btn_sim: "▶ シミュレーション", btn_seal: "🔒 SHA-256 確定", btn_settings: "⚙ 設定", btn_reset: "↺ リセット",
    lbl_rationale: "✍ 意思決定の背景メモ（人間の判断理由をSHA-256に封印）:",
    kpi_cap_title: "配分済み運転資本", kpi_margin_title: "最適化月次マージン",
    kpi_twin_title: "6ヶ月耐久スコア", kpi_ledger_title: "SHA-256 監査チェーン",
    panel_controls_title: "ソルバー・ストレス制御", chip_live: "稼働中",
    preset_normal: "通常運用", preset_supply: "供給ショック", preset_stag: "スタグフレーション", preset_black: "ブラックスワン",
    lbl_budget: "運転資本上限", lbl_shock: "月次コスト上昇ショック",
    lbl_drift: "月次ベンダーリスク上昇", lbl_haircut: "危機時予算削減率",
    lbl_weight: "リスク回避ウェイト", lbl_override: "CONTROLLER権限: REDゾーンSKUのロック解除",
    lbl_dist: "SKU別資本配分比率", panel_twin_title: "デジタルツイン — 6ヶ月マージン・流動性推移予測",
    leg_base: "基準マージン (/月)", leg_stress: "ストレス下マージン (/月)",
    leg_comp: "マージン圧縮 (<65%)", leg_breach: "資本下限突破",
    panel_matrix_title: "インタラクティブSKUポートフォリオ・多目的資本配分マトリクス",
    btn_import: "⬆ JSON読込", btn_export: "⬇ JSON出力", btn_add_sku: "+ SKU追加",
    th_sku: "SKU・部品名", th_comp: "部品名", th_guardrail: "ガードレール", th_cost: "単位原価",
    th_base: "現行価格", th_floor: "推奨下限価格", th_policy: "価格ポリシー", th_qty: "最適数量",
    th_cap: "配分資本", th_util: "効用/原価", th_const: "制約条件", th_rem: "削除",
    panel_ledger_title: "暗号化ハッシュチェーン監査台帳 (SHA-256)",
    btn_tamper: "⚠ SQLite改ざんテスト", btn_verify: "✓ SHA-256チェーン検証",
    th_time: "タイムスタンプ (UTC)", th_role: "権限ロール", th_rationale: "意思決定の理由", th_payload: "封印済みメトリクス",
    modal_title: "⚙ プロフィール・多言語・多通貨グローバル設定",
    set_name_lbl: "意思決定者名（コパイロットの呼びかけ）",
    set_lang_lbl: "表示言語", set_curr_lbl: "表示通貨",
    fx_rate_title: "為替レート (1 USD → 選択通貨)", fx_custom_lbl: "適用レート (手動上書き可能)",
    btn_done: "✓ 適用して閉じる"
  },
  zh: {
    btn_sim: "▶ 模拟推演", btn_seal: "🔒 SHA-256 签章", btn_settings: "⚙ 全局设置", btn_reset: "↺ 重置",
    lbl_rationale: "✍ 决策人备注（将人类战略思考一同封装进 SHA-256 账本）:",
    kpi_cap_title: "已配置营运资金", kpi_margin_title: "校准后月度利润",
    kpi_twin_title: "6个月数字孪生生存分", kpi_ledger_title: "SHA-256 审计链",
    panel_controls_title: "求解器与压力测试控制", chip_live: "实时引擎",
    preset_normal: "常规运营", preset_supply: "供应链冲击", preset_stag: "滞胀危机", preset_black: "黑天鹅事件",
    lbl_budget: "营运资金上限", lbl_shock: "月度成本通胀冲击",
    lbl_drift: "月度供应商风险漂移", lbl_haircut: "危机预算削减比例",
    lbl_weight: "风险厌恶权重", lbl_override: "CONTROLLER 越权: 解锁 RED 警戒线 SKU",
    lbl_dist: "SKU 资金分配比例", panel_twin_title: "What-If 数字孪生 — 6个月利润与流动性轨迹",
    leg_base: "基准利润 (/月)", leg_stress: "压力情景利润 (/月)",
    leg_comp: "利润压缩 (<65%)", leg_breach: "资金底线击穿",
    panel_matrix_title: "交互式 SKU 组合与多目标资金分配矩阵",
    btn_import: "⬆ 导入 JSON", btn_export: "⬇ 导出 JSON", btn_add_sku: "+ 添加 SKU",
    th_sku: "SKU 与组件", th_comp: "组件名称", th_guardrail: "风控区", th_cost: "单位成本",
    th_base: "当前价格", th_floor: "校准底价", th_policy: "定价策略", th_qty: "最优数量",
    th_cap: "分配资金", th_util: "效用/成本", th_const: "约束条件", th_rem: "移除",
    panel_ledger_title: "加密哈希链式审计账本 (SHA-256)",
    btn_tamper: "⚠ 模拟 SQLite 篡改", btn_verify: "✓ 验证 SHA-256 链",
    th_time: "时间戳 (UTC)", th_role: "角色", th_rationale: "人类决策依据", th_payload: "已封装指标",
    modal_title: "⚙ 决策者资料、多语言与多币种汇率设置",
    set_name_lbl: "决策者称呼（智能副驾问候语）",
    set_lang_lbl: "界面语言", set_curr_lbl: "显示货币",
    fx_rate_title: "汇率换算 (1 USD → 所选货币)", fx_custom_lbl: "当前有效汇率 (支持手动修改)",
    btn_done: "✓ 应用并关闭"
  }
};

const DEFAULT_SKUS = [
  { sku_id: "SKU-IND-101", sku_name: "Industrial PLC Logic Module", unit_cost: 120, expected_unit_margin: 18, vendor_risk_index: 0.15, var_ratio: 0.22, guardrail_zone: "YELLOW", min_qty: 2, max_qty: 15 },
  { sku_id: "SKU-SNS-204", sku_name: "Optical Proximity Array", unit_cost: 60, expected_unit_margin: 30, vendor_risk_index: 0.08, var_ratio: 0.12, guardrail_zone: "GREEN", min_qty: 3, max_qty: 20 },
  { sku_id: "SKU-PWR-309", sku_name: "High-Load Servo Driver", unit_cost: 150, expected_unit_margin: 45, vendor_risk_index: 0.65, var_ratio: 0.72, guardrail_zone: "RED", min_qty: 1, max_qty: 10 },
  { sku_id: "SKU-TEL-412", sku_name: "Edge Telemetry Gateway", unit_cost: 95, expected_unit_margin: 22, vendor_risk_index: 0.18, var_ratio: 0.25, guardrail_zone: "GREEN", min_qty: 2, max_qty: 12 }
];

const PRESETS = {
  normal:      { budget: 2400, shock: 1.0, drift: 0.010, haircut: 4,  weight: 0.40 },
  supply:      { budget: 2000, shock: 3.0, drift: 0.025, haircut: 12, weight: 0.50 },
  stagflation: { budget: 1700, shock: 6.5, drift: 0.045, haircut: 24, weight: 0.65 },
  blackswan:   { budget: 1300, shock: 11.0, drift: 0.075, haircut: 40, weight: 0.85 }
};

let portfolio = [];
let auditChain = [];
let corruptedSeq = null;
let lastReport = null;
let animHandles = {};
let prefs = {
  userName: "Az",
  lang: "en",
  currency: "USD",
  rates: { USD: 1.0, IDR: 16250.0, JPY: 154.5, EUR: 0.92, SGD: 1.34, GBP: 0.79 },
  fxTimestamp: null
};

function fmtMoney(usdAmount, compact = false) {
  const curr = prefs.currency || "USD";
  const meta = CURRENCY_META[curr] || CURRENCY_META.USD;
  const rate = prefs.rates[curr] || meta.defaultRate;
  const val = usdAmount * rate;
  return new Intl.NumberFormat(meta.locale, {
    style: "currency",
    currency: curr,
    notation: compact && Math.abs(val) >= 1_000_000 ? "compact" : "standard",
    minimumFractionDigits: compact ? 0 : meta.decimals,
    maximumFractionDigits: compact ? 1 : meta.decimals
  }).format(val);
}

function animateKpi(elId, targetVal, formatter) {
  const el = document.getElementById(elId);
  if (!el) return;
  const startVal = Number(el.dataset.cur || 0);
  if (animHandles[elId]) cancelAnimationFrame(animHandles[elId]);
  const duration = 300;
  const t0 = performance.now();
  function step(now) {
    const p = Math.min(1, (now - t0) / duration);
    const ease = 1 - Math.pow(1 - p, 3);
    const cur = startVal + (targetVal - startVal) * ease;
    el.textContent = formatter(cur);
    if (p < 1) {
      animHandles[elId] = requestAnimationFrame(step);
    } else {
      el.dataset.cur = targetVal;
      el.textContent = formatter(targetVal);
    }
  }
  animHandles[elId] = requestAnimationFrame(step);
}

function getTimeGreeting() {
  const h = new Date().getHours();
  const name = (prefs.userName || "Az").trim();
  const lang = prefs.lang || "en";
  if (lang === "id") {
    const part = h < 11 ? "Selamat pagi" : h < 15 ? "Selamat siang" : h < 19 ? "Selamat sore" : "Selamat malam";
    return `${part}, ${name} — Co-Pilot Strategis Siap Membantu`;
  }
  if (lang === "ja") {
    const part = h < 11 ? "おはようございます" : h < 18 ? "こんにちは" : "こんばんは";
    return `${part}、${name}さん — 戦略コパイロット稼働中`;
  }
  if (lang === "zh") {
    const part = h < 11 ? "早上好" : h < 18 ? "下午好" : "晚上好";
    return `${part}，${name} — 战略智能副驾已就绪`;
  }
  const part = h < 12 ? "Good morning" : h < 18 ? "Good afternoon" : "Good evening";
  return `${part}, ${name} — Strategic Co-Pilot Online`;
}

function buildHumanNarrative({ status, budget, totalCapital, topSku, shock, haircut, survival, firstBreach, repriced }) {
  const lang = prefs.lang || "en";
  const utilPct = budget > 0 ? ((totalCapital / budget) * 100).toFixed(1) : "0.0";
  const topName = topSku ? `${topSku.sku_id} (${fmtMoney(topSku.cap)})` : "N/A";
  const shockPct = (shock * 100).toFixed(1);
  const hairPct = (haircut * 100).toFixed(0);

  if (lang === "id") {
    if (status === "INFEASIBLE_BUDGET") {
      return `Perhatian: pagu modal (${fmtMoney(budget)}) belum cukup menutup komitmen minimum SKU wajib. Coba naikkan pagu anggaran atau turunkan Min Floor SKU di tabel bawah.`;
    }
    if (survival >= 80) {
      return `Portofolio berada di zona sehat (${survival}/100). Kita mengalokasikan ${fmtMoney(totalCapital)} (${utilPct}%) dengan fokus utama pada ${topName}, dan kalibrasi harga otomatis pada ${repriced} SKU menjaga margin tetap tangguh menghadapi inflasi ${shockPct}%/bulan.`;
    }
    if (survival >= 55) {
      return `Tekanan biaya ${shockPct}%/bulan dan pemotongan anggaran ${hairPct}% mulai menggerus ruang napas di paruh kedua. Skor ketahanan saat ini ${survival}/100—pertimbangkan untuk mengunci kontrak harga ${topName} lebih awal.`;
    }
    return `Situasi bertekanan tinggi (${survival}/100): simulasi mendeteksi defisit likuiditas pada Bulan ke-${firstBreach || 1}. Sebaiknya tahan ekspansi SKU berisiko tinggi dan perkuat cadangan kas sebelum krisis memuncak.`;
  }

  if (lang === "ja") {
    if (status === "INFEASIBLE_BUDGET") {
      return `注意：現在の運転資本上限（${fmtMoney(budget)}）では必須SKUの最低発注量を満たせません。上限を引き上げるか最低数量を調整してください。`;
    }
    return `運転資本 ${fmtMoney(totalCapital)}（稼働率 ${utilPct}%）を ${topName} 中心に最適配分しました。月次コスト上昇 ${shockPct}%・予算削減 ${hairPct}% のストレス下で6ヶ月耐久スコアは ${survival}/100 です${firstBreach ? `（第${firstBreach}月に流動性不足の兆候）` : "（流動性破綻なし）"}。`;
  }

  if (lang === "zh") {
    if (status === "INFEASIBLE_BUDGET") {
      return `预警：当前营运资金上限（${fmtMoney(budget)}）不足以覆盖强制性最低 SKU 采购承诺，请提高预算上限或下调最小起订量。`;
    }
    return `已稳健配置 ${fmtMoney(totalCapital)}（资金利用率 ${utilPct}%），核心仓位集中在 ${topName}。在月度通胀 ${shockPct}% 与预算削减 ${hairPct}% 的压力测试下，6个月生存评分为 ${survival}/100${firstBreach ? `（第 ${firstBreach} 个月出现流动性缺口）` : "（全程零流动性违约）"}。`;
  }

  if (status === "INFEASIBLE_BUDGET") {
    return `Heads up: our current working capital ceiling (${fmtMoney(budget)}) falls short of mandatory minimum SKU commitments. Raise the ceiling or lower Min Floor quantities below so operations stay unblocked.`;
  }
  if (survival >= 80) {
    return `We are in a strong, resilient posture (${survival}/100). Deploying ${fmtMoney(totalCapital)} (${utilPct}%) anchored around ${topName}, while floor-calibrating ${repriced} SKU(s) keeps margins insulated against a ${shockPct}%/mo cost shock.`;
  }
  if (survival >= 55) {
    return `Watchful territory (${survival}/100): a ${shockPct}%/mo cost drift paired with a ${hairPct}% crisis haircut gradually compresses margins by Month 4. Locking supplier terms on ${topName} early would give us welcome breathing room.`;
  }
  return `High-pressure alert (${survival}/100): our 6-month digital twin flags a liquidity breach by Month ${firstBreach || 1}. I recommend preserving cash buffer and keeping RED-zone SKUs locked until cost volatility cools down.`;
}

function updateMoodAtmosphere(survival, isInfeasible) {
  const body = document.body;
  const badge = document.getElementById("moodBadge");
  const orb = document.getElementById("orbStatus");
  const ring = document.getElementById("orbRing");
  body.classList.remove("mood-caution", "mood-alert");
  badge.classList.remove("caution", "alert");

  if (isInfeasible || survival < 55 || corruptedSeq) {
    body.classList.add("mood-alert");
    badge.classList.add("alert");
    badge.textContent = "HIGH-PRESSURE ALERT";
    orb.style.background = "var(--rose)"; orb.style.boxShadow = "0 0 12px var(--rose)";
    ring.style.background = "var(--rose)";
  } else if (survival < 80) {
    body.classList.add("mood-caution");
    badge.classList.add("caution");
    badge.textContent = "WATCHFUL CAUTION";
    orb.style.background = "var(--amber)"; orb.style.boxShadow = "0 0 12px var(--amber)";
    ring.style.background = "var(--amber)";
  } else {
    badge.textContent = "CALM & RESILIENT";
    orb.style.background = "var(--emerald)"; orb.style.boxShadow = "0 0 12px var(--emerald)";
    ring.style.background = "var(--emerald)";
  }
}

function activeRate() {
  const curr = prefs.currency || "USD";
  return prefs.rates[curr] || CURRENCY_META[curr].defaultRate;
}

function saveLocalState() {
  try { localStorage.setItem(STORAGE_KEY, JSON.stringify({ portfolio, auditChain, prefs })); } catch (e) {}
}

function loadLocalState() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) {
      const parsed = JSON.parse(raw);
      if (parsed.prefs) {
        prefs = { ...prefs, ...parsed.prefs, rates: { ...prefs.rates, ...(parsed.prefs.rates || {}) } };
      }
      if (Array.isArray(parsed.portfolio) && parsed.portfolio.length) {
        portfolio = parsed.portfolio;
        auditChain = Array.isArray(parsed.auditChain) ? parsed.auditChain : [];
        return true;
      }
    }
  } catch (e) {}
  portfolio = DEFAULT_SKUS.map(s => ({ ...s }));
  auditChain = [];
  return false;
}

function applyTranslations() {
  const dict = I18N[prefs.lang] || I18N.en;
  document.querySelectorAll("[data-i18n]").forEach(el => {
    const key = el.getAttribute("data-i18n");
    if (dict[key]) el.textContent = dict[key];
  });
  document.getElementById("btnSimulate").textContent = dict.btn_sim;
  document.getElementById("btnCommit").textContent = dict.btn_seal;
  document.getElementById("btnSettings").textContent = dict.btn_settings;
  document.getElementById("btnReset").textContent = dict.btn_reset;
  document.getElementById("greetingTitle").textContent = getTimeGreeting();

  const curr = prefs.currency;
  document.getElementById("lblFormCost").textContent = `Unit Cost (${curr})`;
  document.getElementById("lblFormMargin").textContent = `Margin (${curr})`;
  document.getElementById("fxHeaderBadge").textContent = `${curr} • ${activeRate().toLocaleString("en-US", { maximumFractionDigits: 2 })}`;
}

function openSettings() {
  document.getElementById("setUserName").value = prefs.userName || "Az";
  document.getElementById("setLang").value = prefs.lang;
  document.getElementById("setCurrency").value = prefs.currency;
  document.getElementById("setCustomRate").value = activeRate();
  document.getElementById("settingsModal").classList.add("open");
}

function closeSettings() {
  document.getElementById("settingsModal").classList.remove("open");
}

function onNameChanged() {
  prefs.userName = document.getElementById("setUserName").value.trim() || "Az";
  document.getElementById("greetingTitle").textContent = getTimeGreeting();
  saveLocalState();
}

function onSettingsChanged() {
  prefs.lang = document.getElementById("setLang").value;
  applyTranslations();
  saveLocalState();
  runStrategicCycle(false);
}

function onCurrencySelect() {
  prefs.currency = document.getElementById("setCurrency").value;
  document.getElementById("setCustomRate").value = activeRate();
  applyTranslations();
  onSliderInput();
  saveLocalState();
}

function onCustomRateInput() {
  const v = parseFloat(document.getElementById("setCustomRate").value);
  if (v > 0) {
    prefs.rates[prefs.currency] = v;
    document.getElementById("fxStatusText").textContent = `Custom manual override active: 1 USD = ${v} ${prefs.currency}`;
    applyTranslations();
    onSliderInput();
    saveLocalState();
  }
}

async function fetchLiveRates() {
  const btn = document.getElementById("btnSyncFx");
  const statusEl = document.getElementById("fxStatusText");
  btn.disabled = true;
  statusEl.textContent = "Fetching live market FX rates (USD base)...";
  try {
    const resp = await fetch("https://open.er-api.com/v6/latest/USD");
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    const data = await resp.json();
    if (data && data.rates) {
      for (const code of Object.keys(CURRENCY_META)) {
        if (data.rates[code]) prefs.rates[code] = Number(data.rates[code]);
      }
      prefs.fxTimestamp = data.time_last_update_utc || new Date().toUTCString();
      document.getElementById("setCustomRate").value = activeRate();
      statusEl.textContent = `Synced live market rates (${prefs.fxTimestamp}). 1 USD = ${activeRate()} ${prefs.currency}`;
      applyTranslations();
      onSliderInput();
      saveLocalState();
    }
  } catch (err) {
    statusEl.textContent = `Offline / API unreachable (${err.message}). Using cached FX rates.`;
  } finally {
    btn.disabled = false;
  }
}

async function sha256(str) {
  const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(str));
  return Array.from(new Uint8Array(buf)).map(b => b.toString(16).padStart(2, "0")).join("");
}

function applyPreset(key, btnEl) {
  const p = PRESETS[key];
  if (!p) return;
  document.querySelectorAll(".btn-preset").forEach(b => b.classList.remove("active"));
  if (btnEl) btnEl.classList.add("active");
  document.getElementById("inBudget").value = p.budget;
  document.getElementById("inShock").value = p.shock;
  document.getElementById("inDrift").value = p.drift;
  document.getElementById("inHaircut").value = p.haircut;
  document.getElementById("inWeight").value = p.weight;
  onSliderInput();
}

function onSliderInput() {
  const usdBudget = Number(document.getElementById("inBudget").value);
  document.getElementById("valBudget").textContent = fmtMoney(usdBudget);
  document.getElementById("valShock").textContent = `${Number(document.getElementById("inShock").value).toFixed(1)}%`;
  document.getElementById("valDrift").textContent = `+${Number(document.getElementById("inDrift").value).toFixed(3)}`;
  document.getElementById("valHaircut").textContent = `${document.getElementById("inHaircut").value}%`;
  document.getElementById("valWeight").textContent = Number(document.getElementById("inWeight").value).toFixed(2);
  runStrategicCycle(false);
}

function onRoleChange() {
  const role = document.getElementById("rbacRole").value;
  const isCtrl = role === "CONTROLLER";
  document.getElementById("btnCommit").disabled = !isCtrl;
  const ov = document.getElementById("inOverride");
  if (!isCtrl) { ov.checked = false; ov.disabled = true; }
  else { ov.disabled = false; }
  runStrategicCycle(false);
}

function adjustMinQty(skuId, delta) {
  portfolio = portfolio.map(s => {
    if (s.sku_id !== skuId) return s;
    const nextMin = Math.max(0, Math.min(s.max_qty, s.min_qty + delta));
    return { ...s, min_qty: nextMin };
  });
  saveLocalState();
  runStrategicCycle(false);
}

function addCustomSku(e) {
  e.preventDefault();
  const id = document.getElementById("newId").value.trim().toUpperCase();
  if (portfolio.some(s => s.sku_id === id)) {
    setBrief(`Duplicate SKU ID "${id}". Choose a unique identifier.`, true);
    return;
  }
  const rate = activeRate();
  portfolio.push({
    sku_id: id,
    sku_name: document.getElementById("newName").value.trim(),
    unit_cost: parseFloat(document.getElementById("newCost").value) / rate,
    expected_unit_margin: parseFloat(document.getElementById("newMargin").value) / rate,
    vendor_risk_index: parseFloat(document.getElementById("newVRisk").value),
    var_ratio: parseFloat(document.getElementById("newVar").value),
    guardrail_zone: document.getElementById("newZone").value,
    min_qty: 1,
    max_qty: 15
  });
  e.target.reset();
  document.getElementById("newVRisk").value = "0.15";
  document.getElementById("newVar").value = "0.20";
  saveLocalState();
  runStrategicCycle(false);
}

function removeSku(skuId) {
  if (portfolio.length <= 1) {
    setBrief("Portfolio must contain at least 1 active SKU.", true);
    return;
  }
  portfolio = portfolio.filter(s => s.sku_id !== skuId);
  saveLocalState();
  runStrategicCycle(false);
}

function cycleSkuZone(skuId) {
  const order = ["GREEN", "YELLOW", "RED"];
  portfolio = portfolio.map(s => {
    if (s.sku_id !== skuId) return s;
    const next = order[(order.indexOf(s.guardrail_zone) + 1) % order.length];
    return { ...s, guardrail_zone: next };
  });
  saveLocalState();
  runStrategicCycle(false);
}

function solvePortfolio(skus, budget, weight, allowRed) {
  const floorCost = skus.reduce((acc, s) => acc + s.min_qty * s.unit_cost, 0);
  if (floorCost > budget + 1e-9) {
    return { status: "INFEASIBLE_BUDGET", totalCapital: 0, totalMargin: 0, unallocated: budget, allocations: [] };
  }
  let rem = budget - floorCost;
  const qtys = Object.fromEntries(skus.map(s => [s.sku_id, s.min_qty]));
  const scored = skus.map(s => {
    const u = s.expected_unit_margin <= 0 ? 0 :
      (s.expected_unit_margin * Math.max(0, 1 - weight * s.vendor_risk_index) * Math.max(0, 1 - weight * s.var_ratio)) / s.unit_cost;
    return { ...s, u };
  }).sort((a, b) => (b.u - a.u) || (a.unit_cost - b.unit_cost));

  for (const s of scored) {
    if (s.u <= 0 || (s.guardrail_zone === "RED" && !allowRed)) continue;
    const add = Math.min(s.max_qty - qtys[s.sku_id], Math.floor((rem + 1e-9) / s.unit_cost));
    if (add > 0) { qtys[s.sku_id] += add; rem -= add * s.unit_cost; }
  }

  let totalCapital = 0, totalMargin = 0;
  const allocations = skus.map(s => {
    const qty = qtys[s.sku_id];
    const cap = qty * s.unit_cost;
    const margin = qty * s.expected_unit_margin;
    const u = scored.find(x => x.sku_id === s.sku_id).u;
    totalCapital += cap; totalMargin += margin;
    let constraint = "MIN_QTY_ONLY";
    if (s.guardrail_zone === "RED" && !allowRed) constraint = "GUARDRAIL_RED_LOCKED";
    else if (qty === s.max_qty) constraint = "MAX_QTY_BOUND";
    else if (rem < s.unit_cost) constraint = "BUDGET_CEILING";
    return { ...s, qty, cap, margin, u, constraint };
  });

  return { status: "OPTIMAL", totalCapital, totalMargin, unallocated: Math.max(0, rem), allocations };
}

function calibrateSkus() {
  const strictness = auditChain.length ? 0.65 : 0.50;
  let repriced = 0;
  const calibrated = portfolio.map(s => {
    const basePrice = s.unit_cost + s.expected_unit_margin;
    const buf = 0.25 + 0.20 * s.var_ratio + 0.12 * s.vendor_risk_index + 0.10 * strictness + (s.guardrail_zone === "RED" ? 0.05 : 0);
    const floor = s.unit_cost * (1 + buf);
    const maxStep = basePrice * 1.15;
    let effPrice = basePrice;
    let policyAction = "HOLD_ABOVE_FLOOR";
    if (basePrice < floor) {
      repriced++;
      if (floor > maxStep) { effPrice = maxStep; policyAction = "CAPPED_STEP_HIKE"; }
      else { effPrice = floor; policyAction = "RAISE_TO_FLOOR"; }
    }
    return { ...s, basePrice, effPrice, policyAction, expected_unit_margin: effPrice - s.unit_cost };
  });
  return { calibrated, repriced };
}

function simulate6M(calibrated, baseMargin, budget, shock, drift, haircut, weight, allowRed) {
  const stressedBudget = budget * (1 - haircut);
  let simSkus = calibrated.map(s => ({ ...s }));
  const timeline = [];
  let feasibleMonths = 0, totalStressedMargin = 0, firstBreach = null;

  for (let m = 1; m <= v4HorizonMonths; m++) {
    simSkus = simSkus.map(s => {
      const sell = s.unit_cost + s.expected_unit_margin;
      const newCost = s.unit_cost * (1 + shock);
      const newMargin = sell - newCost;
      const newVRisk = Math.min(1, s.vendor_risk_index + drift);
      const newVar = Math.min(1, s.var_ratio * 1.04);
      const newZone = (newMargin <= 0 || newVar >= 0.65) ? "RED" : (newVar >= 0.35 ? "YELLOW" : s.guardrail_zone);
      return { ...s, unit_cost: newCost, expected_unit_margin: newMargin, vendor_risk_index: newVRisk, var_ratio: newVar, guardrail_zone: newZone };
    });
    const step = solvePortfolio(simSkus, stressedBudget, weight, allowRed);
    const ok = step.status !== "INFEASIBLE_BUDGET";
    if (ok) feasibleMonths++;
    else if (!firstBreach) firstBreach = m;
    totalStressedMargin += step.totalMargin;
    const redCnt = simSkus.filter(x => x.guardrail_zone === "RED").length;
    timeline.push({ month: m, margin: step.totalMargin, capital: step.totalCapital, feasible: ok, redCnt });
  }

  const base6M = baseMargin * 6;
  const erosion = Math.max(0, base6M - totalStressedMargin);
  const erosionPct = base6M > 0 ? (erosion / base6M) * 100 : 0;
  const survival = Math.max(0, Math.min(100, Math.round(100 - (erosionPct * (6 / v4HorizonMonths) * 0.42) - (breachMonths * (36 / v4HorizonMonths)))));
  return { stressedBudget, timeline, survival, erosion, erosionPct, firstBreach };
}

function runMonteCarlo() {
  const role = document.getElementById("rbacRole").value;
  const budget = parseFloat(document.getElementById("inBudget").value);
  const baseShock = parseFloat(document.getElementById("inShock").value) / 100.0;
  const baseDrift = parseFloat(document.getElementById("inDrift").value);
  const baseHaircut = parseFloat(document.getElementById("inHaircut").value) / 100.0;
  const weight = parseFloat(document.getElementById("inWeight").value);
  const allowRed = document.getElementById("inOverride").checked && role === "CONTROLLER";

  const { calibrated } = calibrateSkus();
  const opt = solvePortfolio(calibrated, budget, weight, allowRed);
  const scores = [];
  let breaches = 0;

  for (let i = 0; i < 100; i++) {
    const jitter = () => (Math.random() + Math.random() + Math.random() - 1.5);
    const sShock = Math.max(0, baseShock + jitter() * 0.025);
    const sDrift = Math.max(0, baseDrift + jitter() * 0.015);
    const sHair = Math.min(0.65, Math.max(0, baseHaircut + jitter() * 0.08));
    const res = simulate6M(calibrated, opt.totalMargin, budget, sShock, sDrift, sHair, weight, allowRed);
    scores.push(res.survival);
    if (res.firstBreach) breaches++;
  }
  scores.sort((a, b) => a - b);
  const p10 = scores[10], p50 = scores[50], p90 = scores[90];

  document.getElementById("mcRibbon").classList.add("visible");
  document.getElementById("mcP10").textContent = `${p10} / 100`;
  document.getElementById("mcP50").textContent = `${p50} / 100`;
  document.getElementById("mcP90").textContent = `${p90} / 100 (${breaches}% breach)`;
  setBrief(`⚡ 100-Run Monte Carlo Stress Radar complete: P50 Median Survival is ${p50}/100 (P10 tail risk: ${p10}/100, P90 upside: ${p90}/100, liquidity breach probability: ${breaches}%).`, p10 < 50);
}

async function runStrategicCycle(commit) {
  const role = document.getElementById("rbacRole").value;
  const budget = parseFloat(document.getElementById("inBudget").value);
  const shock = parseFloat(document.getElementById("inShock").value) / 100.0;
  const drift = parseFloat(document.getElementById("inDrift").value);
  const haircut = parseFloat(document.getElementById("inHaircut").value) / 100.0;
  const weight = parseFloat(document.getElementById("inWeight").value);
  const allowRed = document.getElementById("inOverride").checked && role === "CONTROLLER";

  if (commit && role !== "CONTROLLER") {
    setBrief("403 RBAC DENIED: OPERATOR role is restricted to dry-run simulations.", true);
    return;
  }

  const check = await checkChainIntegrity();
  if (!check.isValid) {
    setBrief(`EXECUTION HALTED: Cryptographic hash tampering detected at Block #${check.corruptedSeq}.`, true);
    return;
  }

  const { calibrated, repriced } = calibrateSkus();
  const opt = solvePortfolio(calibrated, budget, weight, allowRed);
  const twin = simulate6M(calibrated, opt.totalMargin, budget, shock, drift, haircut, weight, allowRed);

  document.getElementById("stressedBudgetChip").textContent = `STRESSED CAP: ${fmtMoney(twin.stressedBudget, true)}`;

  animateKpi("kpiCap", opt.totalCapital, v => fmtMoney(v));
  document.getElementById("kpiUtil").textContent = `${budget > 0 ? ((opt.totalCapital / budget) * 100).toFixed(1) : 0}% / ${fmtMoney(budget)}`;
  animateKpi("kpiMargin", opt.totalMargin, v => fmtMoney(v));
  document.getElementById("kpiPricing").textContent = `${repriced} / ${calibrated.length} SKUs floor-calibrated`;
  animateKpi("kpiSurvival", twin.survival, v => `${Math.round(v)} / 100`);
  document.getElementById("kpiErosion").textContent = `${v4HorizonMonths}M Erosion: ${fmtMoney(twin.erosion, true)} (${twin.erosionPct.toFixed(1)}%)`;

  updateMoodAtmosphere(twin.survival, opt.status === "INFEASIBLE_BUDGET");
  renderDistributionBar(opt.allocations, budget, opt.unallocated);
  renderSkuTable(opt.allocations);
  renderTwinSvg(opt.totalMargin, twin.timeline);
  renderMonthStrip(opt.totalMargin, twin.timeline);

  lastReport = { role, budget, shock, drift, haircut, survival: twin.survival, erosion: twin.erosion, erosionPct: twin.erosionPct, opt, timeline: twin.timeline };

  const topSku = opt.allocations.slice().sort((a, b) => b.cap - a.cap)[0];
  const briefMsg = buildHumanNarrative({
    status: opt.status,
    budget,
    totalCapital: opt.totalCapital,
    topSku,
    shock,
    haircut,
    survival: twin.survival,
    firstBreach: twin.firstBreach,
    repriced
  });

  if (commit) {
    const seq = auditChain.length + 1;
    const ts = new Date().toISOString();
    const prevHash = auditChain.length ? auditChain[auditChain.length - 1].entryHash : GENESIS;
    const rationaleInput = document.getElementById("humanRationale");
    const rationale = (rationaleInput.value || "").trim() || `Balanced allocation prioritizing ${topSku ? topSku.sku_id : "core portfolio"}`;
    const payloadStr = JSON.stringify({
      currency: prefs.currency,
      deployed_usd: Number(opt.totalCapital.toFixed(2)),
      margin_usd: Number(opt.totalMargin.toFixed(2)),
      survival: twin.survival
    });
    const entryHash = await sha256(`${seq}|${ts}|${role}|${rationale}|${payloadStr}|${prevHash}`);
    auditChain.push({ seq, ts, role, rationale, payloadStr, prevHash, entryHash });
    rationaleInput.value = "";
    saveLocalState();
    await verifyChain(true);
    setBrief(`🔒 Block #${seq} Sealed — ${briefMsg}`, false);
    const bridgeAck = await pushToBackendBridge(role, rationale, JSON.parse(payloadStr));
    document.getElementById("modeChip").textContent = bridgeAck ? `SQLITE + CC (${bridgeAck.command_center_bridge_status})` : `COMMITTED • ${prefs.currency}`;

    const ledgerCard = document.getElementById("ledgerCard");
    ledgerCard.classList.remove("seal-flash");
    void ledgerCard.offsetWidth;
    ledgerCard.classList.add("seal-flash");
  } else {
    setBrief(briefMsg, opt.status === "INFEASIBLE_BUDGET");
    document.getElementById("modeChip").textContent = `DRY-RUN • ${prefs.currency}`;
  }
}

function renderDistributionBar(allocations, budget, unallocated) {
  const bar = document.getElementById("capBar");
  const leg = document.getElementById("capLegend");
  document.getElementById("lblUnalloc").textContent = `Buffer: ${fmtMoney(unallocated, true)}`;
  if (!allocations.length || budget <= 0) { bar.innerHTML = ""; leg.innerHTML = ""; return; }
  bar.innerHTML = allocations.map((a, idx) => {
    const pct = (a.cap / budget) * 100;
    return `<div class="cap-seg" style="width:${pct}%;background:${PALETTE[idx % PALETTE.length]}" title="${a.sku_id}: ${fmtMoney(a.cap)} (${pct.toFixed(1)}%)"></div>`;
  }).join("");
  leg.innerHTML = allocations.map((a, idx) => `
    <span><i class="swatch" style="background:${PALETTE[idx % PALETTE.length]}"></i>${a.sku_id} (${((a.cap / budget) * 100).toFixed(0)}%)</span>
  `).join("");
}

function policyBadgeClass(action) {
  if (action === "RAISE_TO_FLOOR") return "CYAN";
  if (action === "CAPPED_STEP_HIKE") return "INDIGO";
  return "GREEN";
}

function renderSkuTable(allocations) {
  const tbody = document.getElementById("skuTableBody");
  if (!allocations.length) {
    tbody.innerHTML = `<tr><td colspan="12" style="text-align:center;color:#fda4af;">INFEASIBLE BUDGET: Increase working capital ceiling or reduce SKU Min Floor below.</td></tr>`;
    return;
  }
  tbody.innerHTML = allocations.map(a => `
    <tr>
      <td><strong>${a.sku_id}</strong><br><span style="color:var(--muted);font-size:0.75rem">${a.sku_name}</span></td>
      <td><button class="badge ${a.guardrail_zone}" onclick="cycleSkuZone('${a.sku_id}')">${a.guardrail_zone} ↻</button></td>
      <td class="mono">${fmtMoney(a.unit_cost)}</td>
      <td class="mono">${fmtMoney(a.basePrice)}</td>
      <td class="mono" style="color:var(--cyan);font-weight:700;">${fmtMoney(a.effPrice)}</td>
      <td><span class="badge ${policyBadgeClass(a.policyAction)}">${a.policyAction}</span></td>
      <td>
        <div class="stepper">
          <button class="step-btn" onclick="adjustMinQty('${a.sku_id}', -1)">−</button>
          <span class="mono">${a.min_qty}</span>
          <button class="step-btn" onclick="adjustMinQty('${a.sku_id}', 1)">+</button>
        </div>
      </td>
      <td><strong>${a.qty}</strong></td>
      <td class="mono">${fmtMoney(a.cap)}</td>
      <td class="mono">${a.u.toFixed(4)}</td>
      <td class="mono">${a.constraint}</td>
      <td><button class="btn-danger btn-sm" onclick="removeSku('${a.sku_id}')">✕</button></td>
    </tr>
  `).join("");
}

function renderMonthStrip(baseline, timeline) {
  const strip = document.getElementById("monthStrip");
  strip.innerHTML = timeline.map(t => {
    const deltaPct = baseline > 0 ? (((t.margin - baseline) / baseline) * 100).toFixed(0) : 0;
    return `
      <div class="m-tile ${t.feasible ? '' : 'breach'}">
        <div class="m-head"><span>M${t.month}</span><span>${t.feasible ? `${deltaPct}%` : 'BREACH'}</span></div>
        <div class="m-val" style="color:${t.feasible ? '#f1f5f9' : '#fda4af'}">${fmtMoney(t.margin, true)}</div>
        <div class="m-sub">${t.redCnt} RED SKU${t.redCnt === 1 ? '' : 's'}</div>
      </div>
    `;
  }).join("");
}

function showChartTip(evt, idx, baseline, t) {
  const tip = document.getElementById("chartTooltip");
  const wrap = document.getElementById("chartWrap").getBoundingClientRect();
  const erosion = Math.max(0, baseline - t.margin);
  tip.innerHTML = `
    <strong style="color:var(--cyan);">Month ${t.month} Projection</strong><br>
    Baseline: <b>${fmtMoney(baseline)}</b><br>
    Stressed: <b style="color:${t.feasible ? '#34d399' : '#fda4af'}">${fmtMoney(t.margin)}</b><br>
    Erosion: <b>${fmtMoney(erosion)}</b> • RED SKUs: <b>${t.redCnt}</b>
  `;
  tip.style.display = "block";
  const left = Math.min(wrap.width - 190, Math.max(8, evt.clientX - wrap.left + 12));
  const top = Math.max(8, evt.clientY - wrap.top - 45);
  tip.style.left = `${left}px`;
  tip.style.top = `${top}px`;
}

function hideChartTip() {
  document.getElementById("chartTooltip").style.display = "none";
}

function renderTwinSvg(baseline, timeline) {
  window.__twinData = { baseline, timeline };
  const svg = document.getElementById("twinSvg");
  const W = 820, H = 215, padL = 74, padR = 24, padT = 20, padB = 30;
  const maxVal = Math.max(baseline * 1.15, ...timeline.map(t => t.margin), 100);
  const pW = W - padL - padR, pH = H - padT - padB;
  const xOf = i => padL + (i / 5) * pW;
  const yOf = v => padT + pH - (Math.max(0, v) / maxVal) * pH;

  let grid = "";
  for (let i = 0; i <= 4; i++) {
    const val = (maxVal / 4) * i, y = yOf(val);
    grid += `<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="#243147" stroke-dasharray="3,3" />`;
    grid += `<text x="${padL - 8}" y="${y + 4}" fill="#8b9bb4" font-size="11" text-anchor="end">${fmtMoney(val, true)}</text>`;
  }
  const by = yOf(baseline);
  const baseLine = `<line x1="${padL}" y1="${by}" x2="${W - padR}" y2="${by}" stroke="#38bdf8" stroke-width="2" stroke-dasharray="6,4" />`;
  const pts = timeline.map((t, i) => `${xOf(i)},${yOf(t.margin)}`).join(" ");
  const area = `${xOf(0)},${padT + pH} ${pts} ${xOf(5)},${padT + pH}`;

  const dots = timeline.map((t, i) => {
    const cx = xOf(i), cy = yOf(t.margin);
    const col = !t.feasible ? "#f43f5e" : (t.margin < baseline * 0.65 ? "#f59e0b" : "#10b981");
    return `
      <g style="cursor:pointer" onmousemove="showChartTip(event, ${i}, window.__twinData.baseline, window.__twinData.timeline[${i}])" onmouseleave="hideChartTip()">
        <circle cx="${cx}" cy="${cy}" r="14" fill="transparent" />
        <circle cx="${cx}" cy="${cy}" r="5.5" fill="${col}" stroke="#111827" stroke-width="2" />
        <text x="${cx}" y="${cy - 10}" fill="#f1f5f9" font-size="11" font-weight="600" text-anchor="middle">${fmtMoney(t.margin, true)}</text>
        <text x="${cx}" y="${H - 6}" fill="#8b9bb4" font-size="11" text-anchor="middle">M${t.month}</text>
      </g>
    `;
  }).join("");

  svg.innerHTML = `
    <defs>
      <linearGradient id="areaGrad" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="#10b981" stop-opacity="0.30" />
        <stop offset="100%" stop-color="#10b981" stop-opacity="0.0" />
      </linearGradient>
    </defs>
    ${grid}${baseLine}
    <polygon points="${area}" fill="url(#areaGrad)" />
    <polyline points="${pts}" fill="none" stroke="#10b981" stroke-width="3" />
    ${dots}
  `;
}

async function checkChainIntegrity() {
  let prev = GENESIS;
  for (let i = 0; i < auditChain.length; i++) {
    const b = auditChain[i];
    if (b.prevHash !== prev) return { isValid: false, corruptedSeq: b.seq };
    const hash = await sha256(`${b.seq}|${b.ts}|${b.role}|${b.rationale}|${b.payloadStr}|${b.prevHash}`);
    if (hash !== b.entryHash) return { isValid: false, corruptedSeq: b.seq };
    prev = hash;
  }
  return { isValid: true, corruptedSeq: null };
}

async function verifyChain(silent) {
  const res = await checkChainIntegrity();
  corruptedSeq = res.corruptedSeq;
  const kEl = document.getElementById("kpiLedger");
  const bEl = document.getElementById("kpiBlocks");

  if (res.isValid) {
    kEl.textContent = "VALID"; kEl.style.color = "var(--emerald)";
    bEl.textContent = `${auditChain.length} blocks persisted locally`;
    if (!silent) setBrief(`INTEGRITY VERIFIED: All ${auditChain.length} SHA-256 blocks and human rationales passed cryptographic validation.`, false);
  } else {
    kEl.textContent = "CORRUPTED"; kEl.style.color = "var(--rose)";
    bEl.textContent = `Tampered at Seq #${res.corruptedSeq}`;
    setBrief(`SECURITY BREACH: SHA-256 hash mismatch detected at Block #${res.corruptedSeq}!`, true);
  }
  renderLedger();
}

function simulateTamper() {
  if (!auditChain.length) {
    setBrief("Seal at least one block as CONTROLLER before simulating a tamper attack.", true);
    return;
  }
  auditChain[0].payloadStr = auditChain[0].payloadStr.replace(/"deployed_usd":[^,}]+/, '"deployed_usd":999999.99');
  verifyChain(false);
}

function renderLedger() {
  const body = document.getElementById("ledgerBody");
  if (!auditChain.length) {
    body.innerHTML = `<tr><td colspan="7" style="text-align:center;color:var(--muted);">No SHA-256 blocks sealed yet. Add an Executive Rationale and click "Seal SHA-256".</td></tr>`;
    return;
  }
  body.innerHTML = auditChain.slice().reverse().map(b => `
    <tr class="${corruptedSeq === b.seq ? 'corrupted' : ''}">
      <td class="mono"><strong>#${b.seq}</strong></td>
      <td class="mono">${b.ts}</td>
      <td><span class="badge GREEN">${b.role}</span></td>
      <td class="rationale-cell">“${b.rationale || "Standard strategic seal"}”</td>
      <td class="mono">${b.payloadStr}</td>
      <td class="mono" style="color:var(--cyan)">${b.prevHash.slice(0, 12)}...</td>
      <td class="mono" style="color:var(--cyan)">${b.entryHash.slice(0, 24)}...</td>
    </tr>
  `).join("");
}

function setBrief(text, isDanger) {
  const card = document.getElementById("briefCard");
  card.className = isDanger ? "companion-card danger" : "companion-card";
  document.getElementById("briefText").textContent = text;
}

/* Command Palette Logic */
const COMMANDS = [
  { label: "⚡ Run 100x Monte Carlo Stress Radar", tag: "SIM", fn: () => runMonteCarlo() },
  { label: "🔒 Seal Current Allocation to SHA-256 Ledger", tag: "AUDIT", fn: () => runStrategicCycle(true) },
  { label: "🌐 Switch Currency → IDR (Indonesian Rupiah)", tag: "FX", fn: () => { prefs.currency = "IDR"; applyTranslations(); onSliderInput(); saveLocalState(); } },
  { label: "🌐 Switch Currency → JPY (Japanese Yen)", tag: "FX", fn: () => { prefs.currency = "JPY"; applyTranslations(); onSliderInput(); saveLocalState(); } },
  { label: "🌐 Switch Currency → USD (US Dollar)", tag: "FX", fn: () => { prefs.currency = "USD"; applyTranslations(); onSliderInput(); saveLocalState(); } },
  { label: "🗣️ Switch Language → Bahasa Indonesia", tag: "I18N", fn: () => { prefs.lang = "id"; applyTranslations(); runStrategicCycle(false); saveLocalState(); } },
  { label: "🗣️ Switch Language → English", tag: "I18N", fn: () => { prefs.lang = "en"; applyTranslations(); runStrategicCycle(false); saveLocalState(); } },
  { label: "🔥 Load Preset: Black Swan Liquidity Crisis", tag: "SCENARIO", fn: () => applyPreset("blackswan", document.querySelectorAll(".btn-preset")[3]) },
  { label: "🟢 Load Preset: Normal Operations", tag: "SCENARIO", fn: () => applyPreset("normal", document.querySelectorAll(".btn-preset")[0]) },
  { label: "⚙ Open Full Settings & Live FX Sync", tag: "CONFIG", fn: () => openSettings() }
];

function openCmdPalette() {
  document.getElementById("cmdSearch").value = "";
  filterCmds();
  document.getElementById("cmdModal").classList.add("open");
  setTimeout(() => document.getElementById("cmdSearch").focus(), 40);
}

function closeCmdPalette() {
  document.getElementById("cmdModal").classList.remove("open");
}

function filterCmds() {
  const q = document.getElementById("cmdSearch").value.toLowerCase();
  const list = document.getElementById("cmdList");
  const matched = COMMANDS.filter(c => c.label.toLowerCase().includes(q) || c.tag.toLowerCase().includes(q));
  list.innerHTML = matched.map((c, idx) => `
    <div class="cmd-item" onclick="execCmd(${COMMANDS.indexOf(c)})">
      <span>${c.label}</span>
      <span class="chip">${c.tag}</span>
    </div>
  `).join("");
}

function execCmd(idx) {
  closeCmdPalette();
  if (COMMANDS[idx]) COMMANDS[idx].fn();
}

document.addEventListener("keydown", e => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
    e.preventDefault();
    openCmdPalette();
  } else if (e.key === "Escape") {
    closeCmdPalette();
    closeSettings();
  }
});

function exportReport(fmt) {
  if (!lastReport) return;
  const r = lastReport;
  const curr = prefs.currency;
  const rate = activeRate();
  let data = "", name = "", type = "text/plain";
  if (fmt === "csv") {
    name = `tier5_allocation_${curr}.csv`; type = "text/csv";
    data = [
      ["SKU_ID", "Name", "Zone", `Cost_${curr}`, `Floor_Price_${curr}`, "Policy", "Qty", `Capital_${curr}`, "Utility_Per_Dollar", "Constraint"].join(","),
      ...r.opt.allocations.map(a => [
        a.sku_id, `"${a.sku_name}"`, a.guardrail_zone,
        (a.unit_cost * rate).toFixed(2), (a.effPrice * rate).toFixed(2),
        a.policyAction, a.qty, (a.cap * rate).toFixed(2), a.u.toFixed(4), a.constraint
      ].join(","))
    ].join("\n");
  } else {
    name = `tier5_executive_report_${curr}.md`;
    data = [
      `# Tier-5 Strategic Intelligence Executive Report (v1.6.0)`,
      `- **Decision Maker:** ${prefs.userName} (${r.role})`,
      `- **Timestamp (UTC):** ${new Date().toISOString()}`,
      `- **Display Currency:** ${curr} (FX Rate: 1 USD = ${rate} ${curr})`,
      `- **Capital Deployed:** ${fmtMoney(r.opt.totalCapital)} / ${fmtMoney(r.budget)}`,
      `- **Expected Monthly Margin:** ${fmtMoney(r.opt.totalMargin)}`,
      `- **6M Digital Twin Survival Score:** ${r.survival}/100 (Erosion: ${r.erosionPct.toFixed(1)}%)`,
      `- **SHA-256 Audit Chain:** ${auditChain.length} blocks (${corruptedSeq ? "CORRUPTED" : "VERIFIED"})`,
      ``,
      `| SKU | Zone | Cost | Floor Price | Policy | Qty | Capital | Constraint |`,
      `| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |`,
      ...r.opt.allocations.map(a => `| ${a.sku_id} | ${a.guardrail_zone} | ${fmtMoney(a.unit_cost)} | ${fmtMoney(a.effPrice)} | ${a.policyAction} | ${a.qty} | ${fmtMoney(a.cap)} | ${a.constraint} |`)
    ].join("\n");
  }
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([data], { type }));
  a.download = name;
  a.click();
}

function exportPortfolioJson() {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([JSON.stringify(portfolio, null, 2)], { type: "application/json" }));
  a.download = "tier5_sku_portfolio.json";
  a.click();
}

function importPortfolioJson(event) {
  const file = event.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = e => {
    try {
      const parsed = JSON.parse(e.target.result);
      if (!Array.isArray(parsed) || !parsed.length) throw new Error("Invalid SKU array");
      portfolio = parsed.map(s => ({
        sku_id: String(s.sku_id),
        sku_name: String(s.sku_name || s.sku_id),
        unit_cost: Number(s.unit_cost),
        expected_unit_margin: Number(s.expected_unit_margin),
        vendor_risk_index: Number(s.vendor_risk_index ?? 0.15),
        var_ratio: Number(s.var_ratio ?? 0.20),
        guardrail_zone: ["GREEN", "YELLOW", "RED"].includes(s.guardrail_zone) ? s.guardrail_zone : "GREEN",
        min_qty: Number(s.min_qty ?? 1),
        max_qty: Number(s.max_qty ?? 15)
      }));
      saveLocalState();
      runStrategicCycle(false);
      setBrief(`Imported ${portfolio.length} SKUs from ${file.name}.`, false);
    } catch (err) {
      setBrief(`Failed to import JSON: ${err.message}`, true);
    }
  };
  reader.readAsText(file);
}

async function factoryReset() {
  localStorage.removeItem(STORAGE_KEY);
  portfolio = DEFAULT_SKUS.map(s => ({ ...s }));
  auditChain = [];
  corruptedSeq = null;
  document.getElementById("mcRibbon").classList.remove("visible");
  document.getElementById("rbacRole").value = "CONTROLLER";
  applyPreset("supply", document.querySelectorAll(".btn-preset")[1]);
  document.getElementById("inOverride").checked = false;
  onRoleChange();
  await runStrategicCycle(true);
}

(async function init() {
  const restored = loadLocalState();
  applyTranslations();
  onSliderInput();
  onRoleChange();
  if (!restored || !auditChain.length) {
    await runStrategicCycle(true);
  } else {
    await verifyChain(true);
    await runStrategicCycle(false);
  }
})();


async function syncEdgeTelemetry() {
  let sig = null;
  let source = "Edge Simulator (Cloud Fallback)";
  try {
    const res = await fetch("http://localhost:8090/telemetry/stream", { signal: AbortSignal.timeout(1200) });
    if (res.ok) {
      sig = await res.json();
      source = `Go Edge Gateway (${sig.node_id})`;
    }
  } catch (e) {}

  if (!sig) {
    sig = {
      recommended_inflation_shock_pct: Number((2.0 + Math.random() * 5.5).toFixed(1)),
      recommended_vendor_risk_drift: Number((0.015 + Math.random() * 0.04).toFixed(3)),
      recommended_budget_haircut_pct: Math.floor(10 + Math.random() * 20),
      alert_level: "TELEMETRY_PULSE"
    };
  }

  document.getElementById("inShock").value = sig.recommended_inflation_shock_pct;
  document.getElementById("inDrift").value = sig.recommended_vendor_risk_drift;
  document.getElementById("inHaircut").value = sig.recommended_budget_haircut_pct;
  onSliderInput();
  setBrief(`📡 Synced telemetry from ${source}: Shock ${sig.recommended_inflation_shock_pct}%/mo, Risk Drift +${sig.recommended_vendor_risk_drift}, Haircut ${sig.recommended_budget_haircut_pct}%.`, sig.recommended_inflation_shock_pct > 5.5);
}


// === v1.8.0 FastAPI SQLite Warehouse & erp-command-center Live Bridge ===
const LOCAL_API_BASE = window.location.port === "8080" ? "" : "http://localhost:8080";
let backendOnline = false;

async function probeBackendWarehouse() {
  try {
    const res = await fetch(`${LOCAL_API_BASE}/api/v1/health`, { signal: AbortSignal.timeout(900) });
    if (res.ok) {
      backendOnline = true;
      const chip = document.getElementById("modeChip");
      if (chip) chip.textContent = "SQLITE + CC BRIDGE";
    }
  } catch (e) {
    backendOnline = false;
  }
}

async function pushToBackendBridge(role, rationale, payloadObj) {
  if (!backendOnline) return null;
  try {
    const res = await fetch(`${LOCAL_API_BASE}/api/v1/ledger/seal`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ role, human_rationale: rationale, payload: payloadObj })
    });
    if (res.ok) return await res.json();
  } catch (e) {}
  return null;
}

window.addEventListener("DOMContentLoaded", () => {
  syncFromBackendWarehouse();
});


async function syncFromBackendWarehouse() {
  try {
    const hRes = await fetch(`${LOCAL_API_BASE}/api/v1/health`, { signal: AbortSignal.timeout(900) });
    if (!hRes.ok) return;
    backendOnline = true;
    const chip = document.getElementById("modeChip");
    if (chip) chip.textContent = "SQLITE 2-WAY + CC BRIDGE";

    const sRes = await fetch(`${LOCAL_API_BASE}/api/v1/state`, { signal: AbortSignal.timeout(1200) });
    if (!sRes.ok) return;
    const data = await sRes.json();
    if (Array.isArray(data.ledger) && data.ledger.length > 0) {
      auditChain = data.ledger.map(r => ({
        seq: r.seq_id,
        ts: r.committed_at_utc,
        role: r.actor_role,
        rationale: r.human_rationale,
        payloadStr: r.payload_json,
        prevHash: r.prev_hash_sha256,
        entryHash: r.entry_hash_sha256
      }));
      saveLocalState();
      await verifyChain(true);
    }
  } catch (e) {
    backendOnline = false;
  }
}


// ============================================================================
// v4.0.0 VERIFIED APPEND-ONLY PRODUCTION RUNTIME
// ============================================================================
let v4HorizonMonths = 6;
let v4PinnedBaseline = null;

function v4EscapeHtml(str) {
  return String(str == null ? "" : str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function toggleHorizonMonths() {
  v4HorizonMonths = v4HorizonMonths === 6 ? 12 : 6;
  const btn = document.getElementById("btnHorizonToggle");
  if (btn) btn.textContent = "Horizon: " + v4HorizonMonths + "M";
  const chartTitle = document.getElementById("twinChartTitle");
  if (chartTitle) {
    chartTitle.textContent = "What-If Digital Twin — " + v4HorizonMonths + "-Month Margin & Liquidity Trajectory";
  }
  if (typeof runEngine === "function") runEngine();
}

function togglePinScenario() {
  if (typeof lastReport === "undefined" || !lastReport) return;
  const btn = document.getElementById("btnPinScenario");
  const banner = document.getElementById("compareBanner");
  if (v4PinnedBaseline) {
    v4PinnedBaseline = null;
    if (btn) btn.textContent = "📌 Pin Baseline";
    if (banner) banner.classList.remove("visible");
    return;
  }
  v4PinnedBaseline = {
    capital: lastReport.opt.totalCapital,
    margin: lastReport.opt.totalMargin,
    survival: lastReport.survival
  };
  if (btn) btn.textContent = "📌 Unpin A/B";
  if (typeof runEngine === "function") runEngine();
}

function applyAutoMitigation() {
  if (typeof state === "undefined" || !Array.isArray(state.skus)) return;
  let count = 0;
  state.skus.forEach(function(s) {
    const score = (s.vendor_risk_index * 0.55 + s.var_ratio * 0.45) * 100;
    if (score >= 52 && s.guardrail_zone !== "RED") { s.guardrail_zone = "RED"; count++; }
    else if (score >= 30 && s.guardrail_zone === "GREEN") { s.guardrail_zone = "YELLOW"; count++; }
    const floor = Number((s.unit_cost * (1 + s.vendor_risk_index * 0.85 + 0.18)).toFixed(2));
    if (s.base_price < floor) { s.base_price = floor; count++; }
  });
  if (typeof saveLocalState === "function") saveLocalState();
  if (typeof runEngine === "function") runEngine();
  if (typeof setBrief === "function") {
    setBrief("Autonomous Mitigation applied (" + count + " guardrail/floor adjustments).", false);
  }
}

function openBoardBriefModal() {
  if (typeof lastReport === "undefined" || !lastReport) return;
  const anomalies = state.skus.filter(function(s) { return (s.vendor_risk_index * 0.55 + s.var_ratio * 0.45) * 100 >= 32; });
  const topSku = [...lastReport.opt.allocations].sort(function(a, b) { return (b.utility || 0) - (a.utility || 0); })[0];
  alert([
    "EXECUTIVE BOARD BRIEF — ERP STRAT ENGINE v4.0.0",
    "Generated (UTC): " + new Date().toISOString(),
    "------------------------------------------------------------",
    "• Capital Deployed: " + fmtMoney(lastReport.opt.totalCapital) + " / " + fmtMoney(lastReport.budget) + " (" + lastReport.opt.utilPct.toFixed(1) + "%)",
    "• Calibrated Monthly Margin: " + fmtMoney(lastReport.opt.totalMargin),
    "• " + v4HorizonMonths + "-Month Survival Score: " + lastReport.survival + " / 100",
    "• Top Expansion Candidate: " + (topSku ? topSku.sku_id + " (" + topSku.sku_name + ")" : "N/A"),
    "• Elevated Risk SKUs (" + anomalies.length + "): " + (anomalies.map(function(a) { return a.sku_id; }).join(", ") || "None"),
    "• Audit Chain Integrity: " + auditChain.length + " SHA-256 Sealed Block(s)"
  ].join("\n"));
}

function exportFullJsonBundle() {
  const blob = new Blob([JSON.stringify({
    engine: "erp-strat-engine",
    version: "4.0.0",
    exported_at_utc: new Date().toISOString(),
    state: typeof state !== "undefined" ? state : {},
    audit_chain: typeof auditChain !== "undefined" ? auditChain : []
  }, null, 2)], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "erp-strat-engine-v4-bundle-" + Date.now() + ".json";
  a.click();
}

function executeNaturalLanguageWhatIf() {
  const input = document.getElementById("nlPromptInput");
  if (!input) return;
  const text = input.value.trim().toLowerCase();
  if (!text) return;
  const changes = [];
  const infM = text.match(/(?:inflasi|inflation|shock)\s*(\d+(?:[.,]\d+)?)\s*%?/);
  if (infM && document.getElementById("infSlider")) {
    const v = Math.min(15, Math.max(0, parseFloat(infM[1].replace(",", "."))));
    document.getElementById("infSlider").value = v;
    changes.push("Inflation=" + v + "%");
  }
  const cutM = text.match(/(?:potong|cut|haircut|budget)\s*(\d+(?:[.,]\d+)?)\s*%?/);
  if (cutM && document.getElementById("cutSlider")) {
    const v = Math.min(50, Math.max(0, parseFloat(cutM[1].replace(",", "."))));
    document.getElementById("cutSlider").value = v;
    changes.push("Haircut=" + v + "%");
  }
  const capM = text.match(/(?:plafon|ceiling|modal|capital)\s*\$?(\d+)/);
  if (capM && document.getElementById("budgetSlider")) {
    const v = Math.min(10000, Math.max(500, parseInt(capM[1], 10)));
    document.getElementById("budgetSlider").value = v;
    changes.push("Ceiling=$" + v);
  }
  if (text.includes("unlock red") || text.includes("buka red")) {
    if (document.getElementById("overrideRed")) document.getElementById("overrideRed").checked = true;
    changes.push("RED_UNLOCKED");
  } else if (text.includes("lock red") || text.includes("kunci")) {
    if (document.getElementById("overrideRed")) document.getElementById("overrideRed").checked = false;
    changes.push("RED_LOCKED");
  }
  if (typeof runEngine === "function") runEngine();
  if (typeof setBrief === "function") {
    setBrief(changes.length
      ? "NL Co-Pilot applied [" + changes.join(" | ") + "]"
      : 'Try e.g. "inflasi 7% potong 15% unlock red"', false);
  }
}

function selectParetoWeight(w) {
  const slider = document.getElementById("riskSlider");
  if (slider) {
    slider.value = w;
    if (typeof runEngine === "function") runEngine();
  }
}

function filterAuditLedger(query) {
  const q = String(query || "").trim().toLowerCase();
  document.querySelectorAll("#ledgerBody tr").forEach(function(tr) {
    tr.style.display = tr.textContent.toLowerCase().includes(q) ? "" : "none";
  });
}

function v4RefreshAllWidgets() {
  try {
    if (typeof lastReport === "undefined" || !lastReport || !lastReport.opt) return;
    const opt = lastReport.opt;

    
    const ct = document.getElementById("twinChartTitle");
    if (ct) ct.textContent = "What-If Digital Twin — " + v4HorizonMonths + "-Month Margin & Liquidity Trajectory";
    const kt = document.getElementById("twinKpiTitle");
    if (kt) kt.textContent = v4HorizonMonths + "M TWIN SURVIVAL SCORE";

    const pill = document.getElementById("npvPill");
    if (pill) {
      const cap = opt.totalCapital || 1;
      const mMargin = opt.totalMargin || 0;
      const inf = (lastReport.inf || 0) / 100;
      let cum = -cap;
      for (let m = 1; m <= v4HorizonMonths; m++) {
        cum += mMargin * Math.max(0.25, Math.pow(1 - inf, m - 1));
      }
      const rowc = ((cum + cap) / cap * 100).toFixed(1);
      pill.textContent = v4HorizonMonths + "M Net Cashflow: " + fmtMoney(cum, true) + " | ROWC: " + rowc + "%";
    }

    const banner = document.getElementById("compareBanner");
    const deltasEl = document.getElementById("compareDeltas");
    if (banner && deltasEl && v4PinnedBaseline) {
      banner.classList.add("visible");
      const dCap = opt.totalCapital - v4PinnedBaseline.capital;
      const dMar = opt.totalMargin - v4PinnedBaseline.margin;
      const dSur = lastReport.survival - v4PinnedBaseline.survival;
      const fmtD = function(v, m) {
        const cls = v >= 0 ? "delta-pos" : "delta-neg";
        const sgn = v >= 0 ? "+" : "";
        return '<span class="' + cls + '">' + sgn + (m ? fmtMoney(v, true) : v) + "</span>";
      };
      deltasEl.innerHTML = "vs Scenario A (" + fmtMoney(v4PinnedBaseline.margin, true) + "/mo • " + v4PinnedBaseline.survival + "/100): Capital " + fmtD(dCap, true) + " | Margin " + fmtD(dMar, true) + " | Survival " + fmtD(dSur, false) + " pts";
    }

    const qSvg = document.getElementById("quadrantSvg");
    if (qSvg) {
      const W = 260, H = 150, pad = 22, pW = W - pad * 2, pH = H - pad * 2;
      let dots = "";
      opt.allocations.forEach(function(a) {
        const cx = pad + Math.min(1, Math.max(0, a.vendor_risk_index || 0)) * pW;
        const cy = pad + pH - Math.min(1, Math.max(0, a.var_ratio || 0)) * pH;
        const r = Math.max(5, Math.min(14, 4 + Math.sqrt(a.cap || 0) * 0.25));
        const col = a.guardrail_zone === "RED" ? "#f43f5e" : (a.guardrail_zone === "YELLOW" ? "#f59e0b" : "#10b981");
        const shortId = v4EscapeHtml(String(a.sku_id).split("-").pop());
        dots += '<circle cx="' + cx.toFixed(1) + '" cy="' + cy.toFixed(1) + '" r="' + r.toFixed(1) + '" fill="' + col + '" fill-opacity="0.78" stroke="#f8fafc" stroke-width="1.2"><title>' + v4EscapeHtml(a.sku_id) + ': Risk ' + a.vendor_risk_index + ', VaR ' + a.var_ratio + '</title></circle>';
        dots += '<text x="' + cx.toFixed(1) + '" y="' + (cy - r - 3).toFixed(1) + '" fill="#cbd5e1" font-size="8.5" text-anchor="middle">' + shortId + "</text>";
      });
      qSvg.innerHTML = '<rect x="' + pad + '" y="' + pad + '" width="' + pW + '" height="' + pH + '" fill="#0f172a" stroke="#243147" /><line x1="' + (pad + pW / 2) + '" y1="' + pad + '" x2="' + (pad + pW / 2) + '" y2="' + (pad + pH) + '" stroke="#334155" stroke-dasharray="3,3" /><line x1="' + pad + '" y1="' + (pad + pH / 2) + '" x2="' + (pad + pW) + '" y2="' + (pad + pH / 2) + '" stroke="#334155" stroke-dasharray="3,3" /><text x="' + (pad + 4) + '" y="' + (pad + 10) + '" fill="#64748b" font-size="8">HIGH VaR</text><text x="' + (W - pad - 4) + '" y="' + (H - 6) + '" fill="#64748b" font-size="8" text-anchor="end">HIGH VENDOR RISK →</text>' + dots;
    }

    const pSvg = document.getElementById("paretoSvg");
    if (pSvg) {
      const W = 440, H = 175, pad = 28, pW = W - pad * 2, pH = H - pad * 2;
      const pts = [];
      for (let i = 0; i <= 10; i++) {
        const w = Number((i / 10).toFixed(1));
        let mSum = 0, rSum = 0, cSum = 0;
        opt.allocations.forEach(function(a) {
          const uM = a.qty > 0 ? (a.adjMargin / a.qty) : 0;
          const adj = uM * Math.max(0.2, 1 - (w - 0.5) * 0.4 * ((a.vendor_risk_index || 0) + (a.var_ratio || 0)));
          mSum += a.qty * adj;
          cSum += a.cap || 0;
          rSum += (a.cap || 0) * (((a.vendor_risk_index || 0) + (a.var_ratio || 0)) / 2);
        });
        pts.push({ w: w, risk: cSum > 0 ? (rSum / cSum) * 100 : 0, margin: mSum });
      }
      const minR = Math.min.apply(null, pts.map(function(p) { return p.risk; })) * 0.92;
      const maxR = Math.max.apply(null, pts.map(function(p) { return p.risk; })) * 1.05 || 1;
      const minM = Math.min.apply(null, pts.map(function(p) { return p.margin; })) * 0.92;
      const maxM = Math.max.apply(null, pts.map(function(p) { return p.margin; })) * 1.05 || 1;
      const coords = pts.map(function(p) {
        return {
          w: p.w,
          risk: p.risk,
          margin: p.margin,
          x: pad + ((p.risk - minR) / Math.max(0.01, maxR - minR)) * pW,
          y: pad + pH - ((p.margin - minM) / Math.max(0.01, maxM - minM)) * pH
        };
      });
      const poly = coords.map(function(c) { return c.x.toFixed(1) + "," + c.y.toFixed(1); }).join(" ");
      const sliderEl = document.getElementById("riskSlider");
      const curW = sliderEl ? Number(sliderEl.value) : 0.5;
      const circles = coords.map(function(c) {
        const active = Math.abs(c.w - curW) < 0.06;
        return '<circle cx="' + c.x.toFixed(1) + '" cy="' + c.y.toFixed(1) + '" r="' + (active ? 6.5 : 4.2) + '" fill="' + (active ? "#38bdf8" : "#10b981") + '" stroke="#f8fafc" stroke-width="1.3" style="cursor:pointer" onclick="selectParetoWeight(' + c.w + ')"><title>Weight ' + c.w + ': Risk ' + c.risk.toFixed(1) + '% | Margin ' + fmtMoney(c.margin) + "</title></circle>";
      }).join("");
      pSvg.innerHTML = '<rect x="' + pad + '" y="' + pad + '" width="' + pW + '" height="' + pH + '" fill="#0f172a" stroke="#243147" /><polyline fill="none" stroke="#38bdf8" stroke-width="2.2" points="' + poly + '" />' + circles + '<text x="' + pad + '" y="' + (pad - 8) + '" fill="#94a3b8" font-size="9">CALIBRATED MARGIN (Y)</text><text x="' + (W - pad) + '" y="' + (H - 6) + '" fill="#94a3b8" font-size="9" text-anchor="end">PORTFOLIO RISK EXPOSURE % (X) →</text>';
    }

    const pBody = document.getElementById("plantRoutingBody");
    if (pBody) {
      const hubs = [
        { id: "JKT-NORTH", name: "Jakarta North Hub", cap: 16, freight: 1.25, used: 0, net: 0, skus: [] },
        { id: "CKR-PLANT", name: "Cikarang Industrial Plant", cap: 14, freight: 2.40, used: 0, net: 0, skus: [] },
        { id: "SUB-PORT", name: "Surabaya East Port", cap: 12, freight: 4.80, used: 0, net: 0, skus: [] }
      ];
      opt.allocations.forEach(function(a) {
        let rem = a.qty || 0;
        const uMargin = rem > 0 ? (a.adjMargin || 0) / rem : 0;
        hubs.forEach(function(h) {
          if (rem <= 0) return;
          const take = Math.min(rem, Math.max(0, h.cap - h.used));
          if (take > 0) {
            h.used += take;
            h.net += take * uMargin - take * h.freight;
            h.skus.push(String(a.sku_id).split("-").pop() + ":" + take);
            rem -= take;
          }
        });
      });
      pBody.innerHTML = hubs.map(function(h) {
        return '<tr><td><span class="plant-pill">' + h.id + '</span><div style="font-size:0.74rem;color:var(--muted);margin-top:2px;">' + h.name + "</div></td><td><strong>" + h.used + "</strong> / " + h.cap + " u</td><td>" + fmtMoney(h.used * h.freight) + '</td><td style="color:#34d399;font-weight:700;">' + fmtMoney(h.net) + '</td><td style="font-family:monospace;font-size:0.75rem;">' + (h.skus.join(", ") || "—") + "</td></tr>";
      }).join("");
    }
  } catch (err) {
    console.warn("v4 widget refresh warning:", err);
  }
}

if (typeof runEngine === "function") {
  const _v2RunEngine = runEngine;
  runEngine = function() {
    const res = _v2RunEngine.apply(this, arguments);
    v4RefreshAllWidgets();
    return res;
  };
}

window.addEventListener("DOMContentLoaded", function() {
  setTimeout(v4RefreshAllWidgets, 80);
});


// ============================================================================
// v4.0.1 DEFINITIVE 6M/12M CHART, SURVIVAL CLAMP [0..100] & HEADER SYNC
// ============================================================================
function v4DrawCleanTrajectoryChart() {
  try {
    if (typeof lastReport === "undefined" || !lastReport || !lastReport.opt) return;

    const months = typeof v4HorizonMonths !== "undefined" ? v4HorizonMonths : 6;
    const baseMonthly = Number(lastReport.opt.totalMargin || 0);
    const infRate = Number(lastReport.inf || 0) / 100;
    const riskDrift = Number(document.getElementById("driftSlider")?.value || 0.025);
    const stressedCap = Number(lastReport.stressedBudget || lastReport.budget || 1760);

    // Hitung ulang titik bulanan 1..months secara konsisten
    const pts = [];
    let cumErosion = 0;
    let breachCount = 0;
    for (let m = 1; m <= months; m++) {
      const shockFactor = Math.max(-0.6, Math.pow(1 - infRate, m) - (m - 1) * riskDrift * 0.65);
      const val = Number((baseMonthly * shockFactor).toFixed(1));
      if (val < 0) breachCount++;
      cumErosion += Math.max(0, baseMonthly - val);
      pts.push({ month: m, margin: val });
    }

    // 1. Kalibrasi Survival Score wajib [0 .. 100] (tidak akan pernah 122/100 lagi!)
    const totalBase = Math.max(1, baseMonthly * months);
    const erosionPct = (cumErosion / totalBase) * 100;
    const clampedSurvival = Math.max(0, Math.min(100, Math.round(100 - erosionPct * 0.45 - (breachCount / months) * 35)));
    lastReport.survival = clampedSurvival;

    // Update kartu KPI ke-3 & teks erosi
    const kpiTitle = document.getElementById("twinKpiTitle");
    if (kpiTitle) kpiTitle.textContent = months + "M TWIN SURVIVAL SCORE";

    document.querySelectorAll(".kpi-card").forEach(function(card) {
      const txt = card.textContent || "";
      if (txt.includes("TWIN SURVIVAL SCORE")) {
        const valEl = card.querySelector(".kpi-val, .kpi-value, h3, strong, div:nth-child(2)");
        if (valEl && valEl.textContent.includes("/ 100")) {
          valEl.textContent = clampedSurvival + " / 100";
        }
        const subEl = card.querySelector(".kpi-sub, .kpi-meta, small, div:last-child");
        if (subEl && subEl.textContent.includes("Erosion:")) {
          subEl.textContent = months + "M Erosion: " + fmtMoney(cumErosion, true) + " (" + erosionPct.toFixed(1) + "%)";
        }
      }
    });

    // Update judul grafik utama
    const chartTitle = document.getElementById("twinChartTitle");
    if (chartTitle) {
      chartTitle.textContent = "What-If Digital Twin — " + months + "-Month Margin & Liquidity Trajectory";
    }

    // 2. Gambar ulang SVG Trajectory dengan dukungan skala Y negatif & garis baseline penuh M1..M12
    const svg = document.getElementById("twinChart") || document.getElementById("twinSvg") || document.querySelector(".chart-wrap svg, article svg");
    if (!svg || !svg.viewBox) return;

    const vb = svg.viewBox.baseVal;
    const W = (vb && vb.width) ? vb.width : 860;
    const H = (vb && vb.height) ? vb.height : 230;
    const padL = 62, padR = 26, padT = 24, padB = 30;
    const pW = W - padL - padR;
    const pH = H - padT - padB;

    const allVals = pts.map(function(p) { return p.margin; }).concat([baseMonthly, 0]);
    const minY = Math.min.apply(null, allVals) < 0 ? Math.min.apply(null, allVals) * 1.15 : 0;
    const maxY = Math.max.apply(null, allVals) * 1.15 || 100;
    const spanY = Math.max(1, maxY - minY);

    const mapY = function(v) { return padT + pH - ((v - minY) / spanY) * pH; };
    const mapX = function(idx) { return padL + (months <= 1 ? 0 : (idx / (months - 1)) * pW); };

    // Grid horizontal 5 tingkat
    let gridHtml = "";
    for (let g = 0; g <= 4; g++) {
      const v = minY + (spanY * g) / 4;
      const y = mapY(v);
      gridHtml += '<line x1="' + padL + '" y1="' + y.toFixed(1) + '" x2="' + (W - padR) + '" y2="' + y.toFixed(1) + '" stroke="#1e293b" stroke-dasharray="3,3" />';
      gridHtml += '<text x="' + (padL - 8) + '" y="' + (y + 3).toFixed(1) + '" fill="#64748b" font-size="10" text-anchor="end">' + fmtMoney(v, true) + "</text>";
    }

    // Garis nol ($0) tegas bila ada nilai negatif
    if (minY < 0) {
      const yZero = mapY(0);
      gridHtml += '<line x1="' + padL + '" y1="' + yZero.toFixed(1) + '" x2="' + (W - padR) + '" y2="' + yZero.toFixed(1) + '" stroke="#475569" stroke-width="1.2" />';
    }

    // Garis putus-putus Baseline penuh dari M1 sampai M(months)
    const yBase = mapY(baseMonthly);
    gridHtml += '<line x1="' + padL + '" y1="' + yBase.toFixed(1) + '" x2="' + (W - padR) + '" y2="' + yBase.toFixed(1) + '" stroke="#38bdf8" stroke-width="1.8" stroke-dasharray="5,5" />';

    // Polyline & node titik M1..M(months)
    const coords = pts.map(function(p, idx) {
      return { x: mapX(idx), y: mapY(p.margin), margin: p.margin, month: p.month };
    });
    const linePts = coords.map(function(c) { return c.x.toFixed(1) + "," + c.y.toFixed(1); }).join(" ");
    const areaPts = padL + "," + mapY(Math.max(0, minY)).toFixed(1) + " " + linePts + " " + (W - padR) + "," + mapY(Math.max(0, minY)).toFixed(1);

    let nodesHtml = "";
    coords.forEach(function(c, idx) {
      const col = c.margin < 0 ? "#f43f5e" : (c.margin < baseMonthly * 0.65 ? "#f59e0b" : "#10b981");
      const anchor = idx === 0 ? "start" : (idx === coords.length - 1 ? "end" : "middle");
      const labelY = c.margin < 0 ? (c.y + 15) : (c.y - 10);
      nodesHtml += '<circle cx="' + c.x.toFixed(1) + '" cy="' + c.y.toFixed(1) + '" r="4.5" fill="' + col + '" stroke="#0f172a" stroke-width="1.5"><title>M' + c.month + ': ' + fmtMoney(c.margin) + "</title></circle>";
      nodesHtml += '<text x="' + c.x.toFixed(1) + '" y="' + labelY.toFixed(1) + '" fill="#e2e8f0" font-size="10" font-weight="700" text-anchor="' + anchor + '">' + fmtMoney(c.margin, true) + "</text>";
      nodesHtml += '<text x="' + c.x.toFixed(1) + '" y="' + (H - 8) + '" fill="#64748b" font-size="10" text-anchor="middle">M' + c.month + "</text>";
    });

    svg.innerHTML = gridHtml +
      '<polygon points="' + areaPts + '" fill="rgba(16,185,129,0.10)" />' +
      '<polyline fill="none" stroke="#10b981" stroke-width="2.4" points="' + linePts + '" />' +
      nodesHtml;
  } catch (e) {
    console.warn("v4DrawCleanTrajectoryChart warning:", e);
  }
}

const _prevV4Refresh = v4RefreshAllWidgets;
v4RefreshAllWidgets = function() {
  _prevV4Refresh.apply(this, arguments);
  v4DrawCleanTrajectoryChart();
};

window.addEventListener("DOMContentLoaded", function() {
  setTimeout(v4DrawCleanTrajectoryChart, 120);
});
