# MQFS

Arranque de implementación de MQFS basado en el documento maestro:

- estructura modular alineada con `/apps/api`, `/packages/domain` y `/data_packs/mbrx`
- contratos versionados y validación estricta
- flujo "real-data-first" con `unknowns` explícitos en vez de datos inventados
- API mínima reproducible para `state` y `forecast`

Cómo ejecutar:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
uvicorn apps.api.main:app --reload
pytest
```

Actualizar filings reales SEC para MBRX:

```bash
python3 scripts/sync_sec_submissions.py
python3 scripts/build_filing_signals.py
python3 scripts/build_filing_facts.py
python3 scripts/build_warrant_state.py
python3 scripts/build_capital_structure.py
python3 scripts/build_treasury_funding.py
python3 scripts/build_forecast_package.py
python3 scripts/update_state_from_domain.py
```
