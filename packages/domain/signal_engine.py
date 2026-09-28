from __future__ import annotations

from packages.domain.models import (
    CapitalStructureSummaryResponse,
    DataQualityFlag,
    ForecastPackageResponse,
    MarketBar,
    MarketFeatureRow,
    MarketFeaturesResponse,
    MarketHistoryResponse,
    SignalConflictResponse,
    SignalEngineResponse,
    SignalHorizonResponse,
    SignalRuleHit,
    SellingPressureBreakdownResponse,
    SellingPressureTimelineRow,
    TacticalProbabilitySignal,
    TrainingDatasetResponse,
    TrainingDatasetRow,
    TreasuryFundingSummaryResponse,
    WarrantStateResponse,
)


def clamp(value: float, min_value: float, max_value: float) -> float:
    return max(min_value, min(value, max_value))


def score_signal_rules(base_score: float, rules: list[SignalRuleHit], min_value: float = 0.05, max_value: float = 0.95) -> float:
    total = base_score + sum(rule.weight for rule in rules if rule.active)
    return clamp(total, min_value, max_value)


def build_warrant_execution_signal(
    *,
    warrants: WarrantStateResponse,
    capital: CapitalStructureSummaryResponse,
    latest_bar: MarketBar | None,
    latest_feature: MarketFeatureRow | None,
    latest_training_row: TrainingDatasetRow | None,
) -> TacticalProbabilitySignal:
    strike = warrants.warrant_exercise_price.value
    close = latest_bar.close if latest_bar and latest_bar.close is not None else latest_feature.close if latest_feature else None
    rel_vol = latest_feature.relative_volume_20d if latest_feature else None
    overhang = capital.warrant_overhang_ratio.value
    days_since_warrant_signal = latest_training_row.days_since_last_warrant_signal if latest_training_row else None
    latest_signal_is_warrant = bool(latest_training_row.latest_signal_is_warrant) if latest_training_row else False
    latest_signal_is_capital_raise = bool(latest_training_row.latest_signal_is_capital_raising) if latest_training_row else False
    post_signal_return = latest_training_row.post_signal_return_pct if latest_training_row else None

    if not isinstance(strike, (int, float)) or not isinstance(close, (int, float)) or not isinstance(overhang, (int, float)):
        return TacticalProbabilitySignal(
            probability=None,
            label="no estructurada",
            summary="Falta estructura suficiente para estimar una probabilidad de ejecución de warrants en curso.",
            ingredients=[],
            active_rules=[],
        )

    distance_to_strike_pct = (close - strike) / strike
    rules = [
        SignalRuleHit(text="precio claramente por encima del strike", weight=0.28, active=distance_to_strike_pct >= 0.1),
        SignalRuleHit(text="precio moderadamente por encima del strike", weight=0.18, active=0.03 <= distance_to_strike_pct < 0.1),
        SignalRuleHit(text="precio pegado al strike", weight=0.06, active=abs(distance_to_strike_pct) <= 0.03),
        SignalRuleHit(text="precio algo por debajo del strike", weight=-0.08, active=-0.1 <= distance_to_strike_pct < -0.03),
        SignalRuleHit(text="precio claramente por debajo del strike", weight=-0.16, active=distance_to_strike_pct < -0.1),
        SignalRuleHit(text="volumen alto confirmando interés", weight=0.14, active=isinstance(rel_vol, (int, float)) and rel_vol >= 1.8),
        SignalRuleHit(text="volumen algo superior a lo normal", weight=0.08, active=isinstance(rel_vol, (int, float)) and 1.3 <= rel_vol < 1.8),
        SignalRuleHit(text="volumen débil", weight=-0.04, active=isinstance(rel_vol, (int, float)) and rel_vol < 0.9),
        SignalRuleHit(text="señal de warrants muy reciente", weight=0.1, active=isinstance(days_since_warrant_signal, int) and days_since_warrant_signal <= 7),
        SignalRuleHit(text="señal de warrants reciente", weight=0.05, active=isinstance(days_since_warrant_signal, int) and 7 < days_since_warrant_signal <= 14),
        SignalRuleHit(text="overhang muy alto", weight=0.12, active=overhang >= 0.75),
        SignalRuleHit(text="overhang alto", weight=0.08, active=0.5 <= overhang < 0.75),
        SignalRuleHit(text="overhang relevante", weight=0.04, active=0.25 <= overhang < 0.5),
        SignalRuleHit(text="el último evento estructurado también apunta a warrants", weight=0.06, active=latest_signal_is_warrant),
        SignalRuleHit(text="el último evento estructurado empuja más a capital raising", weight=-0.04, active=latest_signal_is_capital_raise),
        SignalRuleHit(text="la reacción post-filing acompaña", weight=0.04, active=isinstance(post_signal_return, (int, float)) and post_signal_return > 5),
        SignalRuleHit(text="la reacción post-filing no confirma", weight=-0.03, active=isinstance(post_signal_return, (int, float)) and post_signal_return < -8),
    ]

    probability = score_signal_rules(0.12, rules, 0.05, 0.9)
    label = "alta" if probability >= 0.65 else "media" if probability >= 0.45 else "baja"
    ingredients = [
        f"cierre {close:.2f} USD",
        f"strike {strike:.2f} USD",
        f"distancia al strike {distance_to_strike_pct * 100:.1f}%",
        f"volumen relativo {rel_vol:.2f}x" if isinstance(rel_vol, (int, float)) else "volumen relativo no disponible",
        f"overhang {overhang * 100:.1f}%",
        f"{days_since_warrant_signal}d desde la última señal de warrants" if isinstance(days_since_warrant_signal, int) else "sin recencia de señal",
        *[rule.text for rule in rules if rule.active],
    ]
    summary = (
        "La probabilidad de ejecución en curso es alta: varias reglas fuertes se alinean a favor de warrants y el precio ya no contradice esa hipótesis."
        if probability >= 0.65 else
        "La probabilidad de ejecución en curso es media: hay varios indicios compatibles con warrants, pero todavía no una confirmación limpia y dominante."
        if probability >= 0.45 else
        "La probabilidad de ejecución en curso es baja: el cuadro actual no alcanza para afirmar activación clara de warrants frente a otras explicaciones."
    )
    return TacticalProbabilitySignal(
        probability=probability,
        label=label,
        summary=summary,
        ingredients=ingredients,
        active_rules=[rule for rule in rules if rule.active],
    )


