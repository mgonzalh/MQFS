const endpoints = {
  state: "/v1/securities/mbrx/state",
  warrants: "/v1/securities/mbrx/warrants",
  capital: "/v1/securities/mbrx/capital-structure",
  treasury: "/v1/securities/mbrx/treasury-funding",
  forecastPackage: "/v1/securities/mbrx/forecast-package",
  predictiveReadiness: "/v1/securities/mbrx/predictive-readiness",
  marketHistory: "/v1/securities/mbrx/market-history",
  marketFeatures: "/v1/securities/mbrx/market-features",
  marketLabels: "/v1/securities/mbrx/market-labels",
  trainingDataset: "/v1/securities/mbrx/training-dataset",
  trainingSplit: "/v1/securities/mbrx/training-split",
  baselineEvaluation: "/v1/securities/mbrx/baseline-evaluation",
  trainedModel: "/v1/securities/mbrx/trained-model",
  walkForwardEvaluation: "/v1/securities/mbrx/walk-forward-evaluation",
  modelComparison: "/v1/securities/mbrx/model-comparison",
  modelResearch: "/v1/securities/mbrx/model-research",
  signalEngine: "/v1/securities/mbrx/signal-engine?lookback_sessions=10",
  predictionOutlook: "/v1/securities/mbrx/prediction-outlook?lookback_sessions=10",
  facts: "/v1/securities/mbrx/filings/facts",
  signals: "/v1/securities/mbrx/filings/signals",
};

const labels = {
  observed: "observado",
  inferred: "inferido",
  missing: "faltante",
  simulated: "simulado",
};

const requirementStatusLabels = {
  ready: "listo",
  partial: "parcial",
  missing: "faltante",
  completed: "completado",
  in_progress: "en curso",
  pending: "pendiente",
};

const factTypeLabels = {
  warrant_exercise_price: "Precio de ejercicio de warrants",
  warrant_share_registration: "Acciones registradas ligadas a warrants",
  warrants_exercised_shares: "Acciones derivadas de warrants ejercidos",
  warrants_exercised_gross_proceeds: "Ingresos brutos por ejercicio de warrants",
  common_stock_outstanding: "Acciones ordinarias en circulación",
  atm_capacity_prior: "Capacidad ATM previa",
  atm_capacity_max_gross_sales: "Capacidad máxima ATM",
  atm_gross_proceeds_q1_2026: "ATM usado en 1T 2026 (gross)",
  atm_shares_sold_q1_2026: "Acciones ATM vendidas en 1T 2026",
  atm_shares_sold_may_2026: "Acciones ATM vendidas en mayo de 2026",
  atm_net_proceeds_may_2026: "ATM en mayo de 2026 (net)",
  atm_lowest_sale_price_may_2026: "Precio mínimo ATM en mayo de 2026",
  cash_and_cash_equivalents: "Caja y equivalentes de caja",
  net_cash_used_in_operating_activities: "Caja neta usada en operaciones",
};

const topicLabels = {
  warrants: "warrants",
  capital_raising: "captación de capital",
  dilution: "dilución",
  atm: "ATM",
  common_stock: "acciones ordinarias",
  exercise_price: "precio de ejercicio",
  offering: "oferta",
  warrant: "warrant",
};

const biasLabels = {
  upside: "alcista",
  downside: "bajista",
  neutral: "neutral",
};

const confidenceLabels = {
  low: "baja",
  medium: "media",
  high: "alta",
};

const scenarioPresets = [
  {
    id: "base",
    title: "Base",
    atm: 0,
    warrants: 0,
    note: "Mantiene la foto actual sin financiación adicional.",
  },
  {
    id: "puente_atm",
    title: "Puente ATM",
    atm: 40,
    warrants: 0,
    note: "Asume uso parcial de la capacidad ATM observada.",
  },
  {
    id: "alivio_mixto",
    title: "Alivio mixto",
    atm: 60,
    warrants: 35,
    note: "Combina ATM y monetización parcial de warrants.",
  },
];

const executiveToneMap = {
  high: "alto",
  medium: "medio",
  low: "bajo",
};

const statusValueLabels = {
  elevated_warrant_overhang: "overhang elevado de warrants",
  moderate_or_unknown: "moderado o indeterminado",
  warrant_state_available: "estado de warrants disponible",
  presion_de_financiacion_abierta_pero_cuantificacion_incompleta: "presión de financiación abierta pero cuantificación incompleta",
  presion_de_financiacion_alta: "presión de financiación alta",
};

const signalNarratives = {
  atm_capacity_max_gross_sales: (fact) =>
    `La capacidad máxima del programa ATM aparece en ${formatNumber(fact.numeric_value)} millones de USD.`,
  atm_gross_proceeds_q1_2026: (fact) =>
    `Durante el primer trimestre de 2026 se observaron aproximadamente ${formatNumber(fact.numeric_value)} miles de USD brutos vendidos vía ATM.`,
  atm_net_proceeds_may_2026: (fact) =>
    `Durante mayo de 2026 se observaron aproximadamente ${formatNumber(fact.numeric_value)} millones de USD netos captados vía ATM.`,
  atm_lowest_sale_price_may_2026: (fact) =>
    `El precio mínimo observado en las ventas ATM de mayo de 2026 fue de ${formatNumber(fact.numeric_value)} USD por acción.`,
  atm_capacity_prior: (fact) =>
    `La capacidad previa del programa ATM era de ${formatNumber(fact.numeric_value)} millones de USD.`,
  warrant_exercise_price: (fact) =>
    `Se documenta un precio de ejercicio de ${formatNumber(fact.numeric_value)} USD por acción para warrants relevantes.`,
  warrant_share_registration: (fact) =>
    `Se registran ${formatNumber(fact.numeric_value)} acciones vinculadas al ejercicio de ciertos warrants.`,
  warrants_exercised_shares: (fact) =>
    `Se informa el ejercicio de warrants sobre ${formatNumber(fact.numeric_value)} acciones.`,
  warrants_exercised_gross_proceeds: (fact) =>
    `Los ejercicios reportados generaron aproximadamente ${formatNumber(fact.numeric_value)} millones de USD brutos.`,
  common_stock_outstanding: (fact) =>
    `La compañía reporta ${formatNumber(fact.numeric_value)} acciones ordinarias en circulación.`,
  cash_and_cash_equivalents: (fact) =>
    `La compañía reporta ${formatNumber(fact.numeric_value)} miles de USD en caja y equivalentes de caja.`,
  net_cash_used_in_operating_activities: (fact) =>
    `La caja neta usada en operaciones para el trimestre asciende a ${formatNumber(fact.numeric_value)} miles de USD.`,
};

const factImpactNarratives = {
  warrant_exercise_price: (fact) =>
    `Este precio de ejercicio marca el nivel al que ciertos warrants pueden transformarse en caja potencial para la compañía y en nuevas acciones para los accionistas existentes.`,
  warrant_share_registration: (fact) =>
    `Este registro define el tamaño visible del bloque de warrants que estamos siguiendo y es una pieza central para medir el overhang.`,
  warrants_exercised_shares: (fact) =>
    `Este dato confirma que parte de la monetización ya no es hipotética: hubo ejercicio real y, por tanto, emisión efectiva de acciones.`,
  warrants_exercised_gross_proceeds: (fact) =>
    `Este importe aporta evidencia de alivio de liquidez, aunque por sí solo no elimina la presión de financiación del caso.`,
  common_stock_outstanding: (fact) =>
    `Este número sirve de denominador para medir dilución potencial y tamaño relativo del overhang de warrants.`,
  atm_capacity_prior: () =>
    `Este punto de partida permite comparar cómo ha cambiado la capacidad de financiación por ATM frente al estado previo.`,
  atm_capacity_max_gross_sales: () =>
    `Este dato mantiene abierta una vía de financiación adicional, pero también introduce riesgo potencial de dilución si se usa de forma material.`,
  atm_gross_proceeds_q1_2026: () =>
    `Este dato ayuda a medir qué parte del ATM ya se ha empezado a consumir, en vez de mirar solo el techo autorizado.`,
  atm_net_proceeds_may_2026: () =>
    `Este dato permite aproximar cuánto ATM se consumió adicionalmente en mayo de 2026 y, por diferencia, cuánto podría quedar.`,
  atm_lowest_sale_price_may_2026: () =>
    `Este precio mínimo ayuda a contextualizar la dilución y además explica el reset del strike de ciertos warrants.`,
  cash_and_cash_equivalents: () =>
    `Esta cifra es la base de la lectura de liquidez y runway que aparece en el semáforo ejecutivo.`,
  net_cash_used_in_operating_activities: () =>
    `Este consumo operativo es la referencia usada para estimar la velocidad a la que la caja actual podría agotarse.`,
};

const formatDateEs = (value) => {
  if (!value) return "—";
  const [year, month, day] = String(value).split("-");
  const months = {
    "01": "ene",
    "02": "feb",
    "03": "mar",
    "04": "abr",
    "05": "may",
    "06": "jun",
    "07": "jul",
    "08": "ago",
    "09": "sep",
    "10": "oct",
    "11": "nov",
    "12": "dic",
  };
  return `${day} ${months[month] ?? month} ${year}`;
};

const formatNumber = (value) => {
  if (value == null) return "—";
  if (typeof value === "number") {
    return value.toLocaleString(undefined, { maximumFractionDigits: value < 10 ? 4 : 2 });
  }
  return String(value);
};

const formatCompact = (value, digits = 1) => {
  if (value == null || typeof value !== "number") return "—";
  return new Intl.NumberFormat(undefined, {
    notation: "compact",
    maximumFractionDigits: digits,
  }).format(value);
};

const formatMonths = (value) => {
  if (value == null || typeof value !== "number") return "—";
  return `${value.toFixed(1)} meses`;
};

const formatPctNumber = (value) => {
  if (value == null || typeof value !== "number") return "—";
  return `${value.toFixed(1)}%`;
};

const formatThousandsUsdAsMillions = (value, suffix = "M USD") => {
  if (value == null || typeof value !== "number") return "—";
  return `${(value / 1000).toFixed(1)}${suffix.startsWith("/") ? "" : " "}${suffix}`;
};

const pct = (value) => {
  if (value == null || typeof value !== "number") return "—";
  return `${(value * 100).toFixed(1)}%`;
};

const clamp = (value, min, max) => Math.max(min, Math.min(max, value));

const badge = (status) => `<span class="badge ${status}">${labels[status] ?? status}</span>`;
const humanize = (value, map) => map[value] ?? value;
const isOk = (obj) => obj && !obj._error;

const unitText = (unit) => {
  const map = {
    "USD/share": "USD por acción",
    "USD_millions": "millones USD",
    "USD_thousands": "miles USD",
    shares: "acciones",
  };
  return map[unit] ?? unit ?? "";
};

const factNarrative = (fact) => {
  const builder = signalNarratives[fact.fact_type];
  if (builder) return builder(fact);
  return `${humanize(fact.fact_type, factTypeLabels)}: ${formatNumber(fact.numeric_value ?? fact.value_text)} ${unitText(fact.unit)}`;
};

const factImpact = (fact) => {
  const builder = factImpactNarratives[fact.fact_type];
  return builder ? builder(fact) : "Este hecho añade evidencia estructurada al caso, aunque su impacto todavía requiere más contexto analítico.";
};

const scoreSignalRules = (baseScore, rules, min = 0.05, max = 0.95) => {
  const total = rules.reduce((sum, rule) => sum + (rule.active ? rule.weight : 0), baseScore);
  return clamp(total, min, max);
};

const buildWarrantExecutionSignal = ({ warrants, capital, latestBar, latestFeature, latestTrainingRow }) => {
  const strike = warrants?.warrant_exercise_price?.value;
  const close = latestBar?.close ?? latestFeature?.close;
  const relVol = latestFeature?.relative_volume_20d;
  const overhang = capital?.warrant_overhang_ratio?.value;
  const daysSinceWarrantSignal = latestTrainingRow?.days_since_last_warrant_signal;
  const latestSignalIsWarrant = latestTrainingRow?.latest_signal_is_warrant;
  const latestSignalIsCapitalRaise = latestTrainingRow?.latest_signal_is_capital_raising;
  const postSignalReturn = latestTrainingRow?.post_signal_return_pct;

  if (
    typeof strike !== "number" ||
    typeof close !== "number" ||
    typeof overhang !== "number"
  ) {
    return {
      probability: null,
      label: "no estructurada",
      summary: "Falta estructura suficiente para estimar una probabilidad de ejecución de warrants en curso.",
      ingredients: [],
    };
  }

  const distanceToStrikePct = (close - strike) / strike;
  const rules = [
    { active: distanceToStrikePct >= 0.1, weight: 0.28, text: "precio claramente por encima del strike" },
    { active: distanceToStrikePct >= 0.03 && distanceToStrikePct < 0.1, weight: 0.18, text: "precio moderadamente por encima del strike" },
    { active: Math.abs(distanceToStrikePct) <= 0.03, weight: 0.06, text: "precio pegado al strike" },
    { active: distanceToStrikePct < -0.03 && distanceToStrikePct >= -0.1, weight: -0.08, text: "precio algo por debajo del strike" },
    { active: distanceToStrikePct < -0.1, weight: -0.16, text: "precio claramente por debajo del strike" },
    { active: typeof relVol === "number" && relVol >= 1.8, weight: 0.14, text: "volumen alto confirmando interés" },
    { active: typeof relVol === "number" && relVol >= 1.3 && relVol < 1.8, weight: 0.08, text: "volumen algo superior a lo normal" },
    { active: typeof relVol === "number" && relVol < 0.9, weight: -0.04, text: "volumen débil" },
    { active: typeof daysSinceWarrantSignal === "number" && daysSinceWarrantSignal <= 7, weight: 0.1, text: "señal de warrants muy reciente" },
    { active: typeof daysSinceWarrantSignal === "number" && daysSinceWarrantSignal > 7 && daysSinceWarrantSignal <= 14, weight: 0.05, text: "señal de warrants reciente" },
    { active: overhang >= 0.75, weight: 0.12, text: "overhang muy alto" },
    { active: overhang >= 0.5 && overhang < 0.75, weight: 0.08, text: "overhang alto" },
    { active: overhang >= 0.25 && overhang < 0.5, weight: 0.04, text: "overhang relevante" },
    { active: latestSignalIsWarrant === true, weight: 0.06, text: "el último evento estructurado también apunta a warrants" },
    { active: latestSignalIsCapitalRaise === true, weight: -0.04, text: "el último evento estructurado empuja más a capital raising" },
    { active: typeof postSignalReturn === "number" && postSignalReturn > 5, weight: 0.04, text: "la reacción post-filing acompaña" },
    { active: typeof postSignalReturn === "number" && postSignalReturn < -8, weight: -0.03, text: "la reacción post-filing no confirma" },
  ];

  const probability = scoreSignalRules(0.12, rules, 0.05, 0.9);

  const label =
    probability >= 0.65 ? "alta" :
    probability >= 0.45 ? "media" :
    "baja";

  const ingredients = [
    `cierre ${close.toFixed(2)} USD`,
    `strike ${strike.toFixed(2)} USD`,
    `distancia al strike ${(distanceToStrikePct * 100).toFixed(1)}%`,
    typeof relVol === "number" ? `volumen relativo ${relVol.toFixed(2)}x` : "volumen relativo no disponible",
    `overhang ${(overhang * 100).toFixed(1)}%`,
    typeof daysSinceWarrantSignal === "number" ? `${daysSinceWarrantSignal}d desde la última señal de warrants` : "sin recencia de señal",
    ...rules.filter((rule) => rule.active).map((rule) => rule.text),
  ];

  const summary =
    probability >= 0.65
      ? "La probabilidad de ejecución en curso es alta: varias reglas fuertes se alinean a favor de warrants y el precio ya no contradice esa hipótesis."
      : probability >= 0.45
        ? "La probabilidad de ejecución en curso es media: hay varios indicios compatibles con warrants, pero todavía no una confirmación limpia y dominante."
        : "La probabilidad de ejecución en curso es baja: el cuadro actual no alcanza para afirmar activación clara de warrants frente a otras explicaciones.";

  return { probability, label, summary, ingredients };
};

const buildAtmUsageSignal = ({ treasury, warrants, latestBar, latestFeature, latestTrainingRow }) => {
  const close = latestBar?.close ?? latestFeature?.close;
  const relVol = latestFeature?.relative_volume_20d;
  const strike = warrants?.warrant_exercise_price?.value;
  const atmRemainingRatio = treasury?.atm_remaining_ratio_estimated?.value;
  const atmConsumedRatio = treasury?.atm_consumed_ratio_estimated?.value;
  const daysSinceCapitalSignal = latestTrainingRow?.days_since_last_capital_raising_signal;
  const latestSignalIsCapitalRaise = latestTrainingRow?.latest_signal_is_capital_raising;
  const latestSignalIsWarrant = latestTrainingRow?.latest_signal_is_warrant;

  if (typeof close !== "number" || typeof atmRemainingRatio !== "number") {
    return {
      probability: null,
      label: "no estructurada",
      summary: "Falta estructura suficiente para estimar una probabilidad de uso de ATM en curso.",
      ingredients: [],
    };
  }

  const distanceToStrikePct =
    typeof strike === "number" && strike !== 0
      ? (close - strike) / strike
      : null;
  const rules = [
    { active: distanceToStrikePct != null && distanceToStrikePct < -0.05, weight: 0.16, text: "precio claramente por debajo del strike" },
    { active: distanceToStrikePct != null && distanceToStrikePct >= -0.05 && distanceToStrikePct <= 0.03, weight: 0.08, text: "precio cerca o por debajo del strike" },
    { active: distanceToStrikePct != null && distanceToStrikePct > 0.1, weight: -0.1, text: "precio demasiado por encima del strike para que ATM sea la única lectura" },
    { active: close <= 2.5, weight: 0.05, text: "precio bajo favoreciendo financiación abierta" },
    { active: typeof relVol === "number" && relVol >= 1.6, weight: 0.1, text: "volumen alto compatible con colocación" },
    { active: typeof relVol === "number" && relVol >= 1.2 && relVol < 1.6, weight: 0.06, text: "volumen algo elevado" },
    { active: atmRemainingRatio > 0.75, weight: 0.16, text: "queda mucha capacidad ATM" },
    { active: atmRemainingRatio > 0.5 && atmRemainingRatio <= 0.75, weight: 0.1, text: "capacidad ATM remanente relevante" },
    { active: atmRemainingRatio > 0.25 && atmRemainingRatio <= 0.5, weight: 0.05, text: "queda algo de capacidad ATM" },
    { active: typeof atmConsumedRatio === "number" && atmConsumedRatio > 0.15, weight: 0.08, text: "ya hubo uso material de ATM" },
    { active: typeof atmConsumedRatio === "number" && atmConsumedRatio > 0.08 && atmConsumedRatio <= 0.15, weight: 0.05, text: "ya hubo uso visible de ATM" },
    { active: typeof daysSinceCapitalSignal === "number" && daysSinceCapitalSignal <= 14, weight: 0.12, text: "señal de capital muy reciente" },
    { active: typeof daysSinceCapitalSignal === "number" && daysSinceCapitalSignal > 14 && daysSinceCapitalSignal <= 30, weight: 0.06, text: "señal de capital reciente" },
    { active: latestSignalIsCapitalRaise === true, weight: 0.08, text: "el último evento estructurado apunta a capital raising" },
    { active: latestSignalIsWarrant === true, weight: -0.04, text: "el último evento estructurado empuja más a warrants" },
  ];

  const probability = scoreSignalRules(0.14, rules, 0.05, 0.9);

  const label =
    probability >= 0.65 ? "alta" :
    probability >= 0.45 ? "media" :
    "baja";

  const ingredients = [
    `cierre ${close.toFixed(2)} USD`,
    typeof relVol === "number" ? `volumen relativo ${relVol.toFixed(2)}x` : "volumen relativo no disponible",
    `ATM restante ${(atmRemainingRatio * 100).toFixed(1)}%`,
    typeof atmConsumedRatio === "number" ? `ATM ya ejecutado ${(atmConsumedRatio * 100).toFixed(1)}%` : "ATM consumido no disponible",
    typeof daysSinceCapitalSignal === "number" ? `${daysSinceCapitalSignal}d desde la última señal de capital` : "sin recencia de señal de capital",
    ...rules.filter((rule) => rule.active).map((rule) => rule.text),
  ];

  const summary =
    probability >= 0.65
      ? "La probabilidad de uso de ATM en curso es alta: varias reglas de financiación siguen activas y el contexto de precio todavía no invalida esa lectura."
      : probability >= 0.45
        ? "La probabilidad de uso de ATM en curso es media: la capacidad sigue abierta y algunos indicios acompañan, pero la cinta reciente no es concluyente."
        : "La probabilidad de uso de ATM en curso es baja: aunque exista capacidad autorizada, hoy no domina con suficiente fuerza frente a otras lecturas.";

  return { probability, label, summary, ingredients };
};

const buildSellingPressureBreakdown = ({ warrantExecutionSignal, atmUsageSignal, latestFeature, latestTrainingRow }) => {
  const relVol = latestFeature?.relative_volume_20d;
  const drawdown20 = latestFeature?.drawdown_20d_pct;
  const return5 = latestFeature?.return_5d_pct;
  const warrantProb = warrantExecutionSignal?.probability ?? 0;
  const atmProb = atmUsageSignal?.probability ?? 0;
  const ambiguityFactor = 1 - clamp(Math.abs(warrantProb - atmProb) / 0.35, 0, 1);
  const lowConvictionFactor = 1 - clamp(Math.max(warrantProb, atmProb) / 0.65, 0, 1);
  const quietVolumeFactor =
    typeof relVol === "number"
      ? clamp((1.15 - relVol) / 0.5, 0, 1)
      : 0.2;
  const stressFactor =
    (typeof drawdown20 === "number" ? clamp((Math.abs(drawdown20) - 20) / 40, 0, 1) : 0) +
    (typeof return5 === "number" ? clamp((Math.abs(Math.min(return5, 0)) - 6) / 14, 0, 1) : 0);

  const technicalRaw = clamp(
    0.08 +
      0.16 * ambiguityFactor +
      0.14 * lowConvictionFactor +
      0.08 * quietVolumeFactor +
      0.06 * clamp(stressFactor, 0, 1) +
      (latestTrainingRow?.latest_signal_is_warrant ? -0.03 : 0) +
      (latestTrainingRow?.latest_signal_is_capital_raising ? -0.03 : 0),
    0.05,
    0.5
  );

  const warrantRaw = clamp(warrantProb, 0.05, 0.9);
  const atmRaw = clamp(atmProb, 0.05, 0.9);
  const total = warrantRaw + atmRaw + technicalRaw;

  const warrantsShare = warrantRaw / total;
  const atmShare = atmRaw / total;
  const technicalShare = technicalRaw / total;

  const dominant =
    warrantsShare >= atmShare && warrantsShare >= technicalShare
      ? "warrants"
      : atmShare >= technicalShare
        ? "ATM"
        : "técnica/mercado";

  return {
    dominant,
    warrantsShare,
    atmShare,
    technicalShare,
  };
};

const buildSellingPressureTimeline = ({ marketHistory, marketFeatures, trainingRows, warrants, capital, treasury, lookback = 10 }) => {
  const bars = marketHistory?.bars ?? [];
  const features = marketFeatures?.rows ?? [];
  const training = trainingRows ?? [];
  const featureByDate = new Map(features.map((row) => [row.date, row]));
  const trainingByDate = new Map(training.map((row) => [row.date, row]));

  return bars.slice(-lookback).map((bar) => {
    const latestFeature = featureByDate.get(bar.date) ?? {};
    const latestTrainingRow = trainingByDate.get(bar.date) ?? {};
    const warrantExecutionSignal = buildWarrantExecutionSignal({
      warrants,
      capital,
      latestBar: bar,
      latestFeature,
      latestTrainingRow,
    });
    const atmUsageSignal = buildAtmUsageSignal({
      treasury,
      warrants,
      latestBar: bar,
      latestFeature,
      latestTrainingRow,
    });
    const breakdown = buildSellingPressureBreakdown({
      warrantExecutionSignal,
      atmUsageSignal,
      latestFeature,
      latestTrainingRow,
    });
    return {
      date: bar.date,
      close: bar.close,
      warrantsShare: breakdown.warrantsShare,
      atmShare: breakdown.atmShare,
      technicalShare: breakdown.technicalShare,
      dominant: breakdown.dominant,
    };
  });
};

const buildSellingPressureSummary = (timelineRows) => {
  const counts = { warrants: 0, ATM: 0, "técnica/mercado": 0 };
  timelineRows.forEach((row) => {
    if (counts[row.dominant] != null) counts[row.dominant] += 1;
  });

  const dominantEntry = Object.entries(counts).sort((a, b) => b[1] - a[1])[0] ?? ["sin lectura", 0];
  const dominantLabel = dominantEntry[0];
  const dominantCount = dominantEntry[1];
  const total = timelineRows.length || 1;
  const endDate = timelineRows[timelineRows.length - 1]?.date;

  return [
    {
      title: "Dominante reciente",
      body: `En las últimas ${timelineRows.length} sesiones${endDate ? ` hasta el ${formatDateEs(endDate)}` : ""}, dominó ${dominantLabel} en ${dominantCount} de ${total} días.`,
    },
    {
      title: "Recuento por bloque",
      body: `Warrants ${counts.warrants} días · ATM ${counts.ATM} días · técnica/mercado ${counts["técnica/mercado"]} días.`,
    },
    {
      title: "Qué significa",
      body:
        dominantLabel === "técnica/mercado"
          ? "La presión reciente parece explicarse más por debilidad de mercado y estructura técnica que por una sola fuente de dilución."
          : dominantLabel === "ATM"
            ? "La presión reciente parece alinearse más con uso potencial de ATM que con ejecución de warrants o ruido técnico puro."
            : "La presión reciente parece alinearse más con ejecución potencial de warrants que con ATM o ruido técnico puro.",
    },
  ];
};

const buildPressureWindowStats = (timelineRows) => {
  const counts = { warrants: 0, ATM: 0, "técnica/mercado": 0 };
  const avg = { warrants: 0, ATM: 0, "técnica/mercado": 0 };
  if (!timelineRows.length) {
    return { dominant: "sin lectura", counts, avg };
  }

  timelineRows.forEach((row) => {
    counts[row.dominant] = (counts[row.dominant] ?? 0) + 1;
    avg.warrants += row.warrantsShare ?? 0;
    avg.ATM += row.atmShare ?? 0;
    avg["técnica/mercado"] += row.technicalShare ?? 0;
  });

  avg.warrants /= timelineRows.length;
  avg.ATM /= timelineRows.length;
  avg["técnica/mercado"] /= timelineRows.length;

  const dominant = [
    ["warrants", avg.warrants],
    ["ATM", avg.ATM],
    ["técnica/mercado", avg["técnica/mercado"]],
  ].sort((a, b) => b[1] - a[1])[0]?.[0] ?? "sin lectura";
  return { dominant, counts, avg };
};

