# Taskmanager API (Python)

Una piccola API REST in Azure Functions Python che gestisce task in memoria. È il repo di partenza per il **corso DevOps & Azure**. Lo evolverai lab dopo lab fino ad avere una pipeline completa con CI, IaC Bicep, deploy multi-stage, slot blue/green, Key Vault e security scan.

## Stack
- Python 3.11+
- Azure Functions runtime v4 (Python worker)
- pytest + pytest-cov per i test
- ruff per il linting

## Endpoint disponibili

| Metodo | Route | Descrizione |
|--------|-------|-------------|
| POST   | `/api/tasks` | Crea un nuovo task |
| GET    | `/api/tasks` | Lista tutti i task (opzionale `?completed=true|false`) |
| GET    | `/api/tasks/{id}` | Recupera un task |
| PUT    | `/api/tasks/{id}` | Aggiorna un task |
| DELETE | `/api/tasks/{id}` | Elimina un task |

## Setup locale

**Strada veloce (consigliata):**
```bash
./bootstrap.sh           # Linux / macOS
.\bootstrap.ps1          # Windows PowerShell
```

**Strada manuale:**

1. Crea il virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate    # su Windows: .venv\Scripts\activate
   ```

2. Installa le dipendenze (incluse quelle di dev):
   ```bash
   pip install -r requirements.txt
   pip install -e ".[dev]"
   ```

3. Copia `local.settings.json.example` in `local.settings.json`:
   ```bash
   cp local.settings.json.example local.settings.json
   ```

4. Avvia la Function in locale:
   ```bash
   func start
   ```

5. Testa con curl:
   ```bash
   curl -X POST http://localhost:7071/api/tasks \
     -H "Content-Type: application/json" \
     -d '{"title": "Studiare DevOps"}'

   curl http://localhost:7071/api/tasks
   ```

## Test

```bash
# Test base
pytest

# Con coverage
pytest --cov=. --cov-report=term-missing

# Con soglia
pytest --cov=. --cov-fail-under=70
```

## Lint

```bash
ruff check .
```

## Come si usa nel corso

Questo repo lo importerai nel tuo Azure DevOps project al **Lab 1.2**. Da lì in poi ogni lab aggiunge pezzi:

- **Lab 1.2:** branch policies + PR workflow. Aggiungerai l'endpoint `GET /stats` come task del workshop
- **Lab 1.3:** prima pipeline YAML con lint e test paralleli
- **Lab 2.1:** CI completa con coverage, artifact, build validation
- **Lab 2.2:** deploy su Azure tramite Workload Identity
- **Lab 2.3:** infrastruttura Bicep
- **Lab 3.1:** Key Vault, gate, deployment slot
- **Lab 3.2:** refactoring con templates
- **Lab 3.3:** security scan integration

## Note

Lo storage in-memory è volutamente semplice. In un caso reale useresti Cosmos DB, Table Storage o SQL. Lo cambierai in autonomia quando vorrai esercitarti.

Non c'è ancora `azure-pipelines.yml`. Lo creerai tu al Lab 1.3.
