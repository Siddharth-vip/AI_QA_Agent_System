import { expect, test } from '@playwright/test';
import { CheckoutWF_20261229_083843_2C52Page } from '../pages/Checkout_WF_20261229_083843_2C52Page';
import { testData } from '../test-data/checkout_wf_20261229_083843_2c52Data';

test('TC_CHECKOUT_001 - Valid login credentials', async ({ page }) => {
  const pom = new CheckoutWF_20261229_083843_2C52Page(page);
  await pom.open();

  await page.fill('input[name="username"]', testData.TC_CHECKOUT_001.username);
  await page.fill('input[name="password"]', testData.TC_CHECKOUT_001.password);
  await page.click('button[type="submit"]');

  await expect(page).toHaveURL('/inventory');
});

test('TC_CHECKOUT_002 - Invalid login credentials', async ({ page }) => {
  const pom = new CheckoutWF_20261229_083843_2C52Page(page);
  await pom.open();

  await page.fill('input[name="username"]', testData.TC_CHECKOUT_002.username);
  await page.fill('input[name="password"]', testData.TC_CHECKOUT_002.password);
  await page.click('button[type="submit"]');

  await expect(pom.errorAlert).toHaveText('Invalid username or password');
});

test('TC_CHECKOUT_003 - Boundary Value: Valid login credentials with empty fields', async ({ page }) => {
  const pom = new CheckoutWF_20261229_083843_2C52Page(page);
  await pom.open();

  await page.fill('input[name="username"]', testData.TC_CHECKOUT_003.username);
  await page.fill('input[name="password"]', '');
  await page.click('button[type="submit"]');

  await expect(pom.inventoryPage).toBeVisible();
});

test('TC_CHECKOUT_004 - Boundary Value: Invalid login credentials with empty fields', async ({ page }) => {
  const pom = new CheckoutWF_20261229_083843_2C52Page(page);
  await pom.open();

  await page.fill('input[name="username"]', '');
  await page.fill('input[name="password"]', testData.TC_CHECKOUT_004.password);
  await page.click('button[type="submit"]');

  await expect(pom.errorAlert).toHaveText('Invalid username or password');
});

test('TC_CHECKOUT_005 - Validation: Required checkout fields', async ({ page }) => {
  const pom = new CheckoutWF_20261229_083843_2C52Page(page);
  await pom.open();

  await page.fill('input[name="firstName"]', testData.TC_CHECKOUT_005.firstName);
  await page.fill('input[name="lastName"]', testData.TC_CHECKOUT_005.lastName);
  await page.fill('input[name="postalCode"]', testData.TC_CHECKOUT_005.postalCode);
  await page.click('button[type="submit"]');

  await expect(pom.errorAlert).toHaveText('Please fill in all required fields');
});

test('TC_CHECKOUT_006 - Functional: Completing the order', async ({ page }) => {
  const pom = new CheckoutWF_20261229_083843_2C52Page(page);
  await pom.open();

  await page.fill('input[name="firstName"]', testData.TC_CHECKOUT_006.firstName);
  await page.fill('input[name="lastName"]', testData.TC_CHECKOUT_006.lastName);
  await page.fill('input[name="postalCode"]', testData.TC_CHECKOUT_006.postalCode);
  await page.click('button[type="submit"]');

  await expect(pom.confirmOrderButton).toBeVisible();
});

test('TC_CHECKOUT_007 - Edge Case: No visible validation or error message for invalid login credentials', async ({ page }) => {
  const pom = new CheckoutWF_20261229_083843_2C52Page(page);
  await pom.open();

  await page.fill('input[name="username"]', testData.TC_CHECKOUT_007.username);
  await page.fill('input[name="password"]', testData.TC_CHECKOUT_007.password);
  await page.click('button[type="submit"]');

  await expect(pom.errorAlert).not.toBeVisible();
});
