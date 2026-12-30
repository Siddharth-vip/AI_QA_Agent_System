import { expect, test } from '@playwright/test';
import { LoginWF_20261230_051810_DB2FPage } from '../pages/Login_WF_20261230_051810_DB2FPage';
import { testData } from '../test-data/login_wf_20261230_051810_db2fData';

test('TC_LOGIN_001 - Accessing the login page', async ({ page }) => {
  const pom = new LoginWF_20261230_051810_DB2FPage(page);
  await pom.open();

  expect(page).toHaveURL('/login');
});

test('TC_LOGIN_002 - Valid login credentials', async ({ page }) => {
  const pom = new LoginWF_20261230_051810_DB2FPage(page);
  await pom.open();

  await page.type('input[name="username"]', testData.TC_LOGIN_002.username);
  await page.type('input[name="password"]', testData.TC_LOGIN_002.password);
  await page.click('button[type="submit"]');

  expect(page).toHaveURL('/inventory.html');
});

test('TC_LOGIN_003 - Invalid login credentials', async ({ page }) => {
  const pom = new LoginWF_20261230_051810_DB2FPage(page);
  await pom.open();

  await page.type('input[name="username"]', testData.TC_LOGIN_003.username);
  await page.type('input[name="password"]', testData.TC_LOGIN_003.password);
  await page.click('button[type="submit"]');

  expect(page.locator('text="Invalid username or password"')).toBeVisible();
});

test('TC_LOGIN_004 - Empty username', async ({ page }) => {
  const pom = new LoginWF_20261230_051810_DB2FPage(page);
  await pom.open();

  await page.type('input[name="username"]', '');
  await page.type('input[name="password"]', testData.TC_LOGIN_004.password);
  await page.click('button[type="submit"]');

  expect(page.locator('text="Username is required"')).toBeVisible();
});

test('TC_LOGIN_005 - Empty password', async ({ page }) => {
  const pom = new LoginWF_20261230_051810_DB2FPage(page);
  await pom.open();

  await page.type('input[name="username"]', testData.TC_LOGIN_005.username);
  await page.type('input[name="password"]', '');
  await page.click('button[type="submit"]');

  expect(page.locator('text="Password is required"')).toBeVisible();
});

test('TC_LOGIN_006 - Locked out user', async ({ page }) => {
  const pom = new LoginWF_20261230_051810_DB2FPage(page);
  await pom.open();

  await page.type('input[name="username"]', testData.TC_LOGIN_006.username);
  await page.type('input[name="password"]', testData.TC_LOGIN_006.password);
  await page.click('button[type="submit"]');

  expect(page.locator('text="Locked out"')).toBeVisible();
});
