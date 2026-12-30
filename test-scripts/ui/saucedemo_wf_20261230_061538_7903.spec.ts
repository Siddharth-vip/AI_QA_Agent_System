import { expect, test } from '@playwright/test';
import { SauceDemoWF_20261230_061538_7903Page } from '../pages/SauceDemo_WF_20261230_061538_7903Page';
import { testData } from '../test-data/saucedemo_wf_20261230_061538_7903Data';

test('TC_SAUCEDEM_001 - Valid login credentials', async ({ page }) => {
  const pom = new SauceDemoWF_20261230_061538_7903Page(page);
  await pom.open();
  await page.fill('input[name="username"]', testData.TC_SAUCEDEM_001.username);
  await page.fill('input[name="password"]', testData.TC_SAUCEDEM_001.password);
  await page.click('button[type="submit"]');
  await expect(page).toHaveURL('/inventory');
});

test('TC_SAUCEDEM_002 - Invalid login credentials', async ({ page }) => {
  const pom = new SauceDemoWF_20261230_061538_7903Page(page);
  await pom.open();
  await page.fill('input[name="username"]', testData.TC_SAUCEDEM_002.username);
  await page.fill('input[name="password"]', testData.TC_SAUCEDEM_002.password);
  await page.click('button[type="submit"]');
  await expect(pom.errorAlert).toBeVisible();
});

test('TC_SAUCEDEM_003 - View product inventory', async ({ page }) => {
  const pom = new SauceDemoWF_20261230_061538_7903Page(page);
  await pom.open();
  await page.click('a[href="/inventory"]');
  await expect(pom.inventoryPage).toBeVisible();
});

test('TC_SAUCEDEM_004 - Add product to cart', async ({ page }) => {
  const pom = new SauceDemoWF_20261230_061538_7903Page(page);
  await pom.open();
  await page.click('a[href="/inventory"]');
  await page.click('button[name="add-to-cart"]');
  await expect(pom.cart).toBeVisible();
});

test('TC_SAUCEDEM_005 - Remove product from cart', async ({ page }) => {
  const pom = new SauceDemoWF_20261230_061538_7903Page(page);
  await pom.open();
  await page.click('a[href="/inventory"]');
  await page.click('button[name="add-to-cart"]');
  await page.click('button[name="remove-from-cart"]');
  await expect(pom.cart).not.toBeVisible();
});

test('TC_SAUCEDEM_006 - Validate required checkout information', async ({ page }) => {
  const pom = new SauceDemoWF_20261230_061538_7903Page(page);
  await pom.open();
  await page.click('a[href="/cart"]');
  await page.fill('input[name="firstName"]', testData.TC_SAUCEDEM_006.username);
  await page.fill('input[name="lastName"]', testData.TC_SAUCEDEM_006.username);
  await page.fill('input[name="postalCode"]', testData.TC_SAUCEDEM_006.username);
  await page.click('button[name="continue"]');
  await expect(pom.checkoutForm).toBeVisible();
});

test('TC_SAUCEDEM_007 - Complete order', async ({ page }) => {
  const pom = new SauceDemoWF_20261230_061538_7903Page(page);
  await pom.open();
  await page.click('a[href="/cart"]');
  await page.fill('input[name="firstName"]', testData.TC_SAUCEDEM_007.username);
  await page.fill('input[name="lastName"]', testData.TC_SAUCEDEM_007.username);
  await page.fill('input[name="postalCode"]', testData.TC_SAUCEDEM_007.username);
  await page.click('button[name="continue"]');
  await page.click('button[name="checkout"]');
  await expect(pom.completeOrderButton).toBeVisible();
  await page.click('button[name="checkout"]');
  await expect(pom.orderConfirmation).toBeVisible();
});
