import { expect, test } from '@playwright/test';
import { LoginWF_20261230_085939_03ABPage } from '../pages/Login_WF_20261230_085939_03ABPage';
import { testData } from '../test-data/login_wf_20261230_085939_03abData';

test('TC_LOGIN_001 - Valid login credentials', async ({ page }) => {
  const pom = new LoginWF_20261230_085939_03ABPage(page);
  await pom.open();

  await pom.usernameInput.fill(testData.TC_LOGIN_001.username);
  await pom.passwordInput.fill(testData.TC_LOGIN_001.password);
  await pom.submitButton.click();

  await expect(page).toHaveURL('/product-inventory');
});

test('TC_LOGIN_002 - Invalid login credentials', async ({ page }) => {
  const pom = new LoginWF_20261230_085939_03ABPage(page);
  await pom.open();

  await pom.usernameInput.fill(testData.TC_LOGIN_002.username);
  await pom.passwordInput.fill(testData.TC_LOGIN_002.password);
  await pom.submitButton.click();

  await expect(pom.errorAlert).toBeVisible();
});

test('TC_LOGIN_003 - Empty username or password', async ({ page }) => {
  const pom = new LoginWF_20261230_085939_03ABPage(page);
  await pom.open();

  await pom.usernameInput.fill(testData.TC_LOGIN_003.username);
  await pom.passwordInput.fill(testData.TC_LOGIN_003.password);
  await pom.submitButton.click();

  await expect(pom.errorAlert).toBeVisible();
});

test('TC_LOGIN_004 - Boundary value: valid username with empty password', async ({ page }) => {
  const pom = new LoginWF_20261230_085939_03ABPage(page);
  await pom.open();

  await pom.usernameInput.fill(testData.TC_LOGIN_004.username);
  await pom.passwordInput.fill('');
  await pom.submitButton.click();

  await expect(pom.errorAlert).toBeVisible();
});

test('TC_LOGIN_005 - Product inventory display', async ({ page }) => {
  const pom = new LoginWF_20261230_085939_03ABPage(page);
  await pom.open();

  await pom.usernameInput.fill('');
  await pom.passwordInput.fill('');
  await pom.submitButton.click();

  await expect(page.locator('text="Product Inventory"')).toBeVisible();
});

test('TC_LOGIN_006 - Cart contents display', async ({ page }) => {
  const pom = new LoginWF_20261230_085939_03ABPage(page);
  await pom.open();

  await pom.usernameInput.fill('');
  await pom.passwordInput.fill('');
  await pom.submitButton.click();

  await expect(page.locator('text="Cart Contents"')).toBeVisible();
});
