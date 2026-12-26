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

Optional environment overrides:

- `SAUCEDEMO_BASE_URL`
- `SAUCEDEMO_STANDARD_USERNAME`
- `SAUCEDEMO_LOCKED_USERNAME`
- `SAUCEDEMO_PASSWORD`

The defaults use SauceDemo's publicly documented demo accounts. Do not substitute production credentials.
