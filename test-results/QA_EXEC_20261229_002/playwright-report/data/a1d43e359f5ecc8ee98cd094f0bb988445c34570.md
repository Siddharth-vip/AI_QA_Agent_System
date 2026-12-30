# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: login_wf_20261229_071652_c9c7.spec.ts >> TC_LOGIN_004 - Invalid login credentials with special characters
- Location: ui\login_wf_20261229_071652_c9c7.spec.ts:38:1

# Error details

```
Test timeout of 30000ms exceeded.
```

```
Error: locator.fill: Test timeout of 30000ms exceeded.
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
  2  | import { LoginWF_20261229_071652_C9C7Page } from '../pages/Login_WF_20261229_071652_C9C7Page';
  3  | import { testData } from '../test-data/login_wf_20261229_071652_c9c7Data';
  4  | 
  5  | test('TC_LOGIN_001 - Valid login credentials', async ({ page }) => {
  6  |   const pom = new LoginWF_20261229_071652_C9C7Page(page);
  7  |   await pom.open();
  8  | 
  9  |   await page.locator('input[name="username"]').fill(testData.TC_LOGIN_001.username);
  10 |   await page.locator('input[name="password"]').fill(testData.TC_LOGIN_001.password);
  11 |   await page.locator('button[type="submit"]').click();
  12 | 
  13 |   await expect(page).toHaveURL('/inventory');
  14 | });
  15 | 
  16 | test('TC_LOGIN_002 - Invalid login credentials', async ({ page }) => {
  17 |   const pom = new LoginWF_20261229_071652_C9C7Page(page);
  18 |   await pom.open();
  19 | 
  20 |   await page.locator('input[name="username"]').fill(testData.TC_LOGIN_002.username);
  21 |   await page.locator('input[name="password"]').fill(testData.TC_LOGIN_002.password);
  22 |   await page.locator('button[type="submit"]').click();
  23 | 
  24 |   await expect(page.locator('div.error-message')).toContainText('Invalid username or password');
  25 | });
  26 | 
  27 | test('TC_LOGIN_003 - Valid login credentials with special characters', async ({ page }) => {
  28 |   const pom = new LoginWF_20261229_071652_C9C7Page(page);
  29 |   await pom.open();
  30 | 
  31 |   await page.locator('input[name="username"]').fill(testData.TC_LOGIN_003.username);
  32 |   await page.locator('input[name="password"]').fill(testData.TC_LOGIN_003.password);
  33 |   await page.locator('button[type="submit"]').click();
  34 | 
  35 |   await expect(page).toHaveURL('/inventory');
  36 | });
  37 | 
  38 | test('TC_LOGIN_004 - Invalid login credentials with special characters', async ({ page }) => {
  39 |   const pom = new LoginWF_20261229_071652_C9C7Page(page);
  40 |   await pom.open();
  41 | 
> 42 |   await page.locator('input[name="username"]').fill(testData.TC_LOGIN_004.username);
     |                                                ^ Error: locator.fill: Test timeout of 30000ms exceeded.
  43 |   await page.locator('input[name="password"]').fill(testData.TC_LOGIN_004.password);
  44 |   await page.locator('button[type="submit"]').click();
  45 | 
  46 |   await expect(page.locator('div.error-message')).toContainText('Invalid username or password');
  47 | });
  48 | 
  49 | test('TC_CHECKOUT_001 - Valid checkout information', async ({ page }) => {
  50 |   const pom = new LoginWF_20261229_071652_C9C7Page(page);
  51 |   await pom.open();
  52 | 
  53 |   await page.locator('input[name="firstName"]').fill(testData.TC_CHECKOUT_001.firstName);
  54 |   await page.locator('input[name="lastName"]').fill(testData.TC_CHECKOUT_001.lastName);
  55 |   await page.locator('input[name="postalCode"]').fill(testData.TC_CHECKOUT_001.postalCode);
  56 |   await page.locator('button[type="submit"]').click();
  57 | 
  58 |   await expect(page.locator('table.product-list')).toBeVisible();
  59 | });
  60 | 
  61 | test('TC_CHECKOUT_002 - Invalid checkout information', async ({ page }) => {
  62 |   const pom = new LoginWF_20261229_071652_C9C7Page(page);
  63 |   await pom.open();
  64 | 
  65 |   await page.locator('input[name="firstName"]').fill(testData.TC_CHECKOUT_002.firstName);
  66 |   await page.locator('input[name="lastName"]').fill(testData.TC_CHECKOUT_002.lastName);
  67 |   await page.locator('input[name="postalCode"]').fill(testData.TC_CHECKOUT_002.postalCode);
  68 |   await page.locator('button[type="submit"]').click();
  69 | 
  70 |   await expect(page.locator('div.error-message')).toContainText('Invalid first name, last name, or postal code');
  71 | });
  72 | 
  73 | test('TC_CART_001 - Adding a product to the cart', async ({ page }) => {
  74 |   const pom = new LoginWF_20261229_071652_C9C7Page(page);
  75 |   await pom.open();
  76 | 
  77 |   await page.locator('input[name="productId"]').fill(testData.TC_CART_001.productId);
  78 |   await page.locator('button[type="submit"]').click();
  79 | 
  80 |   await expect(page.locator('table.cart-list')).toBeVisible();
  81 | });
  82 | 
  83 | test('TC_CART_002 - Removing a product from the cart', async ({ page }) => {
  84 |   const pom = new LoginWF_20261229_071652_C9C7Page(page);
  85 |   await pom.open();
  86 | 
  87 |   await page.locator('input[name="productIdToRemove"]').fill(testData.TC_CART_002.productId);
  88 |   await page.locator('button[type="submit"]').click();
  89 | 
  90 |   await expect(page.locator('table.cart-list')).not.toBeVisible();
  91 | });
  92 | 
```