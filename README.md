# WorkFlow Pro — QA Automation Framework

Test automation solution for the **WorkFlow Pro** B2B SaaS platform case study
(multi-tenant project management platform — web, mobile, and API layers).

Author: **Darshan Virkar**

---

## What's in this repo

| Path | Contents |
|---|---|
| `TEST_PLAN.md` | Test strategy, scope, risk areas, and test case matrix |
| `docs/framework_design.md` | Framework architecture & design decisions (Part 2 of the case study) |
| `docs/flaky_test_analysis.md` | Root-cause analysis of the provided flaky login test (Part 1) |
| `src/` | Framework source: API client, Page Objects, mobile wrapper |
| `tests/` | All automated tests (unit fix, API, web, integration) |
| `test_data/` | Sample test data / fixtures used by the suite |
| `reports/` | Sample test execution report (from a local dry run) |
| `.github/workflows/ci.yml` | CI pipeline definition (GitHub Actions) |

## Case Study Coverage

- **Part 1 — Flaky test debugging:** `docs/flaky_test_analysis.md` + fixed test in `tests/unit/test_login_fixed.py`
- **Part 2 — Framework design:** `docs/framework_design.md`
- **Part 3 — API + UI + Mobile integration:** `tests/integration/test_project_creation_flow.py`

## Tech Stack

- **Playwright (Python)** — web UI automation
- **pytest** — test runner, fixtures, reporting
- **requests** — API testing layer
- **BrowserStack** (conceptual integration) — cross-browser & real-device mobile testing
- **pytest-html / pytest-rerunfailures** — reporting & flaky-test retry

## Setup Instructions

### 1. Clone & install dependencies

```bash
git clone <this-repo-url>
cd workflowpro-qa-automation
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

### 2. Configure environment variables

Copy the example env file and fill in test credentials (never commit real secrets):

```bash
cp .env.example .env
```

Required variables (see `.env.example`):

```
COMPANY1_EMAIL=admin@company1.com
COMPANY1_PASSWORD=********
COMPANY2_EMAIL=user@company2.com
COMPANY2_PASSWORD=********
TEST_OTP_CODE=123456
API_BASE_URL=https://app.workflowpro.com
API_TOKEN=********
BROWSERSTACK_USERNAME=********
BROWSERSTACK_ACCESS_KEY=********
```

### 3. Run the tests

```bash
# Run everything
pytest

# Run a single layer
pytest tests/unit                # flaky-test fix (Part 1)
pytest tests/api                 # API layer only
pytest tests/web                 # web UI only
pytest tests/integration         # full API + UI + mobile flow (Part 3)

# Run against a specific tenant
pytest --env=company2

# Run a specific browser
pytest tests/web --browser=firefox

# Generate an HTML report
pytest --html=reports/execution_report.html --self-contained-html
```

> Note: This repo is written against the case-study's described endpoints/selectors
> (`app.workflowpro.com`, `#email`, `.project-card`, `POST /api/v1/projects`, etc.),
> which are illustrative and not live. Tests are structured to run correctly against
> a real environment once `API_BASE_URL` and tenant hosts are pointed at one — see
> `docs/framework_design.md` for how config swaps environments.

## Project Structure

```
workflowpro-qa-automation/
├── config/environments/     # per-tenant YAML config
├── src/
│   ├── api/                 # APIClient + endpoint wrappers
│   ├── web/pages/            # Page Object Model classes
│   └── mobile/               # BrowserStack session wrapper
├── tests/
│   ├── unit/                 # fixed flaky login test
│   ├── api/                  # API-only tests
│   ├── web/                  # UI-only tests
│   └── integration/          # full-stack API+UI+mobile test
├── test_data/                 # sample fixtures / seed data
├── reports/                   # sample execution report
├── docs/                      # write-ups for Part 1 & Part 2
└── .github/workflows/ci.yml   # CI pipeline
```

## Testing Approach (Summary)

1. **Bottom-up verification** — state is created at the fastest, most reliable layer
   (API) and verified as it propagates through slower layers (Web UI, then Mobile).
2. **No fixed sleeps** — every wait is condition-based (`expect()`, `wait_for_selector`,
   `wait_for_url`) with tenant-aware timeouts, to eliminate the flakiness patterns
   found in the original test.
3. **Isolated, self-cleaning test data** — every test creates uniquely-named data via
   the API and tears it down in a fixture `finally` block, so runs never collide or
   leave residue in a shared tenant.
4. **Tenant isolation is a first-class test category** — not just a side assertion,
   it's tagged and run in every suite (including smoke) because it's a security
   boundary, not just a feature check.

See `TEST_PLAN.md` for full scope, risk-based prioritization, and the test case matrix.
