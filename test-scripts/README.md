# SauceDemo login automation

These Playwright Test scripts use TypeScript and Page Object Model. They cover all 24 approved login cases in `../test-cases/User_Login_Test_Cases.md`.

Automated test IDs:

- `TC_LOGIN_001` through `TC_LOGIN_024`

## Run

From the `test-scripts/` directory:

```sh
npm ci
npx playwright install chromium
npm test
```

The `npm test`, `npm run test:login`, and `npm run test:headed` commands reserve a
unique `QA_EXEC_<UTC-YYYYMMDD>_<sequence>` folder immediately before starting a
test run. Each run receives its ID through `QA_EXECUTION_ID`; its metadata,
Playwright JSON and HTML report, last-run metadata, and test output are stored
under `../test-results/<execution-id>/`.

Configuration and discovery commands do not reserve execution IDs. Run
`npx playwright test --list` directly to list tests. Use
`npx playwright show-report <path-to-an-archived-report>` to view an existing
report. Starting tests directly with `npx playwright test` is rejected by
global setup unless `QA_EXECUTION_ID` and its running metadata were created by
the execution wrapper.

Optional environment overrides:

- `SAUCEDEMO_BASE_URL`
- `SAUCEDEMO_STANDARD_USERNAME`
- `SAUCEDEMO_LOCKED_USERNAME`
- `SAUCEDEMO_PASSWORD`

The defaults use SauceDemo's publicly documented demo accounts. Do not substitute production credentials.
