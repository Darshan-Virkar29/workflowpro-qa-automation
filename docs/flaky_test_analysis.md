# Flaky Test Analysis — Login & Multi-Tenant Access Tests

## Issues Identified in the Original Test

1. **No explicit/auto waits** — assertions run immediately after `click()`, before the
   dynamically-loaded dashboard has rendered.
2. **Brittle exact URL match** (`page.url == "..."`) — breaks with query params,
   trailing slashes, or client-side routing delays.
3. **No 2FA handling** — the test assumes a direct redirect to `/dashboard`, but some
   users are 2FA-enrolled and hit an OTP screen first.
4. **Hardcoded credentials** in the test body instead of environment/config.
5. **No `try`/`finally`** — if an assertion fails mid-test, `browser.close()` never
   runs, leaking browser processes in CI.
6. **No tenant-aware timeout** — company1 and company2 have different load times, but
   a single fixed (or absent) wait is used for both.
7. **No fixed viewport/browser context** — CI runs across different browsers/screen
   sizes, so layout-dependent locators can behave inconsistently.
8. **`.all()` on `.project-card` evaluated once, immediately** — if cards are still
   streaming in via AJAX, the list is incomplete at assertion time.
9. **No screenshot/trace capture on failure** — CI failures are hard to diagnose after
   the fact.

## Why This Manifests More in CI Than Locally

- CI runners are shared, resource-constrained VMs — slower rendering/network calls
  than a local dev machine, so timing assumptions that hold locally break under load.
- Network latency to the real/staging server differs between local and CI networks.
- Headless Chromium in CI can paint at different speed than a local headed browser,
  especially with parallel workers competing for CPU/memory.
- CI browser binaries/versions can differ slightly from local installs.
- Locally, a developer notices and re-runs; in CI, the same transient hiccup becomes
  a hard, unattended failure.

## Fix Summary

See `tests/unit/test_login_fixed.py` and `src/web/pages/`. Key changes:

- Playwright's condition-based waits (`expect()`, `wait_for_url`, `wait_for_selector`)
  replace immediate assertions — no fixed `sleep()` calls anywhere.
- A tenant → timeout map (`TENANT_TIMEOUTS`) accounts for company1 vs company2 load
  time differences.
- 2FA is handled as an *optional* branch: the test waits briefly for an OTP field and
  only fills it if present, so both 2FA and non-2FA accounts pass the same test.
- Credentials come from environment variables (`.env`, injected as CI secrets),
  never hardcoded.
- A pytest fixture owns browser/context lifecycle, guaranteeing cleanup via
  `yield` + teardown even when a test fails, and captures a screenshot on failure.
- `context.set_default_timeout()` and a fixed `viewport` remove browser/size-based
  flakiness in CI.