def build_atm_usage_signal(
    *,
    treasury: TreasuryFundingSummaryResponse,
    warrants: WarrantStateResponse,
    latest_bar: MarketBar | None,
    latest_feature: MarketFeatureRow | None,
    latest_training_row: TrainingDatasetRow | None,
) -> TacticalProbabilitySignal:
    close = latest_bar.close if latest_bar and latest_bar.close is not None else latest_feature.close if latest_feature else None
    rel_vol = latest_feature.relative_volume_20d if latest_feature else None
    strike = warrants.warrant_exercise_price.value
    atm_remaining_ratio = treasury.atm_remaining_ratio_estimated.value
    atm_consumed_ratio = treasury.atm_consumed_ratio_estimated.value
    days_since_capital_signal = latest_training_row.days_since_last_capital_raising_signal if latest_training_row else None
    latest_signal_is_capital_raise = bool(latest_training_row.latest_signal_is_capital_raising) if latest_training_row else False
    latest_signal_is_warrant = bool(latest_training_row.latest_signal_is_warrant) if latest_training_row else False

    if not isinstance(close, (int, float)) or not isinstance(atm_remaining_ratio, (int, float)):
        return TacticalProbabilitySignal(
            probability=None,
            label="no estructurada",
            summary="Falta estructura suficiente para estimar una probabilidad de uso de ATM en curso.",
            ingredients=[],
            active_rules=[],
        )

    distance_to_strike_pct = ((close - strike) / strike) if isinstance(strike, (int, float)) and strike != 0 else None
    rules = [
        SignalRuleHit(text="precio claramente por debajo del strike", weight=0.16, active=isinstance(distance_to_strike_pct, (int, float)) and distance_to_strike_pct < -0.05),
        SignalRuleHit(text="precio cerca o por debajo del strike", weight=0.08, active=isinstance(distance_to_strike_pct, (int, float)) and -0.05 <= distance_to_strike_pct <= 0.03),
        SignalRuleHit(text="precio demasiado por encima del strike para que ATM sea la única lectura", weight=-0.1, active=isinstance(distance_to_strike_pct, (int, float)) and distance_to_strike_pct > 0.1),
        SignalRuleHit(text="precio bajo favoreciendo financiación abierta", weight=0.05, active=close <= 2.5),
        SignalRuleHit(text="volumen alto compatible con colocación", weight=0.1, active=isinstance(rel_vol, (int, float)) and rel_vol >= 1.6),
        SignalRuleHit(text="volumen algo elevado", weight=0.06, active=isinstance(rel_vol, (int, float)) and 1.2 <= rel_vol < 1.6),
        SignalRuleHit(text="queda mucha capacidad ATM", weight=0.16, active=atm_remaining_ratio > 0.75),
        SignalRuleHit(text="capacidad ATM remanente relevante", weight=0.1, active=0.5 < atm_remaining_ratio <= 0.75),
        SignalRuleHit(text="queda algo de capacidad ATM", weight=0.05, active=0.25 < atm_remaining_ratio <= 0.5),
        SignalRuleHit(text="ya hubo uso material de ATM", weight=0.08, active=isinstance(atm_consumed_ratio, (int, float)) and atm_consumed_ratio > 0.15),
        SignalRuleHit(text="ya hubo uso visible de ATM", weight=0.05, active=isinstance(atm_consumed_ratio, (int, float)) and 0.08 < atm_consumed_ratio <= 0.15),
        SignalRuleHit(text="señal de capital muy reciente", weight=0.12, active=isinstance(days_since_capital_signal, int) and days_since_capital_signal <= 14),
        SignalRuleHit(text="señal de capital reciente", weight=0.06, active=isinstance(days_since_capital_signal, int) and 14 < days_since_capital_signal <= 30),
        SignalRuleHit(text="el último evento estructurado apunta a capital raising", weight=0.08, active=latest_signal_is_capital_raise),
        SignalRuleHit(text="el último evento estructurado empuja más a warrants", weight=-0.04, active=latest_signal_is_warrant),
    ]

    probability = score_signal_rules(0.14, rules, 0.05, 0.9)
    label = "alta" if probability >= 0.65 else "media" if probability >= 0.45 else "baja"
    ingredients = [
        f"cierre {close:.2f} USD",
        f"volumen relativo {rel_vol:.2f}x" if isinstance(rel_vol, (int, float)) else "volumen relativo no disponible",
        f"ATM restante {atm_remaining_ratio * 100:.1f}%",
        f"ATM ya ejecutado {atm_consumed_ratio * 100:.1f}%" if isinstance(atm_consumed_ratio, (int, float)) else "ATM consumido no disponible",
        f"{days_since_capital_signal}d desde la última señal de capital" if isinstance(days_since_capital_signal, int) else "sin recencia de señal de capital",
        *[rule.text for rule in rules if rule.active],
    ]
    summary = (
        "La probabilidad de uso de ATM en curso es alta: varias reglas de financiación siguen activas y el contexto de precio todavía no invalida esa lectura."
        if probability >= 0.65 else
        "La probabilidad de uso de ATM en curso es media: la capacidad sigue abierta y algunos indicios acompañan, pero la cinta reciente no es concluyente."
        if probability >= 0.45 else
        "La probabilidad de uso de ATM en curso es baja: aunque exista capacidad autorizada, hoy no domina con suficiente fuerza frente a otras lecturas."
    )
    return TacticalProbabilitySignal(
        probability=probability,
        label=label,
        summary=summary,
        ingredients=ingredients,
        active_rules=[rule for rule in rules if rule.active],
    )


