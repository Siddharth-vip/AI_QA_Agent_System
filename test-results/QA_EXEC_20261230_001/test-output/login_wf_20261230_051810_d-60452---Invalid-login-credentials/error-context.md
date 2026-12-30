# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: login_wf_20261230_051810_db2f.spec.ts >> TC_LOGIN_003 - Invalid login credentials
- Location: ui\login_wf_20261230_051810_db2f.spec.ts:23:1

# Error details

```
Test timeout of 30000ms exceeded.
```

```
Error: page.type: Test timeout of 30000ms exceeded.
Call log:
  - waiting for locator('input[name="username"]')

```

# Page snapshot

```yaml
- generic [ref=e3]:
  - generic [ref=e4]: Swag Labs
  - main [ref=e5]:
    - form "Login" [ref=e9]:
      - textbox "Username" [ref=e11]
      - textbox "Password" [ref=e13]
      - button "Login" [ref=e15] [cursor=pointer]
    - generic [ref=e17]:
      - generic [ref=e18]:
        - heading "Accepted usernames are:" [level=4] [ref=e19]
        - text: standard_userlocked_out_userproblem_userperformance_glitch_usererror_uservisual_user
      - generic [ref=e20]:
        - heading "Password for all users:" [level=4] [ref=e21]
        - text: secret_sauce
```

# Test source

```ts
  1  | import { expect, test } from '@playwright/test';
  2  | import { LoginWF_20261230_051810_DB2FPage } from '../pages/Login_WF_20261230_051810_DB2FPage';
  3  | import { testData } from '../test-data/login_wf_20261230_051810_db2fData';
  4  | 
  5  | test('TC_LOGIN_001 - Accessing the login page', async ({ page }) => {
  6  |   const pom = new LoginWF_20261230_051810_DB2FPage(page);
  7  |   await pom.open();
  8  | 
  9  |   expect(page).toHaveURL('/login');
  10 | });
  11 | 
  12 | test('TC_LOGIN_002 - Valid login credentials', async ({ page }) => {
  13 |   const pom = new LoginWF_20261230_051810_DB2FPage(page);
  14 |   await pom.open();
  15 | 
  16 |   await page.type('input[name="username"]', testData.TC_LOGIN_002.username);
  17 |   await page.type('input[name="password"]', testData.TC_LOGIN_002.password);
  18 |   await page.click('button[type="submit"]');
  19 | 
  20 |   expect(page).toHaveURL('/inventory.html');
  21 | });
  22 | 
  23 | test('TC_LOGIN_003 - Invalid login credentials', async ({ page }) => {
  24 |   const pom = new LoginWF_20261230_051810_DB2FPage(page);
  25 |   await pom.open();
  26 | 
> 27 |   await page.type('input[name="username"]', testData.TC_LOGIN_003.username);
     |              ^ Error: page.type: Test timeout of 30000ms exceeded.
  28 |   await page.type('input[name="password"]', testData.TC_LOGIN_003.password);
  29 |   await page.click('button[type="submit"]');
  30 | 
  31 |   expect(page.locator('text="Invalid username or password"')).toBeVisible();
  32 | });
  33 | 
  34 | test('TC_LOGIN_004 - Empty username', async ({ page }) => {
  35 |   const pom = new LoginWF_20261230_051810_DB2FPage(page);
  36 |   await pom.open();
  37 | 
  38 |   await page.type('input[name="username"]', '');
  39 |   await page.type('input[name="password"]', testData.TC_LOGIN_004.password);
  40 |   await page.click('button[type="submit"]');
  41 | 
  42 |   expect(page.locator('text="Username is required"')).toBeVisible();
  43 | });
  44 | 
  45 | test('TC_LOGIN_005 - Empty password', async ({ page }) => {
  46 |   const pom = new LoginWF_20261230_051810_DB2FPage(page);
  47 |   await pom.open();
  48 | 
  49 |   await page.type('input[name="username"]', testData.TC_LOGIN_005.username);
  50 |   await page.type('input[name="password"]', '');
  51 |   await page.click('button[type="submit"]');
  52 | 
  53 |   expect(page.locator('text="Password is required"')).toBeVisible();
  54 | });
  55 | 
  56 | test('TC_LOGIN_006 - Locked out user', async ({ page }) => {
  57 |   const pom = new LoginWF_20261230_051810_DB2FPage(page);
  58 |   await pom.open();
  59 | 
  60 |   await page.type('input[name="username"]', testData.TC_LOGIN_006.username);
  61 |   await page.type('input[name="password"]', testData.TC_LOGIN_006.password);
  62 |   await page.click('button[type="submit"]');
  63 | 
  64 |   expect(page.locator('text="Locked out"')).toBeVisible();
  65 | });
  66 | 
```