const buildExecutivePressureCallout = (timelineRows) => {
  const counts = { warrants: 0, ATM: 0, "técnica/mercado": 0 };
  const weightedCounts = { warrants: 0, ATM: 0, "técnica/mercado": 0 };
  const weightedMargins = [];
  timelineRows.forEach((row, index) => {
    const weight = 1 + (index / Math.max(timelineRows.length - 1, 1));
    if (counts[row.dominant] != null) counts[row.dominant] += 1;
    if (weightedCounts[row.dominant] != null) weightedCounts[row.dominant] += weight;
    const sortedShares = [
      row.warrantsShare ?? 0,
      row.atmShare ?? 0,
      row.technicalShare ?? 0,
    ].sort((a, b) => b - a);
    weightedMargins.push({
      weight,
      margin: (sortedShares[0] ?? 0) - (sortedShares[1] ?? 0),
    });
  });

  const dominantEntry = Object.entries(weightedCounts).sort((a, b) => b[1] - a[1])[0] ?? ["sin lectura", 0];
  const secondEntry = Object.entries(weightedCounts).sort((a, b) => b[1] - a[1])[1] ?? ["sin lectura", 0];
  const dominantLabel = dominantEntry[0];
  const dominantCount = dominantEntry[1];
  const secondCount = secondEntry[1];
  const total = timelineRows.length || 1;
  const startDate = timelineRows[0]?.date;
  const endDate = timelineRows[timelineRows.length - 1]?.date;
  const dominanceGap = dominantCount - secondCount;
  const averageMargin = weightedMargins.length
    ? weightedMargins.reduce((sum, item) => sum + (item.margin * item.weight), 0) / weightedMargins.reduce((sum, item) => sum + item.weight, 0)
    : 0;
  const confidenceLabel =
    dominanceGap >= 4.0 && averageMargin >= 0.1 ? "alta" :
    dominanceGap >= 2.5 || averageMargin >= 0.06 ? "media" :
    "baja";

  const rawDominantDays = counts[dominantLabel] ?? 0;
  const recentStats = buildPressureWindowStats(timelineRows.slice(-3));
  const recentLabel = recentStats?.dominant ?? dominantLabel;
  let body = `En el conjunto reciente (${rawDominantDays} de ${total} sesiones), pesa más ${dominantLabel}.`;
  if (recentLabel !== dominantLabel) {
    body += ` Pero ahora mismo, en las últimas 3 sesiones, pesa más ${recentLabel}.`;
  } else {
    body += ` También en las últimas 3 sesiones sigue pesando más ${recentLabel}.`;
  }

  return {
    title: "Conclusión ejecutiva de presión vendedora",
    body,
    level:
      dominantLabel === "ATM"
        ? "atm"
        : dominantLabel === "warrants"
          ? "warrants"
          : "technical",
    confidenceLabel,
    averageMargin,
    weightedGap: dominanceGap,
  };
};

const buildPressureWindowComparison = (timelineRows) => {
  const last3 = timelineRows.slice(-3);
  const last10 = timelineRows.slice(-10);
  const stats3 = buildPressureWindowStats(last3);
  const stats10 = buildPressureWindowStats(last10);

  const atmDelta = (stats3.avg.ATM ?? 0) - (stats10.avg.ATM ?? 0);
  const warrantsDelta = (stats3.avg.warrants ?? 0) - (stats10.avg.warrants ?? 0);

  let title = "Comparativa 3 vs 10 sesiones";
  let body = `Últimas 3 sesiones: domina ${stats3.dominant}. Últimas 10 sesiones: domina ${stats10.dominant}.`;

  if (atmDelta > 0.03 && atmDelta >= warrantsDelta) {
    body += ` La presión parece desplazarse hacia ATM (${(atmDelta * 100).toFixed(1)} pp por encima de su media de 10 sesiones).`;
  } else if (warrantsDelta > 0.03 && warrantsDelta > atmDelta) {
    body += ` La presión parece desplazarse hacia warrants (${(warrantsDelta * 100).toFixed(1)} pp por encima de su media de 10 sesiones).`;
  } else {
    body += " No se aprecia una aceleración clara hacia ATM o warrants frente a la media reciente.";
  }

  return { title, body };
};

const buildPressureShiftAlert = (timelineRows) => {
  const last3 = timelineRows.slice(-3);
  const last10 = timelineRows.slice(-10);
  const stats3 = buildPressureWindowStats(last3);
  const stats10 = buildPressureWindowStats(last10);

  const atmDelta = (stats3.avg.ATM ?? 0) - (stats10.avg.ATM ?? 0);
  const warrantsDelta = (stats3.avg.warrants ?? 0) - (stats10.avg.warrants ?? 0);

  if (stats3.dominant !== stats10.dominant) {
    return {
      title: "Alerta de giro de sesgo",
      body: `En las últimas 3 sesiones ha pasado a pesar más ${stats3.dominant} en lugar de ${stats10.dominant}. Conviene seguirlo día a día.`,
      level: "high",
    };
  }

  if (atmDelta >= 0.04) {
    return {
      title: "ATM ganando tracción",
      body: `Las últimas 3 sesiones siguen dominadas por ATM y además mejoran en ${(atmDelta * 100).toFixed(1)} pp frente a la media reciente de 10 sesiones.`,
      level: "medium",
    };
  }

  if (warrantsDelta >= 0.04) {
    return {
      title: "Warrants ganando tracción",
      body: `Las últimas 3 sesiones siguen dominadas por warrants y además mejoran en ${(warrantsDelta * 100).toFixed(1)} pp frente a la media reciente de 10 sesiones.`,
      level: "medium",
    };
  }

  return {
    title: "Sin giro táctico claro",
    body: "No se aprecia un cambio brusco entre la ventana de 10 sesiones y la de 3 sesiones; la presión reciente se parece bastante.",
    level: "low",
  };
};

const buildLastPressureShift = (timelineRows) => {
  if (!timelineRows.length) {
    return {
      title: "Último cambio de sesgo",
      body: "Sin historial suficiente para detectar cambios de sesgo.",
      level: "low",
    };
  }

  let lastShift = null;
  for (let i = 1; i < timelineRows.length; i += 1) {
    const prev = timelineRows[i - 1];
    const curr = timelineRows[i];
    if (prev.dominant !== curr.dominant) {
      lastShift = {
        from: prev.dominant,
        to: curr.dominant,
        date: curr.date,
      };
    }
  }

  if (!lastShift) {
    return {
      title: "Último cambio de sesgo",
      body: `No se detecta ningún cambio claro dentro de la ventana reciente que termina el ${formatDateEs(timelineRows[timelineRows.length - 1].date)}.`,
      level: "low",
    };
  }

  return {
    title: "Último cambio de sesgo",
    body: `El último cambio detectado dentro de la ventana reciente ocurrió el ${formatDateEs(lastShift.date)}, cuando pasó a pesar más ${lastShift.to} que ${lastShift.from}.`,
    level: "medium",
  };
};

const buildPressureShiftTimeline = (timelineRows) => {
  const shortLabel = (value) =>
    value === "ATM" ? "ATM" : value === "warrants" ? "warrants" : "mercado";
  const shifts = [];
  for (let i = 1; i < timelineRows.length; i += 1) {
    const prev = timelineRows[i - 1];
    const curr = timelineRows[i];
    if (prev.dominant !== curr.dominant) {
      const prevDominantShare =
        prev.dominant === "ATM" ? prev.atmShare :
        prev.dominant === "warrants" ? prev.warrantsShare :
        prev.technicalShare;
      const currDominantShare =
        curr.dominant === "ATM" ? curr.atmShare :
        curr.dominant === "warrants" ? curr.warrantsShare :
        curr.technicalShare;
      const swingPp = ((currDominantShare ?? 0) - (prevDominantShare ?? 0)) * 100;
      shifts.push({
        date: curr.date,
        from: prev.dominant,
        to: curr.dominant,
        swingPp,
        badge: `↗ ${shortLabel(curr.dominant)}`,
        badgeClass: curr.dominant === "ATM" ? "atm" : curr.dominant === "warrants" ? "warrants" : "technical",
      });
    }
  }

  if (!shifts.length) {
    return [
      {
        date: timelineRows[timelineRows.length - 1]?.date ?? null,
        title: "Sin cambios de sesgo",
        body: "Dentro de la ventana reciente no hubo cambios claros entre ATM, warrants o mercado.",
        badge: "→ estable",
        badgeClass: "technical",
      },
    ];
  }

  return shifts.slice(-4).reverse().map((shift) => ({
    date: shift.date,
    title: `Cambio de ${shift.from} a ${shift.to}`,
    body: `En esta sesión pasó a pesar más ${shift.to} que ${shift.from}, con una variación aproximada de ${shift.swingPp >= 0 ? "+" : ""}${shift.swingPp.toFixed(1)} pp.`,
    badge: shift.badge,
    badgeClass: shift.badgeClass,
  }));
};

const buildExecutiveMemo = ({
  capital,
  treasury,
  executivePressureCallout,
  executivePressureComparison,
  executivePressureShiftAlert,
  executiveLastPressureShift,
  regimeShiftSummary,
  nextSessionsOutlook,
}) => {
  const runway = treasury.runway_months?.value;
  const overhang = capital.warrant_overhang_ratio?.value;
  const atmRemaining = treasury.atm_capacity_remaining_estimated?.value;
  const atmConsumed = treasury.atm_gross_sales_consumed_estimated?.value;

  const lines = [
    "Memo ejecutivo MQFS / MBRX",
    "",
    "Fecha de elaboración: martes 21 de julio de 2026.",
    "Snapshot operativo: basado en el último mercado cargado y en el snapshot estructural actual.",
    "",
    `Conclusión principal: ${executivePressureCallout.body}`,
    "",
    `Confianza actual: ${executivePressureCallout.confidenceLabel}; margen medio ${(executivePressureCallout.averageMargin * 100).toFixed(1)} pp; gap ponderado ${executivePressureCallout.weightedGap.toFixed(2)}.`,
    `Liquidez estimada: ${typeof runway === "number" ? `${runway.toFixed(1)} meses` : "no estructurada"}.`,
    `Overhang de warrants: ${typeof overhang === "number" ? `${(overhang * 100).toFixed(1)}%` : "no estructurado"}.`,
    `ATM usado estimado: ${typeof atmConsumed === "number" ? `${atmConsumed.toFixed(3)} M USD` : "no disponible"}.`,
    `ATM restante estimado: ${typeof atmRemaining === "number" ? `${atmRemaining.toFixed(3)} M USD` : "no disponible"}.`,
    "",
    `Lo más probable: ${nextSessionsOutlook?.headlineCards?.[0]?.value ?? "—"}.`,
    `Precio más probable 1–3 sesiones: ${nextSessionsOutlook?.headlineCards?.[1]?.value ?? "—"}.`,
    `Probabilidad de más warrants: ${nextSessionsOutlook?.headlineCards?.[2]?.value ?? "—"}.`,
    "",
    `Lectura 3 vs 10 sesiones: ${executivePressureComparison.body}`,
    `Deriva del régimen: ${regimeShiftSummary}`,
    `Alerta táctica: ${executivePressureShiftAlert.body}`,
    `Último cambio de sesgo: ${executiveLastPressureShift.body}`,
  ];

  return lines.join("\n");
};

const buildExecutiveMiniMemo = ({
  capital,
  treasury,
  executivePressureCallout,
  executivePressureComparison,
  regimeShiftSummary,
  nextSessionsOutlook,
}) => {
  const runway = treasury.runway_months?.value;
  const overhang = capital.warrant_overhang_ratio?.value;

  return [
    `MBRX · martes 21 de julio de 2026 · lectura táctica: ${executivePressureCallout.body}`,
    `Lo más probable: ${nextSessionsOutlook?.headlineCards?.[0]?.value ?? "—"}.`,
    `Precio más probable 1–3 sesiones: ${nextSessionsOutlook?.headlineCards?.[1]?.value ?? "—"}.`,
    `Runway estimado ${typeof runway === "number" ? `${runway.toFixed(1)} meses` : "n/d"} · overhang ${typeof overhang === "number" ? `${(overhang * 100).toFixed(1)}%` : "n/d"} · confianza ${executivePressureCallout.confidenceLabel}.`,
    executivePressureComparison.body,
    regimeShiftSummary,
  ].join("\n");
};

const buildExecutiveCommitteeMemo = ({
  capital,
  treasury,
  executivePressureCallout,
  executivePressureComparison,
  executivePressureShiftAlert,
  executiveLastPressureShift,
  regimeShiftSummary,
  nextSessionsOutlook,
}) => {
  const runway = treasury.runway_months?.value;
  const overhang = capital.warrant_overhang_ratio?.value;
  const atmRemaining = treasury.atm_capacity_remaining_estimated?.value;
  const atmConsumed = treasury.atm_gross_sales_consumed_estimated?.value;
  const confidence = executivePressureCallout.confidenceLabel;

  return [
    "Memo comité · MBRX",
    "",
    "Fecha: martes 21 de julio de 2026.",
    "Base de mercado considerada: último cierre cargado en el snapshot actual.",
    "",
    "Resumen ejecutivo",
    `${executivePressureCallout.body}`,
    "",
    "Lectura de financiación y estructura",
    `- Runway estimado: ${typeof runway === "number" ? `${runway.toFixed(1)} meses` : "no estructurado"}.`,
    `- Overhang de warrants: ${typeof overhang === "number" ? `${(overhang * 100).toFixed(1)}%` : "no estructurado"}.`,
    `- ATM usado estimado: ${typeof atmConsumed === "number" ? `${atmConsumed.toFixed(3)} M USD` : "no disponible"}.`,
    `- ATM restante estimado: ${typeof atmRemaining === "number" ? `${atmRemaining.toFixed(3)} M USD` : "no disponible"}.`,
    "",
    "Lectura táctica",
    `- Confianza actual de la lectura: ${confidence}.`,
    `- Lo más probable: ${nextSessionsOutlook?.headlineCards?.[0]?.value ?? "—"}.`,
    `- Precio más probable 1–3 sesiones: ${nextSessionsOutlook?.headlineCards?.[1]?.value ?? "—"}.`,
    `- Probabilidad de más warrants: ${nextSessionsOutlook?.headlineCards?.[2]?.value ?? "—"}.`,
    `- ${executivePressureComparison.body}`,
    `- ${regimeShiftSummary}`,
    `- ${executivePressureShiftAlert.body}`,
    `- ${executiveLastPressureShift.body}`,
    "",
    "Conclusión de comité",
    "A la fecha, la presión reciente sigue siendo más consistente con una dinámica asociada a ATM que con una reactivación dominante de warrants, aunque la ventaja no es lo bastante amplia como para tratarla como una conclusión de alta convicción.",
  ].join("\n");
};

const buildExecutiveInvestorMemo = ({
  capital,
  treasury,
  executivePressureCallout,
  regimeShiftSummary,
  nextSessionsOutlook,
}) => {
  const runway = treasury.runway_months?.value;
  const overhang = capital.warrant_overhang_ratio?.value;

  return [
    "Investor memo · MBRX",
    "",
    "Date: Tuesday, July 21, 2026.",
    "Market snapshot considered through the latest loaded market close in the current snapshot.",
    "",
    `${executivePressureCallout.body}`,
    `Near-term expectation: ${nextSessionsOutlook?.cards?.[0]?.value ?? "—"}.`,
    `Estimated runway: ${typeof runway === "number" ? `${runway.toFixed(1)} months` : "not structured"}.`,
    `Warrant overhang: ${typeof overhang === "number" ? `${(overhang * 100).toFixed(1)}%` : "not structured"}.`,
    `Regime drift: ${regimeShiftSummary}`,
    `Current read: financing-related pressure still appears more consistent with ATM activity than with a dominant warrant-driven reset, with medium confidence.`,
  ].join("\n");
};

const buildWatchlist = ({ warrants, capital, treasury, latestBar, latestFeature, latestSignal }) => {
  const strike = warrants.warrant_exercise_price?.value;
  const close = latestBar?.close;
  const relVol = latestFeature?.relative_volume_20d;
  const atmRemaining = treasury.atm_capacity_remaining_estimated?.value;
  const overhang = capital.warrant_overhang_ratio?.value;
  const distanceToStrikePct =
    typeof strike === "number" && typeof close === "number" && strike !== 0
      ? ((close - strike) / strike) * 100
      : null;

  return [
    {
      title: "Precio vs strike",
      body:
        distanceToStrikePct == null
          ? "Falta estructura suficiente para medir distancia al strike."
          : `El cierre más reciente quedó a ${distanceToStrikePct.toFixed(1)}% del strike de ${formatNumber(strike)} USD. Si el precio se mantiene claramente por encima, esperaría más warrants.`,
      level: distanceToStrikePct != null && distanceToStrikePct > 10 ? "medium" : "low",
    },
    {
      title: "Volumen relativo",
      body:
        typeof relVol !== "number"
          ? "No hay volumen relativo estructurado."
          : `El volumen relativo 20d más reciente está en ${relVol.toFixed(2)}x. Por encima de 1,5x merece atención inmediata.`,
      level: typeof relVol === "number" && relVol > 1.5 ? "medium" : "low",
    },
    {
      title: "Capacidad ATM remanente",
      body:
        typeof atmRemaining !== "number"
          ? "No hay estimación de ATM remanente."
          : `Quedan aproximadamente ${formatNumber(atmRemaining)} M USD de ATM estimado. Mientras ese remanente siga abierto, un repunte de presión vendedora compatible con financiación merece seguimiento diario.`,
      level: typeof atmRemaining === "number" && atmRemaining > 5 ? "medium" : "low",
    },
    {
      title: "Overhang de warrants",
      body:
        typeof overhang !== "number"
          ? "No hay overhang estructurado."
          : `El overhang sigue en torno a ${pct(overhang)} y puede reactivar rápido la presión por warrants.`,
      level: typeof overhang === "number" && overhang > 0.5 ? "medium" : "low",
    },
    {
      title: "Próximo filing relevante",
      body: latestSignal
        ? `El último filing relevante es ${latestSignal.form} del ${formatDateEs(latestSignal.filing_date)}. El siguiente filing sobre capital o warrants puede cambiar la lectura más que el precio.`
        : "Sin señal de filing reciente estructurada.",
      level: latestSignal ? "medium" : "low",
    },
    {
      title: "Qué invalidaría la lectura actual",
      body: "La lectura actual perdería fuerza si en las próximas 3 sesiones pasa a pesar más warrants que ATM, o si un nuevo filing cambia de forma relevante el ATM remanente.",
      level: "low",
    },
  ];
};

const buildDailyMonitor = ({
  warrants,
  capital,
  treasury,
  latestBar,
  latestFeature,
  latestSignal,
  executivePressureCallout,
  executivePressureComparison,
  executiveLastPressureShift,
}) => {
  const strike = warrants.warrant_exercise_price?.value;
  const close = latestBar?.close;
  const relVol = latestFeature?.relative_volume_20d;
  const atmRemaining = treasury.atm_capacity_remaining_estimated?.value;
  const overhang = capital.warrant_overhang_ratio?.value;
  const distanceToStrikePct =
    typeof strike === "number" && typeof close === "number" && strike !== 0
      ? ((close - strike) / strike) * 100
      : null;
  const dominantNow = executivePressureCallout?.dominant ?? null;

  return [
    {
      title: "1. Apertura: precio frente a strike",
      trigger:
        distanceToStrikePct == null
          ? "Sin cálculo suficiente todavía."
          : `${distanceToStrikePct >= 0 ? "Por encima" : "Por debajo"} del strike en ${Math.abs(distanceToStrikePct).toFixed(1)}%.`,
      body:
        distanceToStrikePct == null
          ? "Empieza revisando si el precio sigue lejos o cerca del strike ajustado de 2,01 USD."
          : `Si el precio consolida claramente por encima de ${formatNumber(strike)} USD, esperaría más warrants. Si vuelve a perder esa zona, esa idea pierde fuerza.`,
      level: distanceToStrikePct != null && distanceToStrikePct > 5 ? "medium" : "low",
    },
    {
      title: "2. Volumen: buscar aceleración anómala",
      trigger:
        typeof relVol === "number"
          ? `Volumen relativo actual: ${relVol.toFixed(2)}x.`
          : "Volumen relativo no estructurado.",
      body:
        typeof relVol === "number"
          ? "Por encima de 1,5x de forma sostenida merece revisión inmediata porque puede reforzar colocación o ejercicio de warrants; por debajo de ese umbral, el movimiento puede tener menos importancia."
          : "En cuanto tengamos volumen relativo estable, úsalo como segundo filtro de confirmación.",
      level: typeof relVol === "number" && relVol >= 1.5 ? "medium" : "low",
    },
    {
      title: "3. Qué pesa más hoy: ATM vs warrants",
      trigger: `Confianza actual: ${executivePressureCallout.confidenceLabel} · pesa más ${dominantNow ?? "no disponible"}.`,
      body: executivePressureComparison.body,
      level: executivePressureCallout.level === "high" ? "high" : executivePressureCallout.level === "medium" ? "medium" : "low",
    },
    {
      title: "4. ATM remanente",
      trigger:
        typeof atmRemaining === "number"
          ? `ATM remanente estimado: ${formatNumber(atmRemaining)} M USD.`
          : "Sin estimación de ATM remanente.",
      body:
        typeof atmRemaining === "number"
          ? `Mientras quede una bolsa cercana a ${formatNumber(atmRemaining)} M USD, ATM puede seguir explicando parte importante de la presión.`
          : "Esta tarjeta debe vigilarse en cuanto tengamos mejor trazabilidad del ATM.",
      level: typeof atmRemaining === "number" && atmRemaining > 3 ? "medium" : "low",
    },
    {
      title: "5. Filing nuevo = revisión inmediata",
      trigger: latestSignal
        ? `Último filing relevante: ${latestSignal.form} del ${formatDateEs(latestSignal.filing_date)}.`
        : "Sin filing reciente estructurado.",
      body:
        "Si aparece un 8-K, 10-Q o prospectus supplement sobre capital, ATM o warrants, conviene revisar el tablero en el momento.",
      level: latestSignal ? "medium" : "low",
    },
    {
      title: "6. Regla de escalado",
      trigger: "Subir prioridad si coinciden varias señales.",
      body:
        typeof overhang === "number"
          ? `Escalar a revisión completa si coinciden precio por encima del strike, volumen > 1,5x y cambio reciente en lo que pesa más.`
          : "Escalar a revisión completa si coinciden precio fuerte, volumen anómalo y cambio reciente en lo que pesa más.",
      level: "high",
    },
  ];
};

const buildPredictionDeskRead = ({
  forecastPackage,
  predictiveReadiness,
  modelComparison,
  latestFeature,
  latestTrainingRow,
  latestSignal,
  sellingPressureBreakdown,
}) => {
  const biasShort = forecastPackage.primary_bias;
  const confidence = forecastPackage.confidence_label;
  const upShort = forecastPackage.upside_probability_1_20d_pct?.value;
  const downShort = forecastPackage.downside_probability_1_20d_pct?.value;
  const upLong = forecastPackage.upside_probability_20_60d_pct?.value;
  const downLong = forecastPackage.downside_probability_20_60d_pct?.value;
  const edgeShort =
    typeof upShort === "number" && typeof downShort === "number"
      ? Math.abs(upShort - downShort)
      : null;
  const edgeLong =
    typeof upLong === "number" && typeof downLong === "number"
      ? Math.abs(upLong - downLong)
      : null;
  const relVol = latestFeature?.relative_volume_20d;
  const eventIntensity = latestTrainingRow?.event_signal_count_30d;
  const mode =
    predictiveReadiness.readiness_stage === "market_model_ready"
      ? "modelo validado"
      : forecastPackage.forecast_status === "driver_based"
        ? "heurística con datos reales"
        : "lectura degradada";
  const bestTestModel = modelComparison.best_test_model_id;
  const dominant = sellingPressureBreakdown?.dominant ?? "sin lectura";
  const convictionLabel =
    edgeShort == null
      ? humanize(confidence, confidenceLabels)
      : edgeShort >= 15
        ? "alta"
        : edgeShort >= 7
          ? "media"
          : "baja";
  const headlineLevel =
    confidence === "high" && biasShort === "downside"
      ? "high"
      : confidence === "high" && biasShort === "upside"
        ? "low"
        : confidence === "medium"
          ? "medium"
          : "low";

  const calloutBody =
    biasShort === "downside"
      ? "En el corto plazo, lo más probable sigue siendo presión bajista, aunque no debe leerse como una certeza."
      : biasShort === "upside"
        ? "En el corto plazo, lo más probable es una subida corta, siempre que la financiación no vuelva a pesar más."
        : "En el corto plazo, lo más probable es continuidad cerca de los niveles actuales, porque las señales siguen mezcladas.";

  const whatIsReal =
    latestSignal
      ? `La base observable combina el último mercado cargado, el último filing relevante (${latestSignal.form} del ${formatDateEs(latestSignal.filing_date)}) y las señales estructurales de warrants, ATM y presión vendedora.`
      : "La base observable combina mercado reciente y las señales estructurales de warrants, ATM y presión vendedora.";

  const whatIsInferred =
    mode === "modelo validado"
      ? "La dirección final ya está apoyada por un modelo entrenado y comparado contra una referencia base, aunque sigue siendo probabilística."
      : "La dirección final todavía se apoya sobre todo en reglas y puntuaciones internas; sirve para priorizar revisión, no para tratarla como predicción cerrada.";

  const howToUse =
    biasShort === "downside"
      ? "Úsalo como alerta para no asumir una subida sin confirmación en precio, volumen y filings."
      : biasShort === "upside"
        ? "Úsalo para vigilar una subida corta, pero solo mientras la presión de financiación no vuelva a imponerse."
        : "Úsalo para mantener una postura contenida hasta que aparezca una señal más clara.";

  return {
    callouts: [
      {
        title: "Lectura de predicción bursátil",
        body: calloutBody,
        level: headlineLevel,
      },
      {
        title: "Qué es dato real",
        body: whatIsReal,
        level: "low",
      },
      {
        title: "Qué es heurística",
        body: whatIsInferred,
        level: mode === "modelo validado" ? "low" : "medium",
      },
      {
        title: "Cómo usarlo",
        body: howToUse,
        level: "low",
      },
    ],
    cards: [
      {
        label: "Modo de lectura",
        value: mode,
        helper:
          bestTestModel === "trained_logistic_v1"
            ? "El modelo entrenado ya supera a la baseline en test."
            : "La baseline todavía pesa más que un modelo entrenado fuera de muestra.",
        status: mode === "modelo validado" ? "observed" : "inferred",
      },
      {
        label: "Dirección 1–20d",
        value: forecastPackage.horizon_1_20d.value ?? "—",
        helper:
          edgeShort == null
            ? "Sin edge porcentual estructurado."
            : `Gap entre subida y bajada: ${edgeShort.toFixed(1)} pp.`,
        status: forecastPackage.horizon_1_20d.semantic_status,
      },
      {
        label: "Dirección 20–60d",
        value: forecastPackage.horizon_20_60d.value ?? "—",
        helper:
          edgeLong == null
            ? "Sin edge porcentual estructurado."
            : `Gap entre subida y bajada: ${edgeLong.toFixed(1)} pp.`,
        status: forecastPackage.horizon_20_60d.semantic_status,
      },
      {
        label: "Confianza operativa",
        value: convictionLabel,
        helper: `Confianza declarada por el sistema: ${humanize(confidence, confidenceLabels)}.`,
        status: "inferred",
      },
      {
        label: "Qué pesa más hoy",
        value: dominant,
        helper: "Sirve para separar si el precio parece más explicado por ATM, warrants o mercado.",
        status: "inferred",
      },
      {
        label: "Contexto de volumen/eventos",
        value:
          typeof relVol === "number"
            ? `${relVol.toFixed(2)}x / ${eventIntensity ?? "—"}`
            : `— / ${eventIntensity ?? "—"}`,
        helper: "Volumen relativo 20d / señales de evento en 30 días.",
        status: "observed",
      },
    ],
  };
};

