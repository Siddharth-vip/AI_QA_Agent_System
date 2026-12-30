import { expect, test } from '@playwright/test';
import { LoginWF_20261229_071652_C9C7Page } from '../pages/Login_WF_20261229_071652_C9C7Page';
import { testData } from '../test-data/login_wf_20261229_071652_c9c7Data';

test('TC_LOGIN_001 - Valid login credentials', async ({ page }) => {
  const pom = new LoginWF_20261229_071652_C9C7Page(page);
  await pom.open();

  await page.locator('input[name="username"]').fill(testData.TC_LOGIN_001.username);
  await page.locator('input[name="password"]').fill(testData.TC_LOGIN_001.password);
  await page.locator('button[type="submit"]').click();

  await expect(page).toHaveURL('/inventory');
});

test('TC_LOGIN_002 - Invalid login credentials', async ({ page }) => {
  const pom = new LoginWF_20261229_071652_C9C7Page(page);
  await pom.open();

  await page.locator('input[name="username"]').fill(testData.TC_LOGIN_002.username);
  await page.locator('input[name="password"]').fill(testData.TC_LOGIN_002.password);
  await page.locator('button[type="submit"]').click();

  await expect(page.locator('div.error-message')).toContainText('Invalid username or password');
});

test('TC_LOGIN_003 - Valid login credentials with special characters', async ({ page }) => {
  const pom = new LoginWF_20261229_071652_C9C7Page(page);
  await pom.open();

  await page.locator('input[name="username"]').fill(testData.TC_LOGIN_003.username);
  await page.locator('input[name="password"]').fill(testData.TC_LOGIN_003.password);
  await page.locator('button[type="submit"]').click();

  await expect(page).toHaveURL('/inventory');
});

test('TC_LOGIN_004 - Invalid login credentials with special characters', async ({ page }) => {
  const pom = new LoginWF_20261229_071652_C9C7Page(page);
  await pom.open();

  await page.locator('input[name="username"]').fill(testData.TC_LOGIN_004.username);
  await page.locator('input[name="password"]').fill(testData.TC_LOGIN_004.password);
  await page.locator('button[type="submit"]').click();

  await expect(page.locator('div.error-message')).toContainText('Invalid username or password');
});

test('TC_CHECKOUT_001 - Valid checkout information', async ({ page }) => {
  const pom = new LoginWF_20261229_071652_C9C7Page(page);
  await pom.open();

  await page.locator('input[name="firstName"]').fill(testData.TC_CHECKOUT_001.firstName);
  await page.locator('input[name="lastName"]').fill(testData.TC_CHECKOUT_001.lastName);
  await page.locator('input[name="postalCode"]').fill(testData.TC_CHECKOUT_001.postalCode);
  await page.locator('button[type="submit"]').click();

  await expect(page.locator('table.product-list')).toBeVisible();
});

test('TC_CHECKOUT_002 - Invalid checkout information', async ({ page }) => {
  const pom = new LoginWF_20261229_071652_C9C7Page(page);
  await pom.open();

  await page.locator('input[name="firstName"]').fill(testData.TC_CHECKOUT_002.firstName);
  await page.locator('input[name="lastName"]').fill(testData.TC_CHECKOUT_002.lastName);
  await page.locator('input[name="postalCode"]').fill(testData.TC_CHECKOUT_002.postalCode);
  await page.locator('button[type="submit"]').click();

  await expect(page.locator('div.error-message')).toContainText('Invalid first name, last name, or postal code');
});

test('TC_CART_001 - Adding a product to the cart', async ({ page }) => {
  const pom = new LoginWF_20261229_071652_C9C7Page(page);
  await pom.open();

  await page.locator('input[name="productId"]').fill(testData.TC_CART_001.productId);
  await page.locator('button[type="submit"]').click();

  await expect(page.locator('table.cart-list')).toBeVisible();
});

test('TC_CART_002 - Removing a product from the cart', async ({ page }) => {
  const pom = new LoginWF_20261229_071652_C9C7Page(page);
  await pom.open();

  await page.locator('input[name="productIdToRemove"]').fill(testData.TC_CART_002.productId);
  await page.locator('button[type="submit"]').click();

  await expect(page.locator('table.cart-list')).not.toBeVisible();
});
