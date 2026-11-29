# MyAI — Phase 1 (offline dataset foundations)
This milestone is infrastructure, not a trained AI model. It generates synthetic template tasks, validates them, deduplicates, excludes the fixed benchmark by prompt and ID, creates seeded train/validation/test splits, records metadata and checksums, and verifies artifacts.
## Windows 11 setup
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m myai.cli generate --count 500 --out data/raw/tasks.jsonl
python -m myai.cli prepare --input data/raw/tasks.jsonl
python -m myai.cli verify
python -m pytest -q
```
`data/processed/v0.1.1/` contains split JSONL, metadata and checksum files. Generated examples are templates, not expert-reviewed answers or model-generated knowledge. Use human review before training. The small fixed benchmark is not a meaningful model-quality benchmark yet; expand it separately and keep it isolated.
Later milestones add inference, retrieval, user accounts, rate limits, privacy, monitoring, and deployment. Do not use this offline data generator as a chatbot or represent it as an AI model.
