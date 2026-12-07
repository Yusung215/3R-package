# NBA Player Performance Analytics

A reproducible NBA player performance analytics application
developed for the 3Rs course final project.

The application consists of a Python package, a FastAPI backend,
a Streamlit frontend, and Docker Compose for container orchestration.

## 1. Project Overview

### Real-world Use Case

NBA fans, sports analysts, and basketball researchers can use this
application to explore historical player performance, compare players,
and identify performance trends across seasons.

The application helps users answer questions such as:

- How did player performance vary across NBA seasons?
- Which players had the highest scoring averages in a given season?
- How do two players compare in points, rebounds, and assists?
- How has a player's performance changed throughout their career?

The goal is to provide a simple and reproducible data analysis
workflow rather than a predictive model.

### Features

- Season Overview
- Player Leaderboard
- Player Comparison
- Career Trends
- Input validation and error handling
- Automated testing and CI/CD
- Containerized frontend and backend
- One-command application startup

## 2. Team Members

| Name | GitHub Username |
| --- | --- |
| 陳右崧 | [Yusung215](https://github.com/Yusung215) |
| 張劭謙 | [s1234560108-netizen](https://github.com/s1234560108-netizen) |

## 3. Repositories and Versions

| Component | Repository / Image | Version |
| --- | --- | --- |
| Backend | [3R-package](https://github.com/Yusung215/3R-package) | v0.2.0 |
| Frontend | [nba-frontend](https://github.com/Yusung215/nba-frontend) | v1.0.0 |
| Docker Hub | [package_3r](https://hub.docker.com/r/yusung215/package_3r/tags) | 0.2.0 |

The backend release v0.2.0 corresponds to commit:

`05b2bbb96f8085ec3934b4e2d6fd2b11e12de460`

The Docker Compose configuration is included in the backend
repository's main branch after the backend release.

## 4. Dataset

### Data Source

- Dataset: NBA Players
- Author: Justinas
- Platform: Kaggle
- Source: https://www.kaggle.com/datasets/justinas/nba-players-data
- File: `all_seasons.csv`
- License: Other (specified in description).
- The original dataset is not redistributed in this repository.
- Users should obtain the dataset directly from Kaggle and comply
  with the original dataset's licence and terms.
- The committed sample CSV is synthetic and is used only for
  automated testing and demonstration.


The dataset used in this project contains:

| Property | Value |
| --- | --- |
| Number of records | 12,844 |
| Number of original columns | 22 |
| Number of seasons | 27 |
| First season | 1996-97 |
| Last season | 2022-23 |

The original dataset is not distributed in this repository.
Users should obtain it directly from Kaggle.

A small synthetic CSV is included for testing:

`tests/data/sample_nba.csv`

### Dataset Integrity

The SHA-256 checksum of the original CSV used in this project is:

```text
993129eeb859a053103d3db24cc85da7350a389de324e2f0345eed8656d8c096
```

Verify the downloaded file using:

```bash
sha256sum all_seasons.csv
```

### Required Input Columns

The backend uses the following nine columns:

| Column | Description |
| --- | --- |
| player_name | Player name |
| team_abbreviation | Team abbreviation |
| season | NBA season |
| age | Player age |
| gp | Games played |
| pts | Points per game |
| reb | Rebounds per game |
| ast | Assists per game |
| ts_pct | True shooting percentage as a decimal ratio |

Additional columns in the original dataset are not required.

### Input Validation

The backend validates required columns, numeric types,
season formats, missing values, and invalid numeric values.

Invalid input raises a ValueError in the Python package
and returns HTTP 422 through the API.

## 5. System Architecture

```mermaid
flowchart TD
    A[User Browser]
    B[Streamlit Frontend]
    C[FastAPI Backend]
    D[Python Analysis Package]
    E[JSON Result]

    A -->|Upload CSV and select analysis| B
    B -->|HTTP POST /predict| C
    C --> D
    D --> E
    E --> C
    C -->|JSON response| B
    B -->|Tables and charts| A
```

The frontend only displays the results.
All statistical calculations are performed by the backend package.

The CLI and FastAPI use the same core processing function:

`analyze_nba_data()`

Docker Compose manages the two containers and their internal network.

| Service | Technology | Host Port |
| --- | --- | --- |
| Backend | FastAPI | 8000 |
| Frontend | Streamlit | 8501 |

The frontend communicates with the backend through:

`http://backend:8000`

The backend address is configured using the `BACKEND_URL`
environment variable.

## 6. Quick Start with Docker Compose

### Prerequisites

- Git
- Docker
- Docker Compose

### Clone the Repository

```bash
git clone https://github.com/Yusung215/3R-package.git
cd 3R-package
```

### Start the Application

```bash
docker compose up --build -d
```

Docker Compose automatically:

1. Uses the released backend Docker image.
2. Builds the frontend from GitHub tag v1.0.0.
3. Creates a shared Docker network.
4. Starts the backend and checks its health.
5. Starts the frontend after the backend becomes healthy.

### Check the Services

```bash
docker compose ps
```

The backend should be healthy and the frontend should be running.

### Open the Application

- Dashboard: http://127.0.0.1:8501
- Backend Health: http://127.0.0.1:8000/health
- API Documentation: http://127.0.0.1:8000/docs

Upload either the original NBA CSV or the synthetic sample CSV,
then select an analysis type.

### Stop the Application

```bash
docker compose down
```

## 7. Backend Local Installation

Python 3.12 is used for development.

```bash
git clone https://github.com/Yusung215/3R-package.git
cd 3R-package

python3.12 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
make install-dev
```

Check the installed package version:

```bash
3R-package --version
```

## 8. Command-Line Interface

The examples below assume that the downloaded NBA dataset is
available at `/path/to/all_seasons.csv`.

Replace this path with the actual location of your file.

### Season Overview

```bash
3R-package \
  --input /path/to/all_seasons.csv \
  --analysis overview \
  --season 2022-23
```

### Player Leaderboard

```bash
3R-package \
  --input /path/to/all_seasons.csv \
  --analysis rankings \
  --season 2022-23 \
  --metric pts \
  --min-games 30 \
  --top-n 5
```

Supported ranking metrics:

- pts
- reb
- ast
- ts_pct

### Player Comparison

```bash
3R-package \
  --input /path/to/all_seasons.csv \
  --analysis comparison \
  --season 2022-23 \
  --player-a "Stephen Curry" \
  --player-b "LeBron James"
```

### Career Trends

```bash
3R-package \
  --input /path/to/all_seasons.csv \
  --analysis career \
  --player-name "Stephen Curry"
```

### Dataset Catalog

```bash
3R-package \
  --input /path/to/all_seasons.csv \
  --analysis catalog
```

The catalog provides available seasons and player names
for the frontend selection menus.

## 9. Backend Docker Usage

Pull the released backend image:

```bash
docker pull yusung215/package_3r:0.2.0
```

Check the version:

```bash
docker run --rm \
  yusung215/package_3r:0.2.0 --version
```

Run the analysis using the committed synthetic dataset:

```bash
docker run --rm \
  -v "$PWD/tests/data:/data:ro" \
  yusung215/package_3r:0.2.0 \
  --input /data/sample_nba.csv \
  --analysis overview \
  --season 2022-23
```

The read-only volume mount allows the container to access
the CSV without modifying the original data.

## 10. FastAPI

Start the API locally:

```bash
uvicorn package_3r.api:app --port 8000
```

Swagger UI:

http://127.0.0.1:8000/docs

### API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | /health | Check backend health |
| POST | /predict | Upload a CSV and perform analysis |

### Health Check

```bash
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{"status":"ok"}
```

### Analysis Request

```bash
curl -X POST \
  "http://127.0.0.1:8000/predict?analysis=overview&season=2022-23" \
  -F "file=@tests/data/sample_nba.csv"
```

The CSV is sent as multipart form data.
Analysis options are passed as query parameters.

Invalid input returns HTTP 422 with a clear error message.

## 11. Dashboard

The Streamlit frontend supports four analysis modes.

| Analysis | Output |
| --- | --- |
| Season Overview | Player record count, team count, average age, points, rebounds, and assists |
| Player Leaderboard | Ranked player records and a bar chart |
| Player Comparison | Two selected player records and a comparison chart |
| Career Trends | Historical player records and a line chart |

The frontend also displays error messages when:

- Required CSV columns are missing.
- The uploaded data is invalid.
- The backend cannot be reached.

All statistics are calculated by the backend.

## 12. Testing and Code Quality

Run all formatting, linting, unit, and integration tests:

```bash
make test-all
```

Run unit tests with coverage:

```bash
pytest --cov=package_3r tests/unit
```

Run all tests:

```bash
pytest
```

### Recorded Test Results

Results recorded during Docker Compose integration:

| Test or Quality Metric | Result |
| --- | --- |
| Unit tests | 68 passed |
| Total tests | 99 passed |
| Unit test coverage | 81% |
| NBA analysis module coverage | 100% |
| Pylint | 10.00/10 |

The coverage command measures unit tests only.
API integration tests are included in the full test suite.

These results describe the tested project version and may change
as new tests are added.

### Configuration Hygiene

The backend and frontend repositories provide configuration
files to support safe and reproducible development.

- `.gitignore` excludes virtual environments, local environment
  files, generated files, and the original NBA dataset.
- `.dockerignore` excludes unnecessary local files from the
  Docker build context.
- `.env.example` documents public configuration without secrets.
- The synthetic CSV remains committed for automated testing.
- The frontend reads its backend address from `BACKEND_URL`.

No API keys or credentials are required to run the application.

The configuration changes do not alter the backend processing
logic or the frontend application.

## 13. Continuous Integration and Deployment

GitHub Actions automatically runs formatting, linting,
and pytest checks on pushes and pull requests.

When a release tag is pushed, the release job:

1. Runs the required tests.
2. Builds the backend Docker image.
3. Verifies the installed package version.
4. Runs a CLI smoke test.
5. Logs in to Docker Hub.
6. Publishes the versioned image.

The backend image version 0.2.0 was published automatically
through GitHub Actions.

- GitHub Actions:
  https://github.com/Yusung215/3R-package/actions
- Docker release PR:
  https://github.com/Yusung215/3R-package/pull/5
- Docker Compose PR:
  https://github.com/Yusung215/3R-package/pull/6


### Latest Verification Evidence

After merging PR #9 and completing the configuration hygiene
updates in PR #10, the project passed all 99 automated tests.

| Verification item | Result |
| --- | --- |
| Python version | 3.12.3 |
| Unit tests | 68 passed |
| Total tests | 99 passed |
| Unit test coverage | 81% |
| NBA analysis module coverage | 100% |
| Pylint | 10.00/10 |
| Backend release | v0.2.0 |
| Frontend release | v1.0.0 |

The backend processing logic and runtime dependencies remain
unchanged from release v0.2.0.

- [Passing CI workflow](https://github.com/Yusung215/3R-package/actions/runs/47865083975)
- [Configuration hygiene PR #10](https://github.com/Yusung215/3R-package/pull/10)


## 14. The Three Rs

### Repeatability

Repeatability means obtaining consistent results when the same
analysis is repeated under the same conditions.

The season overview analysis was executed twice in the same
local Python environment using the same CSV and parameters.

The two JSON outputs were exactly identical.

Result: PASS.

### Replicability

Replicability was evaluated by executing the same analysis
in the local Python environment and the released Docker image.

Both environments used the same dataset, analysis parameters,
and backend code version.

The JSON outputs were exactly identical.

Result: PASS.

### Verification Results

Dataset: all_seasons.csv

Analysis: Season Overview

Season: 2022-23

Backend version: 0.2.0

| Statistic | Local Result | Docker Result | Match |
| --- | ---: | ---: | --- |
| Player records | 539 | 539 | Yes |
| Team count | 30 | 30 | Yes |
| Average age | 26.150278 | 26.150278 | Yes |
| Average points | 9.121336 | 9.121336 | Yes |
| Average rebounds | 3.543228 | 3.543228 | Yes |
| Average assists | 2.068831 | 2.068831 | Yes |
| Season | 2022-23 | 2022-23 | Yes |

Values in this table are rounded for presentation only.
The original verification used the full JSON values
without rounding.

### All-mode Verification

All five backend analysis modes were evaluated using the same
dataset, backend source code, and analysis parameters.

Each analysis was executed twice in the local Python environment
and once using the released Docker image version 0.2.0.

| Analysis | Repeatability | Replicability |
| --- | --- | --- |
| Season Overview | PASS | PASS |
| Player Leaderboard | PASS | PASS |
| Player Comparison | PASS | PASS |
| Career Trends | PASS | PASS |
| Dataset Catalog | PASS | PASS |

A total of 15 analysis executions and 10 equality comparisons
were performed.

All comparisons passed using exact JSON value equality,
without rounding or numerical tolerance.

Verification reports:

- [Initial verification](evidence/initial_verification.txt)
- [All-mode verification](evidence/all_modes_verification.txt)
- [Verification metadata](evidence/verification_metadata.json)
- [Dataset checksum](evidence/dataset_checksum.txt)

### Numerical Agreement Rules

Automated unit and integration tests use `pytest.approx`
for floating-point comparisons.

Counts, labels, and other discrete values are checked
using exact equality where appropriate.

For the repeatability and replicability experiments,
complete JSON outputs are compared using exact value equality.

All five analysis modes passed these comparisons without
rounding or numerical tolerance.

### Reproducing the CLI Verification

Run these commands from the backend repository.

For an exact comparison with the released backend,
use backend source tag v0.2.0 and its matching Docker image.

Set the dataset path:

```bash
DATA="/path/to/all_seasons.csv"
```

Run the local analysis twice:

```bash
3R-package \
  --input "$DATA" \
  --analysis overview \
  --season 2022-23 > local_run_1.json

3R-package \
  --input "$DATA" \
  --analysis overview \
  --season 2022-23 > local_run_2.json
```

Run the released Docker image:

```bash
docker run --rm \
  -v "$(dirname "$DATA"):/data:ro" \
  yusung215/package_3r:0.2.0 \
  --input "/data/$(basename "$DATA")" \
  --analysis overview \
  --season 2022-23 > docker_run.json
```

Compare the results:

```bash
diff -s local_run_1.json local_run_2.json
diff -s local_run_1.json docker_run.json
```

### Reproducibility

The project supports reproduction through:

- Public source code repositories
- Recorded dependency versions
- Versioned backend Docker images
- Tagged frontend source code
- Docker Compose configuration
- Synthetic test data
- Documented execution instructions
- Dataset checksum verification

Docker Compose integration has been tested successfully
in the development environment.

### Clean-clone Verification

The backend repository was cloned into a separate directory
without using the original development virtual environment.

The backend Docker image was pulled from Docker Hub, and the
frontend was rebuilt from GitHub tag v1.0.0 without build cache.

Docker Compose successfully started both services.

Both synthetic and real NBA datasets were analyzed successfully.

The season overview result from the clean-clone environment
was exactly identical to the original local result.

Clean-clone verification: PASS.

Evidence:

- [Clean-clone verification](evidence/clean_clone_verification.txt)
- [Git commit](evidence/clean_clone_commit.txt)
- [Docker Compose status](evidence/compose_status.txt)
- [Synthetic data result](evidence/sample_result.json)
- [Invalid input handling](evidence/invalid_data_result.txt)

This verification was conducted on the same physical computer
using a separate source directory and containerized environment.
Independent verification on another computer is not yet documented.

The clean-clone experiment demonstrates that the application
can be rebuilt and executed from version-controlled sources.

It supports reproducible software deployment but does not
constitute an independent scientific reproducibility experiment.

## 15. Project Structure

```text
3R-package/
├── .github/
│   └── workflows/
├── src/
│   └── package_3r/
│       ├── nba_analysis.py
│       ├── api.py
│       └── scripts/
├── tests/
│   ├── data/
│   │   └── sample_nba.csv
│   ├── unit/
│   └── integration/
├── evidence/
├── .gitignore
├── .dockerignore
├── .env.example
├── compose.yaml
├── Dockerfile
├── Makefile
├── requirements.txt
├── setup.cfg
├── pyproject.toml
└── README.md
```

## 16. Limitations

- The application is limited to the historical seasons
  available in the uploaded dataset.
- Player names are not unique identifiers.
- Player record counts may differ from unique player counts.
- Season averages are unweighted averages across player records.
- Leaderboard eligibility is based on configurable games-played
  thresholds rather than official NBA qualification rules.
- The application provides descriptive statistics rather than
  causal inference or future performance predictions.
- The verified release uses Linux/AMD64 Docker images.
- Docker tags and base image tags are not fully immutable.


## 17. Team Collaboration

The project uses feature branches, descriptive commits,
pull requests, code reviews, and automated CI checks.

### Major Pull Requests

- [PR #4: NBA analytics backend](https://github.com/Yusung215/3R-package/pull/4)
- [PR #5: Automated Docker release](https://github.com/Yusung215/3R-package/pull/5)
- [PR #6: Docker Compose integration](https://github.com/Yusung215/3R-package/pull/6)
- [PR #7: Project documentation](https://github.com/Yusung215/3R-package/pull/7)
- [PR #8: Verification evidence](https://github.com/Yusung215/3R-package/pull/8)
- [PR #9: API input validation tests](https://github.com/Yusung215/3R-package/pull/9)
- [PR #10: Configuration hygiene](https://github.com/Yusung215/3R-package/pull/10)

### Individual Contributions

#### 陳右崧 (Yusung215)

- Designed and implemented the NBA analytics backend.
- Developed the command-line interface and FastAPI endpoints.
- Implemented the Streamlit frontend.
- Configured automated testing and CI/CD.
- Built the Docker images and Docker Compose configuration.
- Conducted repeatability, replicability, and clean-clone verification.
- Prepared the project documentation and verification evidence.

#### 張劭謙 (s1234560108-netizen)

- Strengthened the backend API input validation tests.
- Added five API integration tests.
- Contributed to backend quality assurance through code review.

### Individual Pull Requests and Code Reviews

| Member | Authored Backend PR | Reviewed Teammate's PR |
| --- | --- | --- |
| 陳右崧 | [PR #4](https://github.com/Yusung215/3R-package/pull/4) | [Review of PR #9](https://github.com/Yusung215/3R-package/pull/9) |
| 張劭謙 | [PR #9](https://github.com/Yusung215/3R-package/pull/9) | [Review of PR #4](https://github.com/Yusung215/3R-package/pull/4) |

The backend test suite increased from 94 to 99 tests after
the API input validation tests were merged.