def build_selling_pressure_breakdown(
    *,
    warrant_execution_signal: TacticalProbabilitySignal,
    atm_usage_signal: TacticalProbabilitySignal,
    latest_feature: MarketFeatureRow | None,
    latest_training_row: TrainingDatasetRow | None,
) -> SellingPressureBreakdownResponse:
    rel_vol = latest_feature.relative_volume_20d if latest_feature else None
    drawdown20 = latest_feature.drawdown_20d_pct if latest_feature else None
    return5 = latest_feature.return_5d_pct if latest_feature else None
    warrant_prob = warrant_execution_signal.probability or 0.0
    atm_prob = atm_usage_signal.probability or 0.0
    ambiguity_factor = 1 - clamp(abs(warrant_prob - atm_prob) / 0.35, 0, 1)
    low_conviction_factor = 1 - clamp(max(warrant_prob, atm_prob) / 0.65, 0, 1)
    quiet_volume_factor = clamp((1.15 - rel_vol) / 0.5, 0, 1) if isinstance(rel_vol, (int, float)) else 0.2
    stress_factor = (
        (clamp((abs(drawdown20) - 20) / 40, 0, 1) if isinstance(drawdown20, (int, float)) else 0) +
        (clamp((abs(min(return5, 0)) - 6) / 14, 0, 1) if isinstance(return5, (int, float)) else 0)
    )

    technical_raw = clamp(
        0.08 +
        0.16 * ambiguity_factor +
        0.14 * low_conviction_factor +
        0.08 * quiet_volume_factor +
        0.06 * clamp(stress_factor, 0, 1) +
        (-0.03 if latest_training_row and latest_training_row.latest_signal_is_warrant else 0) +
        (-0.03 if latest_training_row and latest_training_row.latest_signal_is_capital_raising else 0),
        0.05,
        0.5,
    )

    warrant_raw = clamp(warrant_prob, 0.05, 0.9)
    atm_raw = clamp(atm_prob, 0.05, 0.9)
    total = warrant_raw + atm_raw + technical_raw
    warrants_share = warrant_raw / total
    atm_share = atm_raw / total
    technical_share = technical_raw / total
    dominant = (
        "warrants" if warrants_share >= atm_share and warrants_share >= technical_share else
        "ATM" if atm_share >= technical_share else
        "técnica/mercado"
    )
    return SellingPressureBreakdownResponse(
        dominant=dominant,
        warrants_share=warrants_share,
        atm_share=atm_share,
        technical_share=technical_share,
    )


