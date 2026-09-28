from __future__ import annotations

from packages.domain.models import (
    ConvictionTimelineRow,
    DataQualityFlag,
    FilingSignal,
    FilingSignalsResponse,
    ForecastPackageResponse,
    ModelComparisonMetric,
    ModelComparisonResponse,
    PredictionCard,
    PredictionInsight,
    PredictionOutlookResponse,
    PredictionRuleGroup,
    PredictionRuleItem,
    PredictiveReadinessResponse,
    SignalConflictResponse,
    SignalEngineResponse,
    TrainedModelMetric,
    TrainedModelResponse,
    TrainingDatasetResponse,
    WalkForwardEvaluationResponse,
)


def _best_metric(metrics: list[ModelComparisonMetric], model_id: str, split_name: str) -> ModelComparisonMetric | None:
    for metric in metrics:
        if metric.model_id == model_id and metric.split_name == split_name:
            return metric
    return None


def _trained_metric(metrics: list[TrainedModelMetric], split_name: str) -> TrainedModelMetric | None:
    for metric in metrics:
        if metric.split_name == split_name:
            return metric
    return None


def _latest_relevant_signal(signals: list[FilingSignal]) -> FilingSignal | None:
    if not signals:
        return None
    ranked = sorted(signals, key=lambda item: (item.filing_date, item.relevance_score))
    return ranked[-1]