const buildOperationalMarker = ({
  forecastPackage,
  latestFeature,
  latestTrainingRow,
  sellingPressureBreakdown,
  warrantExecutionSignal,
  atmUsageSignal,
}) => {
  const bias = forecastPackage.primary_bias;
  const confidence = forecastPackage.confidence_label;
  const relVol = latestFeature?.relative_volume_20d;
  const postSignalReturn = latestTrainingRow?.post_signal_return_pct;
  const dominant = sellingPressureBreakdown?.dominant ?? "sin lectura";
  const warrantsShare = sellingPressureBreakdown?.warrantsShare ?? null;
  const atmShare = sellingPressureBreakdown?.atmShare ?? null;
  const warrantProb = warrantExecutionSignal?.probability ?? null;
  const atmProb = atmUsageSignal?.probability ?? null;

  const stance =
    bias === "downside"
      ? confidence === "high"
        ? "defensivo"
        : "cauto"
      : bias === "upside"
        ? confidence === "high"
          ? "favorable"
          : "rebote corto"
        : "esperar";

  const stanceHelp =
    stance === "defensivo"
      ? "El sistema sugiere protegerse y no asumir una subida sostenida todavía."
      : stance === "cauto"
        ? "La lectura sigue inclinada a la baja, pero no con fuerza suficiente como para endurecer más la postura."
        : stance === "favorable"
          ? "La señal permite una lectura más positiva, aunque todavía hay que vigilar el flujo de financiación."
          : stance === "rebote corto"
            ? "Se puede esperar una subida corta, pero no un cambio estructural completo."
            : "La mezcla de señales sugiere esperar confirmación antes de mover la postura.";

  const conviction =
    confidence === "high" && typeof relVol === "number" && relVol > 1.5
      ? "alta"
      : confidence === "medium" || (typeof relVol === "number" && relVol > 1.1)
        ? "media"
        : "baja";

  const convictionHelp =
    typeof postSignalReturn === "number"
      ? `La reacción acumulada desde el último filing relevante va en ${formatPctNumber(postSignalReturn)}, lo que ayuda a medir si el precio confirma la señal.`
      : "Todavía falta una reacción de mercado más clara para confiar más en esta lectura.";

  const switchTrigger =
    dominant === "ATM"
      ? "Cambiaría a una lectura más favorable a warrants si ATM dejara de mandar y subiera la probabilidad de ejercicio."
      : dominant === "warrants"
        ? "Cambiaría a una lectura más ligada a ATM si el flujo reciente volviera a desplazarse hacia ATM."
        : "Cambiaría de postura cuando el flujo deje de ser mixto y una de las dos fuentes gane peso claro.";

  const switchLevel =
    dominant === "ATM" ? "medio" : dominant === "warrants" ? "alto" : "bajo";

  const flowSnapshot =
    typeof warrantsShare === "number" && typeof atmShare === "number"
      ? `Warrants ${pct(warrantsShare)} · ATM ${pct(atmShare)} · dominante ${dominant}.`
      : `Dominante actual: ${dominant}.`;

  const probabilities =
    warrantProb != null || atmProb != null
      ? `Prob. warrants ${warrantProb == null ? "—" : pct(warrantProb)} · prob. ATM ${atmProb == null ? "—" : pct(atmProb)}.`
      : "Sin probabilidades tácticas suficientes.";

  return [
    {
      title: "Postura operativa",
      level: stance === "defensivo" ? "alto" : stance === "cauto" || stance === "rebote corto" ? "medio" : "bajo",
      body: `${stance}. ${stanceHelp}`,
      helper: `Sesgo ${humanize(bias, biasLabels)} · confianza ${humanize(confidence, confidenceLabels)}.`,
    },
    {
      title: "Convicción hoy",
      level: conviction === "alta" ? "alto" : conviction === "media" ? "medio" : "bajo",
      body: `${conviction}. ${convictionHelp}`,
      helper:
        typeof relVol === "number"
          ? `Volumen relativo 20d: ${relVol.toFixed(2)}x.`
          : "Volumen relativo 20d no estructurado.",
    },
    {
      title: "Qué haría cambiar la postura",
      level: switchLevel,
      body: switchTrigger,
      helper: `${flowSnapshot} ${probabilities}`,
    },
  ];
};

const buildConvictionTimeline = (timelineRows) => {
  return timelineRows.map((row) => {
    const ordered = [
      { label: "ATM", value: row.atmShare ?? 0, tone: "atm" },
      { label: "warrants", value: row.warrantsShare ?? 0, tone: "warrants" },
      { label: "técnica", value: row.technicalShare ?? 0, tone: "technical" },
    ].sort((a, b) => b.value - a.value);

    const first = ordered[0] ?? { label: "sin lectura", value: 0, tone: "technical" };
    const second = ordered[1] ?? { label: "sin lectura", value: 0, tone: "technical" };
    const margin = Math.max(0, first.value - second.value);
    const conviction =
      margin >= 0.15 ? "alta" :
      margin >= 0.07 ? "media" :
      "baja";
    const momentum =
      margin >= 0.15 ? "la señal viene bastante limpia" :
      margin >= 0.07 ? "la señal existe pero compite con otra lectura" :
      "la señal viene mezclada";

    return {
      date: row.date,
      dominant: row.dominant,
      dominantTone: first.tone,
      dominantShare: first.value,
      runnerUpLabel: second.label,
      runnerUpShare: second.value,
      margin,
      conviction,
      body: `Domina ${row.dominant} con ${(first.value * 100).toFixed(1)}% frente a ${(second.value * 100).toFixed(1)}% de ${second.label}; ${momentum}.`,
    };
  });
};

const buildPriceScenarioTable = ({
  warrants,
  latestBar,
  latestFeature,
  treasury,
  warrantExecutionSignal,
  atmUsageSignal,
}) => {
  const strike = warrants.warrant_exercise_price?.value;
  const close = latestBar?.close;
  const relVol = latestFeature?.relative_volume_20d;
  const atmRemaining = treasury.atm_capacity_remaining_estimated?.value;
  const warrantProb = warrantExecutionSignal?.probability ?? null;
  const atmProb = atmUsageSignal?.probability ?? null;

  if (typeof strike !== "number") {
    return [
      {
        title: "Escenarios de precio",
        level: "bajo",
        body: "Falta el strike estructurado para construir esta tabla de escenarios.",
        helper: "En cuanto el strike esté disponible, aquí se compararán ATM y warrants por zona de precio.",
      },
    ];
  }

  const scenarioRows = [
    {
      title: `Por debajo de ${formatNumber(strike)} USD`,
      level: "alto",
      body: "Si el precio cotiza claramente por debajo del strike, la hipótesis de ejecución de warrants pierde fuerza y la lectura suele inclinarse más hacia ATM o presión técnica.",
      helper:
        typeof atmRemaining === "number"
          ? `Mientras siga quedando ATM remanente (~${formatNumber(atmRemaining)} M USD), esta zona favorece más financiación vía ATM que monetización de warrants.`
          : "Sin ATM remanente estructurado, esta zona sigue siendo menos favorable para warrants.",
    },
    {
      title: `Alrededor de ${formatNumber(strike)} USD`,
      level: "medio",
      body: "Cerca del strike la lectura suele ser ambigua: cualquier cambio de volumen o filing puede inclinar la balanza entre ATM, warrants o simple ruido de mercado.",
      helper:
        typeof relVol === "number"
          ? `Con volumen relativo en ${relVol.toFixed(2)}x, esta franja necesita confirmación adicional antes de leerla con convicción.`
          : "En esta franja el volumen relativo es clave para confirmar o descartar ejecución.",
    },
    {
      title: `Claramente por encima de ${formatNumber(strike)} USD`,
      level: "bajo",
      body: "Si el precio se mantiene claramente por encima del strike, sube la probabilidad relativa de ejercicio de warrants y baja la necesidad de explicar todo por ATM.",
      helper:
        warrantProb != null || atmProb != null
          ? `Foto táctica actual: warrants ${warrantProb == null ? "—" : pct(warrantProb)} · ATM ${atmProb == null ? "—" : pct(atmProb)}.`
          : "La comparación táctica entre warrants y ATM se refuerza cuando el mercado aguanta por encima del strike.",
    },
  ];

  if (typeof close === "number") {
    const currentZone =
      close < strike * 0.97
        ? scenarioRows[0].title
        : close > strike * 1.03
          ? scenarioRows[2].title
          : scenarioRows[1].title;
    scenarioRows.unshift({
      title: "Zona actual",
      level: "medio",
      body: `El último cierre disponible fue ${formatNumber(close)} USD. Eso coloca la cotización actualmente en la zona: ${currentZone}.`,
      helper: "Úsalo como referencia para leer si el flujo reciente cuadra más con ATM, warrants o mercado.",
    });
  }

  return scenarioRows;
};

const buildActionPlan = ({
  warrants,
  latestBar,
  latestFeature,
  latestSignal,
  sellingPressureBreakdown,
  warrantExecutionSignal,
  atmUsageSignal,
}) => {
  const strike = warrants.warrant_exercise_price?.value;
  const close = latestBar?.close;
  const relVol = latestFeature?.relative_volume_20d;
  const dominant = sellingPressureBreakdown?.dominant ?? "sin lectura";
  const warrantProb = warrantExecutionSignal?.probability ?? null;
  const atmProb = atmUsageSignal?.probability ?? null;
  const isAboveStrike =
    typeof strike === "number" && typeof close === "number" ? close > strike * 1.03 : false;
  const isNearStrike =
    typeof strike === "number" && typeof close === "number"
      ? close >= strike * 0.97 && close <= strike * 1.03
      : false;
  const highVolume = typeof relVol === "number" && relVol > 1.5;
  const hasFreshFiling = Boolean(latestSignal);

  const immediateReview =
    (isAboveStrike && highVolume && dominant === "warrants") ||
    (hasFreshFiling && highVolume) ||
    ((warrantProb ?? 0) >= 0.6 && dominant === "warrants");

  const closeWatch =
    (!immediateReview && isNearStrike) ||
    (!immediateReview && dominant === "ATM") ||
    (!immediateReview && ((atmProb ?? 0) >= 0.5 || (warrantProb ?? 0) >= 0.45));

  const quietMonitor = !immediateReview && !closeWatch;

  return [
    {
      title: "No hacer nada",
      level: quietMonitor ? "bajo" : "medio",
      body:
        quietMonitor
          ? "Hoy el tablero no obliga a mover nada. Las señales siguen mezcladas o sin confirmación suficiente como para justificar una revisión urgente."
          : "Este estado queda en segundo plano mientras otras señales piden más atención.",
      helper:
        typeof relVol === "number"
          ? `Más probable cuando el volumen relativo siga contenido (${relVol.toFixed(2)}x) y el precio no rompa claramente la zona del strike.`
          : "Más probable cuando precio, volumen y filings no añadan confirmación nueva.",
    },
    {
      title: "Vigilar de cerca",
      level: closeWatch ? "medio" : "bajo",
      body:
        closeWatch
          ? "Es el estado más razonable cuando el precio ronda el strike, todavía no está claro qué pesa más o una de las dos vías empieza a destacar."
          : "Queda como estado intermedio si aparece fricción cerca del strike o sube el volumen sin confirmación completa.",
      helper: `Ahora mismo pesa especialmente si domina ${dominant} y las probabilidades están en warrants ${warrantProb == null ? "—" : pct(warrantProb)} / ATM ${atmProb == null ? "—" : pct(atmProb)}.`,
    },
    {
      title: "Revisar inmediatamente",
      level: immediateReview ? "alto" : "medio",
      body:
        immediateReview
          ? "La combinación actual ya justifica revisión inmediata: hay suficientes señales coincidiendo como para rehacer el análisis, el memo y la vigilancia del flujo."
          : "Se activa si coinciden ruptura clara sobre el strike, volumen > 1,5x, filing fresco o desplazamiento nítido hacia warrants/ATM.",
      helper:
        hasFreshFiling
          ? `Último filing relevante: ${latestSignal.form} del ${formatDateEs(latestSignal.filing_date)}. Si además el volumen acelera, conviene revisar en el acto.`
          : "Sin filing nuevo, este estado depende más de precio, volumen y cambio en lo que pesa más.",
    },
  ];
};

const buildTodayStatus = ({
  latestBar,
  warrants,
  latestFeature,
  latestSignal,
  sellingPressureBreakdown,
  actionPlan,
  regimeShiftSummary,
}) => {
  const close = latestBar?.close;
  const strike = warrants.warrant_exercise_price?.value;
  const relVol = latestFeature?.relative_volume_20d;
  const dominant = sellingPressureBreakdown?.dominant ?? "sin lectura";
  const activePlan =
    actionPlan.find((item) => item.level === "alto" && item.title === "Revisar inmediatamente") ??
    actionPlan.find((item) => item.level === "medio" && item.title === "Vigilar de cerca") ??
    actionPlan.find((item) => item.title === "No hacer nada") ??
    actionPlan[0];

  const title =
    activePlan?.title === "Revisar inmediatamente"
      ? "Estado hoy: revisar inmediatamente"
      : activePlan?.title === "Vigilar de cerca"
        ? "Estado hoy: vigilar de cerca"
        : "Estado hoy: sin cambios";

  const level =
    activePlan?.title === "Revisar inmediatamente"
      ? "high"
      : activePlan?.title === "Vigilar de cerca"
        ? "medium"
        : "low";

  const bodyParts = [];
  if (typeof close === "number" && typeof strike === "number") {
    bodyParts.push(`Cierre ${formatNumber(close)} USD frente a strike ${formatNumber(strike)} USD.`);
  }
  if (typeof relVol === "number") {
    bodyParts.push(`Volumen ${relVol.toFixed(2)}x.`);
  }
  bodyParts.push(`Ahora pesa más ${dominant}.`);
  if (latestSignal) {
    bodyParts.push(`Último filing: ${latestSignal.form} del ${formatDateEs(latestSignal.filing_date)}.`);
  }
  bodyParts.push(activePlan?.body ?? "Sin conclusión operativa suficiente.");

  return {
    title,
    body: bodyParts.join(" "),
    level,
  };
};

const buildRulesEngine = ({
  warrants,
  latestBar,
  latestFeature,
  latestSignal,
  treasury,
  warrantExecutionSignal,
  atmUsageSignal,
  sellingPressureBreakdown,
}) => {
  const strike = warrants.warrant_exercise_price?.value;
  const close = latestBar?.close;
  const relVol = latestFeature?.relative_volume_20d;
  const atmRemainingRatio = treasury.atm_remaining_ratio_estimated?.value;
  const dominant = sellingPressureBreakdown?.dominant ?? "sin lectura";

  const distanceToStrikePct =
    typeof strike === "number" && typeof close === "number" && strike !== 0
      ? ((close - strike) / strike) * 100
      : null;

  const warrantRules = [
    {
      active: distanceToStrikePct != null && distanceToStrikePct > 3,
      text: distanceToStrikePct == null
        ? "Precio vs strike no estructurado."
        : `Precio ${distanceToStrikePct > 0 ? "por encima" : "por debajo"} del strike en ${Math.abs(distanceToStrikePct).toFixed(1)}%.`,
    },
    {
      active: (warrantExecutionSignal?.probability ?? 0) >= 0.45,
      text: `Probabilidad táctica de warrants ${warrantExecutionSignal?.probability == null ? "no disponible" : pct(warrantExecutionSignal.probability)}.`,
    },
    {
      active: dominant === "warrants",
      text: `Dominante reciente: ${dominant}.`,
    },
  ];

  const atmRules = [
    {
      active: typeof atmRemainingRatio === "number" && atmRemainingRatio > 0.5,
      text: typeof atmRemainingRatio === "number"
        ? `ATM remanente ${pct(atmRemainingRatio)}.`
        : "ATM remanente no estructurado.",
    },
    {
      active: (atmUsageSignal?.probability ?? 0) >= 0.45,
      text: `Probabilidad táctica de ATM ${atmUsageSignal?.probability == null ? "no disponible" : pct(atmUsageSignal.probability)}.`,
    },
    {
      active: dominant === "ATM",
      text: `Dominante reciente: ${dominant}.`,
    },
  ];

  const marketRules = [
    {
      active: typeof relVol === "number" && relVol <= 1.1,
      text: typeof relVol === "number"
        ? `Volumen relativo contenido (${relVol.toFixed(2)}x).`
        : "Volumen relativo no estructurado.",
    },
    {
      active: latestSignal == null,
      text: latestSignal
        ? `Hay filing relevante reciente (${latestSignal.form} del ${formatDateEs(latestSignal.filing_date)}).`
        : "No hay filing fresco que fuerce reinterpretación inmediata.",
    },
    {
      active: dominant === "técnica/mercado",
      text: `Dominante reciente: ${dominant}.`,
    },
  ];

  const groups = [
    { title: "Reglas que empujan a warrants", tone: "bajo", items: warrantRules },
    { title: "Reglas que empujan a ATM", tone: "medio", items: atmRules },
    { title: "Reglas que dejan la lectura en mercado/zona gris", tone: "alto", items: marketRules },
  ];

  return groups.map((group) => {
    const activeCount = group.items.filter((item) => item.active).length;
    return {
      title: group.title,
      tone: group.tone,
      activeCount,
      totalCount: group.items.length,
      items: group.items,
    };
  });
};

const buildSignalHorizons = ({
  sellingPressureTimeline,
  forecastPackage,
}) => {
  const sliceStats = (rows) => {
    if (!rows.length) {
      return { dominant: "sin lectura", margin: 0, warrants: 0, atm: 0, technical: 0 };
    }
    const avg = rows.reduce((acc, row) => {
      acc.warrants += row.warrantsShare ?? 0;
      acc.atm += row.atmShare ?? 0;
      acc.technical += row.technicalShare ?? 0;
      return acc;
    }, { warrants: 0, atm: 0, technical: 0 });
    avg.warrants /= rows.length;
    avg.atm /= rows.length;
    avg.technical /= rows.length;
    const ordered = [
      { label: "warrants", value: avg.warrants },
      { label: "ATM", value: avg.atm },
      { label: "técnica/mercado", value: avg.technical },
    ].sort((a, b) => b.value - a.value);
    return {
      dominant: ordered[0]?.label ?? "sin lectura",
      margin: Math.max(0, (ordered[0]?.value ?? 0) - (ordered[1]?.value ?? 0)),
      warrants: avg.warrants,
      atm: avg.atm,
      technical: avg.technical,
    };
  };

  const last3 = sliceStats(sellingPressureTimeline.slice(-3));
  const last10 = sliceStats(sellingPressureTimeline.slice(-10));
  const longBias = forecastPackage.horizon_20_60d?.value ?? "—";
  const shortBias = forecastPackage.horizon_1_20d?.value ?? "—";

  return [
    {
      title: "1–3 sesiones",
      level: last3.margin >= 0.12 ? "alto" : last3.margin >= 0.06 ? "medio" : "bajo",
      body: `Domina ${last3.dominant} con un gap medio de ${(last3.margin * 100).toFixed(1)} pp.`,
      helper: `Warrants ${pct(last3.warrants)} · ATM ${pct(last3.atm)} · técnica ${pct(last3.technical)}.`,
    },
    {
      title: "5–10 sesiones",
      level: last10.margin >= 0.12 ? "alto" : last10.margin >= 0.06 ? "medio" : "bajo",
      body: `En la ventana reciente más amplia domina ${last10.dominant} con un gap medio de ${(last10.margin * 100).toFixed(1)} pp.`,
      helper: `Sesgo de paquete 1–20d: ${shortBias}.`,
    },
    {
      title: "20–60 sesiones",
      level: forecastPackage.confidence_label === "high" ? "alto" : forecastPackage.confidence_label === "medium" ? "medio" : "bajo",
      body: `La lectura más estructural del paquete de previsión sigue en ${longBias}.`,
      helper: `Separa el ruido táctico de corto plazo de la tendencia más lenta esperada a medio plazo.`,
    },
  ];
};

const buildConflictDetector = ({
  signalHorizons,
  forecastPackage,
  sellingPressureBreakdown,
  warrantExecutionSignal,
  atmUsageSignal,
}) => {
  const shortHorizon = signalHorizons[0];
  const mediumHorizon = signalHorizons[1];
  const longHorizon = signalHorizons[2];
  const dominantNow = sellingPressureBreakdown?.dominant ?? "sin lectura";
  const longBias = forecastPackage.primary_bias;
  const warrantProb = warrantExecutionSignal?.probability ?? null;
  const atmProb = atmUsageSignal?.probability ?? null;

  const tacticalVsMediumConflict =
    shortHorizon?.body && mediumHorizon?.body && shortHorizon.body !== mediumHorizon.body &&
    shortHorizon.body.includes("Domina") && mediumHorizon.body.includes("domina") &&
    !shortHorizon.body.toLowerCase().includes((mediumHorizon.body.match(/domina ([^ ]+)/i)?.[1] ?? "").toLowerCase());

  const tacticalVsStructuralConflict =
    (dominantNow === "warrants" && longBias === "downside") ||
    (dominantNow === "ATM" && longBias === "upside");

  const sourceConflict =
    warrantProb != null && atmProb != null && Math.abs(warrantProb - atmProb) < 0.08;

  return [
    {
      title: "Corto vs ventana reciente",
      level: tacticalVsMediumConflict ? "alto" : "bajo",
      body: tacticalVsMediumConflict
        ? "La lectura de 1–3 sesiones no coincide con la de 5–10 sesiones. Conviene tratar el corto plazo como transición."
        : "La lectura de 1–3 sesiones y la de 5–10 sesiones van en la misma dirección.",
      helper: `${shortHorizon?.title ?? "—"} frente a ${mediumHorizon?.title ?? "—"}.`,
    },
    {
      title: "Táctico vs estructural",
      level: tacticalVsStructuralConflict ? "medio" : "bajo",
      body: tacticalVsStructuralConflict
        ? `El dominante táctico actual (${dominantNow}) no encaja del todo con el sesgo estructural del paquete (${longHorizon?.body ?? "—"}).`
        : "La lectura táctica no contradice de forma importante el sesgo más estructural.",
      helper: `Dominante actual: ${dominantNow} · sesgo estructural: ${forecastPackage.horizon_20_60d?.value ?? "—"}.`,
    },
    {
      title: "ATM vs warrants",
      level: sourceConflict ? "medio" : "bajo",
      body: sourceConflict
        ? "ATM y warrants están demasiado cerca entre sí. No conviene apoyarse demasiado en una sola explicación."
        : "Una de las dos fuentes ya pesa más y la lectura es menos ambigua.",
      helper: `Warrants ${warrantProb == null ? "—" : pct(warrantProb)} · ATM ${atmProb == null ? "—" : pct(atmProb)}.`,
    },
  ];
};

const buildQuickRead = ({ capital, warrants, treasury, facts }) => {
  const items = [];
  const overhang = capital.warrant_overhang_ratio.value;
  const exercised = capital.exercised_vs_registered_ratio.value;
  const atmMax = facts.facts.find((fact) => fact.fact_type === "atm_capacity_max_gross_sales");
  const atmPrior = facts.facts.find((fact) => fact.fact_type === "atm_capacity_prior");
  const atmRemaining = treasury?.atm_capacity_remaining_estimated?.value;

  if (typeof overhang === "number") {
    items.push({
      title: "Overhang todavía elevado",
      body: `Los warrants restantes equivalen aproximadamente al ${pct(overhang)} de las acciones en circulación.`,
    });
  }

  if (typeof exercised === "number") {
    items.push({
      title: "Parte material ya ejercida",
      body: `Ya se ha ejercido aproximadamente el ${pct(exercised)} de las acciones registradas ligadas a warrants.`,
    });
  }

  if (atmMax && atmPrior) {
    items.push({
      title: "ATM ampliado",
      body: `La capacidad máxima ATM pasó de ${formatNumber(atmPrior.numeric_value)} a ${formatNumber(atmMax.numeric_value)} millones USD.`,
    });
  }

  if (typeof atmRemaining === "number") {
    items.push({
      title: "ATM remanente estimado",
      body: `Quedarían aproximadamente ${formatNumber(atmRemaining)} millones USD de capacidad ATM por usar.`,
    });
  }

  if (warrants.warrants_exercised_gross_proceeds.value != null) {
    items.push({
      title: "Entrada de caja observada por ejercicios",
      body: `El 8-K del 30 de junio de 2026 reporta aproximadamente ${formatNumber(warrants.warrants_exercised_gross_proceeds.value)} millones USD brutos por ejercicios.`,
    });
  }

  return items;
};