def build_selling_pressure_timeline(
    *,
    market_history: MarketHistoryResponse,
    market_features: MarketFeaturesResponse,
    training_dataset: TrainingDatasetResponse,
    warrants: WarrantStateResponse,
    capital: CapitalStructureSummaryResponse,
    treasury: TreasuryFundingSummaryResponse,
    lookback: int = 10,
) -> list[SellingPressureTimelineRow]:
    feature_by_date = {row.date: row for row in market_features.rows}
    training_by_date = {row.date: row for row in training_dataset.rows}
    timeline: list[SellingPressureTimelineRow] = []

    for bar in market_history.bars[-lookback:]:
        latest_feature = feature_by_date.get(bar.date)
        latest_training_row = training_by_date.get(bar.date)
        warrant_execution_signal = build_warrant_execution_signal(
            warrants=warrants,
            capital=capital,
            latest_bar=bar,
            latest_feature=latest_feature,
            latest_training_row=latest_training_row,
        )
        atm_usage_signal = build_atm_usage_signal(
            treasury=treasury,
            warrants=warrants,
            latest_bar=bar,
            latest_feature=latest_feature,
            latest_training_row=latest_training_row,
        )
        breakdown = build_selling_pressure_breakdown(
            warrant_execution_signal=warrant_execution_signal,
            atm_usage_signal=atm_usage_signal,
            latest_feature=latest_feature,
            latest_training_row=latest_training_row,
        )
        timeline.append(
            SellingPressureTimelineRow(
                date=bar.date,
                close=bar.close,
                dominant=breakdown.dominant,
                warrants_share=breakdown.warrants_share,
                atm_share=breakdown.atm_share,
                technical_share=breakdown.technical_share,
            )
        )
    return timeline


