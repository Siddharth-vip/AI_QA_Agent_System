import { test, expect } from '@playwright/test';
import { login_authenticationWF_20261229_063643_D0EEPage } from '../pages/login_authentication_WF_20261229_063643_D0EEPage';
import { testData } from '../test-data/login_authentication_wf_20261229_063643_d0eeData';

test('TC_LOGIN_AU_001 - Accessing the login page at the application root URL', async ({ page }) => {
  const pom = new login_authenticationWF_20261229_063643_D0EEPage(page);
  await pom.open();
  await expect(page).toHaveURL('/');
});

test('TC_LOGIN_AU_002 - Valid login credentials', async ({ page }) => {
  const pom = new login_authenticationWF_20261229_063643_D0EEPage(page);
  await pom.open();
  await pom.login(testData.TC_LOGIN_AU_002.test_data, testData.TC_LOGIN_AU_002.test_data);
  await expect(page).toHaveURL('/inventory.html');
});

test('TC_LOGIN_AU_003 - Invalid login credentials', async ({ page }) => {
  const pom = new login_authenticationWF_20261229_063643_D0EEPage(page);
  await pom.open();
  await pom.login(testData.TC_LOGIN_AU_003.test_data, testData.TC_LOGIN_AU_003.test_data);
  await expect(pom.errorAlert).toBeVisible();
});

test('TC_LOGIN_AU_004 - Empty username', async ({ page }) => {
  const pom = new login_authenticationWF_20261229_063643_D0EEPage(page);
  await pom.open();
  await pom.login(testData.TC_LOGIN_AU_004.test_data, '');
  await expect(pom.errorAlert).toBeVisible();
});

test('TC_LOGIN_AU_005 - Empty password', async ({ page }) => {
  const pom = new login_authenticationWF_20261229_063643_D0EEPage(page);
  await pom.open();
  await pom.login('', testData.TC_LOGIN_AU_005.test_data);
  await expect(pom.errorAlert).toBeVisible();
});

test('TC_LOGIN_AU_006 - Locked out user', async ({ page }) => {
  const pom = new login_authenticationWF_20261229_063643_D0EEPage(page);
  await pom.open();
  await pom.login(testData.TC_LOGIN_AU_006.test_data, testData.TC_LOGIN_AU_006.test_data);
  await expect(pom.errorAlert).toBeVisible();
});
