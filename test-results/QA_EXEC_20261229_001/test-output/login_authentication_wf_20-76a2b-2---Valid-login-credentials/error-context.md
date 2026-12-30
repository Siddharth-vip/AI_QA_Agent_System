# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: login_authentication_wf_20261229_063643_d0ee.spec.ts >> TC_LOGIN_AU_002 - Valid login credentials
- Location: ui\login_authentication_wf_20261229_063643_d0ee.spec.ts:11:1

# Error details

```
Error: expect(page).toHaveURL(expected) failed

Expected: "https://www.saucedemo.com/inventory.html"
Received: "https://www.saucedemo.com/"
Timeout:  5000ms

Call log:
  - Expect "toHaveURL" with timeout 5000ms
    14 × locator resolved to <html lang="en">…</html>
       - unexpected value "https://www.saucedemo.com/"

```

```yaml
- text: Swag Labs
- main:
  - form "Login":
    - textbox "Username": Valid username, Valid password
    - textbox "Password": Valid username, Valid password
    - alert:
      - button "Dismiss error"
      - text: "Epic sadface: Username and password do not match any user in this service"
    - button "Login"
  - heading "Accepted usernames are:" [level=4]
  - text: standard_user locked_out_user problem_user performance_glitch_user error_user visual_user
  - heading "Password for all users:" [level=4]
  - text: secret_sauce
```

# Test source

```ts
  1  | import { test, expect } from '@playwright/test';
  2  | import { login_authenticationWF_20261229_063643_D0EEPage } from '../pages/login_authentication_WF_20261229_063643_D0EEPage';
  3  | import { testData } from '../test-data/login_authentication_wf_20261229_063643_d0eeData';
  4  | 
  5  | test('TC_LOGIN_AU_001 - Accessing the login page at the application root URL', async ({ page }) => {
  6  |   const pom = new login_authenticationWF_20261229_063643_D0EEPage(page);
  7  |   await pom.open();
  8  |   await expect(page).toHaveURL('/');
  9  | });
  10 | 
  11 | test('TC_LOGIN_AU_002 - Valid login credentials', async ({ page }) => {
  12 |   const pom = new login_authenticationWF_20261229_063643_D0EEPage(page);
  13 |   await pom.open();
  14 |   await pom.login(testData.TC_LOGIN_AU_002.test_data, testData.TC_LOGIN_AU_002.test_data);
> 15 |   await expect(page).toHaveURL('/inventory.html');
     |                      ^ Error: expect(page).toHaveURL(expected) failed
  16 | });
  17 | 
  18 | test('TC_LOGIN_AU_003 - Invalid login credentials', async ({ page }) => {
  19 |   const pom = new login_authenticationWF_20261229_063643_D0EEPage(page);
  20 |   await pom.open();
  21 |   await pom.login(testData.TC_LOGIN_AU_003.test_data, testData.TC_LOGIN_AU_003.test_data);
  22 |   await expect(pom.errorAlert).toBeVisible();
  23 | });
  24 | 
  25 | test('TC_LOGIN_AU_004 - Empty username', async ({ page }) => {
  26 |   const pom = new login_authenticationWF_20261229_063643_D0EEPage(page);
  27 |   await pom.open();
  28 |   await pom.login(testData.TC_LOGIN_AU_004.test_data, '');
  29 |   await expect(pom.errorAlert).toBeVisible();
  30 | });
  31 | 
  32 | test('TC_LOGIN_AU_005 - Empty password', async ({ page }) => {
  33 |   const pom = new login_authenticationWF_20261229_063643_D0EEPage(page);
  34 |   await pom.open();
  35 |   await pom.login('', testData.TC_LOGIN_AU_005.test_data);
  36 |   await expect(pom.errorAlert).toBeVisible();
  37 | });
  38 | 
  39 | test('TC_LOGIN_AU_006 - Locked out user', async ({ page }) => {
  40 |   const pom = new login_authenticationWF_20261229_063643_D0EEPage(page);
  41 |   await pom.open();
  42 |   await pom.login(testData.TC_LOGIN_AU_006.test_data, testData.TC_LOGIN_AU_006.test_data);
  43 |   await expect(pom.errorAlert).toBeVisible();
  44 | });
  45 | 
```