def build_signal_horizons(
    *,
    selling_pressure_timeline: list[SellingPressureTimelineRow],
    forecast_package: ForecastPackageResponse,
) -> list[SignalHorizonResponse]:
    def slice_stats(rows: list[SellingPressureTimelineRow]) -> dict[str, float | str]:
        if not rows:
            return {"dominant": "sin lectura", "margin": 0.0, "warrants": 0.0, "atm": 0.0, "technical": 0.0}
        warrants = sum(row.warrants_share for row in rows) / len(rows)
        atm = sum(row.atm_share for row in rows) / len(rows)
        technical = sum(row.technical_share for row in rows) / len(rows)
        ordered = sorted(
            [
                {"label": "warrants", "value": warrants},
                {"label": "ATM", "value": atm},
                {"label": "técnica/mercado", "value": technical},
            ],
            key=lambda item: item["value"],
            reverse=True,
        )
        return {
            "dominant": ordered[0]["label"],
            "margin": max(0.0, ordered[0]["value"] - ordered[1]["value"]),
            "warrants": warrants,
            "atm": atm,
            "technical": technical,
        }

    last3 = slice_stats(selling_pressure_timeline[-3:])
    last10 = slice_stats(selling_pressure_timeline[-10:])
    long_bias = forecast_package.horizon_20_60d.value or "—"
    short_bias = forecast_package.horizon_1_20d.value or "—"

    return [
        SignalHorizonResponse(
            title="1–3 sesiones",
            level="alto" if last3["margin"] >= 0.12 else "medio" if last3["margin"] >= 0.06 else "bajo",
            body=f"Domina {last3['dominant']} con un gap medio de {last3['margin'] * 100:.1f} pp.",
            helper=f"Warrants {last3['warrants'] * 100:.1f}% · ATM {last3['atm'] * 100:.1f}% · técnica {last3['technical'] * 100:.1f}%.",
        ),
        SignalHorizonResponse(
            title="5–10 sesiones",
            level="alto" if last10["margin"] >= 0.12 else "medio" if last10["margin"] >= 0.06 else "bajo",
            body=f"En la ventana reciente más amplia domina {last10['dominant']} con un gap medio de {last10['margin'] * 100:.1f} pp.",
            helper=f"Sesgo de paquete 1–20d: {short_bias}.",
        ),
        SignalHorizonResponse(
            title="20–60 sesiones",
            level="alto" if forecast_package.confidence_label == "high" else "medio" if forecast_package.confidence_label == "medium" else "bajo",
            body=f"La lectura más estructural del paquete de previsión sigue en {long_bias}.",
            helper="Separa el ruido táctico de corto plazo de la tendencia más lenta esperada a medio plazo.",
        ),
    ]