const buildDrivers = ({ capital, warrants, treasury, facts }) => {
  const items = [];
  const overhang = capital.warrant_overhang_ratio.value;
  const exercised = capital.exercised_vs_registered_ratio.value;
  const remaining = capital.remaining_registered_warrant_shares.value;
  const proceeds = warrants.warrants_exercised_gross_proceeds.value;
  const atmMax = facts.facts.find((fact) => fact.fact_type === "atm_capacity_max_gross_sales");
  const atmRemaining = treasury?.atm_capacity_remaining_estimated?.value;

  if (typeof overhang === "number") {
    items.push({
      title: "Overhang potencial por warrants",
      level: overhang >= 0.5 ? "alto" : "medio",
      body: `Quedan aproximadamente ${formatNumber(remaining)} acciones ligadas a warrants, equivalentes a ${pct(overhang)} del total en circulación.`,
    });
  }

  if (atmMax) {
    items.push({
      title: "Capacidad adicional de financiación vía ATM",
      level: "medio",
      body:
        typeof atmRemaining === "number"
          ? `La capacidad máxima ATM es de ${formatNumber(atmMax.numeric_value)} millones USD; quedarían aproximadamente ${formatNumber(atmRemaining)} millones USD por usar.`
          : `La capacidad máxima ATM es de ${formatNumber(atmMax.numeric_value)} millones USD y sigue abierta como vía adicional de financiación.`,
    });
  }

  if (typeof exercised === "number") {
    items.push({
      title: "Monetización ya observable",
      level: exercised >= 0.2 ? "medio" : "bajo",
      body: `Ya se observa ejercicio sobre aproximadamente el ${pct(exercised)} de las acciones registradas seguidas aquí.`,
    });
  }

  if (typeof proceeds === "number") {
    items.push({
      title: "Entrada de caja observada",
      level: "bajo",
      body: `Los ejercicios reportados aportan aproximadamente ${formatNumber(proceeds)} millones USD brutos, positivo para liquidez pero insuficiente por sí solo.`,
    });
  }

  return items;
};

const buildRatioCharts = ({ capital, warrants }) => {
  const remaining = capital.remaining_registered_warrant_shares.value;
  const outstanding = capital.common_stock_outstanding.value;
  const exercised = capital.warrants_exercised_shares?.value ?? warrants.warrants_exercised_shares.value;
  const registered = capital.warrant_share_registration?.value ?? warrants.warrant_share_registration.value;
  const proceeds = warrants.warrants_exercised_gross_proceeds.value;
  const exercisePrice = warrants.warrant_exercise_price.value;

  return [
    {
      label: "Warrants restantes vs acciones",
      valueText: `${formatNumber(remaining)} / ${formatNumber(outstanding)} acciones`,
      ratio: typeof capital.warrant_overhang_ratio.value === "number" ? capital.warrant_overhang_ratio.value : 0,
      helper: `${pct(capital.warrant_overhang_ratio.value)} del total en circulación.`,
    },
    {
      label: "Warrants ejercidos vs registrados",
      valueText: `${formatNumber(exercised)} / ${formatNumber(registered)} acciones`,
      ratio: typeof capital.exercised_vs_registered_ratio.value === "number" ? capital.exercised_vs_registered_ratio.value : 0,
      helper: `${pct(capital.exercised_vs_registered_ratio.value)} ya ejercido.`,
    },
    {
      label: "Ingresos brutos por ejercicios",
      valueText: `${formatNumber(proceeds)} millones USD`,
      ratio: proceeds != null ? Math.min(proceeds / 10, 1) : 0,
      helper: `Precio de ejercicio: $${formatNumber(exercisePrice)} por acción.`,
    },
  ];
};

const buildAtmProgressSummary = (treasury) => {
  const max = treasury.atm_capacity_max_gross_sales.value;
  const used = treasury.atm_gross_sales_consumed_estimated.value;
  const remaining = treasury.atm_capacity_remaining_estimated.value;
  const usedRatio = treasury.atm_consumed_ratio_estimated?.value;
  const remainingRatio = treasury.atm_remaining_ratio_estimated?.value;

  if (
    typeof max !== "number" &&
    typeof used !== "number" &&
    typeof remaining !== "number"
  ) {
    return "";
  }

  const usedWidth = Math.max(0, Math.min(typeof usedRatio === "number" ? usedRatio : 0, 1)) * 100;
  const remainingWidth = Math.max(0, Math.min(typeof remainingRatio === "number" ? remainingRatio : (100 - usedWidth) / 100, 1)) * 100;
  const atmState =
    typeof remainingRatio !== "number"
      ? { label: "sin lectura clara", tone: "medium", help: "Todavía no hay suficiente estructura para cuantificar bien lo que queda.", implication: "No permite sacar una conclusión firme sobre la presión ATM." }
      : remainingRatio >= 0.75
        ? { label: "queda mucho ATM", tone: "low", help: "Sigue quedando una parte amplia de la capacidad ATM por usar.", implication: "ATM sigue siendo una vía de presión relevante si la compañía necesita seguir financiándose." }
        : remainingRatio >= 0.4
          ? { label: "ATM ya parcialmente consumido", tone: "medium", help: "Ya se ha usado una parte relevante, pero todavía queda capacidad material.", implication: "ATM aún puede pesar, pero ya no domina tanto como al inicio." }
          : { label: "queda poco ATM", tone: "high", help: "La capacidad ATM restante ya es reducida frente al total observado.", implication: "ATM ya parece menos determinante como fuente adicional de presión." };

  return `
    <article class="chart-card atm-progress-card">
      <div class="chart-head">
        <div class="chart-label">Seguimiento ATM</div>
        <div class="chart-value">${typeof remaining === "number" ? `$${formatNumber(remaining)}M` : "—"}</div>
      </div>
      <div class="semaphore-level ${atmState.tone}" style="margin-bottom:10px">${atmState.label}</div>
      <div class="card-help" style="margin-bottom:10px">
        ${typeof used === "number" ? `Usado: $${formatNumber(used)}M` : "Usado: —"} ·
        ${typeof max === "number" ? `Capacidad total: $${formatNumber(max)}M` : "Capacidad total: —"}
      </div>
      <div class="bar-track">
        <div class="bar-fill" style="width: ${usedWidth}%; background: #ff922b"></div>
      </div>
      <div class="bar-track" style="margin-top:8px">
        <div class="bar-fill" style="width: ${remainingWidth}%; background: #74c0fc"></div>
      </div>
      <div class="card-help" style="margin-top:10px">
        ${typeof usedRatio === "number" ? `${pct(usedRatio)} usado` : "— usado"} ·
        ${typeof remainingRatio === "number" ? `${pct(remainingRatio)} restante` : "— restante"}
      </div>
      <div class="subtle" style="margin-top:8px">${atmState.help}</div>
      <div class="card-help" style="margin-top:8px">${atmState.implication}</div>
    </article>
  `;
};

const buildExecutiveAlerts = ({ capital, treasury }) => {
  const alerts = [];
  const overhang = capital.warrant_overhang_ratio.value;
  const runway = treasury.runway_months.value;
  const fundingStatus = treasury.funding_pressure_status.value;
  const atmCapacity = treasury.atm_capacity_max_gross_sales.value;
  const atmRemaining = treasury.atm_capacity_remaining_estimated?.value;

  if (typeof runway === "number") {
    alerts.push({
      level: runway < 6 ? "high" : runway < 12 ? "medium" : "low",
      title: runway < 6 ? "Runway por debajo de seis meses" : "Runway visible",
      body: `El runway estimado es de aproximadamente ${formatMonths(runway)}.`,
    });
  }

  if (typeof overhang === "number" && overhang >= 0.5) {
    alerts.push({
      level: "high",
      title: "Overhang de warrants material",
      body: `Los warrants restantes equivalen aproximadamente al ${pct(overhang)} de las acciones en circulación.`,
    });
  }

  if (typeof atmCapacity === "number") {
    alerts.push({
      level: "medium",
      title: "ATM todavía disponible",
      body:
        typeof atmRemaining === "number"
          ? `La línea ATM autorizada asciende a ${formatNumber(atmCapacity)} millones USD y quedarían aproximadamente ${formatNumber(atmRemaining)} millones USD por usar.`
          : `Sigue abierta una vía ATM documentada por hasta ${formatNumber(atmCapacity)} millones USD.`,
    });
  }

  if (fundingStatus) {
    alerts.push({
      level: fundingStatus === "presion_de_financiacion_alta" ? "high" : "medium",
      title: "Presión de financiación",
      body: `${humanize(fundingStatus, statusValueLabels)}.`,
    });
  }

  return alerts;
};

const buildExecutiveSemaphores = ({ capital, treasury, forecastPackage, regimeShiftSummary, nextSessionsOutlook }) => {
  const runway = treasury.runway_months.value;
  const overhang = capital.warrant_overhang_ratio.value;
  const bias = forecastPackage.primary_bias;
  const forecastTone = nextSessionsOutlook?.headlineCards?.[0]?.tone ?? null;
  const forecastRange = nextSessionsOutlook?.headlineCards?.[0]?.value ?? null;
  const forecastKicker = nextSessionsOutlook?.headlineCards?.[0]?.kicker ?? null;
  const forecastHelper = nextSessionsOutlook?.headlineCards?.[0]?.helper ?? null;

  const liquidityLevel =
    typeof runway !== "number" ? "medium" : runway < 6 ? "high" : runway < 9 ? "medium" : "low";
  const dilutionLevel =
    typeof overhang !== "number" ? "medium" : overhang >= 0.5 ? "high" : overhang >= 0.25 ? "medium" : "low";
  const biasLevel =
    forecastTone === "bear" ? "high" :
    forecastTone === "bull" ? "low" :
    bias === "downside" ? "high" : bias === "neutral" ? "medium" : "low";
  return [
    {
      label: "Liquidez",
      level: liquidityLevel,
      target: "section-treasury",
      value: typeof runway === "number" ? formatMonths(runway) : "no estructurada",
      help:
        typeof runway === "number"
          ? `Runway estimado con la caja observada y el burn prorrateado.`
          : "Todavía falta estructura suficiente para cuantificar la liquidez con más precisión.",
    },
    {
      label: "Dilución",
      level: dilutionLevel,
      target: "section-capital",
      value: typeof overhang === "number" ? pct(overhang) : "indeterminada",
      help:
        typeof overhang === "number"
          ? `Overhang de warrants frente a acciones ordinarias en circulación.`
          : "No hay relación estructurada suficiente para medir presión de dilución.",
    },
    {
      label: "Dirección probable",
      level: biasLevel,
      target: "section-next-sessions",
      value: nextSessionsOutlook?.headlineCards?.[0]?.value ?? forecastKicker ?? humanize(bias, biasLabels),
      help: forecastRange
        ? `Precio probable 1–3 sesiones: ${nextSessionsOutlook?.headlineCards?.[1]?.value ?? forecastRange}.`
        : `Lectura resumida del paquete de previsión actual.`,
    },
  ];
};

const buildExecutiveHeadline = ({ capital, treasury, forecastPackage, regimeShiftSummary, nextSessionsOutlook }) => {
  const runway = treasury.runway_months.value;
  const overhang = capital.warrant_overhang_ratio.value;
  const bias = forecastPackage.primary_bias;
  const forecastKicker = nextSessionsOutlook?.headlineCards?.[0]?.kicker ?? null;
  const forecastHelper = nextSessionsOutlook?.headlineCards?.[0]?.helper ?? "";
  const forecastRange = nextSessionsOutlook?.headlineCards?.[0]?.value ?? null;

  const mainText = nextSessionsOutlook?.headlineCards?.[0]?.value ?? "";
  if (mainText.includes("siga débil")) {
    return "valor débil";
  }
  if (mainText.includes("subida corta")) {
    return "subida corta";
  }
  if (mainText.includes("niveles actuales")) {
    return "sin gran cambio";
  }
  if (forecastKicker && forecastRange) {
    return forecastRange;
  }

  if (typeof runway === "number" && runway < 6 && typeof overhang === "number" && overhang >= 0.5) {
    return "presión alta: liquidez ajustada y dilución relevante";
  }
  if (regimeShiftSummary.includes("warrants/reset")) {
    return "deriva táctica hacia warrants/reset";
  }
  if (regimeShiftSummary.includes("más a ATM")) {
    return "deriva táctica hacia ATM";
  }
  if (bias === "downside") {
    return "sesgo bajista con dependencia de financiación";
  }
  if (typeof runway === "number" && runway >= 9) {
    return "lectura más estable, pero aún sensible a ejecución";
  }
  return "caso abierto con señales mixtas";
};

const buildExecutiveTimeline = ({ facts }) => {
  const factsByType = new Map(facts.facts.map((fact) => [fact.fact_type, fact]));
  const registration = factsByType.get("warrant_share_registration");
  const exercisePrice = factsByType.get("warrant_exercise_price");
  const atmMax = factsByType.get("atm_capacity_max_gross_sales");
  const atmPrior = factsByType.get("atm_capacity_prior");
  const cash = factsByType.get("cash_and_cash_equivalents");
  const proceeds = factsByType.get("warrants_exercised_gross_proceeds");
  const exercisedShares = factsByType.get("warrants_exercised_shares");
  const outstanding = factsByType.get("common_stock_outstanding");

  return [
    {
      date: registration?.filing_date ?? "2026-04-14",
      form: registration?.form ?? "424B3",
      title: "Base de warrants visible",
      target: "section-warrants",
      body: `Se registran ${formatNumber(registration?.numeric_value)} acciones ligadas a warrants con precio de ejercicio de $${formatNumber(exercisePrice?.numeric_value)}.`,
    },
    {
      date: atmMax?.filing_date ?? "2026-05-14",
      form: atmMax?.form ?? "10-Q",
      title: "ATM ampliado y caja observada",
      target: "section-treasury",
      body: `La capacidad ATM sube de ${formatNumber(atmPrior?.numeric_value)} a ${formatNumber(atmMax?.numeric_value)} M USD y la caja reportada se sitúa en ${formatThousandsUsdAsMillions(cash?.numeric_value)}.`,
    },
    {
      date: proceeds?.filing_date ?? "2026-06-30",
      form: proceeds?.form ?? "8-K",
      title: "Ejercicio de warrants ya materializado",
      target: "section-facts",
      body: `Se observan ${formatNumber(exercisedShares?.numeric_value)} acciones ejercidas, ${formatNumber(proceeds?.numeric_value)} M USD brutos y ${formatNumber(outstanding?.numeric_value)} acciones ordinarias en circulación.`,
    },
  ];
};

const attachScrollNav = () => {
  const quickNavPanel = document.querySelector(".quick-nav-panel");
  const focusSection = (target) => {
    if (!target) return;
    target.classList.add("section-focus");
    window.setTimeout(() => target.classList.remove("section-focus"), 1800);
  };
  const targetButtons = Array.from(document.querySelectorAll("[data-target-section]"));
  const setCurrentSection = (sectionId) => {
    targetButtons.forEach((button) => {
      button.classList.toggle("current", button.dataset.targetSection === sectionId);
    });
  };

  targetButtons.forEach((element) => {
    const scrollToTarget = () => {
      const target = document.getElementById(element.dataset.targetSection);
      target?.scrollIntoView({ behavior: "smooth", block: "start" });
      focusSection(target);
      setCurrentSection(element.dataset.targetSection);
    };
    element.addEventListener("click", scrollToTarget);
    element.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        scrollToTarget();
      }
    });
  });

  document.querySelectorAll("[data-scroll-top]").forEach((element) => {
    const scrollTop = () => {
      window.scrollTo({ top: 0, behavior: "smooth" });
      const hero = document.querySelector(".hero");
      focusSection(hero);
    };
    element.addEventListener("click", scrollTop);
    element.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        scrollTop();
      }
    });
  });

  const sections = targetButtons
    .map((button) => document.getElementById(button.dataset.targetSection))
    .filter(Boolean);

  if ("IntersectionObserver" in window && sections.length) {
    const observer = new IntersectionObserver((entries) => {
      const visible = entries
        .filter((entry) => entry.isIntersecting)
        .sort((a, b) => b.intersectionRatio - a.intersectionRatio)[0];
      if (visible?.target?.id) setCurrentSection(visible.target.id);
    }, {
      root: null,
      rootMargin: "-20% 0px -55% 0px",
      threshold: [0.2, 0.35, 0.5, 0.7],
    });

    sections.forEach((section) => observer.observe(section));
  }

  if (quickNavPanel) {
    const syncCompactNav = () => {
      quickNavPanel.classList.toggle("compact", window.scrollY > 220);
    };
    syncCompactNav();
    window.addEventListener("scroll", syncCompactNav, { passive: true });
  }
};

const attachViewMode = () => {
  const buttons = Array.from(document.querySelectorAll("[data-view-mode]"));
  const navButtons = Array.from(document.querySelectorAll("[data-target-section]"));
  if (!buttons.length) return;

  const syncQuickNav = () => {
    navButtons.forEach((button) => {
      const target = document.getElementById(button.dataset.targetSection);
      const isHidden = !target || window.getComputedStyle(target).display === "none";
      button.classList.toggle("nav-hidden", isHidden);
      button.disabled = isHidden;
    });
  };

  const applyMode = (mode) => {
    document.body.classList.remove("view-all", "view-tactical", "view-research");
    document.body.classList.add(mode === "tactical" ? "view-tactical" : mode === "research" ? "view-research" : "view-all");
    buttons.forEach((button) => button.classList.toggle("active", button.dataset.viewMode === mode));
    syncQuickNav();
    try {
      localStorage.setItem("mqfs_view_mode", mode);
    } catch (error) {}
  };

  let initialMode = "tactical";
  try {
    initialMode = localStorage.getItem("mqfs_view_mode") || "tactical";
  } catch (error) {}

  applyMode(initialMode);
  buttons.forEach((button) => {
    button.addEventListener("click", () => applyMode(button.dataset.viewMode || "all"));
  });
};

const attachFactDetail = (facts) => {
  const rows = document.querySelectorAll("[data-fact-index]");
  const detail = document.getElementById("factDetail");

  const renderFactDetail = (index) => {
    const fact = facts[index];
    if (!fact) return;

    rows.forEach((row) => row.classList.toggle("active", Number(row.dataset.factIndex) === index));

    detail.innerHTML = `
      <article class="fact-detail-card">
        <div class="panel-header">
          <div>
            <h3>${humanize(fact.fact_type, factTypeLabels)}</h3>
            <p class="subtle">${fact.filing_date} · ${fact.form} · ${fact.accession_number}</p>
          </div>
          <span>${badge(fact.semantic_status)}</span>
        </div>
        <div class="grid grid-3">
          <div class="card">
            <div class="card-label">Valor extraído</div>
            <div class="card-value">${formatNumber(fact.numeric_value ?? fact.value_text)}</div>
            <div class="card-help">${unitText(fact.unit)}</div>
          </div>
          <div class="card">
            <div class="card-label">Qué nos dice</div>
            <div class="subtle">${factNarrative(fact)}</div>
          </div>
          <div class="card">
            <div class="card-label">Por qué importa</div>
            <div class="subtle">${factImpact(fact)}</div>
          </div>
        </div>
        <div class="fact-detail-actions">
          <a href="${fact.evidence_url}" target="_blank" rel="noreferrer">Abrir evidencia en la SEC</a>
        </div>
      </article>
    `;
  };

  rows.forEach((row) => {
    const open = () => renderFactDetail(Number(row.dataset.factIndex));
    row.addEventListener("click", open);
    row.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        open();
      }
    });
  });

  renderFactDetail(0);
};

const buildScenarios = ({ treasury, capital }) => {
  const runway = treasury.runway_months.value;
  const overhang = capital.warrant_overhang_ratio.value;
  const base = typeof runway === "number" ? runway : null;
  return [
    {
      title: "Escenario base",
      status: "visible",
      body:
        base == null
          ? "Todavía no hay suficiente estructura para construir un escenario base cuantificado."
          : `Manteniendo el burn trimestral observado, el runway estimado ronda ${formatMonths(base)}.`,
    },
    {
      title: "Escenario de alivio por financiación",
      status: "condicional",
      body:
        treasury.atm_capacity_max_gross_sales.value == null
          ? "Falta cuantificación suficiente de capacidad adicional."
          : `Si la capacidad ATM observada se utilizara con éxito, la flexibilidad financiera aumentaría, aunque a costa de riesgo potencial de dilución.`,
    },
    {
      title: "Escenario de presión estructural",
      status: "riesgo",
      body:
        typeof overhang === "number" && overhang >= 0.5
          ? `Con un overhang de warrants de ${pct(overhang)}, la estructura puede seguir tensionada incluso aunque entre caja adicional.`
          : "La presión estructural por warrants no parece extrema con la evidencia actual.",
    },
  ];
};

const calculateScenario = ({ treasury, warrants, atmUsagePct, warrantUsagePct }) => {
  const baseCash = treasury.cash_balance.value;
  const baseBurn = treasury.burn_rate.value;
  const atmCapacity = treasury.atm_capacity_max_gross_sales.value;
  const remainingWarrants = warrants.remaining_registered_warrant_shares.value;
  const commonOutstanding = warrants.common_stock_outstanding?.value ?? null;
  const exercisePrice = warrants.warrant_exercise_price.value;
  if (
    typeof baseCash !== "number" ||
    typeof baseBurn !== "number" ||
    typeof atmCapacity !== "number" ||
    typeof remainingWarrants !== "number" ||
    typeof exercisePrice !== "number"
  ) {
    return { runway: null, addedFunding: null, atmAdd: null, warrantAdd: null, warrantSharesIssued: null, dilutionRatio: null };
  }

  const atmAdd = atmCapacity * (atmUsagePct / 100) * 1000; // ATM in thousands USD
  const warrantAdd = remainingWarrants * (warrantUsagePct / 100) * exercisePrice / 1000; // convert USD to thousands
  const totalAdded = atmAdd + warrantAdd;
  const runway = (baseCash + totalAdded) / baseBurn;
  const warrantSharesIssued = remainingWarrants * (warrantUsagePct / 100);
  const dilutionRatio = typeof commonOutstanding === "number" && commonOutstanding > 0
    ? warrantSharesIssued / commonOutstanding
    : null;
  return { runway, addedFunding: totalAdded, atmAdd, warrantAdd, warrantSharesIssued, dilutionRatio };
};

const card = (label, value, helper = "", status = "") => `
  <article class="card">
    <div class="card-label">${label}</div>
    <div class="card-value">${value}</div>
    ${status ? `<div>${badge(status)}</div>` : ""}
    ${helper ? `<div class="card-help">${helper}</div>` : ""}
  </article>
`;

const buildStrikeAtmPressureCards = ({
  warrants,
  treasury,
  latestBar,
  latestFeature,
  latestTrainingRow,
  warrantExecutionSignal,
  atmUsageSignal,
}) => {
  const strike = warrants?.warrant_exercise_price?.value;
  const close = latestBar?.close ?? latestFeature?.close ?? null;
  const relVol = latestFeature?.relative_volume_20d ?? null;
  const atmRemainingRatio = treasury?.atm_remaining_ratio_estimated?.value ?? null;
  const daysSinceWarrant = latestTrainingRow?.days_since_last_warrant_signal ?? null;
  const daysSinceCapital = latestTrainingRow?.days_since_last_capital_raising_signal ?? null;
  const strikeDistancePct = typeof strike === "number" && typeof close === "number" && strike !== 0
    ? ((close - strike) / strike) * 100
    : null;

  const strikeResetScore = Math.max(0, Math.min(
    100,
    (warrantExecutionSignal?.probability ?? 0) * 55 +
    (typeof strikeDistancePct === "number" ? (strikeDistancePct >= 0 ? Math.min(strikeDistancePct * 2.2, 22) : Math.max(strikeDistancePct * 1.2, -12)) : 0) +
    (typeof relVol === "number" ? Math.min(Math.max((relVol - 1) * 18, -8), 18) : 0) +
    (typeof daysSinceWarrant === "number" && daysSinceWarrant <= 14 ? 10 : 0)
  ));

  const atmPressureScore = Math.max(0, Math.min(
    100,
    (atmUsageSignal?.probability ?? 0) * 55 +
    (typeof atmRemainingRatio === "number" ? atmRemainingRatio * 22 : 0) +
    (typeof strikeDistancePct === "number" ? (strikeDistancePct <= 3 ? 10 : strikeDistancePct > 10 ? -8 : 0) : 0) +
    (typeof daysSinceCapital === "number" && daysSinceCapital <= 30 ? 9 : 0)
  ));

  const strikeTone = strikeResetScore >= 65 ? "alta" : strikeResetScore >= 45 ? "media" : "baja";
  const atmTone = atmPressureScore >= 65 ? "alta" : atmPressureScore >= 45 ? "media" : "baja";

  return [
    card(
      "Presión strike 2,01 USD",
      `${strikeResetScore.toFixed(0)}/100`,
      strikeDistancePct == null
        ? "Sin distancia al strike disponible."
        : `Cierre ${formatNumber(close)} USD frente a strike ${formatNumber(strike)} USD (${strikeDistancePct >= 0 ? "+" : ""}${strikeDistancePct.toFixed(1)}%) · volumen ${typeof relVol === "number" ? `${relVol.toFixed(2)}x` : "—"} · tono ${strikeTone}.`,
      "inferred"
    ),
    card(
      "Presión ATM remanente",
      `${atmPressureScore.toFixed(0)}/100`,
      typeof atmRemainingRatio !== "number"
        ? "ATM remanente no estructurado."
        : `ATM remanente ${(atmRemainingRatio * 100).toFixed(1)}% · ${typeof daysSinceCapital === "number" ? `${daysSinceCapital}d desde la última señal de capital` : "sin recencia de capital"} · tono ${atmTone}.`,
      "inferred"
    ),
    card(
      "Lectura comparada",
      strikeResetScore > atmPressureScore + 8
        ? "más warrants/reset"
        : atmPressureScore > strikeResetScore + 8
          ? "más ATM"
          : "zona mixta",
      strikeResetScore > atmPressureScore + 8
        ? "La zona del strike y la foto táctica empujan relativamente más hacia hipótesis de warrants/reset."
        : atmPressureScore > strikeResetScore + 8
          ? "La capacidad ATM abierta y la proximidad de precio encajan mejor con presión de financiación vía ATM."
          : "Ambas lecturas siguen demasiado cerca; conviene tratar la señal como mixta y vigilar nuevas sesiones.",
      "inferred"
    ),
  ];
};

