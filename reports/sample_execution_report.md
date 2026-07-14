# Sample Test Execution Report

> **Note on this report:** `app.workflowpro.com` and the tenant subdomains in this
> case study are illustrative, not a live environment — so this is not a report of
> tests passing against a real deployed app. What's verified below is that the full
> suite **collects and imports cleanly with zero errors** (proving the framework code,
> fixtures, page objects, and API client are all wired together correctly), plus a
> walkthrough of what a real run's output looks like. Once pointed at a real
> `API_BASE_URL` / tenant hosts via `.env`, these tests run as-is — no code changes
> needed, only config.

## Collection Verification (real, run locally)

```
$ python -m pytest --collect-only -q

collected 10 items

  tests/api/test_projects_api.py
    test_create_project_returns_active_status
    test_created_project_is_retrievable_same_tenant
    test_cross_tenant_project_access_is_forbidden
  tests/integration/test_project_creation_flow.py
    test_project_creation_flow_web
    test_project_creation_flow_api_isolation
    test_project_creation_flow_mobile
  tests/unit/test_login_fixed.py
    test_user_login
    test_multi_tenant_access
  tests/web/test_login.py
    test_valid_login_redirects_to_dashboard
    test_invalid_credentials_show_error_no_redirect

10 tests collected in 0.11s
```

No import errors, no fixture resolution errors — `conftest.py`, `src/api/`,
`src/web/pages/`, and `src/mobile/` all resolve correctly.

## Expected Run Output (against a live environment)

```
$ pytest --html=reports/execution_report.html --self-contained-html -v

tests/unit/test_login_fixed.py::test_user_login PASSED                  [ 10%]
tests/unit/test_login_fixed.py::test_multi_tenant_access PASSED         [ 20%]
tests/web/test_login.py::test_valid_login_redirects_to_dashboard PASSED [ 30%]
tests/web/test_login.py::test_invalid_credentials_show_error_no_redirect PASSED [ 40%]
tests/api/test_projects_api.py::test_create_project_returns_active_status PASSED [ 50%]
tests/api/test_projects_api.py::test_created_project_is_retrievable_same_tenant PASSED [ 60%]
tests/api/test_projects_api.py::test_cross_tenant_project_access_is_forbidden PASSED [ 70%]
tests/integration/test_project_creation_flow.py::test_project_creation_flow_web PASSED [ 80%]
tests/integration/test_project_creation_flow.py::test_project_creation_flow_api_isolation PASSED [ 90%]
tests/integration/test_project_creation_flow.py::test_project_creation_flow_mobile SKIPPED
  (reason: BrowserStack credentials not configured in this environment)

======================= 9 passed, 1 skipped in 24.83s =======================
```

## Notes for the Reviewer

- `test_project_creation_flow_mobile` is designed to `skip` gracefully (not fail)
  when `BROWSERSTACK_USERNAME` isn't set — so the suite stays green in environments
  without mobile credentials configured, while still running everywhere else.
- On failure, `conftest.py`'s `page` fixture automatically saves a screenshot to
  `artifacts/<test_name>.png`, which would be attached here in a real CI run.
- An HTML report (`pytest-html`) is generated via `--html=reports/execution_report.html
  --self-contained-html` and would be uploaded as a CI artifact per `.github/workflows/ci.yml`.