def build_conflict_detector(
    *,
    signal_horizons: list[SignalHorizonResponse],
    forecast_package: ForecastPackageResponse,
    selling_pressure_breakdown: SellingPressureBreakdownResponse,
    warrant_execution_signal: TacticalProbabilitySignal,
    atm_usage_signal: TacticalProbabilitySignal,
) -> list[SignalConflictResponse]:
    short_horizon = signal_horizons[0] if len(signal_horizons) > 0 else None
    medium_horizon = signal_horizons[1] if len(signal_horizons) > 1 else None
    long_horizon = signal_horizons[2] if len(signal_horizons) > 2 else None
    dominant_now = selling_pressure_breakdown.dominant
    long_bias = forecast_package.primary_bias
    warrant_prob = warrant_execution_signal.probability
    atm_prob = atm_usage_signal.probability
    medium_dominant = None
    if medium_horizon and "domina " in medium_horizon.body.lower():
        medium_dominant = medium_horizon.body.lower().split("domina ", 1)[1].split(" ", 1)[0]

    tactical_vs_medium_conflict = (
        short_horizon is not None and medium_horizon is not None and
        "Domina" in short_horizon.body and "domina" in medium_horizon.body and
        medium_dominant is not None and medium_dominant not in short_horizon.body.lower()
    )
    tactical_vs_structural_conflict = (
        (dominant_now == "warrants" and long_bias == "downside") or
        (dominant_now == "ATM" and long_bias == "upside")
    )
    source_conflict = warrant_prob is not None and atm_prob is not None and abs(warrant_prob - atm_prob) < 0.08

    return [
        SignalConflictResponse(
            title="Corto vs ventana reciente",
            level="alto" if tactical_vs_medium_conflict else "bajo",
            body=(
                "La lectura de 1–3 sesiones no cuenta la misma historia que la de 5–10 sesiones. Eso exige bajar convicción y tratar el corto plazo como transición, no como señal limpia."
                if tactical_vs_medium_conflict else
                "El corto plazo y la ventana reciente ampliada se cuentan una historia compatible; la señal táctica viene más ordenada."
            ),
            helper=f"{short_horizon.title if short_horizon else '—'} frente a {medium_horizon.title if medium_horizon else '—'}.",
        ),
        SignalConflictResponse(
            title="Táctico vs estructural",
            level="medio" if tactical_vs_structural_conflict else "bajo",
            body=(
                f"El dominante táctico actual ({dominant_now}) no encaja del todo con el sesgo estructural del paquete ({long_horizon.body if long_horizon else '—'})."
                if tactical_vs_structural_conflict else
                "La lectura táctica no contradice de forma fuerte el sesgo más estructural del paquete predictivo."
            ),
            helper=f"Dominante actual: {dominant_now} · sesgo estructural: {forecast_package.horizon_20_60d.value or '—'}.",
        ),
        SignalConflictResponse(
            title="ATM vs warrants",
            level="medio" if source_conflict else "bajo",
            body=(
                "Las probabilidades tácticas de ATM y warrants están demasiado cerca entre sí. La señal existe, pero no justifica convicción fuerte en una sola fuente de presión."
                if source_conflict else
                "Una de las dos fuentes tácticas ya destaca con cierta ventaja y la interpretación es menos ambigua."
            ),
            helper=(
                f"Warrants {warrant_prob * 100:.1f}% · ATM {atm_prob * 100:.1f}%."
                if warrant_prob is not None and atm_prob is not None else
                "Warrants — · ATM —."
            ),
        ),
    ]


