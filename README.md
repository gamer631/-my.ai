# MY.AI — Problem-solving AI (Phase 1)
Phase 1 data pipeline: generate seed tasks, validate JSONL, normalize/deduplicate, and split into reproducible train/validation/test datasets. This is data infrastructure, not a trained model.

## Windows setup
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m myai.cli generate --count 120 --out data/raw/tasks.jsonl
python -m myai.cli prepare --input data/raw/tasks.jsonl
python -m myai.cli verify
```
Outputs go into versioned folders under `data/processed/<dataset-version>/`. The fixed benchmark is manually authored under `data/benchmark/` and is never included in generated splits. The starter benchmark is tiny and should be expanded by a human before using it for serious evaluation.

See docs/DATA_POLICY.md. Random seed is fixed in config/default.json. Generator currently creates synthetic template tasks without an external teacher/API; Phase 1 is usable offline.
