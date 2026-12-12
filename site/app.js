"use strict";

const FX_SERIES = [
  {
    key: "usdKrw",
    label: "달러/원",
    card: "usd",
    cssVar: "--usd",
    format: "krw",
  },
  {
    key: "jpyKrw100",
    label: "엔/원",
    card: "jpy",
    cssVar: "--jpy",
    format: "krw",
  },
  {
    key: "usdJpy",
    label: "달러/엔",
    card: "usdjpy",
    cssVar: "--usdjpy",
    format: "jpy",
  },
];

const DOLLAR_SERIES = [
  {
    key: "dxy",
    label: "달러 인덱스",
    card: "dxy",
    cssVar: "--dxy",
    format: "index",
  },
];

const YIELD_SERIES = [
  { key: "us2y", label: "2년", card: "y2", cssVar: "--y2", format: "percent" },
  { key: "us5y", label: "5년", card: "y5", cssVar: "--y5", format: "percent" },
  {
    key: "us10y",
    label: "10년",
    card: "y10",
    cssVar: "--y10",
    format: "percent",
  },
  {
    key: "us30y",
    label: "30년",
    card: "y30",
    cssVar: "--y30",
    format: "percent",
  },
];

const SPREAD_SERIES = {
  key: "spread10y2y",
  label: "10년–2년",
  card: "spread",
  cssVar: "--spread",
  format: "spread",
};

const FUTURES_SERIES = [
  { key: "gold", label: "금", card: "gold", cssVar: "--gold", format: "usd" },
  { key: "wti", label: "WTI", card: "wti", cssVar: "--wti", format: "usd" },
  {
    key: "brent",
    label: "브렌트",
    card: "brent",
    cssVar: "--brent",
    format: "usd",
  },
];

const CRYPTO_SERIES = [
  {
    key: "btc_krw",
    label: "비트코인 · 업비트",
    card: "btc-krw",
    cssVar: "--btc-krw",
    format: "krw0",
  },
  {
    key: "btc_usd",
    label: "비트코인 · Binance US",
    card: "btc-usd",
    cssVar: "--btc-usd",
    format: "usd",
  },
];

const PREMIUM_SERIES = {
  key: "premium",
  label: "김치 프리미엄",
  card: "premium",
  cssVar: "--premium",
  format: "premium",
};

const STOCK_SERIES = [
  {
    key: "vti",
    label: "VTI",
    card: "vti",
    cssVar: "--vti",
    format: "usd",
  },
];

const ETF1489_SERIES = [
  {
    key: "etf1489",
    label: "닛케이225 고배당 50",
    card: "etf1489",
    cssVar: "--etf1489",
    format: "jpy",
  },
];

const POLICY_SERIES = [
  {
    key: "kr",
    card: "kr",
    label: "한국",
    dot: "dot--kr",
    source: "한국은행 ECOS",
  },
  {
    key: "jp",
    card: "jp",
    label: "일본",
    dot: "dot--jp",
    source: "BIS · 일본은행",
  },
  {
    key: "us",
    card: "us",
    label: "미국",
    dot: "dot--us",
    source: "FRED · 연준",
    keys: ["us_low", "us_high"],
  },
];

const PCE_SERIES = [
  {
    key: "core_pce_yoy",
    label: "근원 PCE",
    card: "pce-yoy",
    cssVar: "--pce",
    format: "percent",
  },
  {
    key: "core_pce_mom",
    label: "전월비",
    card: "pce-mom",
    cssVar: "--pce",
    format: "percent",
  },
];

const CPI_SERIES = [
  {
    key: "core_cpi_yoy",
    label: "근원 CPI",
    card: "cpi-yoy",
    cssVar: "--cpi",
    format: "percent",
  },
];

const CHARTS = [
  {
    id: "usd",
    group: "fx",
    series: [FX_SERIES[0]],
    area: true,
    legend: "legend-usd",
  },
  {
    id: "jpy",
    group: "fx",
    series: [FX_SERIES[1]],
    area: true,
    legend: "legend-jpy",
  },
  {
    id: "usdjpy",
    group: "fx",
    series: [FX_SERIES[2]],
    area: true,
    legend: "legend-usdjpy",
  },
  {
    id: "dxy",
    group: "dollar",
    series: [DOLLAR_SERIES[0]],
    area: true,
    legend: "legend-dxy",
  },
  {
    id: "yields",
    group: "yields",
    series: YIELD_SERIES,
    area: false,
    legend: null,
  },
  {
    id: "spread",
    group: "yields",
    series: [SPREAD_SERIES],
    area: true,
    legend: "legend-spread",
    zero: true,
  },
  {
    id: "pce",
    group: "pce",
    series: [PCE_SERIES[0], CPI_SERIES[0]],
    area: true,
    range: "pce",
    baseline: { value: 2, label: "2%" },
  },
  {
    id: "gold",
    group: "futures",
    series: [FUTURES_SERIES[0]],
    area: true,
    legend: "legend-gold",
  },
  {
    id: "oil",
    group: "futures",
    series: [FUTURES_SERIES[1], FUTURES_SERIES[2]],
    area: false,
    legend: null,
  },
  {
    id: "btc-krw",
    group: "crypto",
    series: [CRYPTO_SERIES[0]],
    area: true,
    legend: "legend-btc-krw",
  },
  {
    id: "btc-usd",
    group: "crypto",
    series: [CRYPTO_SERIES[1]],
    area: true,
    legend: "legend-btc-usd",
  },
  {
    id: "premium",
    group: "crypto",
    series: [PREMIUM_SERIES],
    area: true,
    legend: "legend-premium",
    zero: true,
  },
  {
    id: "vti",
    group: "stocks",
    series: [STOCK_SERIES[0]],
    area: true,
    legend: "legend-vti",
    baseline: { value: 361.28, label: "$361.28" },
  },
  {
    id: "etf1489",
    group: "etf1489",
    series: [ETF1489_SERIES[0]],
    area: true,
    legend: "legend-etf1489",
    baseline: { value: 3506.14, label: "3,506.14엔" },
  },
];

const RANGE_LABELS = {
  30: "최근 30일",
  90: "최근 90일",
  365: "최근 1년",
  1095: "최근 3년",
};

const PCE_RANGE_LABELS = {
  365: "최근 1년",
  1095: "최근 3년",
  1825: "최근 5년",
  3650: "최근 10년",
};

