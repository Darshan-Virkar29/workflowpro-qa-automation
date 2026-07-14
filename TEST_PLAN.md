# Test Plan — WorkFlow Pro

## 1. Objective

Validate the reliability, security, and cross-platform correctness of WorkFlow Pro's
core project-management flows, with a focus on multi-tenant isolation, since a leak
of one company's data to another is the platform's highest-impact failure mode.

## 2. Scope

### In scope
- User login (including optional 2FA path)
- Multi-tenant data isolation (UI, mobile, API)
- Project creation flow across API → Web UI → Mobile
- Cross-browser execution (Chrome, Firefox, Safari/WebKit)
- Cross-device mobile execution (iOS, Android via BrowserStack)

### Out of scope (for this case study; would be added in a full framework)
- Third-party integration testing (e.g., Slack, SSO) — no sandbox endpoints specified
- Load/performance testing — separate framework (k6/Locust) recommended
- Visual regression testing — would use Percy/Applitools if adopted

## 3. Risk-Based Prioritization

| Risk Area | Impact if broken | Priority |
|---|---|---|
| Tenant data isolation | Data breach — one company sees another's data | **Critical** |
| Login / auth (incl. 2FA) | Total platform lockout | **Critical** |
| Project creation (API) | Core workflow broken | High |
| Web UI rendering of new data | User-facing trust issue | High |
| Mobile parity | Poor mobile UX, but web still usable | Medium |
| Cross-browser edge cases | Affects subset of users only | Medium |

## 4. Test Case Matrix

| ID | Layer | Test Case | Priority |
|---|---|---|---|
| TC-01 | Web | Valid login redirects to dashboard and shows welcome message | Critical |
| TC-02 | Web | Login with 2FA-enrolled account completes after OTP step | Critical |
| TC-03 | Web | Invalid credentials show an error, no redirect | High |
| TC-04 | Web | Company2 user's dashboard shows only Company2 projects | Critical |
| TC-05 | API | `POST /api/v1/projects` creates a project and returns `status: active` | Critical |
| TC-06 | API | Created project is retrievable via `GET` with the same tenant header | High |
| TC-07 | API | `GET` a project with a *different* tenant's header returns 403/404 | Critical |
| TC-08 | Integration | Project created via API appears in Web UI dashboard | High |
| TC-09 | Integration | Project created via API appears on mobile (iOS + Android) | High |
| TC-10 | Integration | Project created for Tenant A is never visible to Tenant B (UI + mobile + API) | Critical |
| TC-11 | Web | Dashboard loads correctly across Chrome, Firefox, WebKit | Medium |
| TC-12 | Mobile | Dashboard is responsive and elements are within viewport on iPhone 14 / Pixel 7 | Medium |
| TC-13 | Resilience | API creation retries on transient 5xx, fails fast on 4xx | Medium |
| TC-14 | Resilience | Slow-loading tenant (higher latency) does not cause false-negative timeouts | High |

## 5. Test Data Strategy

- Every test-created project uses a unique name (`QA-Test-<uuid8>`) to avoid collisions
  across parallel runs.
- Data is created via API (fast, reliable) and torn down via API in fixture teardown —
  UI/mobile layers are used only for verification, never setup.
- A nightly cleanup sweep removes any `QA-Test-*` project older than 24h as a safety
  net against interrupted CI runs.
- No production or real customer data is used anywhere in this suite.

## 6. Environments & Execution

| Environment | Purpose |
|---|---|
| `company1.workflowpro.com` | Primary test tenant |
| `company2.workflowpro.com` | Secondary tenant, used for isolation checks |

- Local: `pytest` against a single browser for fast dev feedback.
- CI (PR): smoke subset (TC-01, 04, 05, 07, 10) on Chromium + one mobile device.
- CI (nightly): full matrix — all browsers + full BrowserStack device set.

## 7. Entry / Exit Criteria

**Entry:** Test environment is reachable, seeded test accounts exist for both tenants,
API token is valid.

**Exit:** All Critical and High priority cases pass; any Medium failures are triaged
and either fixed or explicitly waived with a tracked ticket before release sign-off.

## 8. Tools

| Purpose | Tool |
|---|---|
| Web automation | Playwright (Python) |
| Test runner / assertions | pytest |
| API testing | requests |
| Mobile / cross-browser cloud | BrowserStack |
| CI | GitHub Actions |
| Reporting | pytest-html (sample in `reports/`) |

## 9. Assumptions

- Dedicated, isolated test tenants exist and are safe to create/delete data in.
- Test accounts' 2FA can be satisfied deterministically (fixed/mock OTP) in automation.
- An API token/service account with tenant-scoped access is provisioned for the suite.
- BrowserStack Automate (not App Automate) is sufficient, i.e. the mobile experience
  is a responsive web view rather than a fully native app.