def build_execution_proxy_detector(
    *,
    warrants: WarrantStateResponse,
    treasury: TreasuryFundingSummaryResponse,
    latest_bar: MarketBar | None,
    latest_feature: MarketFeatureRow | None,
    latest_training_row: TrainingDatasetRow | None,
    warrant_execution_signal: TacticalProbabilitySignal,
    atm_usage_signal: TacticalProbabilitySignal,
    selling_pressure_breakdown: SellingPressureBreakdownResponse,
) -> list[SignalConflictResponse]:
    strike = warrants.warrant_exercise_price.value
    close = latest_bar.close if latest_bar and latest_bar.close is not None else latest_feature.close if latest_feature else None
    rel_vol = latest_feature.relative_volume_20d if latest_feature else None
    atm_remaining_ratio = treasury.atm_remaining_ratio_estimated.value
    days_since_warrant_signal = latest_training_row.days_since_last_warrant_signal if latest_training_row else None
    days_since_capital_signal = latest_training_row.days_since_last_capital_raising_signal if latest_training_row else None
    distance_to_strike_pct = ((close - strike) / strike) if isinstance(close, (int, float)) and isinstance(strike, (int, float)) and strike != 0 else None
    warrant_prob = warrant_execution_signal.probability
    atm_prob = atm_usage_signal.probability
    dominant = selling_pressure_breakdown.dominant

    evidence_for_warrants = [
        isinstance(distance_to_strike_pct, (int, float)) and distance_to_strike_pct >= 0.03,
        isinstance(rel_vol, (int, float)) and rel_vol >= 1.3,
        isinstance(days_since_warrant_signal, int) and days_since_warrant_signal <= 14,
        dominant == "warrants",
        isinstance(warrant_prob, (int, float)) and warrant_prob >= 0.45,
    ]
    evidence_for_atm = [
        isinstance(distance_to_strike_pct, (int, float)) and distance_to_strike_pct <= 0.03,
        isinstance(atm_remaining_ratio, (int, float)) and atm_remaining_ratio >= 0.4,
        isinstance(days_since_capital_signal, int) and days_since_capital_signal <= 30,
        dominant == "ATM",
        isinstance(atm_prob, (int, float)) and atm_prob >= 0.45,
    ]
    warrants_score = sum(1 for item in evidence_for_warrants if item)
    atm_score = sum(1 for item in evidence_for_atm if item)

    if warrants_score >= 4 and warrants_score > atm_score:
        operational_body = "La foto táctica ya es compatible con ejecución de warrants en curso, pero sigue siendo una inferencia de flujo: no una confirmación directa trade a trade."
        operational_level = "medio"
    elif atm_score >= 4 and atm_score >= warrants_score:
        operational_body = "La foto táctica encaja mejor con uso de ATM que con ejecución de warrants. Conviene vigilar si el precio vuelve a separarse claramente por encima del strike."
        operational_level = "medio"
    else:
        operational_body = "La evidencia sigue mezclada. Hoy no hay suficiente limpieza para afirmar que las ventas observadas se explican principalmente por ejecución de warrants."
        operational_level = "alto"

    return [
        SignalConflictResponse(
            title="Qué sí podemos inferir",
            level="bajo",
            body=(
                "Sí podemos estimar compatibilidad táctica entre precio, volumen, strike, recencia de señales y presión dominante para aproximar si el flujo cuadra más con warrants o con ATM."
            ),
            helper=(
                f"Cierre {close:.2f} USD · strike {strike:.2f} USD · volumen relativo {rel_vol:.2f}x."
                if isinstance(close, (int, float)) and isinstance(strike, (int, float)) and isinstance(rel_vol, (int, float)) else
                "Faltan algunas piezas de precio/volumen para completar la foto táctica."
            ),
        ),
        SignalConflictResponse(
            title="Qué no confirma todavía",
            level="medio",
            body=(
                "No observamos una confirmación directa de cada ejecución de warrants. Sin datos de ventas a crédito enlazadas, prints de colocación o disclosures intraperiodo, la lectura sigue siendo proxy."
            ),
            helper="Esto sirve para subir o bajar probabilidad, no para declarar confirmación legal/operativa.",
        ),
        SignalConflictResponse(
            title="Balance warrants vs ATM",
            level="bajo" if abs((warrant_prob or 0) - (atm_prob or 0)) >= 0.1 else "medio",
            body=operational_body,
            helper=(
                f"Warrants {warrant_prob * 100:.1f}% · ATM {atm_prob * 100:.1f}% · dominante {dominant}."
                if warrant_prob is not None and atm_prob is not None else
                f"Dominante {dominant}."
            ),
        ),
        SignalConflictResponse(
            title="Qué faltaría para subir convicción",
            level=operational_level,
            body=(
                "Harían falta varias sesiones por encima del strike con volumen anormal, reducción visible del ATM remanente o un filing nuevo que acote mejor la fuente del flujo. Si no aparece eso, la hipótesis de warrants debe tratarse con prudencia."
            ),
            helper=(
                f"ATM remanente {atm_remaining_ratio * 100:.1f}%."
                if isinstance(atm_remaining_ratio, (int, float)) else
                "ATM remanente no estructurado."
            ),
        ),
    ]


