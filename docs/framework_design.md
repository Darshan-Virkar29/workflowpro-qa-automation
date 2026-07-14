# Framework Design

## 1. Structure & Rationale

```
workflowpro-qa-automation/
├── config/environments/    # per-tenant YAML: base_url, tenant_id, timeouts
├── src/
│   ├── api/                # APIClient (auth, tenant header, retries) + endpoint wrappers
│   ├── web/pages/           # Page Object Model — one class per screen
│   └── mobile/               # BrowserStack session wrapper, same interface shape as web pages
├── tests/
│   ├── unit/                 # isolated fixes / logic tests
│   ├── api/                  # API-only tests
│   ├── web/                  # UI-only tests
│   └── integration/          # cross-layer flows
├── test_data/                 # fixtures / factories
└── reports/                   # execution output
```

**Why Page Object Model:** selectors and page-specific waits live in one place
(`src/web/pages/`), so a UI change requires editing one class, not every test that
touches that page.

**Why a shared interface across web/mobile:** `DashboardPage` (web) and
`MobileDashboardScreen` both expose `.has_project(name)` / `.get_project_names()`,
so `tests/integration/` can assert the same thing against both without
platform-specific branching in the test itself.

**Why API client is separate from page objects:** API tests need to run fast and
independently of a browser; keeping `src/api/` free of any Playwright dependency
means the API suite can run in seconds, in isolation, in any CI job.

## 2. Configuration Management

| Concern | Approach |
|---|---|
| Tenant/environment | One YAML per tenant in `config/environments/`; selected via `pytest --env=company1` |
| Browser | `pytest-playwright`'s `--browser` flag (chromium/firefox/webkit) for local/CI matrix jobs |
| Mobile devices | `config/browserstack.yaml` capability matrix; small set on PRs, larger set nightly |
| Secrets | Environment variables only (`.env` locally, CI secret store in pipelines) — never committed |
| Timeouts | Tenant-aware map (see `docs/flaky_test_analysis.md`), not one global constant |

## 3. Missing Requirements — Questions I'd Ask the Team

1. **Test data:** Is there a dedicated sandbox tenant we can freely create/delete data
   in, or do we need a request process against shared environments?
2. **Roles:** What's the exact permission matrix for Admin/Manager/Employee, so
   negative-permission tests are meaningful?
3. **Mobile:** Native app (Appium/App Automate) or responsive mobile web
   (Playwright emulation + BrowserStack Automate)? This changes the whole mobile layer.
4. **2FA:** For automation accounts, is there a deterministic OTP/bypass mechanism?
5. **Integrations:** Which third-party integrations are in automated scope, and are
   sandbox/mock endpoints available?
6. **Reporting:** Does the team already use Allure/ReportPortal/a dashboard this
   framework should plug into, or is `pytest-html` sufficient?
7. **Parallelism:** How many parallel CI workers, and what's the BrowserStack
   concurrent-session cap?
8. **Cost:** What's the BrowserStack budget — should nightly runs use a wider matrix
   than PR runs?
9. **Flaky policy:** Is there an existing quarantine/retry policy, or should this
   framework establish one (e.g., `pytest-rerunfailures`, capped at 1 retry, tracked)?
10. **Auth model:** OAuth client-credentials vs a static service token for the test
    suite's API access?
