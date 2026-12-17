# VISORIA

InspectAI is the working name of a local visual inspection decision-support API.
This prototype evaluates **simulated observations only**. It does not process images or control equipment.

## Local setup (PowerShell, Python 3.13, Docker Compose)

Run from the repository root. Keep the same password when reusing the database volume.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
if (!(Test-Path .env)) { "POSTGRES_PASSWORD=$([guid]::NewGuid().ToString('N'))" | Set-Content .env }
$env:POSTGRES_PASSWORD=(Get-Content .env).Split('=',2)[1]
docker compose up -d --wait
.venv\Scripts\alembic upgrade head
.venv\Scripts\python -m pytest -q
.venv\Scripts\python -m uvicorn app.main:app
```

Open [Swagger UI](http://127.0.0.1:8000/docs). In another terminal run
`.venv\Scripts\python demo.py`. Each run creates two new products, publishes
one recipe per product and prints the IDs of four persisted inspections.
Use GET /inspections/{inspection_id} to compare the reports.
Stop Uvicorn with Ctrl+C and run `docker compose down` to keep the volume.

See [architecture](ARCHITECTURE.md), [roadmap](ROADMAP.md) and [development](CONTRIBUTING.md).

## Author and copyright

VISORIA is a project by **Enzo Cristopher Oliveira Bittencourt**.

Copyright © 2026 Enzo Cristopher Oliveira Bittencourt. All rights reserved.
This repository is public for portfolio and demonstration purposes.
See [LICENSE](LICENSE) for terms of use.