const SOURCE_LABELS = {
  yahoo: "Yahoo Finance",
  frankfurter: "ECB 기준환율",
  "frankfurter+dxy": "ECB 기준환율 · 자체 계산",
  treasury: "미국 재무부",
  sina: "Sina Finance",
  eastmoney: "Eastmoney",
  "ecos+fred+bis": "한국은행 ECOS · BIS · FRED",
  fred: "FRED · BEA · BLS",
  "upbit+binance-us": "업비트 · Binance US",
  nasdaq: "Nasdaq",
  kis: "KIS OpenAPI",
};

const W = 720;
const H = 180;
const PAD = { top: 14, right: 14, bottom: 8, left: 14 };
const PLOT_W = W - PAD.left - PAD.right;
const PLOT_H = H - PAD.top - PAD.bottom;

const numberFmt = new Intl.NumberFormat("ko-KR", {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

const signedFmt = new Intl.NumberFormat("ko-KR", {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
  signDisplay: "always",
});

const krw0Fmt = new Intl.NumberFormat("ko-KR", {
  maximumFractionDigits: 0,
});

const updatedFmt = new Intl.DateTimeFormat("ko-KR", {
  year: "numeric",
  month: "2-digit",
  day: "2-digit",
  hour: "2-digit",
  minute: "2-digit",
  hour12: false,
  timeZone: "Asia/Seoul",
});

const dateFmt = new Intl.DateTimeFormat("ko-KR", {
  year: "numeric",
  month: "2-digit",
  day: "2-digit",
  timeZone: "UTC",
});

const monthFmt = new Intl.DateTimeFormat("ko-KR", {
  year: "numeric",
  month: "long",
  timeZone: "UTC",
});

const state = {
  rangeDays: 30,
  pceRangeDays: 1095,
  groups: {
    fx: { payload: null, points: [], error: null },
    dollar: { payload: null, points: [], error: null },
    policy: { payload: null, points: [], error: null },
    pce: { payload: null, points: [], error: null },
    yields: { payload: null, points: [], error: null },
    futures: { payload: null, points: [], error: null },
    crypto: { payload: null, points: [], error: null },
    stocks: { payload: null, points: [], error: null },
    etf1489: { payload: null, points: [], error: null },
  },
  charts: {},
};

const $ = (id) => document.getElementById(id);

function cssVar(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

function dayNumber(iso) {
  const [year, month, day] = iso.split("-").map(Number);
  return Date.UTC(year, month - 1, day) / 86_400_000;
}

function formatDate(iso) {
  const [year, month, day] = String(iso).split("-").map(Number);
  if (!year || !month || !day) return String(iso);
  return dateFmt.format(new Date(Date.UTC(year, month - 1, day)));
}

function formatUpdated(iso) {
  if (!iso) return "";
  const parsed = new Date(iso);
  if (Number.isNaN(parsed.getTime())) return "";
  return updatedFmt.format(parsed);
}

function formatMonth(iso) {
  const [year, month] = String(iso).split("-").map(Number);
  if (!year || !month) return String(iso);
  return monthFmt.format(new Date(Date.UTC(year, month - 1, 1)));
}

function formatValue(series, value) {
  if (series.format === "spread") return `${signedFmt.format(value)}%p`;
  if (series.format === "percent") return `${numberFmt.format(value)}%`;
  if (series.format === "premium") return `${signedFmt.format(value)}%`;
  if (series.format === "usd") return `$${numberFmt.format(value)}`;
  if (series.format === "jpy") return `${numberFmt.format(value)}엔`;
  if (series.format === "index") return numberFmt.format(value);
  if (series.format === "krw0") return `${krw0Fmt.format(value)}원`;
  return `${numberFmt.format(value)}원`;
}

function sourceLabel(group) {
  return SOURCE_LABELS[group.payload?.source] ?? "출처 미상";
}

function latestPair(group) {
  return {
    latest: group.points[group.points.length - 1] ?? null,
    previous: group.points[group.points.length - 2] ?? null,
  };
}

function latestPairFor(group, key) {
  const points = group.points;
  let latest = null;
  let previous = null;

  for (let index = points.length - 1; index >= 0; index -= 1) {
    if (!Number.isFinite(points[index][key])) continue;
    if (!latest) {
      latest = points[index];
    } else {
      previous = points[index];
      break;
    }
  }

  return { latest, previous };
}

function rangePoints(group, days = state.rangeDays) {
  const points = group?.points ?? [];
  if (points.length === 0) return [];
  const end = dayNumber(points[points.length - 1].date);
  const cutoff = end - days + 1;
  return points.filter((point) => dayNumber(point.date) >= cutoff);
}

function parseGroup(payload, keys) {
  return (Array.isArray(payload?.points) ? payload.points : [])
    .map((raw) => {
      const point = { date: String(raw?.date ?? "") };
      for (const key of keys) point[key] = Number(raw?.[key]);
      return point;
    })
    .filter(
      (point) =>
        /^\d{4}-\d{2}-\d{2}$/.test(point.date) &&
        keys.every(
          (key) => Number.isFinite(point[key]) && point[key] > 0,
        ),
    )
    .sort((a, b) => a.date.localeCompare(b.date));
}

function parseFx(payload) {
  return (Array.isArray(payload?.points) ? payload.points : [])
    .map((raw) => {
      const point = {
        date: String(raw?.date ?? ""),
        usdKrw: Number(raw?.usdKrw),
        jpyKrw100: Number(raw?.jpyKrw100),
      };
      const direct = Number(raw?.usdJpy);
      point.usdJpy =
        Number.isFinite(direct) && direct > 0
          ? direct
          : point.usdKrw > 0 && point.jpyKrw100 > 0
            ? (point.usdKrw * 100) / point.jpyKrw100
            : Number.NaN;
      return point;
    })
    .filter(
      (point) =>
        /^\d{4}-\d{2}-\d{2}$/.test(point.date) &&
        [point.usdKrw, point.jpyKrw100, point.usdJpy].every(
          (value) => Number.isFinite(value) && value > 0,
        ),
    )
    .sort((a, b) => a.date.localeCompare(b.date));
}

function parsePolicy(payload) {
  const keys = ["kr", "jp", "us_low", "us_high"];
  const numeric = (value) =>
    value === null || value === undefined || value === ""
      ? Number.NaN
      : Number(value);

  return (Array.isArray(payload?.points) ? payload.points : [])
    .map((raw) => {
      const point = { date: String(raw?.date ?? "") };
      for (const key of keys) {
        const value = numeric(raw?.[key]);
        if (Number.isFinite(value)) point[key] = value;
      }
      return point;
    })
    .filter(
      (point) =>
        /^\d{4}-\d{2}-\d{2}$/.test(point.date) &&
        (Number.isFinite(point.kr) ||
          Number.isFinite(point.jp) ||
          (Number.isFinite(point.us_low) &&
            Number.isFinite(point.us_high))),
    )
    .sort((a, b) => a.date.localeCompare(b.date));
}

function parsePce(payload) {
  const allSeries = [...PCE_SERIES, ...CPI_SERIES];
  const pceKeys = PCE_SERIES.map((item) => item.key);
  const cpiKeys = CPI_SERIES.map((item) => item.key);
  const keys = allSeries.map((item) => item.key);
  const numeric = (value) =>
    value === null || value === undefined || value === ""
      ? Number.NaN
      : Number(value);

  return (Array.isArray(payload?.points) ? payload.points : [])
    .map((raw) => {
      const point = { date: String(raw?.date ?? "") };
      for (const key of keys) point[key] = numeric(raw?.[key]);
      return point;
    })
    .filter(
      (point) =>
        /^\d{4}-\d{2}-\d{2}$/.test(point.date) &&
        (pceKeys.every((key) => Number.isFinite(point[key])) ||
          cpiKeys.every((key) => Number.isFinite(point[key]))),
    )
    .sort((a, b) => a.date.localeCompare(b.date));
}

function parseYields(payload) {
  const keys = YIELD_SERIES.map((series) => series.key);

  return (Array.isArray(payload?.points) ? payload.points : [])
    .map((raw) => {
      const point = { date: String(raw?.date ?? "") };
      for (const key of keys) {
        const value = Number(raw?.[key]);
        point[key] = Number.isFinite(value) && value > 0 ? value : Number.NaN;
      }
      point.spread10y2y =
        Number.isFinite(point.us10y) && Number.isFinite(point.us2y)
          ? Math.round((point.us10y - point.us2y) * 10000) / 10000
          : Number.NaN;
      return point;
    })
    .filter(
      (point) =>
        /^\d{4}-\d{2}-\d{2}$/.test(point.date) &&
        keys.some((key) => Number.isFinite(point[key])),
    )
    .sort((a, b) => a.date.localeCompare(b.date));
}

function parseCrypto(payload) {
  const keys = CRYPTO_SERIES.map((series) => series.key);

  return (Array.isArray(payload?.points) ? payload.points : [])
    .map((raw) => {
      const point = { date: String(raw?.date ?? "") };
      for (const key of keys) {
        const value = Number(raw?.[key]);
        point[key] = Number.isFinite(value) && value > 0 ? value : Number.NaN;
      }
      return point;
    })
    .filter(
      (point) =>
        /^\d{4}-\d{2}-\d{2}$/.test(point.date) &&
        keys.some((key) => Number.isFinite(point[key])),
    )
    .sort((a, b) => a.date.localeCompare(b.date));
}

function applyCryptoPremium() {
  const crypto = state.groups.crypto;
  const fx = state.groups.fx;
  if (crypto.points.length === 0 || fx.points.length === 0) return;

  const fxByDay = new Map();
  for (const point of fx.points) {
    if (Number.isFinite(point.usdKrw)) fxByDay.set(point.date, point.usdKrw);
  }

  const fxDates = [...fxByDay.keys()].sort();
  let index = -1;
  let rate = Number.NaN;

  for (const point of crypto.points) {
    while (index + 1 < fxDates.length && fxDates[index + 1] <= point.date) {
      index += 1;
      rate = fxByDay.get(fxDates[index]);
    }

    point.premium =
      Number.isFinite(rate) &&
      Number.isFinite(point.btc_krw) &&
      Number.isFinite(point.btc_usd)
        ? (point.btc_krw / (point.btc_usd * rate) - 1) * 100
        : Number.NaN;
  }
}

async function fetchPayload(file) {
  const response = await fetch(`data/${file}?t=${Date.now()}`, {
    cache: "no-store",
  });
  if (!response.ok) throw new Error(`${file}: HTTP ${response.status}`);
  return response.json();
}

async function load() {
  $("stamp").textContent = "불러오는 중…";

  const specs = [
    {
      name: "fx",
      file: "rates.json",
      keys: FX_SERIES.map((s) => s.key),
      parse: parseFx,
    },
    {
      name: "dollar",
      file: "dollar.json",
      keys: DOLLAR_SERIES.map((series) => series.key),
    },
    {
      name: "policy",
      file: "policy.json",
      keys: ["kr", "jp", "us_low", "us_high"],
      parse: parsePolicy,
    },
    {
      name: "pce",
      file: "pce.json",
      keys: [...PCE_SERIES, ...CPI_SERIES].map((series) => series.key),
      parse: parsePce,
    },
    {
      name: "yields",
      file: "yields.json",
      keys: YIELD_SERIES.map((s) => s.key),
      parse: parseYields,
    },
    {
      name: "futures",
      file: "futures.json",
      keys: FUTURES_SERIES.map((s) => s.key),
    },
    {
      name: "crypto",
      file: "crypto.json",
      keys: CRYPTO_SERIES.map((series) => series.key),
      parse: parseCrypto,
    },
    {
      name: "stocks",
      file: "stocks.json",
      keys: STOCK_SERIES.map((series) => series.key),
    },
    {
      name: "etf1489",
      file: "etf1489.json",
      keys: ETF1489_SERIES.map((series) => series.key),
    },
  ];

  const results = await Promise.allSettled(
    specs.map((spec) => fetchPayload(spec.file)),
  );

  const failed = [];
  results.forEach((result, index) => {
    const spec = specs[index];
    const group = state.groups[spec.name];

    if (result.status !== "fulfilled") {
      group.error = result.reason;
      failed.push(spec.name);
      return;
    }

    const points = spec.parse
      ? spec.parse(result.value)
      : parseGroup(result.value, spec.keys);
    if (points.length === 0) {
      group.error = new Error(`${spec.file}: no valid points`);
      failed.push(spec.name);
      return;
    }

    group.payload = result.value;
    group.points = points;
    group.error = null;
  });

  const ready = Object.values(state.groups).some(
    (group) => group.points.length > 0,
  );
  if (!ready) {
    showError("시장 데이터를 불러오지 못했어요. 잠시 후 다시 시도해 주세요.");
    return;
  }

  if (failed.length > 0) {
    const labels = {
      fx: "환율",
      dollar: "달러 인덱스",
      policy: "기준금리",
      pce: "미국 물가",
      yields: "미국 국채",
      futures: "원자재 선물",
      crypto: "비트코인",
      stocks: "VTI",
      etf1489: "닛케이225 고배당 ETF",
    };
    showError(
      `일부 데이터를 불러오지 못했어요: ${failed
        .map((name) => labels[name])
        .join(", ")}`,
    );
  } else {
    $("error").hidden = true;
  }

  applyCryptoPremium();
  renderAll();
}

function showError(message) {
  $("error-text").textContent = message;
  $("error").hidden = false;
}

function isStale(group) {
  if (group.points.length === 0) return false;
  const stamp = Date.parse(group.payload?.updatedAt);
  if (!Number.isFinite(stamp)) return true;
  return Date.now() - stamp > 96 * 3600 * 1000;
}

function setStale(name, group) {
  const badge = $(`${name}-stale`);
  if (badge) badge.hidden = !isStale(group);
}

function asOf(group) {
  if (group.points.length === 0) return "데이터 없음";
  const latest = group.points[group.points.length - 1];
  return `${sourceLabel(group)} · ${formatDate(latest.date)} 기준`;
}

function renderAll() {
  renderStamp();
  renderFx();
  renderDollar();
  renderPolicy();
  renderPce();
  renderYields();
  renderFutures();
  renderCrypto();
  renderStocks();
  renderEtf1489();
  renderAssetsAsOf();
  renderCharts();

  const fxLabel = sourceLabel(state.groups.fx);
  const dollarLabel = state.groups.dollar.points.length
    ? sourceLabel(state.groups.dollar)
    : "Yahoo Finance";
  const fxSources =
    dollarLabel === fxLabel
      ? `${fxLabel}(환율·달러 인덱스)`
      : `${fxLabel} · 달러 인덱스 ${dollarLabel}`;
  const futuresLabel = state.groups.futures.points.length
    ? sourceLabel(state.groups.futures)
    : "Sina Finance";
  const policyLabel = state.groups.policy.points.length
    ? sourceLabel(state.groups.policy)
    : "한국은행 ECOS · BIS · FRED";
  const pceLabel = state.groups.pce.points.length
    ? sourceLabel(state.groups.pce)
    : "FRED · BEA · BLS";
  const cryptoLabel = state.groups.crypto.points.length
    ? sourceLabel(state.groups.crypto)
    : "업비트 · Binance US";
  const stocksLabel = state.groups.stocks.points.length
    ? sourceLabel(state.groups.stocks)
    : "Yahoo Finance";
  const etf1489Label = state.groups.etf1489.points.length
    ? sourceLabel(state.groups.etf1489)
    : "KIS OpenAPI";
  $("source-text").textContent =
    `${fxSources} · ${policyLabel} · ${pceLabel} · 미국 재무부 · ` +
    `${futuresLabel} · 비트코인 ${cryptoLabel} · VTI ${stocksLabel} · ` +
    `1489 ${etf1489Label}`;
  $("source-note").hidden = state.groups.fx.payload?.source !== "frankfurter";
}

function renderStamp() {
  const stamps = Object.values(state.groups)
    .map((group) => group.payload?.updatedAt)
    .filter((value) => typeof value === "string");

  if (stamps.length === 0) {
    $("stamp").textContent = "업데이트 정보를 불러오지 못했어요";
    return;
  }

  const latest = stamps.sort()[stamps.length - 1];
  $("stamp").textContent = `업데이트 ${formatUpdated(latest)}`;
}

function setCardEmpty(card) {
  const rate = $(`${card}-rate`);
  rate.textContent = "—";
  rate.classList.add("placeholder");

  const delta = $(`${card}-delta`);
  delta.className = "delta flat";
  delta.textContent = "—";
  $(`${card}-meta`).textContent = "데이터 없음";
}

function renderDelta(
  card,
  latest,
  previous,
  series,
  mode,
  epsilon,
  options = {},
) {
  const period = options.period ?? "전일";
  const format = options.format ?? formatDate;
  const delta = $(`${card}-delta`);
  const meta = $(`${card}-meta`);
  delta.replaceChildren();

  if (!previous) {
    delta.className = "delta flat";
    delta.textContent = `${period} 데이터 없음`;
    meta.textContent = "비교할 이전 데이터가 없습니다";
    return;
  }

  const change = latest[series.key] - previous[series.key];
  const trend =
    Math.abs(change) < epsilon ? "flat" : change > 0 ? "up" : "down";
  const arrow = trend === "up" ? "▲" : trend === "down" ? "▼" : "–";
  delta.className = `delta ${trend}`;

  if (mode === "krw" || mode === "index") {
    delta.append(`${arrow} ${signedFmt.format(change)} `);
    const percent = (change / previous[series.key]) * 100;
    const pct = document.createElement("span");
    pct.className = "pct";
    pct.textContent = `(${signedFmt.format(percent)}%)`;
    delta.append(pct);
  } else if (mode === "percent") {
    delta.textContent = `${arrow} ${signedFmt.format(change)}%p`;
  } else if (mode === "jpy") {
    delta.append(`${arrow} ${numberFmt.format(Math.abs(change))}엔 `);
    const percent = (change / previous[series.key]) * 100;
    const pct = document.createElement("span");
    pct.className = "pct";
    pct.textContent = `(${signedFmt.format(percent)}%)`;
    delta.append(pct);
  } else {
    delta.append(`${arrow} $${numberFmt.format(Math.abs(change))} `);
    const percent = (change / previous[series.key]) * 100;
    const pct = document.createElement("span");
    pct.className = "pct";
    pct.textContent = `(${signedFmt.format(percent)}%)`;
    delta.append(pct);
  }

  meta.textContent = `${period}(${format(previous.date)}) 대비`;
}

function renderFx() {
  const group = state.groups.fx;
  const { latest, previous } = latestPair(group);

  for (const series of FX_SERIES) {
    if (!latest) {
      setCardEmpty(series.card);
      continue;
    }

    const rate = $(`${series.card}-rate`);
    rate.classList.remove("placeholder");
    rate.textContent = numberFmt.format(latest[series.key]);
    renderDelta(series.card, latest, previous, series, "krw", 0.005);
  }

  $("fx-asof").textContent = asOf(group);
  setStale("fx", group);
}

function renderDollar() {
  const group = state.groups.dollar;
  const { latest, previous } = latestPair(group);
  const series = DOLLAR_SERIES[0];

  if (!latest) {
    setCardEmpty(series.card);
  } else {
    const rate = $(`${series.card}-rate`);
    rate.classList.remove("placeholder");
    rate.textContent = numberFmt.format(latest[series.key]);
    renderDelta(series.card, latest, previous, series, "index", 0.005);
  }

  $("dollar-asof").textContent = asOf(group);
  setStale("dollar", group);
}

function renderYields() {
  const group = state.groups.yields;

  for (const series of [...YIELD_SERIES, SPREAD_SERIES]) {
    const { latest, previous } = latestPairFor(group, series.key);
    if (!latest) {
      setCardEmpty(series.card);
      continue;
    }

    const rate = $(`${series.card}-rate`);
    rate.classList.remove("placeholder");
    rate.textContent =
      series.format === "spread"
        ? signedFmt.format(latest[series.key])
        : numberFmt.format(latest[series.key]);
    renderDelta(series.card, latest, previous, series, "percent", 0.005);
  }

  $("yields-asof").textContent = asOf(group);
  setStale("yields", group);
}

function renderFutures() {
  const group = state.groups.futures;
  const { latest, previous } = latestPair(group);

  for (const series of FUTURES_SERIES) {
    if (!latest) {
      setCardEmpty(series.card);
      continue;
    }

    const rate = $(`${series.card}-rate`);
    rate.classList.remove("placeholder");
    rate.textContent = numberFmt.format(latest[series.key]);
    renderDelta(series.card, latest, previous, series, "usd", 0.005);
  }

  $("futures-asof").textContent = asOf(group);
  setStale("futures", group);
}

function renderCrypto() {
  const group = state.groups.crypto;

  for (const series of CRYPTO_SERIES) {
    const { latest, previous } = latestPairFor(group, series.key);
    if (!latest) {
      setCardEmpty(series.card);
      continue;
    }

    const rate = $(`${series.card}-rate`);
    rate.classList.remove("placeholder");
    rate.textContent =
      series.format === "krw0"
        ? krw0Fmt.format(latest[series.key])
        : numberFmt.format(latest[series.key]);
    renderDelta(
      series.card,
      latest,
      previous,
      series,
      series.format === "krw0" ? "krw" : "usd",
      0.005,
    );
  }

  const { latest, previous } = latestPairFor(group, "premium");
  if (!latest) {
    setCardEmpty(PREMIUM_SERIES.card);
  } else {
    const rate = $(`${PREMIUM_SERIES.card}-rate`);
    rate.classList.remove("placeholder");
    rate.textContent = signedFmt.format(latest.premium);
    renderDelta(
      PREMIUM_SERIES.card,
      latest,
      previous,
      PREMIUM_SERIES,
      "percent",
      0.005,
    );
  }

  setStale("crypto", group);
}

function renderStocks() {
  const group = state.groups.stocks;
  const series = STOCK_SERIES[0];
  const { latest, previous } = latestPairFor(group, series.key);

  if (!latest) {
    setCardEmpty(series.card);
  } else {
    const rate = $(`${series.card}-rate`);
    rate.classList.remove("placeholder");
    rate.textContent = numberFmt.format(latest[series.key]);
    renderDelta(series.card, latest, previous, series, "usd", 0.005);
  }

  setStale("stocks", group);
}

function renderEtf1489() {
  const group = state.groups.etf1489;
  const series = ETF1489_SERIES[0];
  const { latest, previous } = latestPairFor(group, series.key);

  if (!latest) {
    setCardEmpty(series.card);
  } else {
    const rate = $(`${series.card}-rate`);
    rate.classList.remove("placeholder");
    rate.textContent = numberFmt.format(latest[series.key]);
    renderDelta(series.card, latest, previous, series, "jpy", 0.005);
  }

  setStale("etf1489", group);
}

function renderAssetsAsOf() {
  const crypto = state.groups.crypto;
  const stocks = state.groups.stocks;
  const cryptoText = crypto.points.length
    ? asOf(crypto)
    : "비트코인 데이터 없음";
  const stocksText = stocks.points.length ? asOf(stocks) : "VTI 데이터 없음";
  const etf1489Text = state.groups.etf1489.points.length
    ? asOf(state.groups.etf1489)
    : "1489 데이터 없음";
  $("assets-asof").textContent = `${cryptoText} · ${stocksText} · ${etf1489Text}`;
}

function policyKeys(def) {
  return def.keys ?? [def.key];
}

function policyEvents(def) {
  const keys = policyKeys(def);
  return state.groups.policy.points.filter((point) =>
    keys.every((key) => Number.isFinite(point[key])),
  );
}

function policyValue(def, point) {
  if (def.key === "us") {
    return {
      text: `${numberFmt.format(point.us_low)}–${numberFmt.format(
        point.us_high,
      )}`,
      number: (point.us_low + point.us_high) / 2,
    };
  }

  return {
    text: numberFmt.format(point[def.key]),
    number: point[def.key],
  };
}

function renderPolicy() {
  const eventsByCountry = new Map();
  let latestDate = "";

  for (const def of POLICY_SERIES) {
    const events = policyEvents(def);
    eventsByCountry.set(def, events);
    if (events.length > 0) {
      const date = events[events.length - 1].date;
      if (!latestDate || date > latestDate) latestDate = date;
    }
  }

  for (const def of POLICY_SERIES) {
    const events = eventsByCountry.get(def) ?? [];
    if (events.length === 0) {
      setCardEmpty(def.card);
      continue;
    }

    const latest = events[events.length - 1];
    const previous = events.length > 1 ? events[events.length - 2] : null;
    const current = policyValue(def, latest);
    const rate = $(`${def.card}-rate`);
    rate.classList.remove("placeholder");
    rate.textContent = current.text;

    const delta = $(`${def.card}-delta`);
    const meta = $(`${def.card}-meta`);

    if (!previous) {
      delta.className = "delta flat";
      delta.textContent = "첫 기록";
      meta.textContent = `${formatDate(latest.date)} 시행 · ${def.source}`;
      continue;
    }

    const before = policyValue(def, previous);
    const change = current.number - before.number;
    const trend =
      Math.abs(change) < 0.001 ? "flat" : change > 0 ? "up" : "down";
    const arrow = trend === "up" ? "▲" : trend === "down" ? "▼" : "–";
    delta.className = `delta ${trend}`;
    delta.textContent = `${arrow} ${signedFmt.format(change)}%p`;
    meta.textContent = `${formatDate(latest.date)} 시행 · ${def.source}`;
  }

  $("policy-asof").textContent = latestDate
    ? `${formatDate(latestDate)} 기준 · ECOS · BIS · FRED`
    : "데이터 없음";
  setStale("policy", state.groups.policy);
  renderPolicyHistory(eventsByCountry, latestDate);
}

function pceAsOf(group) {
  if (group.points.length === 0) return "데이터 없음";
  const latest = group.points[group.points.length - 1];
  return `${sourceLabel(group)} · ${formatMonth(latest.date)} 기준`;
}

function renderPce() {
  const group = state.groups.pce;

  for (const series of [...PCE_SERIES, ...CPI_SERIES]) {
    const { latest, previous } = latestPairFor(group, series.key);

    if (!latest) {
      setCardEmpty(series.card);
      continue;
    }

    const rate = $(`${series.card}-rate`);
    rate.classList.remove("placeholder");
    rate.textContent = numberFmt.format(latest[series.key]);
    renderDelta(series.card, latest, previous, series, "percent", 0.005, {
      period: "전월",
      format: formatMonth,
    });
  }

  $("pce-asof").textContent = pceAsOf(group);
  setStale("pce", group);
}

function renderPolicyHistory(eventsByCountry, latestDate) {
  const body = $("policy-history");
  const wrap = $("policy-table-wrap");
  const empty = $("policy-empty");
  body.replaceChildren();

  if (!latestDate) {
    wrap.hidden = true;
    empty.hidden = false;
    return;
  }

  const cutoff = dayNumber(latestDate) - 1095;
  const rows = [];

  for (const def of POLICY_SERIES) {
    const events = eventsByCountry.get(def) ?? [];
    for (let index = 1; index < events.length; index += 1) {
      const current = events[index];
      if (dayNumber(current.date) < cutoff) continue;

      const previous = events[index - 1];
      const before = policyValue(def, previous);
      const after = policyValue(def, current);
      rows.push({
        date: current.date,
        def,
        before: before.text,
        after: after.text,
        change: after.number - before.number,
      });
    }
  }

  rows.sort(
    (a, b) =>
      b.date.localeCompare(a.date) ||
      POLICY_SERIES.indexOf(a.def) - POLICY_SERIES.indexOf(b.def),
  );

  if (rows.length === 0) {
    wrap.hidden = true;
    empty.hidden = false;
    return;
  }

  wrap.hidden = false;
  empty.hidden = true;

  for (const row of rows) {
    const tr = document.createElement("tr");

    const country = document.createElement("td");
    const label = document.createElement("span");
    label.className = "policy-country";
    const dot = document.createElement("i");
    dot.className = `dot ${row.def.dot}`;
    dot.setAttribute("aria-hidden", "true");
    label.append(dot, document.createTextNode(row.def.label));
    country.append(label);

    const date = document.createElement("td");
    date.textContent = formatDate(row.date);

    const before = document.createElement("td");
    before.textContent = `${row.before}%`;

    const after = document.createElement("td");
    after.textContent = `${row.after}%`;

    const change = document.createElement("td");
    const trend =
      Math.abs(row.change) < 0.001
        ? "flat"
        : row.change > 0
          ? "up"
          : "down";
    const arrow = trend === "up" ? "▲" : trend === "down" ? "▼" : "–";
    change.className = `policy-change ${trend}`;
    change.textContent = `${arrow} ${signedFmt.format(row.change)}%p`;

    tr.append(country, date, before, after, change);
    body.append(tr);
  }
}

function renderCharts() {
  $("range-label").textContent =
    RANGE_LABELS[state.rangeDays] ?? `최근 ${state.rangeDays}일`;
  $("pce-range-label").textContent =
    PCE_RANGE_LABELS[state.pceRangeDays] ??
    `최근 ${state.pceRangeDays}일`;

  for (const chart of CHARTS) {
    const days =
      chart.range === "pce" ? state.pceRangeDays : state.rangeDays;
    renderChart(chart, rangePoints(state.groups[chart.group], days));
  }

  renderAxis("fx", state.groups.fx, state.rangeDays);
  renderAxis("dollar", state.groups.dollar, state.rangeDays);
  renderAxis("pce", state.groups.pce, state.pceRangeDays);
  renderAxis("yields", state.groups.yields, state.rangeDays);
  renderAxis("futures", state.groups.futures, state.rangeDays);
  renderAxis("crypto", state.groups.crypto, state.rangeDays);
  renderAxis("stocks", state.groups.stocks, state.rangeDays);
  renderAxis("etf1489", state.groups.etf1489, state.rangeDays);
}

function renderAxis(prefix, group, days = state.rangeDays) {
  const points = rangePoints(group, days);
  const start = $(`axis-${prefix}-start`);
  const mid = $(`axis-${prefix}-mid`);
  const end = $(`axis-${prefix}-end`);
  if (!start || !mid || !end) return;

  const format = prefix === "pce" ? formatMonth : formatDate;
  start.textContent = points.length ? format(points[0].date) : "—";
  end.textContent = points.length
    ? format(points[points.length - 1].date)
    : "—";

  if (points.length < 3) {
    mid.hidden = true;
    mid.textContent = "—";
    return;
  }

  const first = dayNumber(points[0].date);
  const last = dayNumber(points[points.length - 1].date);
  const target = (first + last) / 2;
  let nearest = points[0];
  for (const point of points) {
    if (
      Math.abs(dayNumber(point.date) - target) <
      Math.abs(dayNumber(nearest.date) - target)
    ) {
      nearest = point;
    }
  }

  mid.hidden = false;
  mid.textContent = format(nearest.date);
}

function renderChart(chart, points) {
  const svg = $(`chart-${chart.id}`);
  const tooltip = $(`tooltip-${chart.id}`);
  const empty = $(`empty-${chart.id}`);
  const legend = chart.legend ? $(chart.legend) : null;
  const range = $(`range-${chart.id}`);

  tooltip.hidden = true;

  const series = chart.series.filter((item) =>
    points.some((point) => Number.isFinite(point[item.key])),
  );

  if (points.length < 2 || series.length === 0) {
    svg.innerHTML = "";
    svg.toggleAttribute("hidden", true);
    empty.hidden = false;
    if (legend) legend.textContent = "—";
    if (range) range.textContent = "—";
    for (const item of chart.series) {
      const node = $(`rng-${chart.id}-${item.key}`);
      if (node) node.textContent = "—";
    }
    state.charts[chart.id] = null;
    return;
  }

  svg.toggleAttribute("hidden", false);
  empty.hidden = true;

  let rawMin = Infinity;
  let rawMax = -Infinity;
  for (const point of points) {
    for (const item of series) {
      const value = point[item.key];
      if (Number.isFinite(value)) {
        rawMin = Math.min(rawMin, value);
        rawMax = Math.max(rawMax, value);
      }
    }
  }

  if (chart.baseline && Number.isFinite(chart.baseline.value)) {
    rawMin = Math.min(rawMin, chart.baseline.value);
    rawMax = Math.max(rawMax, chart.baseline.value);
  }

  if (chart.zero) {
    rawMin = Math.min(rawMin, 0);
    rawMax = Math.max(rawMax, 0);
  }

  const spread = rawMax - rawMin;
  const padding = spread > 0 ? spread * 0.16 : Math.max(rawMax * 0.005, 0.01);
  const min = rawMin - padding;
  const max = rawMax + padding;

  const extents = new Map(
    series.map((item) => [item.key, extentOf(points, item.key)]),
  );

  const startDay = dayNumber(points[0].date);
  const endDay = dayNumber(points[points.length - 1].date);
  const span = Math.max(1, endDay - startDay);
  const xAtDate = (iso) =>
    PAD.left + ((dayNumber(iso) - startDay) / span) * PLOT_W;
  const yAt = (value) =>
    PAD.top + ((max - value) / (max - min || 1)) * PLOT_H;

  const gridColor = cssVar("--chart-grid");
  const panelColor = cssVar("--panel");
  const faintColor = cssVar("--faint");
  const baseline = PAD.top + PLOT_H;

  const paths = series.map((item) => {
    const segments = points.filter((point) =>
      Number.isFinite(point[item.key]),
    );
    const path = segments
      .map((point, index) => {
        const command = index === 0 ? "M" : "L";
        return `${command}${xAtDate(point.date).toFixed(1)},${yAt(
          point[item.key],
        ).toFixed(1)}`;
      })
      .join(" ");
    return { item, segments, path };
  });

  let markup = "";
  if (chart.area) {
    markup += `<defs>
      <linearGradient id="fill-${chart.id}" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="${cssVar(
          series[0].cssVar,
        )}" stop-opacity="0.20" />
        <stop offset="100%" stop-color="${cssVar(
          series[0].cssVar,
        )}" stop-opacity="0" />
      </linearGradient>
    </defs>`;
  }

  for (let step = 1; step <= 2; step += 1) {
    const y = PAD.top + (PLOT_H / 3) * step;
    markup += `<line x1="${PAD.left}" y1="${y.toFixed(
      1,
    )}" x2="${W - PAD.right}" y2="${y.toFixed(
      1,
    )}" stroke="${gridColor}" stroke-width="1" stroke-dasharray="3 6" />`;
  }

  if (chart.area) {
    const first = paths[0];
    const areaPath = `${first.path} L${xAtDate(
      first.segments[first.segments.length - 1].date,
    ).toFixed(1)},${baseline} L${xAtDate(first.segments[0].date).toFixed(
      1,
    )},${baseline} Z`;
    markup += `<path d="${areaPath}" fill="url(#fill-${chart.id})" />`;
  }

  const reference = chart.baseline;
  if (reference && Number.isFinite(reference.value)) {
    const referenceY = yAt(reference.value);
    markup += `<line x1="${PAD.left}" y1="${referenceY.toFixed(
      1,
    )}" x2="${W - PAD.right}" y2="${referenceY.toFixed(
      1,
    )}" stroke="${faintColor}" stroke-width="1" stroke-dasharray="4 4" opacity="0.85" />`;
    markup += `<text x="${W - PAD.right}" y="${(referenceY - 4).toFixed(
      1,
    )}" text-anchor="end" fill="${faintColor}" font-size="10">${
      reference.label
    }</text>`;
  }

  if (chart.zero) {
    const zeroY = yAt(0);
    markup += `<line x1="${PAD.left}" y1="${zeroY.toFixed(
      1,
    )}" x2="${W - PAD.right}" y2="${zeroY.toFixed(
      1,
    )}" stroke="${faintColor}" stroke-width="1" stroke-dasharray="4 4" opacity="0.85" />`;
    markup += `<text x="${W - PAD.right}" y="${(zeroY - 4).toFixed(
      1,
    )}" text-anchor="end" fill="${faintColor}" font-size="10">0</text>`;
  }

  for (const path of paths) {
    const color = cssVar(path.item.cssVar);
    const last = path.segments[path.segments.length - 1];
    markup += `<path d="${path.path}" fill="none" stroke="${color}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" />`;
    markup += `<circle cx="${xAtDate(last.date).toFixed(
      1,
    )}" cy="${yAt(last[path.item.key]).toFixed(
      1,
    )}" r="4" fill="${color}" stroke="${panelColor}" stroke-width="2" />`;
  }

  markup += `<line id="hover-line-${chart.id}" x1="0" y1="${
    PAD.top
  }" x2="0" y2="${baseline}" stroke="${faintColor}" stroke-width="1" stroke-dasharray="3 4" opacity="0" />`;

  const hoverDots = {};
  for (const item of series) {
    const id = `hover-dot-${chart.id}-${item.key}`;
    markup += `<circle id="${id}" cx="0" cy="0" r="5" fill="${cssVar(
      item.cssVar,
    )}" stroke="${panelColor}" stroke-width="2" opacity="0" />`;
    hoverDots[item.key] = id;
  }

  svg.innerHTML = markup;

  if (legend) {
    const latest = [...points]
      .reverse()
      .find((point) => Number.isFinite(point[series[0].key]));
    legend.textContent = latest
      ? formatValue(series[0], latest[series[0].key])
      : "—";
  }

  for (const item of chart.series) {
    const node = $(`rng-${chart.id}-${item.key}`);
    if (!node) continue;
    const extent = extents.get(item.key);
    node.textContent = extent
      ? formatExtent(item, extent.min, extent.max)
      : "—";
  }

  if (range) {
    const extent = extents.get(series[0].key);
    range.textContent =
      series.length === 1 && extent
        ? `범위 ${formatExtent(series[0], extent.min, extent.max)}`
        : "—";
  }

  state.charts[chart.id] = {
    chart,
    points,
    series,
    startDay,
    span,
    xAtDate,
    yAt,
    hoverLine: svg.querySelector(`#hover-line-${chart.id}`),
    hoverDots: Object.fromEntries(
      Object.entries(hoverDots).map(([key, id]) => [
        key,
        svg.querySelector(`#${id}`),
      ]),
    ),
  };
}

function extentOf(points, key) {
  let min = Infinity;
  let max = -Infinity;
  for (const point of points) {
    const value = point[key];
    if (!Number.isFinite(value)) continue;
    if (value < min) min = value;
    if (value > max) max = value;
  }
  return Number.isFinite(min) ? { min, max } : null;
}

function formatExtent(item, min, max) {
  if (item.format === "spread") {
    return `${signedFmt.format(min)} – ${signedFmt.format(max)}%p`;
  }
  if (item.format === "percent") {
    return `${numberFmt.format(min)} – ${numberFmt.format(max)}%`;
  }
  if (item.format === "premium") {
    return `${signedFmt.format(min)} – ${signedFmt.format(max)}%`;
  }
  if (item.format === "usd") {
    return `$${numberFmt.format(min)} – $${numberFmt.format(max)}`;
  }
  if (item.format === "jpy") {
    return `${numberFmt.format(min)} – ${numberFmt.format(max)}엔`;
  }
  if (item.format === "index") {
    return `${numberFmt.format(min)} – ${numberFmt.format(max)}`;
  }
  if (item.format === "krw0") {
    return `${krw0Fmt.format(min)} – ${krw0Fmt.format(max)}원`;
  }
  return `${numberFmt.format(min)} – ${numberFmt.format(max)}원`;
}

function nearestIndex(points, target) {
  let best = 0;
  let bestDiff = Infinity;
  for (let index = 0; index < points.length; index += 1) {
    const diff = Math.abs(dayNumber(points[index].date) - target);
    if (diff < bestDiff) {
      best = index;
      bestDiff = diff;
    }
  }
  return best;
}

function updateHover(id, event) {
  const chart = state.charts[id];
  if (!chart) return;

  const svg = $(`chart-${id}`);
  const rect = svg.getBoundingClientRect();
  if (rect.width === 0) return;

  const ratio = (event.clientX - rect.left) / rect.width;
  const x = ratio * W;
  const target = chart.startDay + ((x - PAD.left) / PLOT_W) * chart.span;
  const point = chart.points[nearestIndex(chart.points, target)];
  const px = chart.xAtDate(point.date);

  chart.hoverLine.setAttribute("x1", px.toFixed(1));
  chart.hoverLine.setAttribute("x2", px.toFixed(1));
  chart.hoverLine.setAttribute("opacity", "0.7");

  for (const item of chart.series) {
    const dot = chart.hoverDots[item.key];
    const value = point[item.key];
    if (Number.isFinite(value)) {
      dot.setAttribute("cx", px.toFixed(1));
      dot.setAttribute("cy", chart.yAt(value).toFixed(1));
      dot.setAttribute("opacity", "1");
    } else {
      dot.setAttribute("opacity", "0");
    }
  }

  const tooltip = $(`tooltip-${id}`);
  tooltip.replaceChildren();

  const dateNode = document.createElement("span");
  dateNode.className = "tt-date";
  dateNode.textContent =
    chart.chart.range === "pce" ? formatMonth(point.date) : formatDate(point.date);
  tooltip.append(dateNode);

  for (const item of chart.series) {
    const row = document.createElement("span");
    row.className = "tt-row";

    const label = document.createElement("span");
    label.className = "tt-label";

    const dot = document.createElement("i");
    dot.className = "tt-dot";
    dot.style.background = cssVar(item.cssVar);
    label.append(dot, document.createTextNode(item.label));

    const value = document.createElement("span");
    value.textContent = Number.isFinite(point[item.key])
      ? formatValue(item, point[item.key])
      : "—";

    row.append(label, value);
    tooltip.append(row);
  }

  tooltip.hidden = false;
  const percent = (px / W) * 100;
  tooltip.style.left = `${Math.min(87, Math.max(13, percent))}%`;
}

function hideHover(id) {
  const chart = state.charts[id];
  if (!chart) return;

  $(`tooltip-${id}`).hidden = true;
  chart.hoverLine.setAttribute("opacity", "0");
  for (const item of chart.series) {
    chart.hoverDots[item.key].setAttribute("opacity", "0");
  }
}

function bindEvents() {
  $("retry").addEventListener("click", load);

  document.querySelectorAll("[data-range]").forEach((button) => {
    button.addEventListener("click", () => {
      state.rangeDays = Number(button.dataset.range);
      document
        .querySelectorAll("[data-range]")
        .forEach((node) =>
          node.classList.toggle("active", node === button),
        );
      for (const chart of CHARTS) hideHover(chart.id);
      renderCharts();
    });
  });

  document.querySelectorAll("[data-pce-range]").forEach((button) => {
    button.addEventListener("click", () => {
      state.pceRangeDays = Number(button.dataset.pceRange);
      document
        .querySelectorAll("[data-pce-range]")
        .forEach((node) =>
          node.classList.toggle("active", node === button),
        );
      hideHover("pce");
      renderCharts();
    });
  });

  for (const chart of CHARTS) {
    const svg = $(`chart-${chart.id}`);

    svg.addEventListener("pointermove", (event) =>
      updateHover(chart.id, event),
    );
    svg.addEventListener("pointerdown", (event) =>
      updateHover(chart.id, event),
    );
    svg.addEventListener("pointerleave", () => hideHover(chart.id));
    svg.addEventListener("pointerup", (event) => {
      if (event.pointerType !== "mouse") hideHover(chart.id);
    });
    svg.addEventListener("pointercancel", () => hideHover(chart.id));
  }
}

bindEvents();
load();
