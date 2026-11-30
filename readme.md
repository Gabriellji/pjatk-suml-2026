# Credit decision

A Streamlit app that approves or declines a loan applicant. It runs in Docker on Azure Container Apps; Terraform builds the infrastructure and GitHub Actions deploys every change pushed to `main`.

- **App:** https://ca-creditapp-dev-frc.jollysmoke-7994968e.francecentral.azurecontainerapps.io
- **Pipeline:** https://github.com/Gabriellji/pjatk-suml-2026/actions/workflows/deploy.yml
- **Author:** Yauheniya Habrykava (s32054)

![App](docs/screenshots/step8-cicd-deployed-change.png)

## Stack

| | Where |
|---|---|
| Streamlit | `app.py` |
| Docker | `Dockerfile` |
| Azure | Container Registry + Container Apps (France Central) |
| Terraform | `terraform/`, `terraform/bootstrap/` |
| CI/CD | `.github/workflows/deploy.yml` |
| Clean code | pre-commit: ruff, mypy, hygiene hooks |

## Model

- Data: [Statlog German Credit](https://doi.org/10.24432/C5NC77) (UCI, CC BY 4.0), 1,000 applicants.
- Cost rule from the dataset: approving a bad applicant costs 5, declining a good one costs 1.
- 18 inputs; "personal status and sex" and "foreign worker" are left out.
- LightGBM pipeline; the decision cut-off (0.13) is tuned to minimise that cost.
- Test cost per applicant: **0.565** — decline everyone 0.70, approve everyone 1.50. Details in `models/metrics.json`.

## Run locally

```bash
python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt -r requirements-dev.txt
.venv/bin/streamlit run app.py
```

Docker:

```bash
docker build --platform linux/amd64 -t credit-app .
docker run --rm -p 8501:8501 credit-app
```

## Infrastructure

- `terraform/bootstrap/` — run once: storage for the Terraform state and the identity GitHub Actions uses to sign in to Azure (OIDC, no stored password). First run uses local state, then `terraform init -migrate-state` moves it to the storage it created.
- `terraform/` — the app: resource group, container registry, Log Analytics, Container Apps environment, Container App.

## Pipeline

On every push to `main`: **checks** (pre-commit) → **infrastructure** (`terraform apply`) → **build** (image + smoke test, push to the registry) → **deploy** (new image on the Container App, then a health check on the public URL).

## Differences from the lectures

- GitHub Actions instead of Azure Pipelines — same three stages.
- OIDC sign-in instead of a stored service-principal secret.
- Terraform state in Azure Storage, so the pipeline and any computer share it.
- The Container Apps environment is created with `azapi` in standard mode: without a mode, this subscription got an *Express* environment that could not pull the image from the registry.
- France Central: the student subscription allows only some regions.