const buildRegimeShiftCards = (timelineRows) => {
  const sliceAvg = (rows) => {
    if (!rows.length) {
      return { warrants: 0, atm: 0, technical: 0 };
    }
    return {
      warrants: rows.reduce((sum, row) => sum + (row.warrantsShare ?? 0), 0) / rows.length,
      atm: rows.reduce((sum, row) => sum + (row.atmShare ?? 0), 0) / rows.length,
      technical: rows.reduce((sum, row) => sum + (row.technicalShare ?? 0), 0) / rows.length,
    };
  };

  const last3 = sliceAvg(timelineRows.slice(-3));
  const last10 = sliceAvg(timelineRows.slice(-10));
  const warrantsDelta = last3.warrants - last10.warrants;
  const atmDelta = last3.atm - last10.atm;
  const technicalDelta = last3.technical - last10.technical;

  const regime =
    warrantsDelta > 0.03 && warrantsDelta >= atmDelta
      ? "acercándose a warrants/reset"
      : atmDelta > 0.03 && atmDelta > warrantsDelta
        ? "acercándose a ATM"
        : technicalDelta > 0.03
          ? "más técnico/mercado"
          : "estable/mixto";

  const drift =
    regime === "acercándose a warrants/reset"
      ? `Las últimas 3 sesiones pesan ${(warrantsDelta * 100).toFixed(1)} pp más en warrants que la media de 10 sesiones.`
      : regime === "acercándose a ATM"
        ? `Las últimas 3 sesiones pesan ${(atmDelta * 100).toFixed(1)} pp más en ATM que la media de 10 sesiones.`
        : regime === "más técnico/mercado"
          ? `La parte técnica sube ${(technicalDelta * 100).toFixed(1)} pp frente a la media reciente.`
          : "No hay un desplazamiento suficientemente claro frente a la media reciente.";

  const urgency =
    regime === "acercándose a warrants/reset"
      ? "vigilar strike y volumen"
      : regime === "acercándose a ATM"
        ? "vigilar remanente ATM"
        : regime === "más técnico/mercado"
          ? "vigilar si la señal financiera se enfría"
          : "seguir observando";

  return [
    card(
      "Deriva del régimen",
      regime,
      drift,
      "inferred"
    ),
    card(
      "Últimas 3 sesiones vs 10",
      `W ${(last3.warrants * 100).toFixed(1)} / A ${(last3.atm * 100).toFixed(1)} / T ${(last3.technical * 100).toFixed(1)}`,
      `Media 10 sesiones: W ${(last10.warrants * 100).toFixed(1)} / A ${(last10.atm * 100).toFixed(1)} / T ${(last10.technical * 100).toFixed(1)}.`,
      "inferred"
    ),
    card(
      "Qué vigilar ahora",
      urgency,
      regime === "acercándose a warrants/reset"
        ? "Si el precio sigue sosteniéndose por encima o muy cerca de 2,01 USD con volumen alto, sube la convicción de lectura warrants/reset."
        : regime === "acercándose a ATM"
          ? "Si el precio no rompe limpio por encima del strike y el ATM sigue abierto, la lectura ATM gana consistencia."
          : regime === "más técnico/mercado"
            ? "Si baja el volumen relativo o desaparece la presión de financiación, el mercado puro puede estar explicando más del movimiento."
            : "Hace falta una ruptura más limpia para declarar cambio de régimen.",
      "inferred"
    ),
  ];
};

const summarizeRegimeShift = (timelineRows) => {
  const sliceAvg = (rows) => {
    if (!rows.length) return { warrants: 0, atm: 0, technical: 0 };
    return {
      warrants: rows.reduce((sum, row) => sum + (row.warrantsShare ?? 0), 0) / rows.length,
      atm: rows.reduce((sum, row) => sum + (row.atmShare ?? 0), 0) / rows.length,
      technical: rows.reduce((sum, row) => sum + (row.technicalShare ?? 0), 0) / rows.length,
    };
  };

  const last3 = sliceAvg(timelineRows.slice(-3));
  const last10 = sliceAvg(timelineRows.slice(-10));
  const warrantsDelta = last3.warrants - last10.warrants;
  const atmDelta = last3.atm - last10.atm;
  const technicalDelta = last3.technical - last10.technical;

  if (warrantsDelta > 0.03 && warrantsDelta >= atmDelta) {
    return `La deriva reciente se está acercando a un régimen más compatible con warrants/reset, con ${(warrantsDelta * 100).toFixed(1)} pp por encima de su media de 10 sesiones.`;
  }
  if (atmDelta > 0.03 && atmDelta > warrantsDelta) {
    return `La deriva reciente se está acercando más a ATM, con ${(atmDelta * 100).toFixed(1)} pp por encima de su media de 10 sesiones.`;
  }
  if (technicalDelta > 0.03) {
    return `La deriva reciente se está volviendo más técnica/mercado, con ${(technicalDelta * 100).toFixed(1)} pp por encima de su media de 10 sesiones.`;
  }
  return "La deriva reciente sigue estable/mixta y todavía no confirma un cambio de régimen limpio.";
};

const quantile = (values, q) => {
  if (!values.length) return null;
  const sorted = [...values].sort((a, b) => a - b);
  const pos = (sorted.length - 1) * q;
  const base = Math.floor(pos);
  const rest = pos - base;
  if (sorted[base + 1] !== undefined) {
    return sorted[base] + rest * (sorted[base + 1] - sorted[base]);
  }
  return sorted[base];
};

const formatRangePct = (min, max) => {
  if (min == null || max == null) return "—";
  const a = `${min >= 0 ? "+" : ""}${min.toFixed(1)}%`;
  const b = `${max >= 0 ? "+" : ""}${max.toFixed(1)}%`;
  return `${a} a ${b}`;
};

const formatPriceUsd = (value) => {
  if (value == null || typeof value !== "number") return "—";
  return `${value.toFixed(2)} USD`;
};

const pctRangeToPriceRange = (close, range) => {
  const [min, max] = range ?? [];
  if (typeof close !== "number" || min == null || max == null) return [null, null];
  return [
    close * (1 + (min / 100)),
    close * (1 + (max / 100)),
  ];
};

const formatPriceRangeFromPct = (close, range) => {
  const [a, b] = pctRangeToPriceRange(close, range);
  if (a == null || b == null) return "—";
  return `${formatPriceUsd(a)} a ${formatPriceUsd(b)}`;
};

const formatRangeBlock = (title, range) => `<span class="range-chip"><strong>${title}:</strong> ${range}</span>`;

const describeRangeBias = (range) => {
  const [min, max] = range ?? [];
  if (min == null || max == null) {
    return { label: "lectura incompleta", tone: "neutral" };
  }
  const midpoint = (min + max) / 2;
  if (min > 0) {
    return { label: midpoint >= 10 ? "sesgo base alcista fuerte" : "sesgo base alcista", tone: "bull" };
  }
  if (max < 0) {
    return { label: midpoint <= -20 ? "sesgo base bajista fuerte" : "sesgo base bajista", tone: "bear" };
  }
  if (midpoint >= 4) {
    return { label: "sesgo base alcista", tone: "bull" };
  }
  if (midpoint <= -4) {
    return { label: "sesgo base bajista", tone: "bear" };
  }
  return { label: "sesgo base neutral", tone: "base" };
};

const buildPressureAlert = ({ dominant, warrantProb, atmProb, tacticalShift }) => {
  if (dominant === "warrants" && warrantProb != null && warrantProb >= 0.65) {
    return {
      title: "Convicción alta en warrants/reset",
      body: `La señal táctica supera el umbral alto en warrants (${pct(warrantProb)}), así que el rango se vuelve más agresivo a la baja.`,
      tone: "bear",
    };
  }
  if (dominant === "ATM" && atmProb != null && atmProb >= 0.65) {
    return {
      title: "Convicción alta en ATM",
      body: `La señal táctica supera el umbral alto en ATM (${pct(atmProb)}), así que el rango incorpora más presión de financiación inmediata.`,
      tone: "bear",
    };
  }
  if (tacticalShift <= -8) {
    return {
      title: "Sesgo bajista reforzado",
      body: `El ajuste táctico ya es muy fuerte (${tacticalShift.toFixed(1)} pp), incluso sin una confirmación absoluta de una sola fuente.`,
      tone: "bear",
    };
  }
  if (tacticalShift >= 2) {
    return {
      title: "Castigo táctico limitado",
      body: `La lectura táctica actual reduce parte del castigo histórico (${tacticalShift >= 0 ? "+" : ""}${tacticalShift.toFixed(1)} pp).`,
      tone: "bull",
    };
  }
  return {
    title: "Convicción táctica media",
    body: "La lectura actual sigue siendo útil, pero todavía no cruza un umbral alto de dominancia única.",
    tone: "base",
  };
};

const deriveDirectionalProbabilities = ({ range, downProb, upProb, tacticalShift }) => {
  const [min, max] = range ?? [];
  const midpoint = min != null && max != null ? (min + max) / 2 : 0;
  const historicalDown = typeof downProb === "number" ? downProb : 50;
  const historicalUp = typeof upProb === "number" ? upProb : 100 - historicalDown;
  const tacticalBias = clamp((tacticalShift ?? 0) * -2.4, -18, 18);
  const midpointBias = clamp(midpoint * -1.4, -16, 16);
  const downside = clamp(historicalDown + tacticalBias + midpointBias, 5, 95);
  const upside = clamp(historicalUp - tacticalBias - (midpointBias * 0.7), 5, 95);
  const normalizedDown = clamp((downside / (downside + upside)) * 100, 5, 95);
  const normalizedUp = clamp(100 - normalizedDown, 5, 95);
  return {
    downside: normalizedDown,
    upside: normalizedUp,
  };
};

const classifyWarrantProbability = ({ warrantProb, close, strike, relVol, dominant }) => {
  if (warrantProb == null) {
    return {
      label: "indeterminada",
      helper: "Falta estructura suficiente para estimar ejecución adicional de warrants.",
    };
  }

  const aboveStrike = typeof close === "number" && typeof strike === "number" && close > strike * 1.03;
  const strongVolume = typeof relVol === "number" && relVol >= 1.5;

  if (warrantProb >= 0.65 || (aboveStrike && strongVolume && dominant === "warrants")) {
    return {
      label: "alta",
      helper: `Si el precio sigue por encima de ${formatNumber(strike)} USD con volumen fuerte, espero más ejecución de warrants en el muy corto plazo.`,
    };
  }

  if (warrantProb >= 0.45 || aboveStrike) {
    return {
      label: "media",
      helper: `Si el precio consolida por encima de ${formatNumber(strike)} USD y entra más volumen, esperaría más ejecución de warrants.`,
    };
  }

  return {
    label: "baja",
    helper: `Mientras no recupere ${formatNumber(strike)} USD con más volumen, no espero una oleada clara de nuevos warrants.`,
  };
};

const buildExecutiveForecastSentence = ({ biasRead, shortDirection, range, pressureAlert, dominant }) => {
  const rangeText = formatRangePct(range?.[0], range?.[1]);
  const dominantText =
    dominant === "warrants" ? "warrants/reset" :
    dominant === "ATM" ? "ATM" :
    "mercado/técnica";
  return `A martes 21 de julio de 2026, lo más probable es una caída del ${shortDirection.downside.toFixed(0)}% en 1–3 sesiones, dentro de un rango estimado de ${rangeText}; hoy pesa más ${dominantText}. ${pressureAlert.title}.`;
};

const shiftRange = (range, shift) => {
  const [min, max] = range ?? [];
  if (min == null || max == null || shift == null) return range;
  return [min + shift, max + shift];
};

const tightenRange = (range, maxHalfWidth, centerFloor = null, centerCeil = null) => {
  const [min, max] = range ?? [];
  if (min == null || max == null) return range;
  let midpoint = (min + max) / 2;
  if (centerFloor != null) midpoint = Math.max(centerFloor, midpoint);
  if (centerCeil != null) midpoint = Math.min(centerCeil, midpoint);
  const halfWidth = Math.min(Math.max((max - min) / 2, 0.8), maxHalfWidth);
  return [midpoint - halfWidth, midpoint + halfWidth];
};

const inferReturnRanges = ({ trainingRows, forecastPackage, warrantExecutionSignal, atmUsageSignal, sellingPressureBreakdown, latestFeature }) => {
  const pick = (field) => (trainingRows ?? []).map((row) => row?.[field]).filter((v) => typeof v === "number");
  const r1 = pick("forward_return_1_5d_pct");
  const r2 = pick("forward_return_5_20d_pct");
  const r3 = pick("forward_return_20_60d_pct");

  const downShort = forecastPackage?.downside_probability_1_20d_pct?.value ?? null;
  const upShort = forecastPackage?.upside_probability_1_20d_pct?.value ?? null;
  const downLong = forecastPackage?.downside_probability_20_60d_pct?.value ?? null;
  const upLong = forecastPackage?.upside_probability_20_60d_pct?.value ?? null;
  const shortBias = forecastPackage?.primary_bias ?? "neutral";
  const warrantProb = warrantExecutionSignal?.probability ?? 0;
  const atmProb = atmUsageSignal?.probability ?? 0;
  const technicalShare = sellingPressureBreakdown?.technicalShare ?? 0;
  const dominant = sellingPressureBreakdown?.dominant ?? null;
  const vol20 = latestFeature?.volatility_20d_pct ?? 7;

  const structuralShiftShort = clamp(
    ((warrantProb - 0.35) * -8.5) +
    ((atmProb - 0.35) * -6.5) +
    (dominant === "warrants" ? -2.5 : 0) +
    (dominant === "ATM" ? -1.8 : 0) +
    (technicalShare >= 0.45 ? 1.0 : 0),
    -12,
    4
  );
  const structuralShiftMedium = clamp(structuralShiftShort * 1.45, -18, 6);
  const structuralShiftLong = clamp(structuralShiftShort * 1.2, -14, 5);

  const central1 = shortBias === "downside"
    ? [quantile(r1, 0.2), quantile(r1, 0.55)]
    : shortBias === "upside"
      ? [quantile(r1, 0.45), quantile(r1, 0.8)]
      : [quantile(r1, 0.3), quantile(r1, 0.7)];
  const central2 = shortBias === "downside"
    ? [quantile(r2, 0.2), quantile(r2, 0.55)]
    : shortBias === "upside"
      ? [quantile(r2, 0.45), quantile(r2, 0.8)]
      : [quantile(r2, 0.3), quantile(r2, 0.7)];
  const central3 = (downLong != null && upLong != null && downLong > upLong)
    ? [quantile(r3, 0.2), quantile(r3, 0.55)]
    : [quantile(r3, 0.3), quantile(r3, 0.7)];

  const shiftedShort = shiftRange(central1, structuralShiftShort);
  const shiftedMedium = shiftRange(central2, structuralShiftMedium);
  const shiftedLong = shiftRange(central3, structuralShiftLong);
  const shiftedBullShort = shiftRange([quantile(r1, 0.7), quantile(r1, 0.9)], structuralShiftShort * 0.35);
  const shiftedBullMedium = shiftRange([quantile(r2, 0.7), quantile(r2, 0.9)], structuralShiftMedium * 0.35);
  const shiftedBullLong = shiftRange([quantile(r3, 0.7), quantile(r3, 0.9)], structuralShiftLong * 0.25);
  const shiftedBearShort = shiftRange([quantile(r1, 0.1), quantile(r1, 0.3)], structuralShiftShort * 0.6);
  const shiftedBearMedium = shiftRange([quantile(r2, 0.1), quantile(r2, 0.3)], structuralShiftMedium * 0.6);
  const shiftedBearLong = shiftRange([quantile(r3, 0.1), quantile(r3, 0.3)], structuralShiftLong * 0.5);

  return {
    short: {
      central: tightenRange(shiftedShort, Math.max(1.7, vol20 * 0.3), -16, 7),
      bull: tightenRange(shiftedBullShort, Math.max(1.7, vol20 * 0.28), -1, 16),
      bear: tightenRange(shiftedBearShort, Math.max(1.9, vol20 * 0.3), -24, 1),
      downProb: downShort,
      upProb: upShort,
      tacticalShift: structuralShiftShort,
    },
    medium: {
      central: tightenRange(shiftedMedium, Math.max(3.6, vol20 * 0.62), -28, 10),
      bull: tightenRange(shiftedBullMedium, Math.max(3.2, vol20 * 0.5), -3, 24),
      bear: tightenRange(shiftedBearMedium, Math.max(3.8, vol20 * 0.55), -38, 2),
      downProb: downShort,
      upProb: upShort,
      tacticalShift: structuralShiftMedium,
    },
    long: {
      central: tightenRange(shiftedLong, Math.max(9.0, vol20 * 1.6), -45, 18),
      bull: tightenRange(shiftedBullLong, Math.max(7.0, vol20 * 1.1), -6, 35),
      bear: tightenRange(shiftedBearLong, Math.max(7.5, vol20 * 1.25), -60, 4),
      downProb: downLong,
      upProb: upLong,
      tacticalShift: structuralShiftLong,
    },
  };
};

const buildNextSessionsOutlook = ({
  forecastPackage,
  warrants,
  latestBar,
  latestFeature,
  latestSignal,
  sellingPressureBreakdown,
  warrantExecutionSignal,
  atmUsageSignal,
  regimeShiftSummary,
  signalHorizons,
  priceScenarioRows,
  trainingRows,
}) => {
  const close = latestBar?.close ?? null;
  const relVol = latestFeature?.relative_volume_20d ?? null;
  const dominant = sellingPressureBreakdown?.dominant ?? "sin lectura";
  const strike = warrants?.warrant_exercise_price?.value ?? 2.01;
  const shortBias = forecastPackage?.horizon_1_20d?.value ?? "—";
  const longBias = forecastPackage?.horizon_20_60d?.value ?? "—";
  const shortLevel = signalHorizons?.[0]?.level ?? "bajo";
  const mediumLevel = signalHorizons?.[1]?.level ?? "bajo";
  const longLevel = signalHorizons?.[2]?.level ?? "bajo";
  const warrantProb = warrantExecutionSignal?.probability ?? null;
  const atmProb = atmUsageSignal?.probability ?? null;
  const mainScenario = priceScenarioRows?.[0]?.body ?? "Sin escenario principal estructurado.";
  const ranges = inferReturnRanges({
    trainingRows,
    forecastPackage,
    warrantExecutionSignal,
    atmUsageSignal,
    sellingPressureBreakdown,
    latestFeature,
  });
  const shortBiasRead = describeRangeBias(ranges.short.central);
  const bullBiasRead = describeRangeBias(ranges.short.bull);
  const bearBiasRead = describeRangeBias(ranges.short.bear);
  const pressureAlert = buildPressureAlert({
    dominant,
    warrantProb,
    atmProb,
    tacticalShift: ranges.short.tacticalShift,
  });
  const shortDirection = deriveDirectionalProbabilities({
    range: ranges.short.central,
    downProb: ranges.short.downProb,
    upProb: ranges.short.upProb,
    tacticalShift: ranges.short.tacticalShift,
  });
  const mediumDirection = deriveDirectionalProbabilities({
    range: ranges.medium.central,
    downProb: ranges.medium.downProb,
    upProb: ranges.medium.upProb,
    tacticalShift: ranges.medium.tacticalShift,
  });
  const longDirection = deriveDirectionalProbabilities({
    range: ranges.long.central,
    downProb: ranges.long.downProb,
    upProb: ranges.long.upProb,
    tacticalShift: ranges.long.tacticalShift,
  });
  const executiveSentence = buildExecutiveForecastSentence({
    biasRead: shortBiasRead,
    shortDirection,
    range: ranges.short.central,
    pressureAlert,
    dominant,
  });
  const warrantRead = classifyWarrantProbability({
    warrantProb,
    close,
    strike,
    relVol,
    dominant,
  });
  const invalidation =
    dominant === "warrants"
      ? "Se invalidaría si el precio deja de sostenerse cerca/por encima del strike y la presión vuelve a desplazarse hacia ATM o mercado."
      : dominant === "ATM"
        ? "Se invalidaría si el precio rompe limpio por encima del strike con volumen alto y la deriva reciente se mueve hacia warrants/reset."
        : "Se invalidaría si una sola fuente de presión gana ventaja clara en varias sesiones consecutivas.";

  const shortExpectation =
    dominant === "warrants"
      ? "esperamos presión bajista ligada a warrants/reset"
      : dominant === "ATM"
        ? "esperamos presión bajista de financiación todavía compatible con ATM"
        : shortBias === "upside"
          ? "esperamos una subida corta pero frágil"
          : shortBias === "downside"
            ? "esperamos continuidad de debilidad en el precio"
            : "esperamos un movimiento lateral con sesgo flojo";

  const mediumExpectation =
    regimeShiftSummary.includes("warrants/reset")
      ? "si no cambia el flujo, la próxima semana podría empeorar hacia una lectura más ligada a warrants/reset"
      : regimeShiftSummary.includes("más a ATM")
        ? "si no cambia el flujo, la próxima semana sigue encajando mejor con ATM que con warrants"
        : regimeShiftSummary.includes("técnica/mercado")
          ? "la próxima semana podría seguir lateral o dominada por mercado más que por financiación"
          : "la próxima semana sigue abierta y sin una dirección única dominante";

  const longExpectation =
    longBias === "upside"
      ? "a varias semanas todavía hay opción de rebote o alivio, pero no está limpio"
      : longBias === "downside"
        ? "a varias semanas sigue pesando más el riesgo de financiación y dilución que una recuperación ordenada"
        : "a varias semanas el caso sigue mixto y dependiente de nuevos filings y de la cinta";

  const directShortText =
    shortDirection.downside >= 60
      ? "Lo más probable es que el valor siga débil."
      : shortDirection.upside >= 60
        ? "Lo más probable es una subida corta y limitada."
        : "Lo más probable es que el valor siga alrededor de los niveles actuales, con sesgo débil.";
  const shortPriceText = formatPriceRangeFromPct(close, ranges.short.central);
  const shortRangePctText = formatRangePct(ranges.short.central?.[0], ranges.short.central?.[1]);
  const likelyTriggerText =
    warrantRead.label === "alta"
      ? `Si el precio sigue por encima de ${formatNumber(strike)} USD con volumen, espero más ejecución de warrants muy pronto.`
      : warrantRead.label === "media"
        ? `Si el precio aguanta por encima de ${formatNumber(strike)} USD con más volumen, pasaría a esperar más ejecución de warrants.`
        : `Mientras el precio no recupere y sostenga ${formatNumber(strike)} USD con volumen, no espero más warrants de forma relevante.`;
  const likelyWarrantState =
    warrantRead.label === "alta"
      ? "Si sigue sobre 2,01 USD, sí"
      : warrantRead.label === "media"
        ? "Si consolida sobre 2,01 USD"
        : "No mientras siga por debajo";

  return {
    executiveSentence,
    headlineCards: [
      {
        label: "Lo más probable que va a pasar",
        value: directShortText,
        tone: shortBiasRead.tone,
        kicker: "dirección esperada",
        helper: `Espero este movimiento con precio probable en ${shortPriceText}. ${pressureAlert.title}.`,
      },
      {
        label: "Precio más probable en 1–3 sesiones",
        value: shortPriceText,
        tone: shortBiasRead.tone,
        kicker: "rango central",
        helper: `${shortRangePctText} desde 2,14 USD de cierre el lunes 20 de julio de 2026.`,
      },
      {
        label: "Cuándo esperar más warrants",
        value: likelyWarrantState,
        tone: warrantRead.label === "alta" ? "bear" : warrantRead.label === "media" ? "base" : "bull",
        kicker: "disparador principal",
        helper: warrantRead.helper,
      },
    ],
    summary: [
      {
        title: "Lo más probable hoy",
        body: `${directShortText} Hoy pesa más ${dominant}.`,
        level: shortLevel === "alto" ? "high" : shortLevel === "medio" ? "medium" : "low",
      },
      {
        title: "Qué precio esperamos",
        body: `Con cierre en ${typeof close === "number" ? `${formatNumber(close)} USD` : "—"}, el precio más probable en 1–3 sesiones está en ${formatPriceRangeFromPct(close, ranges.short.central)}.${latestSignal ? ` Último filing relevante: ${latestSignal.form} del ${formatDateEs(latestSignal.filing_date)}.` : ""}`,
        level: "low",
      },
      {
        title: "Más warrants",
        body: likelyTriggerText,
        level: warrantRead.label === "alta" ? "high" : warrantRead.label === "media" ? "medium" : "low",
      },
    ],
    cards: [
      {
        label: "1–3 sesiones",
        value: formatRangePct(ranges.short.central?.[0], ranges.short.central?.[1]),
        helper: `${shortExpectation}. Precio ${formatPriceRangeFromPct(close, ranges.short.central)} · prob. de bajar ${shortDirection.downside.toFixed(0)}% · prob. de subir ${shortDirection.upside.toFixed(0)}%. ${formatRangeBlock("Subida", `${formatRangePct(ranges.short.bull?.[0], ranges.short.bull?.[1])} · ${formatPriceRangeFromPct(close, ranges.short.bull)}`)} ${formatRangeBlock("Caída", `${formatRangePct(ranges.short.bear?.[0], ranges.short.bear?.[1])} · ${formatPriceRangeFromPct(close, ranges.short.bear)}`)}`,
        status: "inferred",
      },
      {
        label: "5–10 sesiones",
        value: formatRangePct(ranges.medium.central?.[0], ranges.medium.central?.[1]),
        helper: `${mediumExpectation}. Precio ${formatPriceRangeFromPct(close, ranges.medium.central)} · prob. de bajar ${mediumDirection.downside.toFixed(0)}% · prob. de subir ${mediumDirection.upside.toFixed(0)}%. ${formatRangeBlock("Subida", `${formatRangePct(ranges.medium.bull?.[0], ranges.medium.bull?.[1])} · ${formatPriceRangeFromPct(close, ranges.medium.bull)}`)} ${formatRangeBlock("Caída", `${formatRangePct(ranges.medium.bear?.[0], ranges.medium.bear?.[1])} · ${formatPriceRangeFromPct(close, ranges.medium.bear)}`)}`,
        status: "inferred",
      },
      {
        label: "20–60 sesiones",
        value: formatRangePct(ranges.long.central?.[0], ranges.long.central?.[1]),
        helper: `${longExpectation}. Precio ${formatPriceRangeFromPct(close, ranges.long.central)} · prob. de bajar ${longDirection.downside.toFixed(0)}% · prob. de subir ${longDirection.upside.toFixed(0)}%. ${formatRangeBlock("Subida", `${formatRangePct(ranges.long.bull?.[0], ranges.long.bull?.[1])} · ${formatPriceRangeFromPct(close, ranges.long.bull)}`)} ${formatRangeBlock("Caída", `${formatRangePct(ranges.long.bear?.[0], ranges.long.bear?.[1])} · ${formatPriceRangeFromPct(close, ranges.long.bear)}`)}`,
        status: "inferred",
      },
      {
        label: "Qué domina hoy",
        value: dominant === "warrants" ? "warrants/reset" : dominant === "ATM" ? "ATM" : "mercado / neutral",
        helper: `${mainScenario} Rango central 5–10 sesiones: ${formatRangePct(ranges.medium.central?.[0], ranges.medium.central?.[1])} · precio ${formatPriceRangeFromPct(close, ranges.medium.central)}.`,
        status: "inferred",
      },
      {
        label: "Qué invalidaría la lectura",
        value: "cambio de régimen",
        helper: invalidation,
        status: "inferred",
      },
      {
        label: "Qué vigilar mañana",
        value: dominant === "warrants" ? "strike + volumen" : dominant === "ATM" ? "ATM + dominante" : "ruptura + volumen",
        helper: dominant === "warrants"
          ? "Si la cotización no aguanta la zona del strike, baja rápido la convicción de warrants/reset."
          : dominant === "ATM"
            ? "Si el dominante deja de ser ATM y el precio acelera, toca rehacer la lectura."
            : "Hace falta una señal más limpia para salir del modo mixto.",
        status: "inferred",
      },
    ],
  };
};

