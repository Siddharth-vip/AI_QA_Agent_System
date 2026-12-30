# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: login_wf_20261230_085939_03ab.spec.ts >> TC_LOGIN_001 - Valid login credentials
- Location: ui\login_wf_20261230_085939_03ab.spec.ts:5:1

# Error details

```
Error: expect(page).toHaveURL(expected) failed

Expected: "https://www.saucedemo.com/product-inventory"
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
    - textbox "Username": valid_username
    - textbox "Password": valid_password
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
  1  | import { expect, test } from '@playwright/test';
  2  | import { LoginWF_20261230_085939_03ABPage } from '../pages/Login_WF_20261230_085939_03ABPage';
  3  | import { testData } from '../test-data/login_wf_20261230_085939_03abData';
  4  | 
  5  | test('TC_LOGIN_001 - Valid login credentials', async ({ page }) => {
  6  |   const pom = new LoginWF_20261230_085939_03ABPage(page);
  7  |   await pom.open();
  8  | 
  9  |   await pom.usernameInput.fill(testData.TC_LOGIN_001.username);
  10 |   await pom.passwordInput.fill(testData.TC_LOGIN_001.password);
  11 |   await pom.submitButton.click();
  12 | 
> 13 |   await expect(page).toHaveURL('/product-inventory');
     |                      ^ Error: expect(page).toHaveURL(expected) failed
  14 | });
  15 | 
  16 | test('TC_LOGIN_002 - Invalid login credentials', async ({ page }) => {
  17 |   const pom = new LoginWF_20261230_085939_03ABPage(page);
  18 |   await pom.open();
  19 | 
  20 |   await pom.usernameInput.fill(testData.TC_LOGIN_002.username);
  21 |   await pom.passwordInput.fill(testData.TC_LOGIN_002.password);
  22 |   await pom.submitButton.click();
  23 | 
  24 |   await expect(pom.errorAlert).toBeVisible();
  25 | });
  26 | 
  27 | test('TC_LOGIN_003 - Empty username or password', async ({ page }) => {
  28 |   const pom = new LoginWF_20261230_085939_03ABPage(page);
  29 |   await pom.open();
  30 | 
  31 |   await pom.usernameInput.fill(testData.TC_LOGIN_003.username);
  32 |   await pom.passwordInput.fill(testData.TC_LOGIN_003.password);
  33 |   await pom.submitButton.click();
  34 | 
  35 |   await expect(pom.errorAlert).toBeVisible();
  36 | });
  37 | 
  38 | test('TC_LOGIN_004 - Boundary value: valid username with empty password', async ({ page }) => {
  39 |   const pom = new LoginWF_20261230_085939_03ABPage(page);
  40 |   await pom.open();
  41 | 
  42 |   await pom.usernameInput.fill(testData.TC_LOGIN_004.username);
  43 |   await pom.passwordInput.fill('');
  44 |   await pom.submitButton.click();
  45 | 
  46 |   await expect(pom.errorAlert).toBeVisible();
  47 | });
  48 | 
  49 | test('TC_LOGIN_005 - Product inventory display', async ({ page }) => {
  50 |   const pom = new LoginWF_20261230_085939_03ABPage(page);
  51 |   await pom.open();
  52 | 
  53 |   await pom.usernameInput.fill('');
  54 |   await pom.passwordInput.fill('');
  55 |   await pom.submitButton.click();
  56 | 
  57 |   await expect(page.locator('text="Product Inventory"')).toBeVisible();
  58 | });
  59 | 
  60 | test('TC_LOGIN_006 - Cart contents display', async ({ page }) => {
  61 |   const pom = new LoginWF_20261230_085939_03ABPage(page);
  62 |   await pom.open();
  63 | 
  64 |   await pom.usernameInput.fill('');
  65 |   await pom.passwordInput.fill('');
  66 |   await pom.submitButton.click();
  67 | 
  68 |   await expect(page.locator('text="Cart Contents"')).toBeVisible();
  69 | });
  70 | 
```