def build_prediction_outlook(
    *,
    security_id: str,
    forecast_package: ForecastPackageResponse,
    predictive_readiness: PredictiveReadinessResponse,
    model_comparison: ModelComparisonResponse,
    trained_model: TrainedModelResponse,
    walk_forward_evaluation: WalkForwardEvaluationResponse,
    training_dataset: TrainingDatasetResponse,
    signal_engine: SignalEngineResponse,
    filing_signals: FilingSignalsResponse,
) -> PredictionOutlookResponse:
    latest_feature_row = training_dataset.rows[-1] if training_dataset.rows else None
    latest_signal = _latest_relevant_signal(filing_signals.signals)
    best_test_model = model_comparison.best_test_model_id
    baseline_test = _best_metric(model_comparison.metrics, "heuristic_baseline_v1", "test")
    trained_test = _best_metric(model_comparison.metrics, "trained_logistic_v1", "test")
    trained_validation = _trained_metric(trained_model.metrics, "validation")
    trained_test_metric = _trained_metric(trained_model.metrics, "test")

    model_is_validated = (
        predictive_readiness.readiness_stage == "market_model_ready"
        and trained_test is not None
        and baseline_test is not None
        and (trained_test.accuracy or 0) > (baseline_test.accuracy or 0)
        and (walk_forward_evaluation.average_accuracy or 0) >= 0.55
    )
    mode = (
        "modelo_validado"
        if model_is_validated
        else "heuristica_con_datos_reales"
        if forecast_package.forecast_status == "driver_based"
        else "lectura_degradada"
    )

    up_short = forecast_package.upside_probability_1_20d_pct.value
    down_short = forecast_package.downside_probability_1_20d_pct.value
    up_long = forecast_package.upside_probability_20_60d_pct.value
    down_long = forecast_package.downside_probability_20_60d_pct.value
    edge_short = abs(up_short - down_short) if isinstance(up_short, (int, float)) and isinstance(down_short, (int, float)) else None
    edge_long = abs(up_long - down_long) if isinstance(up_long, (int, float)) and isinstance(down_long, (int, float)) else None
    confidence = forecast_package.confidence_label
    tactical_bias = forecast_package.primary_bias
    tactical_dominant_source = signal_engine.selling_pressure_breakdown.dominant
    tactical_conviction = (
        "alta" if edge_short is not None and edge_short >= 15 else
        "media" if edge_short is not None and edge_short >= 7 else
        "baja"
    )

    headline_level = (
        "high" if confidence == "high" and tactical_bias == "downside" else
        "low" if confidence == "high" and tactical_bias == "upside" else
        "medium" if confidence == "medium" else
        "low"
    )
    latest_signal_text = (
        f"el último filing relevante ({latest_signal.form} del {latest_signal.filing_date})"
        if latest_signal is not None
        else "el último bloque observable de filings"
    )
    latest_date = training_dataset.rows[-1].date if training_dataset.rows else "2026-07-16"
    dominant = tactical_dominant_source
    rel_vol = latest_feature_row.relative_volume_20d if latest_feature_row else None
    event_intensity = latest_feature_row.event_signal_count_30d if latest_feature_row else None
    post_signal_return = latest_feature_row.post_signal_return_pct if latest_feature_row else None
    latest_close = latest_feature_row.close if latest_feature_row else None

    warrant_prob = signal_engine.warrant_execution_signal.probability
    atm_prob = signal_engine.atm_usage_signal.probability
    warrants_share = signal_engine.selling_pressure_breakdown.warrants_share
    atm_share = signal_engine.selling_pressure_breakdown.atm_share
    technical_share = signal_engine.selling_pressure_breakdown.technical_share

    stance = (
        "defensivo" if tactical_bias == "downside" and confidence == "high" else
        "cauto" if tactical_bias == "downside" else
        "constructivo" if tactical_bias == "upside" and confidence == "high" else
        "rebote táctico" if tactical_bias == "upside" else
        "esperar"
    )
    stance_help = (
        "El sistema favorece protegerse y exigir validación fuerte antes de aumentar convicción alcista."
        if stance == "defensivo" else
        "La lectura sigue inclinada a la baja, pero todavía no con una ventaja suficiente como para convertirla en postura dura."
        if stance == "cauto" else
        "La señal permitiría una lectura más favorable, aunque siempre vigilando el flujo de financiación."
        if stance == "constructivo" else
        "Se puede vigilar alivio de corto plazo, pero sin tratarlo aún como cambio estructural."
        if stance == "rebote táctico" else
        "La mezcla de señales aconseja esperar más confirmación antes de mover postura."
    )
    conviction = (
        "alta" if confidence == "high" and isinstance(rel_vol, (int, float)) and rel_vol > 1.5 else
        "media" if confidence == "medium" or (isinstance(rel_vol, (int, float)) and rel_vol > 1.1) else
        "baja"
    )
    conviction_help = (
        f"La reacción acumulada desde el último filing relevante va en {post_signal_return:.1f}%, lo que ayuda a medir si el precio confirma la señal."
        if isinstance(post_signal_return, (int, float)) else
        "Todavía falta una reacción de mercado más limpia para subir la convicción."
    )
    switch_trigger = (
        "Cambiaría a una lectura más dura sobre warrants si el dominante dejara de ser ATM y las próximas sesiones elevan la probabilidad de ejercicio."
        if dominant == "ATM" else
        "Cambiaría a una lectura más financiada por ATM si el flujo reciente vuelve a desplazarse hacia ATM con mayor peso relativo."
        if dominant == "warrants" else
        "Cambiaría de postura cuando el flujo deje de ser mixto y una de las dos fuentes gane peso claro."
    )
    switch_level = "medio" if dominant == "ATM" else "alto" if dominant == "warrants" else "bajo"

    strike_value = 2.01
    is_above_strike = isinstance(latest_close, (int, float)) and latest_close > strike_value * 1.03
    is_near_strike = isinstance(latest_close, (int, float)) and strike_value * 0.97 <= latest_close <= strike_value * 1.03
    high_volume = isinstance(rel_vol, (int, float)) and rel_vol > 1.5
    has_fresh_filing = latest_signal is not None
    immediate_review = (
        (is_above_strike and high_volume and dominant == "warrants")
        or (has_fresh_filing and high_volume)
        or ((warrant_prob or 0) >= 0.6 and dominant == "warrants")
    )
    close_watch = (
        (not immediate_review and is_near_strike)
        or (not immediate_review and dominant == "ATM")
        or (not immediate_review and ((atm_prob or 0) >= 0.5 or (warrant_prob or 0) >= 0.45))
    )
    quiet_monitor = not immediate_review and not close_watch

    action_plan = [
        SignalConflictResponse(
            title="No hacer nada",
            level="bajo" if quiet_monitor else "medio",
            body=(
                "Hoy el tablero no obliga a mover postura. La señal sigue mezclada o sin confirmación suficiente como para justificar una revisión urgente."
                if quiet_monitor else
                "Este estado queda en segundo plano mientras otras señales piden más atención."
            ),
            helper=(
                f"Más probable cuando el volumen relativo siga contenido ({rel_vol:.2f}x) y el precio no rompa claramente la zona del strike."
                if isinstance(rel_vol, (int, float)) else
                "Más probable cuando precio, volumen y filings no añadan confirmación nueva."
            ),
        ),
        SignalConflictResponse(
            title="Vigilar de cerca",
            level="medio" if close_watch else "bajo",
            body=(
                "Es el estado más razonable cuando el precio ronda el strike, la presión dominante todavía no es concluyente o una de las dos probabilidades tácticas empieza a destacar."
                if close_watch else
                "Queda como estado intermedio si aparece fricción cerca del strike o sube el volumen sin confirmación completa."
            ),
            helper=f"Ahora mismo pesa especialmente si domina {dominant} y las probabilidades tácticas están en warrants {f'{(warrant_prob or 0)*100:.1f}%' if warrant_prob is not None else '—'} / ATM {f'{(atm_prob or 0)*100:.1f}%' if atm_prob is not None else '—'}.",
        ),
        SignalConflictResponse(
            title="Revisar inmediatamente",
            level="alto" if immediate_review else "medio",
            body=(
                "La combinación actual ya justifica revisión inmediata: hay suficientes señales coincidiendo como para rehacer lectura táctica, memo y vigilancia del flujo."
                if immediate_review else
                "Se activa si coinciden ruptura clara sobre el strike, volumen > 1,5x, filing fresco o desplazamiento nítido hacia warrants/ATM."
            ),
            helper=(
                f"Último filing relevante: {latest_signal.form} del {latest_signal.filing_date}. Si además el volumen acelera, conviene revisar en el acto."
                if has_fresh_filing else
                "Sin filing nuevo, este estado depende más de precio, volumen y cambio de dominante."
            ),
        ),
    ]
    active_plan = next((item for item in action_plan if item.level == "alto" and item.title == "Revisar inmediatamente"), None) or \
        next((item for item in action_plan if item.level == "medio" and item.title == "Vigilar de cerca"), None) or action_plan[0]
    today_title = (
        "Estado hoy: revisar inmediatamente" if active_plan.title == "Revisar inmediatamente" else
        "Estado hoy: vigilar de cerca" if active_plan.title == "Vigilar de cerca" else
        "Estado hoy: sin cambios"
    )
    today_level = "high" if active_plan.title == "Revisar inmediatamente" else "medium" if active_plan.title == "Vigilar de cerca" else "low"
    body_parts = []
    if isinstance(latest_close, (int, float)):
        body_parts.append(f"El cierre más reciente ({latest_close:.2f} USD) se compara contra el strike ajustado de {strike_value:.2f} USD.")
    if isinstance(rel_vol, (int, float)):
        body_parts.append(f"El volumen relativo está en {rel_vol:.2f}x.")
    body_parts.append(f"La lectura dominante reciente sigue en {dominant}.")
    if latest_signal:
        body_parts.append(f"Último filing relevante: {latest_signal.form} del {latest_signal.filing_date}.")
    body_parts.append(active_plan.body)

    operational_marker = [
        SignalConflictResponse(
            title="Postura operativa",
            level="alto" if stance == "defensivo" else "medio" if stance in {"cauto", "rebote táctico"} else "bajo",
            body=f"{stance}. {stance_help}",
            helper=f"Sesgo {tactical_bias} · confianza {confidence}.",
        ),
        SignalConflictResponse(
            title="Convicción hoy",
            level="alto" if conviction == "alta" else "medio" if conviction == "media" else "bajo",
            body=f"{conviction}. {conviction_help}",
            helper=f"Volumen relativo 20d: {rel_vol:.2f}x." if isinstance(rel_vol, (int, float)) else "Volumen relativo 20d no estructurado.",
        ),
        SignalConflictResponse(
            title="Qué haría cambiar la postura",
            level=switch_level,
            body=switch_trigger,
            helper=f"Warrants {warrants_share*100:.1f}% · ATM {atm_share*100:.1f}% · dominante {dominant}. Prob. warrants {f'{warrant_prob*100:.1f}%' if warrant_prob is not None else '—'} · prob. ATM {f'{atm_prob*100:.1f}%' if atm_prob is not None else '—'}.",
        ),
    ]

    rules_engine = [
        PredictionRuleGroup(
            title="Reglas que empujan a warrants",
            tone="bajo",
            activeCount=sum([
                1 if is_above_strike else 0,
                1 if (warrant_prob or 0) >= 0.45 else 0,
                1 if dominant == "warrants" else 0,
            ]),
            totalCount=3,
            items=[
                PredictionRuleItem(active=is_above_strike, text=f"Precio por encima del strike en {abs(((latest_close - strike_value) / strike_value) * 100):.1f}%." if isinstance(latest_close, (int, float)) else "Precio vs strike no estructurado."),
                PredictionRuleItem(active=(warrant_prob or 0) >= 0.45, text=f"Probabilidad táctica de warrants {f'{warrant_prob*100:.1f}%' if warrant_prob is not None else 'no disponible'}."),
                PredictionRuleItem(active=dominant == "warrants", text=f"Dominante reciente: {dominant}."),
            ],
        ),
        PredictionRuleGroup(
            title="Reglas que empujan a ATM",
            tone="medio",
            activeCount=sum([
                1 if dominant == "ATM" else 0,
                1 if (atm_prob or 0) >= 0.45 else 0,
                1 if signal_engine.atm_usage_signal.probability is not None else 0,
            ]),
            totalCount=3,
            items=[
                PredictionRuleItem(active=signal_engine.atm_usage_signal.probability is not None, text="Hay estructura suficiente para estimar ATM en curso."),
                PredictionRuleItem(active=(atm_prob or 0) >= 0.45, text=f"Probabilidad táctica de ATM {f'{atm_prob*100:.1f}%' if atm_prob is not None else 'no disponible'}."),
                PredictionRuleItem(active=dominant == "ATM", text=f"Dominante reciente: {dominant}."),
            ],
        ),
        PredictionRuleGroup(
            title="Reglas que dejan la lectura en mercado/zona gris",
            tone="alto",
            activeCount=sum([
                1 if (isinstance(rel_vol, (int, float)) and rel_vol <= 1.1) else 0,
                1 if latest_signal is None else 0,
                1 if dominant == "técnica/mercado" else 0,
            ]),
            totalCount=3,
            items=[
                PredictionRuleItem(active=isinstance(rel_vol, (int, float)) and rel_vol <= 1.1, text=f"Volumen relativo contenido ({rel_vol:.2f}x)." if isinstance(rel_vol, (int, float)) else "Volumen relativo no estructurado."),
                PredictionRuleItem(active=latest_signal is None, text="No hay filing fresco que fuerce reinterpretación inmediata." if latest_signal is None else f"Hay filing relevante reciente ({latest_signal.form} del {latest_signal.filing_date})."),
                PredictionRuleItem(active=dominant == "técnica/mercado", text=f"Dominante reciente: {dominant}."),
            ],
        ),
    ]

    conviction_timeline: list[ConvictionTimelineRow] = []
    for row in signal_engine.selling_pressure_timeline:
        ordered = sorted(
            [
                {"label": "ATM", "value": row.atm_share, "tone": "atm"},
                {"label": "warrants", "value": row.warrants_share, "tone": "warrants"},
                {"label": "técnica", "value": row.technical_share, "tone": "technical"},
            ],
            key=lambda item: item["value"],
            reverse=True,
        )
        first = ordered[0]
        second = ordered[1]
        margin = max(0.0, first["value"] - second["value"])
        conviction_label = "alta" if margin >= 0.15 else "media" if margin >= 0.07 else "baja"
        momentum = (
            "la señal viene bastante limpia"
            if margin >= 0.15 else
            "la señal existe pero compite con otra lectura"
            if margin >= 0.07 else
            "la señal viene mezclada"
        )
        conviction_timeline.append(
            ConvictionTimelineRow(
                date=row.date,
                dominant=row.dominant,
                dominantTone=first["tone"],
                dominantShare=first["value"],
                runnerUpLabel=second["label"],
                runnerUpShare=second["value"],
                margin=margin,
                conviction=conviction_label,
                body=f"Domina {row.dominant} con {first['value'] * 100:.1f}% frente a {second['value'] * 100:.1f}% de {second['label']}; {momentum}.",
            )
        )

    if not isinstance(strike_value, (int, float)):
        price_scenarios = [
            SignalConflictResponse(
                title="Escenarios de precio",
                level="bajo",
                body="Falta el strike estructurado para construir esta tabla de escenarios.",
                helper="En cuanto el strike esté disponible, aquí se compararán ATM y warrants por zona de precio.",
            )
        ]
    else:
        price_scenarios = [
            SignalConflictResponse(
                title=f"Por debajo de {strike_value:.2f} USD",
                level="alto",
                body="Si el precio cotiza claramente por debajo del strike, la hipótesis de ejecución de warrants pierde fuerza y la lectura suele inclinarse más hacia ATM o presión técnica.",
                helper="Mientras siga quedando ATM remanente, esta zona favorece más financiación vía ATM que monetización de warrants.",
            ),
            SignalConflictResponse(
                title=f"Alrededor de {strike_value:.2f} USD",
                level="medio",
                body="Cerca del strike la lectura suele ser ambigua: cualquier cambio de volumen o filing puede inclinar la balanza entre ATM, warrants o simple ruido de mercado.",
                helper=f"Con volumen relativo en {rel_vol:.2f}x, esta franja necesita confirmación adicional antes de leerla con convicción." if isinstance(rel_vol, (int, float)) else "En esta franja el volumen relativo es clave para confirmar o descartar ejecución.",
            ),
            SignalConflictResponse(
                title=f"Claramente por encima de {strike_value:.2f} USD",
                level="bajo",
                body="Si el precio se mantiene claramente por encima del strike, sube la probabilidad relativa de ejercicio de warrants y baja la necesidad de explicar todo por ATM.",
                helper=f"Foto táctica actual: warrants {f'{warrant_prob*100:.1f}%' if warrant_prob is not None else '—'} · ATM {f'{atm_prob*100:.1f}%' if atm_prob is not None else '—'}.",
            ),
        ]
        if isinstance(latest_close, (int, float)):
            current_zone = (
                price_scenarios[0].title
                if latest_close < strike_value * 0.97 else
                price_scenarios[2].title
                if latest_close > strike_value * 1.03 else
                price_scenarios[1].title
            )
            price_scenarios.insert(
                0,
                SignalConflictResponse(
                    title="Zona actual",
                    level="medio",
                    body=f"El último cierre disponible del jueves 16 de julio de 2026 fue {latest_close:.2f} USD. Eso coloca la cotización actualmente en la zona: {current_zone}.",
                    helper="Úsalo como referencia para leer si el flujo reciente cuadra más con ATM, warrants o mercado.",
                ),
            )

    callout_body = (
        "La lectura táctica de corto plazo sigue apuntando a presión bajista, pero debe leerse como probabilidad de trabajo y no como predicción cerrada."
        if tactical_bias == "downside" else
        "La lectura táctica de corto plazo favorece rebote o alivio, aunque todavía depende de que el flujo de financiación no vuelva a dominar."
        if tactical_bias == "upside" else
        "La lectura de corto plazo sigue mixta: el sistema ve señales cruzadas y no justifica una convicción fuerte en una sola dirección."
    )
    what_is_real = (
        f"La base observable combina mercado hasta el {latest_date}, {latest_signal_text} y las señales estructurales de warrants, ATM y presión vendedora."
    )
    what_is_inferred = (
        "La dirección final ya está apoyada por un modelo entrenado que supera baseline y walk-forward, aunque sigue siendo probabilístico."
        if mode == "modelo_validado" else
        "La dirección final todavía se apoya sobre todo en heurísticas y scorecards de drivers; sirve para priorizar revisión, no para tratarla como predicción dura."
    )
    how_to_use = (
        "En mesa, úsalo como alerta para exigir confirmación adicional antes de asumir rebote: precio, volumen y filings deben acompañar."
        if tactical_bias == "downside" else
        "En mesa, úsalo como permiso para vigilar alivio táctico, pero solo mientras la presión de financiación no vuelva a imponerse."
        if tactical_bias == "upside" else
        "En mesa, úsalo para mantener tamaño y convicción contenidos hasta que aparezca una señal más limpia."
    )

    cards = [
        PredictionCard(
            label="Modo de lectura",
            value=(
                "modelo validado" if mode == "modelo_validado" else
                "heurística con datos reales" if mode == "heuristica_con_datos_reales" else
                "lectura degradada"
            ),
            helper=(
                "El modelo entrenado ya supera a la baseline fuera de muestra."
                if best_test_model == "trained_logistic_v1" else
                "La baseline todavía pesa más que el modelo entrenado fuera de muestra."
            ),
            status="observed" if mode == "modelo_validado" else "inferred",
        ),
        PredictionCard(
            label="Dirección 1–20d",
            value=str(forecast_package.horizon_1_20d.value or "—"),
            helper=(
                f"Gap entre subida y bajada: {edge_short:.1f} pp." if edge_short is not None else "Sin edge porcentual estructurado."
            ),
            status=forecast_package.horizon_1_20d.semantic_status.value,
        ),
        PredictionCard(
            label="Dirección 20–60d",
            value=str(forecast_package.horizon_20_60d.value or "—"),
            helper=(
                f"Gap entre subida y bajada: {edge_long:.1f} pp." if edge_long is not None else "Sin edge porcentual estructurado."
            ),
            status=forecast_package.horizon_20_60d.semantic_status.value,
        ),
        PredictionCard(
            label="Convicción operativa",
            value=tactical_conviction,
            helper=f"Confianza declarada por el sistema: {confidence}.",
            status="inferred",
        ),
        PredictionCard(
            label="Dominante táctica hoy",
            value=dominant,
            helper="Separa si el precio parece más explicado por ATM, warrants o mercado.",
            status="inferred",
        ),
        PredictionCard(
            label="Contexto de volumen/eventos",
            value=f"{rel_vol:.2f}x / {event_intensity if event_intensity is not None else '—'}" if isinstance(rel_vol, (int, float)) else f"— / {event_intensity if event_intensity is not None else '—'}",
            helper="Volumen relativo 20d / señales de evento en 30 días.",
            status="observed",
        ),
        PredictionCard(
            label="Modelo vs baseline",
            value=(
                f"{trained_test.accuracy:.3f} vs {baseline_test.accuracy:.3f}"
                if trained_test and baseline_test and trained_test.accuracy is not None and baseline_test.accuracy is not None
                else "—"
            ),
            helper="Accuracy en test del modelo entrenado frente a la baseline heurística.",
            status="observed",
        ),
        PredictionCard(
            label="Walk-forward medio",
            value=f"{walk_forward_evaluation.average_accuracy:.3f}" if walk_forward_evaluation.average_accuracy is not None else "—",
            helper="Promedio de accuracy en ventanas walk-forward.",
            status="observed",
        ),
    ]

    callouts = [
        PredictionInsight(title="Lectura de predicción bursátil", body=callout_body, level=headline_level),
        PredictionInsight(title="Qué es dato real", body=what_is_real, level="low"),
        PredictionInsight(
            title="Qué es heurística y qué es modelo",
            body=(
                f"{what_is_inferred} En este snapshot del {forecast_package.as_of_time[:10]}, la readiness sigue en {predictive_readiness.readiness_stage}, "
                f"el mejor modelo en test es {best_test_model}, la accuracy test del entrenado es "
                f"{trained_test_metric.accuracy:.3f} frente a {baseline_test.accuracy:.3f} de baseline, "
                f"y el walk-forward medio está en {walk_forward_evaluation.average_accuracy:.3f}."
                if trained_test_metric and trained_test_metric.accuracy is not None and baseline_test and baseline_test.accuracy is not None and walk_forward_evaluation.average_accuracy is not None
                else what_is_inferred
            ),
            level="low" if mode == "modelo_validado" else "medium",
        ),
        PredictionInsight(title="Cómo usarlo", body=how_to_use, level="low"),
        PredictionInsight(
            title="Control de realidad",
            body=(
                f"La señal táctica dominante hoy es {dominant}. Eso sirve para no confundir una previsión bajista con una sola causa: ahora mismo la fuente dominante no es automáticamente la misma que el sesgo estructural."
            ),
            level="low",
        ),
    ]

    quality_flags: list[DataQualityFlag] = [
        *forecast_package.data_quality_flags,
        *predictive_readiness.data_quality_flags,
        *model_comparison.data_quality_flags,
        *trained_model.data_quality_flags,
        *walk_forward_evaluation.data_quality_flags,
        *training_dataset.data_quality_flags,
        *signal_engine.data_quality_flags,
        *filing_signals.data_quality_flags,
    ]

    return PredictionOutlookResponse(
        security_id=security_id,
        snapshot_version=forecast_package.snapshot_version,
        as_of_time=forecast_package.as_of_time,
        mode=mode,
        tactical_bias=tactical_bias,
        tactical_conviction=tactical_conviction,
        tactical_dominant_source=tactical_dominant_source,
        short_horizon_label=str(forecast_package.horizon_1_20d.value or "—"),
        medium_horizon_label=str(forecast_package.horizon_20_60d.value or "—"),
        callouts=callouts,
        cards=cards,
        operational_marker=operational_marker,
        action_plan=action_plan,
        rules_engine=rules_engine,
        conviction_timeline=conviction_timeline,
        price_scenarios=price_scenarios,
        signal_horizons=signal_engine.signal_horizons,
        conflict_detector=signal_engine.conflict_detector,
        today_status=PredictionInsight(title=today_title, body=" ".join(body_parts), level=today_level),
        data_quality_flags=quality_flags,
        lineage_ref=forecast_package.lineage_ref,
    )