const downloadTextFile = (filename, content) => {
  const blob = new Blob([content], { type: "text/plain;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  URL.revokeObjectURL(url);
};

async function fetchJson(url) {
  try {
    const response = await fetch(url);
    if (!response.ok) {
      return { _error: `${response.status} ${response.statusText}`, _url: url };
    }
    return await response.json();
  } catch (error) {
    return { _error: String(error), _url: url };
  }
}

async function load() {
  const [state, warrants, capital, treasury, forecastPackage, predictiveReadiness, marketHistory, marketFeatures, marketLabels, trainingDataset, trainingSplit, baselineEvaluation, trainedModel, walkForwardEvaluation, modelComparison, modelResearch, signalEngine, predictionOutlook, facts, signals] = await Promise.all(
    Object.values(endpoints).map((url) => fetchJson(url))
  );

  if (!isOk(capital) || !isOk(warrants) || !isOk(state)) {
    throw new Error("No se pudieron cargar los contratos base de la vista.");
  }

  const defaultDomainValue = { value: null, semantic_status: "missing" };
  const safeTreasury = isOk(treasury)
    ? {
        ...treasury,
        observed_warrant_gross_proceeds: treasury.observed_warrant_gross_proceeds ?? defaultDomainValue,
        atm_capacity_max_gross_sales: treasury.atm_capacity_max_gross_sales ?? defaultDomainValue,
        atm_gross_sales_consumed_estimated: treasury.atm_gross_sales_consumed_estimated ?? defaultDomainValue,
        atm_capacity_remaining_estimated: treasury.atm_capacity_remaining_estimated ?? defaultDomainValue,
        atm_consumed_ratio_estimated: treasury.atm_consumed_ratio_estimated ?? defaultDomainValue,
        atm_remaining_ratio_estimated: treasury.atm_remaining_ratio_estimated ?? defaultDomainValue,
        estimated_total_near_term_financing_capacity: treasury.estimated_total_near_term_financing_capacity ?? defaultDomainValue,
        cash_balance: treasury.cash_balance ?? defaultDomainValue,
        burn_rate: treasury.burn_rate ?? defaultDomainValue,
        runway_months: treasury.runway_months ?? defaultDomainValue,
        funding_pressure_status: treasury.funding_pressure_status ?? { value: "no disponible", semantic_status: "missing" },
      }
    : {
        observed_warrant_gross_proceeds: defaultDomainValue,
        atm_capacity_max_gross_sales: defaultDomainValue,
        atm_gross_sales_consumed_estimated: defaultDomainValue,
        atm_capacity_remaining_estimated: defaultDomainValue,
        atm_consumed_ratio_estimated: defaultDomainValue,
        atm_remaining_ratio_estimated: defaultDomainValue,
        estimated_total_near_term_financing_capacity: defaultDomainValue,
        cash_balance: defaultDomainValue,
        burn_rate: defaultDomainValue,
        runway_months: defaultDomainValue,
        funding_pressure_status: { value: "no disponible", semantic_status: "missing" },
        data_quality_flags: [{ code: "TREASURY_FETCH_FAILED", message: `No se pudo cargar treasury/funding: ${treasury?._error ?? "error desconocido"}` }],
      };

  const safeForecastPackage = isOk(forecastPackage)
    ? forecastPackage
    : {
        model_stage: "trained_model_pending",
        primary_bias: "neutral",
        confidence_label: "low",
        forecast_status: "degraded",
        prediction_readiness: { value: "No disponible", semantic_status: "missing" },
        horizon_1_20d: { value: "No disponible", semantic_status: "missing" },
        horizon_20_60d: { value: "No disponible", semantic_status: "missing" },
        probability_up_1_20d: { value: "—", semantic_status: "missing" },
        probability_down_1_20d: { value: "—", semantic_status: "missing" },
        probability_up_20_60d: { value: "—", semantic_status: "missing" },
        probability_down_20_60d: { value: "—", semantic_status: "missing" },
        upside_probability_1_20d_pct: { value: null, semantic_status: "missing" },
        downside_probability_1_20d_pct: { value: null, semantic_status: "missing" },
        upside_probability_20_60d_pct: { value: null, semantic_status: "missing" },
        downside_probability_20_60d_pct: { value: null, semantic_status: "missing" },
        driver_scorecard: [],
        scenarios: [],
      };

  const safePredictiveReadiness = isOk(predictiveReadiness)
    ? predictiveReadiness
    : {
        readiness_stage: "market_model_pending",
        training_data_status: { value: "No disponible", semantic_status: "missing" },
        market_history_status: { value: "No disponible", semantic_status: "missing" },
        feature_pipeline_status: { value: "No disponible", semantic_status: "missing" },
        backtest_status: { value: "No disponible", semantic_status: "missing" },
        deployment_recommendation: { value: "No disponible", semantic_status: "missing" },
        required_datasets: [],
        required_features: [],
        milestones: [],
        data_quality_flags: [{ code: "PREDICTIVE_READINESS_FETCH_FAILED", message: `No se pudo cargar la readiness predictiva: ${predictiveReadiness?._error ?? "error desconocido"}` }],
      };

  const safeMarketHistory = isOk(marketHistory)
    ? marketHistory
    : {
        source_name: "No disponible",
        source_classification: "provisional_market_data",
        bars: [],
        data_quality_flags: [{ code: "MARKET_HISTORY_FETCH_FAILED", message: `No se pudo cargar el histórico de mercado: ${marketHistory?._error ?? "error desconocido"}` }],
      };

  const safeMarketFeatures = isOk(marketFeatures)
    ? marketFeatures
    : {
        feature_stage: "market_features_v1",
        rows: [],
        data_quality_flags: [{ code: "MARKET_FEATURES_FETCH_FAILED", message: `No se pudieron cargar las features de mercado: ${marketFeatures?._error ?? "error desconocido"}` }],
      };

  const safeMarketLabels = isOk(marketLabels)
    ? marketLabels
    : {
        label_stage: "market_labels_v1",
        rows: [],
        data_quality_flags: [{ code: "MARKET_LABELS_FETCH_FAILED", message: `No se pudieron cargar las etiquetas de mercado: ${marketLabels?._error ?? "error desconocido"}` }],
      };

  const safeTrainingDataset = isOk(trainingDataset)
    ? trainingDataset
    : {
        dataset_stage: "training_dataset_v1",
        row_count: 0,
        rows: [],
        data_quality_flags: [{ code: "TRAINING_DATASET_FETCH_FAILED", message: `No se pudo cargar el dataset de entrenamiento: ${trainingDataset?._error ?? "error desconocido"}` }],
      };

  const safeTrainingSplit = isOk(trainingSplit)
    ? trainingSplit
    : {
        split_stage: "training_split_v1",
        label_horizon: "1_5d",
        eligible_row_count: 0,
        windows: [],
        data_quality_flags: [{ code: "TRAINING_SPLIT_FETCH_FAILED", message: `No se pudo cargar el split de entrenamiento: ${trainingSplit?._error ?? "error desconocido"}` }],
      };

  const safeBaselineEvaluation = isOk(baselineEvaluation)
    ? baselineEvaluation
    : {
        evaluation_stage: "baseline_evaluation_v1",
        baseline_name: "No disponible",
        metrics: [],
        data_quality_flags: [{ code: "BASELINE_EVALUATION_FETCH_FAILED", message: `No se pudo cargar la evaluación baseline: ${baselineEvaluation?._error ?? "error desconocido"}` }],
      };

  const safeTrainedModel = isOk(trainedModel)
    ? trainedModel
    : {
        model_stage: "trained_model_v1",
        model_name: "No disponible",
        label_horizon: "1_5d",
        selected_candidate_id: "No disponible",
        selected_feature_names: [],
        selection_strategy: "No disponible",
        regularization_strength: 0,
        validation_selection_score: null,
        decision_threshold: 0.5,
        intercept: 0,
        feature_weights: [],
        metrics: [],
        data_quality_flags: [{ code: "TRAINED_MODEL_FETCH_FAILED", message: `No se pudo cargar el modelo entrenado: ${trainedModel?._error ?? "error desconocido"}` }],
      };

  const safeWalkForwardEvaluation = isOk(walkForwardEvaluation)
    ? walkForwardEvaluation
    : {
        evaluation_stage: "walk_forward_v1",
        model_name: "No disponible",
        selected_feature_names: [],
        horizon: "1_5d",
        windows: [],
        average_accuracy: null,
        data_quality_flags: [{ code: "WALK_FORWARD_FETCH_FAILED", message: `No se pudo cargar la evaluación walk-forward: ${walkForwardEvaluation?._error ?? "error desconocido"}` }],
      };

  const safeModelComparison = isOk(modelComparison)
    ? modelComparison
    : {
        comparison_stage: "model_comparison_v1",
        horizon: "1_5d",
        best_validation_model_id: "No disponible",
        best_test_model_id: "No disponible",
        metrics: [],
        data_quality_flags: [{ code: "MODEL_COMPARISON_FETCH_FAILED", message: `No se pudo cargar la comparación de modelos: ${modelComparison?._error ?? "error desconocido"}` }],
      };
  const safeModelResearch = isOk(modelResearch)
    ? modelResearch
    : {
        current_champion_candidate_id: safeTrainedModel.selected_candidate_id ?? "No disponible",
        current_challenger_candidate_id: null,
        baseline_test_accuracy: null,
        trained_model_test_accuracy: null,
        candidates: [],
        data_quality_flags: [{ code: "MODEL_RESEARCH_FETCH_FAILED", message: `No se pudo cargar la investigación de modelos: ${modelResearch?._error ?? "error desconocido"}` }],
      };

  const safeFacts = isOk(facts) ? facts : { facts: [], data_quality_flags: [{ code: "FACTS_FETCH_FAILED", message: `No se pudieron cargar los filing facts: ${facts?._error ?? "error desconocido"}` }] };
  const safeSignals = isOk(signals) ? signals : { signals: [], data_quality_flags: [{ code: "SIGNALS_FETCH_FAILED", message: `No se pudieron cargar las filing signals: ${signals?._error ?? "error desconocido"}` }] };
  const latestBar = safeMarketHistory.bars?.[safeMarketHistory.bars.length - 1];
  const latestFeature = safeMarketFeatures.rows?.[safeMarketFeatures.rows.length - 1];
  const latestSignal = [...(safeSignals.signals ?? [])].sort((a, b) => (a.filing_date < b.filing_date ? 1 : -1))[0];
  const executivePressureTimeline = buildSellingPressureTimeline({
    marketHistory: safeMarketHistory,
    marketFeatures: safeMarketFeatures,
    trainingRows: safeTrainingDataset.rows ?? [],
    warrants,
    capital,
    treasury: safeTreasury,
    lookback: 10,
  });
  const executivePressureCallout = buildExecutivePressureCallout(executivePressureTimeline);
  const executivePressureComparison = buildPressureWindowComparison(executivePressureTimeline);
  const executivePressureShiftAlert = buildPressureShiftAlert(executivePressureTimeline);
  const executiveLastPressureShift = buildLastPressureShift(executivePressureTimeline);
  const executivePressureShiftTimeline = buildPressureShiftTimeline(executivePressureTimeline);
  const regimeShiftSummary = summarizeRegimeShift(executivePressureTimeline);
  let nextSessionsOutlook = buildNextSessionsOutlook({
    forecastPackage: safeForecastPackage,
    warrants,
    latestBar,
    latestFeature,
    latestSignal,
    sellingPressureBreakdown: null,
    warrantExecutionSignal: null,
    atmUsageSignal: null,
    regimeShiftSummary,
    signalHorizons: [],
    priceScenarioRows: [],
    trainingRows: safeTrainingDataset.rows ?? [],
  });

  document.getElementById("snapshotVersion").textContent = capital.snapshot_version;
  document.getElementById("asOfTime").textContent = capital.as_of_time;
  document.getElementById("lastQuoteDate").textContent = latestBar?.date ? formatDateEs(latestBar.date) : "—";
  document.getElementById("capitalStatus").textContent = humanize(capital.capital_structure_status.value, statusValueLabels);
  document.getElementById("executiveHeadline").textContent = buildExecutiveHeadline({
    capital,
    treasury: safeTreasury,
    forecastPackage: safeForecastPackage,
    regimeShiftSummary,
    nextSessionsOutlook,
  });
  document.getElementById("executivePressureCallout").innerHTML = `
    <article class="insight alert-${executivePressureCallout.level}">
      <div class="insight-title">${executivePressureCallout.title}</div>
      <div class="card-help" style="margin-bottom:8px">
        Confianza ${executivePressureCallout.confidenceLabel}
        · gap ${(executivePressureCallout.averageMargin * 100).toFixed(1)} pp
      </div>
      <div class="subtle">${executivePressureCallout.body}</div>
    </article>
    <article class="insight alert-${executivePressureShiftAlert.level}">
      <div class="insight-title">${executivePressureShiftAlert.title}</div>
      <div class="subtle">${executivePressureShiftAlert.body}</div>
    </article>
  `;
  document.getElementById("executivePressureShiftTimeline").innerHTML = executivePressureShiftTimeline.map((item) => `
    <article class="timeline-item">
      <div class="timeline-top">
        <div class="timeline-title">${item.title}</div>
        <div class="executive-date">${formatDateEs(item.date)}</div>
      </div>
      <div style="margin-bottom:8px">
        <span class="shift-chip ${item.badgeClass ?? "technical"}">${item.badge ?? ""}</span>
      </div>
      <div class="subtle">${item.body}</div>
    </article>
  `).join("");

  const executiveMemo = buildExecutiveMemo({
    capital,
    treasury: safeTreasury,
    executivePressureCallout,
    executivePressureComparison,
    executivePressureShiftAlert,
    executiveLastPressureShift,
    regimeShiftSummary,
    nextSessionsOutlook,
  });
  const executiveMiniMemo = buildExecutiveMiniMemo({
    capital,
    treasury: safeTreasury,
    executivePressureCallout,
    executivePressureComparison,
    regimeShiftSummary,
    nextSessionsOutlook,
  });
  const executiveCommitteeMemo = buildExecutiveCommitteeMemo({
    capital,
    treasury: safeTreasury,
    executivePressureCallout,
    executivePressureComparison,
    executivePressureShiftAlert,
    executiveLastPressureShift,
    regimeShiftSummary,
    nextSessionsOutlook,
  });
  const executiveInvestorMemo = buildExecutiveInvestorMemo({
    capital,
    treasury: safeTreasury,
    executivePressureCallout,
    regimeShiftSummary,
    nextSessionsOutlook,
  });
  const memoText = document.getElementById("executiveMemoText");
  const memoStatus = document.getElementById("copyExecutiveMemoStatus");
  const memoButton = document.getElementById("copyExecutiveMemo");
  const miniMemoText = document.getElementById("executiveMiniMemoText");
  const miniMemoStatus = document.getElementById("copyExecutiveMiniMemoStatus");
  const miniMemoButton = document.getElementById("copyExecutiveMiniMemo");
  const committeeMemoText = document.getElementById("executiveCommitteeMemoText");
  const committeeMemoStatus = document.getElementById("copyExecutiveCommitteeMemoStatus");
  const committeeMemoButton = document.getElementById("copyExecutiveCommitteeMemo");
  const investorMemoText = document.getElementById("executiveInvestorMemoText");
  const investorMemoStatus = document.getElementById("copyExecutiveInvestorMemoStatus");
  const investorMemoButton = document.getElementById("copyExecutiveInvestorMemo");
  const downloadMemoButton = document.getElementById("downloadExecutiveMemo");
  const downloadMiniMemoButton = document.getElementById("downloadExecutiveMiniMemo");
  const downloadCommitteeMemoButton = document.getElementById("downloadExecutiveCommitteeMemo");
  const downloadInvestorMemoButton = document.getElementById("downloadExecutiveInvestorMemo");
  const copyAllMemosButton = document.getElementById("copyAllMemos");
  const copyAllMemosStatus = document.getElementById("copyAllMemosStatus");
  const downloadAllMemosButton = document.getElementById("downloadAllMemos");
  memoText.value = executiveMemo;
  miniMemoText.value = executiveMiniMemo;
  committeeMemoText.value = executiveCommitteeMemo;
  investorMemoText.value = executiveInvestorMemo;
  const allMemos = [
    "=== MEMO EJECUTIVO ===",
    executiveMemo,
    "",
    "=== MINI MEMO ===",
    executiveMiniMemo,
    "",
    "=== MEMO COMITÉ ===",
    executiveCommitteeMemo,
    "",
    "=== MEMO INVERSOR ===",
    executiveInvestorMemo,
  ].join("\n");
  memoButton.onclick = async () => {
    try {
      await navigator.clipboard.writeText(executiveMemo);
      memoStatus.textContent = "Copiado.";
    } catch (error) {
      memoStatus.textContent = "No se pudo copiar automáticamente.";
    }
  };
  miniMemoButton.onclick = async () => {
    try {
      await navigator.clipboard.writeText(executiveMiniMemo);
      miniMemoStatus.textContent = "Copiado.";
    } catch (error) {
      miniMemoStatus.textContent = "No se pudo copiar automáticamente.";
    }
  };
  committeeMemoButton.onclick = async () => {
    try {
      await navigator.clipboard.writeText(executiveCommitteeMemo);
      committeeMemoStatus.textContent = "Copiado.";
    } catch (error) {
      committeeMemoStatus.textContent = "No se pudo copiar automáticamente.";
    }
  };
  investorMemoButton.onclick = async () => {
    try {
      await navigator.clipboard.writeText(executiveInvestorMemo);
      investorMemoStatus.textContent = "Copiado.";
    } catch (error) {
      investorMemoStatus.textContent = "No se pudo copiar automáticamente.";
    }
  };
  downloadMemoButton.onclick = () => downloadTextFile("mbrx_memo_ejecutivo.txt", executiveMemo);
  downloadMiniMemoButton.onclick = () => downloadTextFile("mbrx_mini_memo.txt", executiveMiniMemo);
  downloadCommitteeMemoButton.onclick = () => downloadTextFile("mbrx_memo_comite.txt", executiveCommitteeMemo);
  downloadInvestorMemoButton.onclick = () => downloadTextFile("mbrx_memo_inversor.txt", executiveInvestorMemo);
  copyAllMemosButton.onclick = async () => {
    try {
      await navigator.clipboard.writeText(allMemos);
      copyAllMemosStatus.textContent = "Todo copiado.";
    } catch (error) {
      copyAllMemosStatus.textContent = "No se pudo copiar automáticamente.";
    }
  };
  downloadAllMemosButton.onclick = () => downloadTextFile("mbrx_paquete_memos.txt", allMemos);

  document.getElementById("executiveSemaphores").innerHTML = buildExecutiveSemaphores({
    capital,
    treasury: safeTreasury,
    forecastPackage: safeForecastPackage,
    regimeShiftSummary,
    nextSessionsOutlook,
  }).map((item) => `
    <article class="semaphore-card nav-card" role="button" tabindex="0" data-target-section="${item.target}">
      <div class="semaphore-top">
        <div class="card-label">${item.label}</div>
        <span class="semaphore-dot ${item.level}"></span>
      </div>
      <div class="card-value">${item.value}</div>
      <div class="semaphore-level ${item.level}">${humanize(item.level, executiveToneMap)}</div>
      <div class="card-help">${item.help}</div>
    </article>
  `).join("");

  document.getElementById("executiveTimeline").innerHTML = buildExecutiveTimeline({ facts: safeFacts }).map((item) => `
    <article class="executive-milestone nav-card" role="button" tabindex="0" data-target-section="${item.target}">
      <div class="executive-date">${formatDateEs(item.date)}</div>
      <div class="executive-form">${item.form}</div>
      <div class="insight-title">${item.title}</div>
      <div class="subtle">${item.body}</div>
    </article>
  `).join("");

  attachScrollNav();
  attachViewMode();

  document.getElementById("summaryCards").innerHTML = [
    card("Acciones ordinarias en circulación", formatNumber(capital.common_stock_outstanding.value), "", capital.common_stock_outstanding.semantic_status),
    card("Warrants registrados restantes", formatNumber(capital.remaining_registered_warrant_shares.value), "", capital.remaining_registered_warrant_shares.semantic_status),
    card("Warrants ya ejercidos", pct(capital.exercised_vs_registered_ratio.value), "", capital.exercised_vs_registered_ratio.semantic_status),
    card("Ratio de overhang de warrants", pct(capital.warrant_overhang_ratio.value), "", capital.warrant_overhang_ratio.semantic_status),
    card("Precio de ejercicio", `$${formatNumber(warrants.warrant_exercise_price.value)}`, "", warrants.warrant_exercise_price.semantic_status),
  ].join("");

  document.getElementById("quickRead").innerHTML = buildQuickRead({ capital, warrants, treasury: safeTreasury, facts: safeFacts }).map((item) => `
    <article class="insight">
      <div class="insight-title">${item.title}</div>
      <div class="subtle">${item.body}</div>
    </article>
  `).join("");

  document.getElementById("driversGrid").innerHTML = buildDrivers({ capital, warrants, treasury: safeTreasury, facts: safeFacts }).map((item) => `
    <article class="driver-card">
      <div class="driver-level ${item.level}">${item.level}</div>
      <div class="insight-title">${item.title}</div>
      <div class="subtle">${item.body}</div>
    </article>
  `).join("");

  document.getElementById("ratioCharts").innerHTML = buildRatioCharts({ capital, warrants }).map((item) => `
    <article class="chart-card">
      <div class="chart-head">
        <div class="chart-label">${item.label}</div>
        <div class="chart-value">${item.valueText}</div>
      </div>
      <div class="bar-track">
        <div class="bar-fill" style="width: ${Math.max(0, Math.min(item.ratio, 1)) * 100}%"></div>
      </div>
      <div class="subtle">${item.helper}</div>
    </article>
  `).join("");

  document.getElementById("atmProgressSummary").innerHTML = buildAtmProgressSummary(safeTreasury);

  document.getElementById("treasuryCards").innerHTML = [
    card("Ingresos por ejercicios observados", safeTreasury.observed_warrant_gross_proceeds.value == null ? "—" : `$${formatNumber(safeTreasury.observed_warrant_gross_proceeds.value)}M`, "", safeTreasury.observed_warrant_gross_proceeds.semantic_status),
    card("ATM usado estimado", safeTreasury.atm_gross_sales_consumed_estimated.value == null ? "—" : `$${formatNumber(safeTreasury.atm_gross_sales_consumed_estimated.value)}M`, "", safeTreasury.atm_gross_sales_consumed_estimated.semantic_status),
    card("ATM restante estimado", safeTreasury.atm_capacity_remaining_estimated.value == null ? "—" : `$${formatNumber(safeTreasury.atm_capacity_remaining_estimated.value)}M`, "", safeTreasury.atm_capacity_remaining_estimated.semantic_status),
    card("Capacidad máxima ATM", safeTreasury.atm_capacity_max_gross_sales.value == null ? "—" : `$${formatNumber(safeTreasury.atm_capacity_max_gross_sales.value)}M`, "", safeTreasury.atm_capacity_max_gross_sales.semantic_status),
    card("Capacidad financiera cercana", safeTreasury.estimated_total_near_term_financing_capacity.value == null ? "—" : `$${formatNumber(safeTreasury.estimated_total_near_term_financing_capacity.value)}M`, "", safeTreasury.estimated_total_near_term_financing_capacity.semantic_status),
    card("Caja", safeTreasury.cash_balance.value == null ? "No estructurada aún" : formatThousandsUsdAsMillions(safeTreasury.cash_balance.value), "", safeTreasury.cash_balance.semantic_status),
    card("Burn rate", safeTreasury.burn_rate.value == null ? "No estructurado aún" : formatThousandsUsdAsMillions(safeTreasury.burn_rate.value, "M USD/mes"), "", safeTreasury.burn_rate.semantic_status),
    card("Runway", safeTreasury.runway_months.value == null ? "No estructurado aún" : formatMonths(safeTreasury.runway_months.value), "", safeTreasury.runway_months.semantic_status),
  ].join("");

  document.getElementById("executiveAlerts").innerHTML = buildExecutiveAlerts({ capital, treasury: safeTreasury }).map((item) => `
    <article class="insight alert-${item.level}">
      <div class="insight-title">${item.title}</div>
      <div class="subtle">${item.body}</div>
    </article>
  `).join("");

  const watchlist = buildWatchlist({
    warrants,
    capital,
    treasury: safeTreasury,
    latestBar,
    latestFeature,
    latestSignal,
  });
  document.getElementById("watchlistCards").innerHTML = watchlist.map((item) => `
    <article class="driver-card">
      <div class="driver-level ${item.level === "medium" ? "medio" : item.level === "high" ? "alto" : "bajo"}">${item.level === "medium" ? "vigilar" : item.level === "high" ? "atención" : "monitor"}</div>
      <div class="insight-title">${item.title}</div>
      <div class="subtle">${item.body}</div>
    </article>
  `).join("");

  const dailyMonitor = buildDailyMonitor({
    warrants,
    capital,
    treasury: safeTreasury,
    latestBar,
    latestFeature,
    latestSignal,
    executivePressureCallout,
    executivePressureComparison,
    executiveLastPressureShift,
  });
  document.getElementById("dailyMonitorCards").innerHTML = dailyMonitor.map((item) => `
    <article class="driver-card">
      <div class="driver-level ${item.level === "medium" ? "medio" : item.level === "high" ? "alto" : "bajo"}">
        ${item.level === "medium" ? "vigilar" : item.level === "high" ? "escalar" : "rutina"}
      </div>
      <div class="insight-title">${item.title}</div>
      <div class="card-help" style="margin-bottom:8px">${item.trigger}</div>
      <div class="subtle">${item.body}</div>
    </article>
  `).join("");

  const scenarios = buildScenarios({ treasury: safeTreasury, capital });
  if (!document.getElementById("scenarioCards")) {
    const panel = document.createElement("section");
    panel.className = "panel";
    panel.innerHTML = `
      <div class="panel-header">
        <div>
          <h2>Escenarios</h2>
          <p class="subtle">Lectura preliminar de cómo podrían cambiar las condiciones a partir del estado actual.</p>
        </div>
      </div>
      <div id="scenarioCards" class="grid grid-3"></div>
    `;
    document.querySelectorAll(".panel")[5]?.after(panel);
  }
  document.getElementById("scenarioCards").innerHTML = scenarios.map((item) => `
    <article class="driver-card">
      <div class="driver-level ${item.status === "riesgo" ? "alto" : item.status === "condicional" ? "medio" : "bajo"}">
        ${item.status === "riesgo" ? "riesgo" : item.status === "condicional" ? "condicional" : "base"}
      </div>
      <div class="insight-title">${item.title}</div>
      <div class="subtle">${item.body}</div>
    </article>
  `).join("");

  document.getElementById("capitalCards").innerHTML = [
    card("Estado de la estructura de capital", humanize(capital.capital_structure_status.value, statusValueLabels), "Resumen heurístico inicial.", capital.capital_structure_status.semantic_status),
    card("Ejercido vs registrado", pct(capital.exercised_vs_registered_ratio.value), "", capital.exercised_vs_registered_ratio.semantic_status),
    card("Outstanding observado", formatNumber(capital.common_stock_outstanding.value), "", capital.common_stock_outstanding.semantic_status),
  ].join("");

  document.getElementById("warrantCards").innerHTML = [
    card("Warrants registrados", formatNumber(warrants.warrant_share_registration.value), "", warrants.warrant_share_registration.semantic_status),
    card("Warrants ejercidos", formatNumber(warrants.warrants_exercised_shares.value), "", warrants.warrants_exercised_shares.semantic_status),
    card("Ingresos brutos", `$${formatNumber(warrants.warrants_exercised_gross_proceeds.value)}M`, "", warrants.warrants_exercised_gross_proceeds.semantic_status),
  ].join("");

  document.getElementById("factsTable").innerHTML = safeFacts.facts.map((fact, index) => `
    <tr class="fact-row" tabindex="0" role="button" data-fact-index="${index}">
      <td>${fact.filing_date}</td>
      <td>${fact.form}</td>
      <td>${humanize(fact.fact_type, factTypeLabels)}</td>
      <td>${formatNumber(fact.numeric_value ?? fact.value_text)} ${unitText(fact.unit)}</td>
      <td>${badge(fact.semantic_status)}</td>
      <td><a href="${fact.evidence_url}" target="_blank" rel="noreferrer">fuente</a></td>
    </tr>
  `).join("");

  attachFactDetail(safeFacts.facts);

  const factsByAccession = new Map();
  for (const fact of safeFacts.facts) {
    const arr = factsByAccession.get(fact.accession_number) ?? [];
    arr.push(fact);
    factsByAccession.set(fact.accession_number, arr);
  }

  document.getElementById("signalsTimeline").innerHTML = safeSignals.signals.map((signal) => {
    const relatedFacts = factsByAccession.get(signal.accession_number) ?? [];
    const narrative = relatedFacts.length
      ? relatedFacts.slice(0, 2).map(factNarrative).join(" ")
      : (signal.snippet ?? "No hay snippet disponible.");
    const title = relatedFacts.length
      ? humanize(relatedFacts[0].fact_type, factTypeLabels)
      : `${signal.form} relevante`;

    return `
    <article class="timeline-item">
      <div class="timeline-top">
        <div>
          <div class="timeline-title">${title} · ${signal.filing_date}</div>
          <div class="subtle">${signal.accession_number}</div>
        </div>
        <span class="pill">score ${signal.relevance_score}</span>
      </div>
      <div class="subtle">${narrative}</div>
      <div class="topic-list">
        ${signal.candidate_topics.map((topic) => `<span class="topic">${humanize(topic, topicLabels)}</span>`).join("")}
        ${signal.matched_keywords.map((keyword) => `<span class="topic">${humanize(keyword, topicLabels)}</span>`).join("")}
      </div>
      <div style="margin-top:10px"><a href="${signal.sec_url}" target="_blank" rel="noreferrer">abrir filing en la SEC</a></div>
    </article>
  `;
  }).join("");

  const allFlags = [
    ...state.data_quality_flags,
    ...warrants.data_quality_flags,
    ...capital.data_quality_flags,
    ...(safeTreasury.data_quality_flags ?? []),
    ...(safePredictiveReadiness.data_quality_flags ?? []),
    ...(safeMarketHistory.data_quality_flags ?? []),
    ...(safeMarketFeatures.data_quality_flags ?? []),
    ...(safeMarketLabels.data_quality_flags ?? []),
    ...(safeTrainingDataset.data_quality_flags ?? []),
    ...(safeTrainingSplit.data_quality_flags ?? []),
    ...(safeBaselineEvaluation.data_quality_flags ?? []),
    ...(safeTrainedModel.data_quality_flags ?? []),
    ...(safeWalkForwardEvaluation.data_quality_flags ?? []),
    ...(safeModelComparison.data_quality_flags ?? []),
    ...(safeFacts.data_quality_flags ?? []),
    ...(safeSignals.data_quality_flags ?? []),
  ];

  document.getElementById("qualityFlags").innerHTML = allFlags.map((flag) => `
    <div class="flag">
      <strong>${flag.code}</strong>
      <div>${flag.message}</div>
    </div>
  `).join("");

  const atmRange = document.getElementById("atmRange");
  const warrantRange = document.getElementById("warrantRange");
  const atmRangeValue = document.getElementById("atmRangeValue");
  const warrantRangeValue = document.getElementById("warrantRangeValue");
  const scenarioRunway = document.getElementById("scenarioRunway");
  const scenarioFunding = document.getElementById("scenarioFunding");
  const scenarioCashAdded = document.getElementById("scenarioCashAdded");
  const scenarioCashSplit = document.getElementById("scenarioCashSplit");
  const scenarioDilution = document.getElementById("scenarioDilution");
  const scenarioDilutionHelp = document.getElementById("scenarioDilutionHelp");
  const scenarioTone = document.getElementById("scenarioTone");
  const scenarioToneHelp = document.getElementById("scenarioToneHelp");
  const scenarioPresetsContainer = document.getElementById("scenarioPresets");

  scenarioPresetsContainer.innerHTML = scenarioPresets.map((preset) => `
    <button class="preset-card" type="button" data-preset-id="${preset.id}" data-atm="${preset.atm}" data-warrants="${preset.warrants}">
      <div class="preset-title">${preset.title}</div>
      <div class="card-help">ATM ${preset.atm}% · warrants ${preset.warrants}%</div>
      <div class="card-help">${preset.note}</div>
    </button>
  `).join("");

  scenarioPresetsContainer.querySelectorAll("[data-preset-id]").forEach((button) => {
    button.addEventListener("click", () => {
      atmRange.value = button.dataset.atm;
      warrantRange.value = button.dataset.warrants;
      renderScenario(button.dataset.presetId);
    });
  });

  const renderScenario = (activePresetId = null) => {
    const atmPct = Number(atmRange.value);
    const warrantPct = Number(warrantRange.value);
    atmRangeValue.textContent = `${atmPct}%`;
    warrantRangeValue.textContent = `${warrantPct}%`;
    const result = calculateScenario({ treasury: safeTreasury, warrants, atmUsagePct: atmPct, warrantUsagePct: warrantPct });
    scenarioPresetsContainer.querySelectorAll("[data-preset-id]").forEach((button) => {
      button.classList.toggle("active", activePresetId != null && button.dataset.presetId === activePresetId);
    });
    if (result.runway == null) {
      scenarioRunway.textContent = "—";
      scenarioFunding.textContent = "Faltan inputs para este escenario";
      scenarioCashAdded.textContent = "—";
      scenarioCashSplit.textContent = "Sin desglose todavía";
      scenarioDilution.textContent = "—";
      scenarioDilutionHelp.textContent = "Sin cálculo disponible";
      scenarioTone.textContent = "indeterminado";
      scenarioTone.className = "card-value scenario-tone";
      scenarioToneHelp.textContent = "Faltan datos estructurados para simular este caso.";
      return;
    }
    scenarioRunway.textContent = formatMonths(result.runway);
    scenarioFunding.textContent = `Financiación adicional simulada: ${formatThousandsUsdAsMillions(result.addedFunding)}`;
    scenarioCashAdded.textContent = formatThousandsUsdAsMillions(result.addedFunding);
    scenarioCashSplit.textContent = `ATM: ${formatThousandsUsdAsMillions(result.atmAdd)} · warrants: ${formatThousandsUsdAsMillions(result.warrantAdd)}`;
    scenarioDilution.textContent = result.dilutionRatio == null ? "—" : pct(result.dilutionRatio);
    scenarioDilutionHelp.textContent =
      result.warrantSharesIssued == null || result.warrantSharesIssued === 0
        ? "Sin nuevas acciones por warrants en este escenario."
        : `${formatCompact(result.warrantSharesIssued, 2)} acciones potenciales por ejercicio de warrants.`;

    let toneLabel = "base";
    let toneClass = "neutral";
    let toneHelp = "Sin financiación adicional activada.";
    if (result.runway < 6) {
      toneLabel = "frágil";
      toneClass = "risk";
      toneHelp = "Incluso con este escenario, el runway seguiría por debajo de seis meses.";
    } else if (result.runway < 9) {
      toneLabel = "ajustado";
      toneClass = "warn";
      toneHelp = "El escenario alivia la presión, pero el margen financiero sigue siendo estrecho.";
    } else {
      toneLabel = "aliviado";
      toneClass = "good";
      toneHelp = "La liquidez simulada mejora materialmente el margen de maniobra.";
    }
    if ((result.dilutionRatio ?? 0) >= 0.15) {
      toneHelp += " Aun así, la dilución potencial por warrants ya es visible.";
    }
    scenarioTone.textContent = toneLabel;
    scenarioTone.className = `card-value scenario-tone ${toneClass}`;
    scenarioToneHelp.textContent = toneHelp;
  };

  atmRange.addEventListener("input", () => renderScenario());
  warrantRange.addEventListener("input", () => renderScenario());
  renderScenario();

  document.getElementById("forecastCards").innerHTML = [
    card("Sesgo principal", humanize(safeForecastPackage.primary_bias, biasLabels), "", "inferred"),
    card("Confianza", humanize(safeForecastPackage.confidence_label, confidenceLabels), "", "inferred"),
    card("Estado", safeForecastPackage.forecast_status === "driver_based" ? "basado en factores" : "degradado", "", "inferred"),
    card("Etapa del modelo", safeForecastPackage.model_stage === "structural_signal_v1" ? "señal estructural" : "modelo pendiente", "", "inferred"),
    card("Preparación predictiva", safeForecastPackage.prediction_readiness.value ?? "—", "", safeForecastPackage.prediction_readiness.semantic_status),
    card("Horizonte 1–20d", safeForecastPackage.horizon_1_20d.value ?? "—", "", safeForecastPackage.horizon_1_20d.semantic_status),
    card("Horizonte 20–60d", safeForecastPackage.horizon_20_60d.value ?? "—", "", safeForecastPackage.horizon_20_60d.semantic_status),
    card("Escenarios activos", String(safeForecastPackage.scenarios.length), "", "observed"),
    card("Subida 1–20d", formatPctNumber(safeForecastPackage.upside_probability_1_20d_pct.value), safeForecastPackage.probability_up_1_20d.value ?? "—", safeForecastPackage.upside_probability_1_20d_pct.semantic_status),
    card("Bajada 1–20d", formatPctNumber(safeForecastPackage.downside_probability_1_20d_pct.value), safeForecastPackage.probability_down_1_20d.value ?? "—", safeForecastPackage.downside_probability_1_20d_pct.semantic_status),
    card("Subida 20–60d", formatPctNumber(safeForecastPackage.upside_probability_20_60d_pct.value), safeForecastPackage.probability_up_20_60d.value ?? "—", safeForecastPackage.upside_probability_20_60d_pct.semantic_status),
    card("Bajada 20–60d", formatPctNumber(safeForecastPackage.downside_probability_20_60d_pct.value), safeForecastPackage.probability_down_20_60d.value ?? "—", safeForecastPackage.downside_probability_20_60d_pct.semantic_status),
  ].join("");

  document.getElementById("forecastDrivers").innerHTML = (safeForecastPackage.driver_scorecard ?? []).map((driver) => `
    <article class="driver-card">
      <div class="driver-level ${driver.directional_bias === "downside" ? "alto" : driver.directional_bias === "upside" ? "bajo" : "medio"}">
        ${driver.directional_bias === "downside" ? "presión" : driver.directional_bias === "upside" ? "alivio" : "mixto"}
      </div>
      <div class="insight-title">${driver.title}</div>
      <div class="card-help">puntuación ${driver.score.toFixed(2)} · peso ${(driver.weight * 100).toFixed(0)}%</div>
      <div class="subtle" style="margin-top:8px">${driver.summary}</div>
    </article>
  `).join("");

  document.getElementById("forecastScenarios").innerHTML = safeForecastPackage.scenarios.map((scenario) => `
    <article class="insight alert-${scenario.directional_bias === "downside" ? "high" : scenario.directional_bias === "neutral" ? "medium" : "low"}">
      <div class="insight-title">${scenario.title}</div>
      <div class="subtle">${scenario.summary}</div>
      <div class="card-help" style="margin-top:8px">Dirección: ${humanize(scenario.directional_bias, biasLabels)} · probabilidad: ${humanize(scenario.probability_bucket, confidenceLabels)}</div>
    </article>
  `).join("");

  document.getElementById("predictiveStage").textContent =
    safePredictiveReadiness.readiness_stage === "market_model_pending"
      ? "modelo de mercado pendiente"
      : safePredictiveReadiness.readiness_stage === "market_model_ready"
        ? "modelo de mercado listo"
        : "señal estructural";

  document.getElementById("predictiveStatusCards").innerHTML = [
    card("Datos de entrenamiento", safePredictiveReadiness.training_data_status.value ?? "—", "", safePredictiveReadiness.training_data_status.semantic_status),
    card("Histórico de mercado", safePredictiveReadiness.market_history_status.value ?? "—", "", safePredictiveReadiness.market_history_status.semantic_status),
    card("Pipeline de features", safePredictiveReadiness.feature_pipeline_status.value ?? "—", "", safePredictiveReadiness.feature_pipeline_status.semantic_status),
    card("Backtest", safePredictiveReadiness.backtest_status.value ?? "—", "", safePredictiveReadiness.backtest_status.semantic_status),
    card("Recomendación de despliegue", safePredictiveReadiness.deployment_recommendation.value ?? "—", "", safePredictiveReadiness.deployment_recommendation.semantic_status),
  ].join("");

  document.getElementById("predictiveDatasets").innerHTML = safePredictiveReadiness.required_datasets.map((item) => `
    <article class="driver-card">
      <div class="driver-level ${item.status === "ready" ? "bajo" : item.status === "partial" ? "medio" : "alto"}">${humanize(item.status, requirementStatusLabels)}</div>
      <div class="insight-title">${item.title}</div>
      <div class="subtle">${item.summary}</div>
    </article>
  `).join("");

  document.getElementById("predictiveFeatures").innerHTML = safePredictiveReadiness.required_features.map((item) => `
    <article class="driver-card">
      <div class="driver-level ${item.status === "ready" ? "bajo" : item.status === "partial" ? "medio" : "alto"}">${humanize(item.status, requirementStatusLabels)}</div>
      <div class="insight-title">${item.title}</div>
      <div class="subtle">${item.summary}</div>
    </article>
  `).join("");

  document.getElementById("predictiveMilestones").innerHTML = safePredictiveReadiness.milestones.map((item) => `
    <article class="insight alert-${item.status === "completed" ? "low" : item.status === "in_progress" ? "medium" : "high"}">
      <div class="insight-title">${item.title}</div>
      <div class="card-help">${humanize(item.status, requirementStatusLabels)}</div>
      <div class="subtle">${item.summary}</div>
    </article>
  `).join("");

  document.getElementById("marketSourceStatus").textContent =
    safeMarketHistory.source_classification === "provisional_market_data" ? "fuente provisional" : "fuente validada";

  document.getElementById("marketSummaryCards").innerHTML = [
    card("Fuente de mercado", safeMarketHistory.source_name ?? "—", "", "inferred"),
    card("Sesiones cargadas", String(safeMarketHistory.bars?.length ?? 0), "", "observed"),
    card("Último cierre disponible", latestBar?.close == null ? "—" : `$${formatNumber(latestBar.close)}`, latestBar?.date ?? "", "observed"),
    card("Último volumen", latestBar?.volume == null ? "—" : formatCompact(latestBar.volume, 2), latestBar?.date ?? "", "observed"),
  ].join("");

  document.getElementById("marketFeatureCards").innerHTML = [
    card("Retorno 1 día", latestFeature?.return_1d_pct == null ? "—" : formatPctNumber(latestFeature.return_1d_pct), latestFeature?.date ?? "", "inferred"),
    card("Retorno 5 días", latestFeature?.return_5d_pct == null ? "—" : formatPctNumber(latestFeature.return_5d_pct), latestFeature?.date ?? "", "inferred"),
    card("Retorno 20 días", latestFeature?.return_20d_pct == null ? "—" : formatPctNumber(latestFeature.return_20d_pct), latestFeature?.date ?? "", "inferred"),
    card("Volatilidad 20d", latestFeature?.volatility_20d_pct == null ? "—" : formatPctNumber(latestFeature.volatility_20d_pct), latestFeature?.date ?? "", "inferred"),
    card("Volumen medio 20d", latestFeature?.avg_volume_20d == null ? "—" : formatCompact(latestFeature.avg_volume_20d, 2), latestFeature?.date ?? "", "inferred"),
    card("Volumen relativo 20d", latestFeature?.relative_volume_20d == null ? "—" : `${latestFeature.relative_volume_20d.toFixed(2)}x`, latestFeature?.date ?? "", "inferred"),
  ].join("");

  const labeledRows = (safeMarketLabels.rows ?? []).filter((row) => row.forward_return_20_60d_pct != null);
  const latestLabeledRow = labeledRows[labeledRows.length - 1];

  document.getElementById("marketLabelCards").innerHTML = [
    card("Etapa de labels", safeMarketLabels.label_stage === "market_labels_v1" ? "labels v1" : "—", "", "inferred"),
    card("Filas con etiqueta 1–5d", String((safeMarketLabels.rows ?? []).filter((row) => row.forward_return_1_5d_pct != null).length), "", "observed"),
    card("Filas con etiqueta 5–20d", String((safeMarketLabels.rows ?? []).filter((row) => row.forward_return_5_20d_pct != null).length), "", "observed"),
    card("Filas con etiqueta 20–60d", String((safeMarketLabels.rows ?? []).filter((row) => row.forward_return_20_60d_pct != null).length), "", "observed"),
    card("Última etiqueta 1–5d", latestLabeledRow?.forward_return_1_5d_pct == null ? "—" : formatPctNumber(latestLabeledRow.forward_return_1_5d_pct), latestLabeledRow?.date ?? "", "inferred"),
    card("Última etiqueta 20–60d", latestLabeledRow?.forward_return_20_60d_pct == null ? "—" : formatPctNumber(latestLabeledRow.forward_return_20_60d_pct), latestLabeledRow?.date ?? "", "inferred"),
  ].join("");

  document.getElementById("trainingDatasetCards").innerHTML = [
    card("Etapa del dataset", safeTrainingDataset.dataset_stage === "training_dataset_v1" ? "training dataset v1" : "—", "", "inferred"),
    card("Filas totales", String(safeTrainingDataset.row_count ?? 0), "", "observed"),
    card("Filas con label 1–5d", String((safeTrainingDataset.rows ?? []).filter((row) => row.forward_return_1_5d_pct != null).length), "", "observed"),
    card("Filas con label 5–20d", String((safeTrainingDataset.rows ?? []).filter((row) => row.forward_return_5_20d_pct != null).length), "", "observed"),
    card("Filas con label 20–60d", String((safeTrainingDataset.rows ?? []).filter((row) => row.forward_return_20_60d_pct != null).length), "", "observed"),
    card("Última fecha entrenable", (safeTrainingDataset.rows ?? [])[safeTrainingDataset.rows.length - 1]?.date ?? "—", `Última sesión incluida en este snapshot: ${formatDateEs((safeTrainingDataset.rows ?? [])[safeTrainingDataset.rows.length - 1]?.date)}.`, "observed"),
  ].join("");

  const hasSignalEngine = isOk(signalEngine);
  const hasPredictionOutlook = isOk(predictionOutlook);
  const latestTrainingRow = (safeTrainingDataset.rows ?? []).at(-1) ?? {};
  const earliestSignal = [...(safeSignals.signals ?? [])].sort((a, b) => (a.filing_date > b.filing_date ? 1 : -1))[0];

  let warrantExecutionSignal;
  let atmUsageSignal;
  let sellingPressureBreakdown;
  let sellingPressureTimeline;

  if (hasSignalEngine) {
    warrantExecutionSignal = signalEngine.warrant_execution_signal;
    atmUsageSignal = signalEngine.atm_usage_signal;
    sellingPressureBreakdown = signalEngine.selling_pressure_breakdown;
    sellingPressureTimeline = signalEngine.selling_pressure_timeline ?? [];
  } else {
    warrantExecutionSignal = buildWarrantExecutionSignal({
      warrants,
      capital,
      latestBar,
      latestFeature,
      latestTrainingRow,
    });
    atmUsageSignal = buildAtmUsageSignal({
      treasury: safeTreasury,
      warrants,
      latestBar,
      latestFeature,
      latestTrainingRow,
    });
    sellingPressureBreakdown = buildSellingPressureBreakdown({
      warrantExecutionSignal,
      atmUsageSignal,
      latestFeature,
      latestTrainingRow,
    });
    sellingPressureTimeline = buildSellingPressureTimeline({
      marketHistory: safeMarketHistory,
      marketFeatures: safeMarketFeatures,
      trainingRows: safeTrainingDataset.rows ?? [],
      warrants,
      capital,
      treasury: safeTreasury,
      lookback: 10,
    });
  }
  const sellingPressureSummary = buildSellingPressureSummary(sellingPressureTimeline);
  const predictionDeskRead = hasPredictionOutlook && predictionOutlook.callouts?.length && predictionOutlook.cards?.length
    ? { callouts: predictionOutlook.callouts, cards: predictionOutlook.cards }
    : buildPredictionDeskRead({
        forecastPackage: safeForecastPackage,
        predictiveReadiness: safePredictiveReadiness,
        modelComparison: safeModelComparison,
        latestFeature,
        latestTrainingRow,
        latestSignal,
        sellingPressureBreakdown,
      });
  document.getElementById("forecastPredictionCallout").innerHTML = predictionDeskRead.callouts.map((item) => `
    <article class="insight alert-${item.level}">
      <div class="insight-title">${item.title}</div>
      <div class="subtle">${item.body}</div>
    </article>
  `).join("");

  document.getElementById("forecastPredictionCards").innerHTML = predictionDeskRead.cards.map((item) =>
    card(item.label, item.value, item.helper, item.status)
  ).join("");
  const operationalMarker = hasPredictionOutlook ? [] : buildOperationalMarker({
    forecastPackage: safeForecastPackage,
    latestFeature,
    latestTrainingRow,
    sellingPressureBreakdown,
    warrantExecutionSignal,
    atmUsageSignal,
  });
  const convictionTimeline = hasPredictionOutlook ? [] : buildConvictionTimeline(sellingPressureTimeline);
  const priceScenarioTable = hasPredictionOutlook ? [] : buildPriceScenarioTable({
    warrants,
    latestBar,
    latestFeature,
    treasury: safeTreasury,
    warrantExecutionSignal,
    atmUsageSignal,
  });
  const actionPlan = hasPredictionOutlook ? [] : buildActionPlan({
    warrants,
    latestBar,
    latestFeature,
    latestSignal,
    sellingPressureBreakdown,
    warrantExecutionSignal,
    atmUsageSignal,
  });
  const todayStatus = hasPredictionOutlook ? null : buildTodayStatus({
    latestBar,
    warrants,
    latestFeature,
    latestSignal,
    sellingPressureBreakdown,
    actionPlan,
    regimeShiftSummary,
  });
  const rulesEngine = hasPredictionOutlook ? [] : buildRulesEngine({
    warrants,
    latestBar,
    latestFeature,
    latestSignal,
    treasury: safeTreasury,
    warrantExecutionSignal,
    atmUsageSignal,
    sellingPressureBreakdown,
  });
  const operationalMarkerCards = hasPredictionOutlook && predictionOutlook.operational_marker?.length
    ? predictionOutlook.operational_marker
    : operationalMarker;
  const actionPlanCards = hasPredictionOutlook && predictionOutlook.action_plan?.length
    ? predictionOutlook.action_plan
    : actionPlan;
  const todayStatusCard = hasPredictionOutlook && predictionOutlook.today_status
    ? predictionOutlook.today_status
    : todayStatus;
  const heroTodayStatusBody = [
    typeof latestBar?.close === "number" ? `Cierre ${formatNumber(latestBar.close)} USD.` : "",
    typeof latestFeature?.relative_volume_20d === "number" ? `Volumen ${latestFeature.relative_volume_20d.toFixed(2)}x.` : "",
    sellingPressureBreakdown?.dominant ? `Ahora pesa más ${sellingPressureBreakdown.dominant}.` : "",
    todayStatusCard?.title === "Estado hoy: revisar inmediatamente"
      ? "Conviene revisar ya."
      : todayStatusCard?.title === "Estado hoy: vigilar de cerca"
        ? "Conviene vigilar de cerca."
        : "Hoy no pide cambios inmediatos.",
  ].filter(Boolean).join(" ");
  const heroForecastBody = [
    nextSessionsOutlook?.headlineCards?.[0]?.value ?? "",
    nextSessionsOutlook?.headlineCards?.[1]?.value ? `Precio probable: ${nextSessionsOutlook.headlineCards[1].value}.` : "",
    nextSessionsOutlook?.headlineCards?.[2]?.value ? `Warrants: ${nextSessionsOutlook.headlineCards[2].value}.` : "",
  ].filter(Boolean).join(" ");
  const rulesEngineGroups = hasPredictionOutlook && predictionOutlook.rules_engine?.length
    ? predictionOutlook.rules_engine
    : rulesEngine;
  const convictionTimelineRows = hasPredictionOutlook && predictionOutlook.conviction_timeline?.length
    ? predictionOutlook.conviction_timeline
    : convictionTimeline;
  const priceScenarioRows = hasPredictionOutlook && predictionOutlook.price_scenarios?.length
    ? predictionOutlook.price_scenarios
    : priceScenarioTable;
  const signalHorizons = hasPredictionOutlook && predictionOutlook.signal_horizons?.length
    ? predictionOutlook.signal_horizons
    : hasSignalEngine && signalEngine.signal_horizons?.length
      ? signalEngine.signal_horizons
      : buildSignalHorizons({
          sellingPressureTimeline,
          forecastPackage: safeForecastPackage,
        });
  nextSessionsOutlook = buildNextSessionsOutlook({
    forecastPackage: safeForecastPackage,
    warrants,
    latestBar,
    latestFeature,
    latestSignal,
    sellingPressureBreakdown,
    warrantExecutionSignal,
    atmUsageSignal,
    regimeShiftSummary,
    signalHorizons,
    priceScenarioRows,
    trainingRows: safeTrainingDataset.rows ?? [],
  });
  document.getElementById("executiveHeadline").textContent = buildExecutiveHeadline({
    capital,
    treasury: safeTreasury,
    forecastPackage: safeForecastPackage,
    regimeShiftSummary,
    nextSessionsOutlook,
  });
  const conflictDetector = hasPredictionOutlook && predictionOutlook.conflict_detector?.length
    ? predictionOutlook.conflict_detector
    : hasSignalEngine && signalEngine.conflict_detector?.length
      ? signalEngine.conflict_detector
      : buildConflictDetector({
          signalHorizons,
          forecastPackage: safeForecastPackage,
          sellingPressureBreakdown,
          warrantExecutionSignal,
          atmUsageSignal,
        });
  const executionProxyDetector = hasSignalEngine && signalEngine.execution_proxy_detector?.length
    ? signalEngine.execution_proxy_detector
    : [
        {
          title: "Qué sí podemos inferir",
          level: "bajo",
          body: "Podemos aproximar si el flujo cuadra más con warrants o con ATM a partir de precio, volumen, strike y recencia de señales.",
          helper: "Vista proxy; no confirmación directa."
        },
        {
          title: "Qué no confirma todavía",
          level: "medio",
          body: "Sin datos de ventas a crédito enlazadas o disclosures intraperiodo, la lectura sigue siendo inferencial.",
          helper: "Sirve para probabilidad, no para certeza legal."
        },
      ];
  document.getElementById("forecastOperationalMarker").innerHTML = operationalMarkerCards.map((item) => `
    <article class="driver-card">
      <div class="driver-level ${item.level}">${item.level === "alto" ? "mover mesa" : item.level === "medio" ? "vigilar" : "estable"}</div>
      <div class="insight-title">${item.title}</div>
      <div class="subtle" style="margin-bottom:8px">${item.body}</div>
      <div class="card-help">${item.helper}</div>
    </article>
  `).join("");
  document.getElementById("forecastConvictionTimeline").innerHTML = `
    <div class="pressure-legend">
      <span class="legend-item"><span class="legend-swatch atm"></span> Convicción ATM</span>
      <span class="legend-item"><span class="legend-swatch warrants"></span> Convicción warrants</span>
      <span class="legend-item"><span class="legend-swatch technical"></span> Señal mixta / técnica</span>
    </div>
    ${convictionTimelineRows.map((row) => `
      <article class="chart-card">
        <div class="chart-head">
          <div class="chart-label">${formatDateEs(row.date)}</div>
          <div class="chart-value">${row.conviction}</div>
        </div>
        <div style="margin-bottom:10px">
          <span class="dominant-chip ${row.dominantTone}">Dominante: ${row.dominant}</span>
        </div>
        <div class="card-help">${row.body}</div>
        <div class="bar-track" style="margin-top:10px">
          <div class="bar-fill" style="width: ${Math.max(0, Math.min(row.margin, 1)) * 100}%; background: ${row.dominantTone === "atm" ? "#74c0fc" : row.dominantTone === "warrants" ? "#ffd43b" : "#ff922b"}"></div>
        </div>
        <div class="card-help" style="margin-top:8px">Gap dominante vs segunda lectura: ${(row.margin * 100).toFixed(1)} pp.</div>
      </article>
    `).join("")}
  `;
  document.getElementById("forecastPriceScenarios").innerHTML = priceScenarioRows.map((item) => `
    <article class="driver-card">
      <div class="driver-level ${item.level}">${item.level === "alto" ? "más ATM" : item.level === "medio" ? "zona gris" : "más warrants"}</div>
      <div class="insight-title">${item.title}</div>
      <div class="subtle" style="margin-bottom:8px">${item.body}</div>
      <div class="card-help">${item.helper}</div>
    </article>
  `).join("");
  document.getElementById("forecastActionPlan").innerHTML = actionPlanCards.map((item) => `
    <article class="driver-card">
      <div class="driver-level ${item.level}">${item.level === "alto" ? "actuar ya" : item.level === "medio" ? "seguir encima" : "sin cambios"}</div>
      <div class="insight-title">${item.title}</div>
      <div class="subtle" style="margin-bottom:8px">${item.body}</div>
      <div class="card-help">${item.helper}</div>
    </article>
  `).join("");
  document.getElementById("forecastRulesEngine").innerHTML = rulesEngineGroups.map((group) => `
    <article class="driver-card">
      <div class="driver-level ${group.tone}">${group.activeCount}/${group.totalCount} activas</div>
      <div class="insight-title">${group.title}</div>
      <div class="card-help" style="margin-bottom:10px">Motor explicable de señales: qué reglas están empujando la lectura hoy.</div>
      <div class="subtle">
        ${group.items.map((item) => `${item.active ? "●" : "○"} ${item.text}`).join("<br />")}
      </div>
    </article>
  `).join("");
  document.getElementById("forecastConflictDetector").innerHTML = conflictDetector.map((item) => `
    <article class="driver-card">
      <div class="driver-level ${item.level}">${item.level === "alto" ? "conflicto" : item.level === "medio" ? "mezcla" : "alineado"}</div>
      <div class="insight-title">${item.title}</div>
      <div class="subtle" style="margin-bottom:8px">${item.body}</div>
      <div class="card-help">${item.helper}</div>
    </article>
  `).join("");
  document.getElementById("forecastSignalHorizons").innerHTML = signalHorizons.map((item) => `
    <article class="driver-card">
      <div class="driver-level ${item.level}">${item.title}</div>
      <div class="insight-title">${item.body}</div>
      <div class="card-help">${item.helper}</div>
    </article>
  `).join("");
  document.getElementById("nextSessionsSummary").innerHTML = nextSessionsOutlook.summary.map((item) => `
    <article class="insight alert-${item.level}">
      <div class="insight-title">${item.title}</div>
      <div class="subtle">${item.body}</div>
    </article>
  `).join("");
  document.getElementById("nextSessionsHeadlineCards").innerHTML = (nextSessionsOutlook.headlineCards ?? []).map((item, index) => `
    <article class="card next-range-card ${item.tone} ${index === 0 ? "headline-primary" : ""}">
      <div class="range-kicker ${item.tone}">${item.kicker ?? ""}</div>
      <div class="card-label">${item.label}</div>
      <div class="card-value">${item.value}</div>
      <div class="card-help">${item.helper}</div>
    </article>
  `).join("");
  document.getElementById("nextSessionsCards").innerHTML = nextSessionsOutlook.cards.map((item) =>
    card(item.label, item.value, item.helper, item.status)
  ).join("");
  document.getElementById("heroTodayStatus").innerHTML = `
    <article class="insight alert-${todayStatusCard.level}">
      <div class="insight-title">${todayStatusCard.title}</div>
      <div class="subtle">${heroTodayStatusBody}</div>
    </article>
    <article class="insight alert-${(nextSessionsOutlook?.headlineCards?.[0]?.tone ?? "base") === "bear" ? "high" : (nextSessionsOutlook?.headlineCards?.[0]?.tone ?? "base") === "bull" ? "medium" : "low"}">
      <div class="insight-title">Predicción ejecutiva inmediata</div>
      <div class="subtle">${heroForecastBody}</div>
    </article>
  `;
  document.getElementById("executiveSemaphores").innerHTML = buildExecutiveSemaphores({
    capital,
    treasury: safeTreasury,
    forecastPackage: safeForecastPackage,
    regimeShiftSummary,
    nextSessionsOutlook,
  }).map((item) => `
    <article class="semaphore-card nav-card" role="button" tabindex="0" data-target-section="${item.target}">
      <div class="semaphore-top">
        <div class="card-label">${item.label}</div>
        <span class="semaphore-dot ${item.level}"></span>
      </div>
      <div class="card-value">${item.value}</div>
      <div class="semaphore-level ${item.level}">${humanize(item.level, executiveToneMap)}</div>
      <div class="card-help">${item.help}</div>
    </article>
  `).join("");
  document.getElementById("eventReactionCards").innerHTML = [
    card(
      "Último filing relevante",
      latestSignal ? `${latestSignal.form} · ${latestSignal.filing_date}` : "—",
      latestSignal ? (latestSignal.candidate_topics ?? []).map((topic) => humanize(topic, topicLabels)).join(" · ") : "Sin señal reciente estructurada.",
      "observed"
    ),
    card(
      "Relevancia con decaimiento 30d",
      latestTrainingRow.decayed_event_relevance_30d == null ? "—" : formatNumber(latestTrainingRow.decayed_event_relevance_30d),
      latestTrainingRow.high_relevance_signal_count_30d == null
        ? "Sin recuento reciente."
        : `${latestTrainingRow.high_relevance_signal_count_30d} señales de alta relevancia en los últimos 30 días.`,
      "inferred"
    ),
    card(
      "Retorno desde el último filing",
      latestTrainingRow.post_signal_return_pct == null ? "—" : formatPctNumber(latestTrainingRow.post_signal_return_pct),
      latestTrainingRow.days_since_last_signal == null
        ? "No disponible."
        : `Han pasado ${latestTrainingRow.days_since_last_signal} días desde la última señal estructurada.`,
      "inferred"
    ),
    card(
      "Tema reciente principal",
      latestTrainingRow.latest_signal_is_warrant ? "warrants" : latestTrainingRow.latest_signal_is_capital_raising ? "ampliación de capital" : latestTrainingRow.latest_signal_is_dilution ? "dilución" : "sin tema principal",
      `Dilución ${latestTrainingRow.days_since_last_dilution_signal ?? "—"}d · warrants ${latestTrainingRow.days_since_last_warrant_signal ?? "—"}d · capital ${latestTrainingRow.days_since_last_capital_raising_signal ?? "—"}d`,
      "inferred"
    ),
    card(
      "Intensidad de eventos 30d",
      latestTrainingRow.event_signal_count_30d == null ? "—" : String(latestTrainingRow.event_signal_count_30d),
      latestTrainingRow.event_signal_count_7d == null
        ? "Sin dato semanal."
        : `${latestTrainingRow.event_signal_count_7d} señales en 7 días.`,
      "observed"
    ),
    card(
      "Cobertura histórica de señales",
      String((safeSignals.signals ?? []).length),
      earliestSignal ? `Señales estructuradas desde ${earliestSignal.filing_date}.` : "Sin histórico estructurado todavía.",
      "observed"
    ),
    card(
      "Lectura de reacción",
      latestTrainingRow.post_signal_return_pct == null
        ? "sin dato"
        : latestTrainingRow.post_signal_return_pct > 5
          ? "reacción positiva"
        : latestTrainingRow.post_signal_return_pct < -5
          ? "reacción negativa"
            : "reacción neutra",
      "Sirve para ver si el precio acompaña o contradice al último filing relevante.",
      "inferred"
    ),
    card(
      "Probable ejecución de warrants",
      warrantExecutionSignal.probability == null ? "—" : pct(warrantExecutionSignal.probability),
      warrantExecutionSignal.probability == null
        ? "Sin estructura suficiente."
        : `${warrantExecutionSignal.label} · ${warrantExecutionSignal.ingredients.join(" · ")}`,
      "inferred"
    ),
    card(
      "Resumen táctico warrants",
      warrantExecutionSignal.label,
      warrantExecutionSignal.summary,
      "inferred"
    ),
    card(
      "Probable uso de ATM",
      atmUsageSignal.probability == null ? "—" : pct(atmUsageSignal.probability),
      atmUsageSignal.probability == null
        ? "Sin estructura suficiente."
        : `${atmUsageSignal.label} · ${atmUsageSignal.ingredients.join(" · ")}`,
      "inferred"
    ),
    card(
      "Resumen táctico ATM",
      atmUsageSignal.label,
      atmUsageSignal.summary,
      "inferred"
    ),
    card(
      "Qué pesa más en ventas",
      sellingPressureBreakdown.dominant,
      `Foto del snapshot actual a partir de precio, volumen, strike y contexto de financiación.`,
      "inferred"
    ),
    card(
      "Desglose presión: warrants",
      pct(sellingPressureBreakdown.warrantsShare),
      "Peso relativo estimado dentro de la presión vendedora total.",
      "inferred"
    ),
    card(
      "Desglose presión: ATM",
      pct(sellingPressureBreakdown.atmShare),
      "Peso relativo estimado dentro de la presión vendedora total.",
      "inferred"
    ),
    card(
      "Desglose presión: técnica/mercado",
      pct(sellingPressureBreakdown.technicalShare),
      "Captura la parte no explicada directamente por warrants o ATM.",
      "inferred"
    ),
  ].join("");

  document.getElementById("sellingPressureTimeline").innerHTML = sellingPressureTimeline.map((row) => `
    <article class="chart-card">
      <div class="chart-head">
        <div class="chart-label">${formatDateEs(row.date)}</div>
        <div class="chart-value">${row.close == null ? "—" : `$${formatNumber(row.close)}`}</div>
      </div>
      <div style="margin-bottom:10px">
        <span class="dominant-chip ${row.dominant === "ATM" ? "atm" : row.dominant === "warrants" ? "warrants" : "technical"}">
          Dominante: ${row.dominant}
        </span>
      </div>
      <div class="card-help">Warrants ${pct(row.warrantsShare)} · ATM ${pct(row.atmShare)} · Técnica ${pct(row.technicalShare)}</div>
      <div class="bar-track" style="margin-top:10px">
        <div class="bar-fill" style="width: ${Math.max(0, Math.min(row.warrantsShare, 1)) * 100}%; background: #ffd43b"></div>
      </div>
      <div class="bar-track" style="margin-top:8px">
        <div class="bar-fill" style="width: ${Math.max(0, Math.min(row.atmShare, 1)) * 100}%; background: #74c0fc"></div>
      </div>
      <div class="bar-track" style="margin-top:8px">
        <div class="bar-fill" style="width: ${Math.max(0, Math.min(row.technicalShare, 1)) * 100}%; background: #ff922b"></div>
      </div>
    </article>
  `).join("");

  document.getElementById("sellingPressureTimeline").insertAdjacentHTML(
    "afterbegin",
    `
      <div class="pressure-legend">
        <span class="legend-item"><span class="legend-swatch warrants"></span> Warrants</span>
        <span class="legend-item"><span class="legend-swatch atm"></span> ATM</span>
        <span class="legend-item"><span class="legend-swatch technical"></span> Técnica/mercado</span>
      </div>
    `
  );

  document.getElementById("sellingPressureSummary").innerHTML = sellingPressureSummary.map((item) => `
    <article class="insight">
      <div class="insight-title">${item.title}</div>
      <div class="subtle">${item.body}</div>
    </article>
  `).join("");

  document.getElementById("strikeAtmPressureCards").innerHTML = buildStrikeAtmPressureCards({
    warrants,
    treasury: safeTreasury,
    latestBar,
    latestFeature,
    latestTrainingRow,
    warrantExecutionSignal,
    atmUsageSignal,
  }).join("");

  document.getElementById("regimeShiftCards").innerHTML = buildRegimeShiftCards(
    sellingPressureTimeline
  ).join("");

  document.getElementById("executionProxyDetector").innerHTML = executionProxyDetector.map((item) =>
    card(
      item.title,
      item.level === "alto" ? "prudencia" : item.level === "medio" ? "seguimiento" : "útil",
      `${item.body} ${item.helper}`,
      "inferred"
    )
  ).join("");

  document.getElementById("trainingSplitCards").innerHTML = (safeTrainingSplit.windows ?? []).map((window) =>
    card(
      `Split ${window.split_name}`,
      String(window.row_count),
      `${window.start_date} → ${window.end_date}`,
      "observed"
    )
  ).join("");

  document.getElementById("baselineCards").innerHTML = (safeBaselineEvaluation.metrics ?? []).map((metric) =>
    card(
      `Baseline ${metric.split_name}`,
      metric.accuracy == null ? "—" : formatPctNumber(metric.accuracy * 100),
      `positivos predichos ${metric.predicted_positive_rate == null ? "—" : `${(metric.predicted_positive_rate * 100).toFixed(1)}%`} · positivos reales ${metric.actual_positive_rate == null ? "—" : `${(metric.actual_positive_rate * 100).toFixed(1)}%`}`,
      "inferred"
    )
  ).join("");

  document.getElementById("trainedModelCards").innerHTML = [
    card("Modelo entrenado", safeTrainedModel.model_name ?? "—", "Entrenado solo con datos pasados disponibles en el snapshot actual.", "inferred"),
    card(
      "Candidato seleccionado",
      safeTrainedModel.selected_candidate_id ?? "—",
      safeTrainedModel.selection_strategy ?? "Selección automática no disponible.",
      "inferred"
    ),
    card(
      "Features activas",
      String((safeTrainedModel.selected_feature_names ?? []).length),
      (safeTrainedModel.selected_feature_names ?? []).join(" · ") || "No disponible",
      "inferred"
    ),
    card(
      "Cobertura del candidato",
      String((safeTrainedModel.metrics ?? [])[0]?.row_count ?? 0),
      "Filas válidas de entrenamiento para la familia de features seleccionada.",
      "observed"
    ),
    ...((safeTrainedModel.metrics ?? []).map((metric) =>
      card(
        `Accuracy ${metric.split_name}`,
        metric.accuracy == null ? "—" : formatPctNumber(metric.accuracy * 100),
        `positivos predichos ${metric.predicted_positive_rate == null ? "—" : `${(metric.predicted_positive_rate * 100).toFixed(1)}%`} · positivos reales ${metric.actual_positive_rate == null ? "—" : `${(metric.actual_positive_rate * 100).toFixed(1)}%`}`,
        "inferred"
      )
    )),
    ...((safeTrainedModel.feature_weights ?? []).slice(0, 3).map((feature) =>
      card(
        `Peso ${feature.feature_name}`,
        formatNumber(feature.weight),
        `media ${formatNumber(feature.mean)} · desvío ${formatNumber(feature.std)}`,
        "inferred"
      )
    )),
  ].join("");

  document.getElementById("walkForwardCards").innerHTML = [
    card("Walk-forward medio", safeWalkForwardEvaluation.average_accuracy == null ? "—" : formatPctNumber(safeWalkForwardEvaluation.average_accuracy * 100), "Evaluación temporal rolling sobre los datos históricos disponibles en el snapshot actual.", "inferred"),
    card(
      "Features en walk-forward",
      String((safeWalkForwardEvaluation.selected_feature_names ?? []).length),
      (safeWalkForwardEvaluation.selected_feature_names ?? []).join(" · ") || "No disponible",
      "inferred"
    ),
    ...((safeWalkForwardEvaluation.windows ?? []).map((window) =>
      card(
        `WF ${window.window_id}`,
        window.accuracy == null ? "—" : formatPctNumber(window.accuracy * 100),
        `${window.test_start_date} → ${window.test_end_date}`,
        "observed"
      )
    )),
  ].join("");

  const bySplit = (safeModelComparison.metrics ?? []).reduce((acc, metric) => {
    acc[metric.split_name] = acc[metric.split_name] ?? [];
    acc[metric.split_name].push(metric);
    return acc;
  }, {});

  const getMetric = (modelId, splitName) =>
    (safeModelComparison.metrics ?? []).find((metric) => metric.model_id === modelId && metric.split_name === splitName);

  const validationBaseline = getMetric("heuristic_baseline_v1", "validation");
  const validationModel = getMetric("trained_logistic_v1", "validation");
  const testBaseline = getMetric("heuristic_baseline_v1", "test");
  const testModel = getMetric("trained_logistic_v1", "test");
  const validationDelta = validationModel?.accuracy != null && validationBaseline?.accuracy != null
    ? validationModel.accuracy - validationBaseline.accuracy
    : null;
  const testDelta = testModel?.accuracy != null && testBaseline?.accuracy != null
    ? testModel.accuracy - testBaseline.accuracy
    : null;
  const researchChampion = safeModelResearch.current_champion_candidate_id ?? "—";
  const researchChallenger = safeModelResearch.current_challenger_candidate_id ?? "—";
  const researchGap = safeModelResearch.trained_model_test_accuracy != null && safeModelResearch.baseline_test_accuracy != null
    ? safeModelResearch.trained_model_test_accuracy - safeModelResearch.baseline_test_accuracy
    : null;
  const researchCandidates = (safeModelResearch.candidates ?? []).slice(0, 6);
  const researchChampionCard = (safeModelResearch.candidates ?? []).find((candidate) => candidate.candidate_id === researchChampion);
  const researchChallengerCard = (safeModelResearch.candidates ?? []).find((candidate) => candidate.candidate_id === researchChallenger);
  const challengerTestEdge = researchChallengerCard?.test_accuracy != null && researchChampionCard?.test_accuracy != null
    ? researchChallengerCard.test_accuracy - researchChampionCard.test_accuracy
    : null;
  const challengerValidationEdge = researchChallengerCard?.validation_accuracy != null && researchChampionCard?.validation_accuracy != null
    ? researchChallengerCard.validation_accuracy - researchChampionCard.validation_accuracy
    : null;

  document.getElementById("modelComparisonCards").innerHTML = [
    card("Mejor en validación", safeModelComparison.best_validation_model_id ?? "—", "Comparado sobre datos pasados del snapshot actual, sin mirar al futuro.", "inferred"),
    card("Mejor en test", safeModelComparison.best_test_model_id ?? "—", "Comparado sobre la última ventana temporal de test disponible.", "inferred"),
    card("Campeón actual", researchChampion, "Candidato promocionado en el snapshot actual del martes 21 de julio de 2026.", "inferred"),
    card("Challenger actual", researchChallenger, researchChallenger === "—" ? "No hay challenger estructurado todavía." : "Mejor candidato alternativo observado en la investigación rápida del pipeline.", "inferred"),
    card(
      "Gap modelo vs baseline · test",
      researchGap == null ? "—" : formatPctNumber(researchGap * 100),
      researchGap == null
        ? "Comparación no disponible."
        : researchGap >= 0
          ? "El modelo entrenado ya gana a la baseline en test."
          : "La baseline sigue por delante del modelo entrenado en test.",
      "inferred"
    ),
    card(
      "Delta vs baseline · validation",
      validationDelta == null ? "—" : formatPctNumber(validationDelta * 100),
      validationDelta == null
        ? "Comparación no disponible."
        : validationDelta >= 0
          ? "El modelo entrenado mejora frente a la baseline heurística en validation."
          : "La baseline heurística sigue por delante en validation.",
      "inferred"
    ),
    card(
      "Delta vs baseline · test",
      testDelta == null ? "—" : formatPctNumber(testDelta * 100),
      testDelta == null
        ? "Comparación no disponible."
        : testDelta >= 0
          ? "El modelo entrenado mejora frente a la baseline heurística en test."
          : "La baseline heurística sigue por delante en test.",
      "inferred"
    ),
    card(
      "Lectura operativa",
      safeModelComparison.best_test_model_id === "trained_logistic_v1"
        ? "El modelo entrenado ya domina fuera de muestra."
        : "La baseline sigue mandando en test.",
      safeModelComparison.best_test_model_id === "trained_logistic_v1"
        ? "Podría plantearse promoción controlada."
        : "El sistema debe seguir en shadow hasta superar claramente al baseline.",
      "inferred"
    ),
    ...(["validation", "test"].flatMap((splitName) =>
      (bySplit[splitName] ?? []).map((metric) =>
        card(
          `${metric.model_label} · ${splitName}`,
          metric.accuracy == null ? "—" : formatPctNumber(metric.accuracy * 100),
          `predichos positivos ${metric.predicted_positive_rate == null ? "—" : `${(metric.predicted_positive_rate * 100).toFixed(1)}%`} · reales ${metric.actual_positive_rate == null ? "—" : `${(metric.actual_positive_rate * 100).toFixed(1)}%`}`,
          "inferred"
        )
      )
    )),
  ].join("");

  document.getElementById("modelResearchSummary").innerHTML = [
    `<article class="insight">
      <div class="insight-title">Lectura del laboratorio de modelos</div>
      <div class="card-help">${
        researchChallenger === "—"
          ? "Todavía no hay challenger estructurado."
          : challengerTestEdge != null && challengerTestEdge > 0
            ? `${researchChallenger} gana en test a ${researchChampion} por ${formatPctNumber(challengerTestEdge * 100)}, pero aún no se promociona automáticamente.`
            : `${researchChampion} sigue siendo el campeón porque no hay un challenger claramente superior en el balance global del pipeline.`
      }</div>
    </article>`,
    `<article class="insight">
      <div class="insight-title">Motivo de no promoción automática</div>
      <div class="card-help">${
        researchChallenger === "—"
          ? "Seguimos sin alternativa consistente para retar al campeón actual."
          : challengerValidationEdge != null && challengerValidationEdge < 0
            ? `${researchChallenger} pierde en validation frente a ${researchChampion} por ${formatPctNumber(Math.abs(challengerValidationEdge) * 100)} y además se vigila la robustez temporal.`
            : "La promoción requiere equilibrio entre validation, test, calibración y robustez temporal interna, no solo una mejor foto puntual en test."
      }</div>
    </article>`,
    ...((safeModelResearch.data_quality_flags ?? []).map((flag) =>
      `<article class="insight alert-${flag.severity === "error" ? "high" : flag.severity === "warning" ? "medium" : "low"}">
        <div class="insight-title">Nota ${flag.code}</div>
        <div class="card-help">${flag.message}</div>
      </article>`
    )),
  ].join("");

  document.getElementById("modelResearchCards").innerHTML = researchCandidates.map((candidate, index) =>
    card(
      `${index + 1}. ${candidate.candidate_id}`,
      candidate.test_accuracy == null ? "—" : formatPctNumber(candidate.test_accuracy * 100),
      [
        candidate.label,
        `score ${candidate.selection_score == null ? "—" : formatNumber(candidate.selection_score)}`,
        `validation ${candidate.validation_accuracy == null ? "—" : formatPctNumber(candidate.validation_accuracy * 100)}`,
        `test ${candidate.test_accuracy == null ? "—" : formatPctNumber(candidate.test_accuracy * 100)}`,
        `features ${candidate.feature_count}`,
        candidate.notes?.length ? `notas ${candidate.notes.join(" · ")}` : ""
      ].filter(Boolean).join(" · "),
      candidate.candidate_id === researchChampion ? "observed" : candidate.candidate_id === researchChallenger ? "inferred" : "simulated"
    )
  ).join("");
}

load().catch((error) => {
  document.body.innerHTML = `<main class="page"><section class="panel"><h1>La interfaz no pudo cargarse</h1><p>${error}</p></section></main>`;
});