def build_signal_engine_response(
    *,
    security_id: str,
    warrants: WarrantStateResponse,
    capital: CapitalStructureSummaryResponse,
    treasury: TreasuryFundingSummaryResponse,
    forecast_package: ForecastPackageResponse,
    market_history: MarketHistoryResponse,
    market_features: MarketFeaturesResponse,
    training_dataset: TrainingDatasetResponse,
    lookback_sessions: int = 10,
) -> SignalEngineResponse:
    latest_bar = market_history.bars[-1] if market_history.bars else None
    latest_feature = market_features.rows[-1] if market_features.rows else None
    latest_training_row = training_dataset.rows[-1] if training_dataset.rows else None

    warrant_execution_signal = build_warrant_execution_signal(
        warrants=warrants,
        capital=capital,
        latest_bar=latest_bar,
        latest_feature=latest_feature,
        latest_training_row=latest_training_row,
    )
    atm_usage_signal = build_atm_usage_signal(
        treasury=treasury,
        warrants=warrants,
        latest_bar=latest_bar,
        latest_feature=latest_feature,
        latest_training_row=latest_training_row,
    )
    selling_pressure_breakdown = build_selling_pressure_breakdown(
        warrant_execution_signal=warrant_execution_signal,
        atm_usage_signal=atm_usage_signal,
        latest_feature=latest_feature,
        latest_training_row=latest_training_row,
    )
    selling_pressure_timeline = build_selling_pressure_timeline(
        market_history=market_history,
        market_features=market_features,
        training_dataset=training_dataset,
        warrants=warrants,
        capital=capital,
        treasury=treasury,
        lookback=lookback_sessions,
    )
    signal_horizons = build_signal_horizons(
        selling_pressure_timeline=selling_pressure_timeline,
        forecast_package=forecast_package,
    )
    conflict_detector = build_conflict_detector(
        signal_horizons=signal_horizons,
        forecast_package=forecast_package,
        selling_pressure_breakdown=selling_pressure_breakdown,
        warrant_execution_signal=warrant_execution_signal,
        atm_usage_signal=atm_usage_signal,
    )
    execution_proxy_detector = build_execution_proxy_detector(
        warrants=warrants,
        treasury=treasury,
        latest_bar=latest_bar,
        latest_feature=latest_feature,
        latest_training_row=latest_training_row,
        warrant_execution_signal=warrant_execution_signal,
        atm_usage_signal=atm_usage_signal,
        selling_pressure_breakdown=selling_pressure_breakdown,
    )
    quality_flags: list[DataQualityFlag] = [
        *warrants.data_quality_flags,
        *capital.data_quality_flags,
        *treasury.data_quality_flags,
        *forecast_package.data_quality_flags,
        *market_history.data_quality_flags,
        *market_features.data_quality_flags,
        *training_dataset.data_quality_flags,
    ]

    return SignalEngineResponse(
        security_id=security_id,
        snapshot_version=forecast_package.snapshot_version,
        as_of_time=forecast_package.as_of_time,
        lookback_sessions=lookback_sessions,
        warrant_execution_signal=warrant_execution_signal,
        atm_usage_signal=atm_usage_signal,
        selling_pressure_breakdown=selling_pressure_breakdown,
        selling_pressure_timeline=selling_pressure_timeline,
        signal_horizons=signal_horizons,
        conflict_detector=conflict_detector,
        execution_proxy_detector=execution_proxy_detector,
        data_quality_flags=quality_flags,
        lineage_ref=forecast_package.lineage_ref,
    )
