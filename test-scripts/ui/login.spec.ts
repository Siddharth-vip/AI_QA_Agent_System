import { expect, test } from "@playwright/test";
import { LoginPage } from "../pages/LoginPage";
import { loginUsers } from "../test-data/loginUsers";

test.describe("SauceDemo login", () => {
  let loginPage: LoginPage;

  test.beforeEach(async ({ page }) => {
    loginPage = new LoginPage(page);
    await loginPage.open();
  });

  test("TC_LOGIN_001 - visible login controls and demo credential hints", async ({ page }) => {
    await expect(page).toHaveTitle("Swag Labs");
    await expect(loginPage.usernameInput).toBeVisible();
    await expect(loginPage.passwordInput).toBeVisible();
    await expect(loginPage.loginButton).toBeVisible();

    const credentialsContainer = page.locator('[data-test="login-credentials"]');
    await expect(credentialsContainer).toContainText("Accepted usernames are:");
    await expect(credentialsContainer).toContainText("standard_user");
    await expect(credentialsContainer).toContainText("locked_out_user");
    await expect(credentialsContainer).toContainText("problem_user");
    await expect(credentialsContainer).toContainText("performance_glitch_user");
    await expect(credentialsContainer).toContainText("error_user");
    await expect(credentialsContainer).toContainText("visual_user");

    const passwordContainer = page.locator('[data-test="login-password"]');
    await expect(passwordContainer).toContainText("Password for all users:");
    await expect(passwordContainer).toContainText("secret_sauce");
  });

  test("TC_LOGIN_002 - password is masked", async () => {
    await loginPage.enterPassword(loginUsers.standard.password);

    await expect(loginPage.passwordInput).toHaveAttribute("type", "password");
  });

  test("TC_LOGIN_003 - both fields empty show username-required error", async ({ page }) => {
    await loginPage.submit();

    await expect(loginPage.errorAlert).toHaveText("Epic sadface: Username is required");
    await expect(page).toHaveURL(/\/$/);
  });

  test("TC_LOGIN_004 - empty password shows required error", async ({ page }) => {
    await loginPage.enterUsername(loginUsers.standard.username);
    await loginPage.submit();

    await expect(loginPage.errorAlert).toHaveText("Epic sadface: Password is required");
    await expect(page).toHaveURL(/\/$/);
  });

  test("TC_LOGIN_005 - empty username shows required error", async ({ page }) => {
    await loginPage.enterPassword(loginUsers.standard.password);
    await loginPage.submit();

    await expect(loginPage.errorAlert).toHaveText("Epic sadface: Username is required");
    await expect(page).toHaveURL(/\/$/);
  });

  test("TC_LOGIN_006 - standard user logs in successfully by button", async ({ page }) => {
    await loginPage.login(loginUsers.standard.username, loginUsers.standard.password);

    await expect(page).toHaveURL(/\/inventory\.html$/);
    await expect(loginPage.inventoryTitle).toBeVisible();
    await expect(loginPage.errorAlert).toHaveCount(0);
  });

  test("TC_LOGIN_007 - standard user logs in successfully with Enter", async ({ page }) => {
    await loginPage.enterUsername(loginUsers.standard.username);
    await loginPage.enterPassword(loginUsers.standard.password);
    await loginPage.submitWithEnter();

    await expect(page).toHaveURL(/\/inventory\.html$/);
    await expect(loginPage.inventoryTitle).toBeVisible();
  });

  test("TC_LOGIN_008 - unknown username and password are rejected", async ({ page }) => {
    await loginPage.login(loginUsers.unknown.username, loginUsers.unknown.password);

    await expect(loginPage.errorAlert).toHaveText(
      "Epic sadface: Username and password do not match any user in this service",
    );
    await expect(page).toHaveURL(/\/$/);
  });

  test("TC_LOGIN_009 - known username with wrong password is rejected", async ({ page }) => {
    await loginPage.login(loginUsers.standard.username, loginUsers.invalidPassword);

    await expect(loginPage.errorAlert).toHaveText(
      "Epic sadface: Username and password do not match any user in this service",
    );
    await expect(page).toHaveURL(/\/$/);
  });

  test("TC_LOGIN_010 - unknown username with correct password is rejected", async ({ page }) => {
    await loginPage.login(loginUsers.unknown.username, loginUsers.standard.password);

    await expect(loginPage.errorAlert).toHaveText(
      "Epic sadface: Username and password do not match any user in this service",
    );
    await expect(page).toHaveURL(/\/$/);
  });

  test("TC_LOGIN_011 - locked-out user is rejected", async ({ page }) => {
    await loginPage.login(loginUsers.lockedOut.username, loginUsers.lockedOut.password);

    await expect(loginPage.errorAlert).toHaveText(
      "Epic sadface: Sorry, this user has been locked out.",
    );
    await expect(page).toHaveURL(/\/$/);
  });

  test("TC_LOGIN_012 - problem account logs in successfully", async ({ page }) => {
    await loginPage.login(loginUsers.problem.username, loginUsers.problem.password);

    await expect(page).toHaveURL(/\/inventory\.html$/);
    await expect(loginPage.inventoryTitle).toBeVisible();
    await expect(loginPage.errorAlert).toHaveCount(0);
  });

  test("TC_LOGIN_013 - performance-glitch account logs in successfully", async ({ page }) => {
    await loginPage.login(
      loginUsers.performanceGlitch.username,
      loginUsers.performanceGlitch.password,
    );

    await expect(page).toHaveURL(/\/inventory\.html$/);
    await expect(loginPage.inventoryTitle).toBeVisible();
    await expect(loginPage.errorAlert).toHaveCount(0);
  });

  test("TC_LOGIN_014 - error account logs in successfully", async ({ page }) => {
    await loginPage.login(loginUsers.error.username, loginUsers.error.password);

    await expect(page).toHaveURL(/\/inventory\.html$/);
    await expect(loginPage.inventoryTitle).toBeVisible();
    await expect(loginPage.errorAlert).toHaveCount(0);
  });

  test("TC_LOGIN_015 - visual account logs in successfully", async ({ page }) => {
    await loginPage.login(loginUsers.visual.username, loginUsers.visual.password);

    await expect(page).toHaveURL(/\/inventory\.html$/);
    await expect(loginPage.inventoryTitle).toBeVisible();
    await expect(loginPage.errorAlert).toHaveCount(0);
  });

  test("TC_LOGIN_016 - uppercase username is rejected", async ({ page }) => {
    await loginPage.login(loginUsers.uppercaseUsername, loginUsers.standard.password);

    await expect(loginPage.errorAlert).toHaveText(
      "Epic sadface: Username and password do not match any user in this service",
    );
    await expect(page).toHaveURL(/\/$/);
  });

  test("TC_LOGIN_017 - uppercase password is rejected", async ({ page }) => {
    await loginPage.login(loginUsers.standard.username, loginUsers.uppercasePassword);

    await expect(loginPage.errorAlert).toHaveText(
      "Epic sadface: Username and password do not match any user in this service",
    );
    await expect(page).toHaveURL(/\/$/);
  });

  test("TC_LOGIN_018 - leading and trailing username spaces are not normalized", async ({ page }) => {
    await loginPage.login(loginUsers.spacedUsername, loginUsers.standard.password);

    await expect(loginPage.errorAlert).toHaveText(
      "Epic sadface: Username and password do not match any user in this service",
    );
    await expect(page).toHaveURL(/\/$/);
  });

  test("TC_LOGIN_019 - leading and trailing password spaces are not normalized", async ({ page }) => {
    await loginPage.login(loginUsers.standard.username, loginUsers.spacedPassword);

    await expect(loginPage.errorAlert).toHaveText(
      "Epic sadface: Username and password do not match any user in this service",
    );
    await expect(page).toHaveURL(/\/$/);
  });

  test("TC_LOGIN_020 - dismiss validation alert", async ({ page }) => {
    await loginPage.submit();

    await expect(loginPage.errorAlert).toBeVisible();
    const usernameValueBeforeDismiss = await loginPage.usernameInput.inputValue();
    const passwordValueBeforeDismiss = await loginPage.passwordInput.inputValue();

    await loginPage.dismissError();
    await expect(loginPage.errorAlert).toHaveCount(0);
    await expect(loginPage.usernameInput).toBeVisible();
    await expect(loginPage.passwordInput).toBeVisible();
    await expect(loginPage.usernameInput).toHaveValue(usernameValueBeforeDismiss);
    await expect(loginPage.passwordInput).toHaveValue(passwordValueBeforeDismiss);
    await expect(page).toHaveURL(/\/$/);
  });

  test("TC_LOGIN_021 - failed login retains entered credentials", async ({ page }) => {
    await loginPage.enterUsername(loginUsers.standard.username);
    await loginPage.enterPassword(loginUsers.invalidPassword);
    await loginPage.submit();

    await expect(loginPage.errorAlert).toHaveText(
      "Epic sadface: Username and password do not match any user in this service",
    );
    await expect(loginPage.usernameInput).toHaveValue(loginUsers.standard.username);
    await expect(loginPage.passwordInput).toHaveValue(loginUsers.invalidPassword);
    await expect(page).toHaveURL(/\/$/);
  });

  test("TC_LOGIN_022 - logout from inventory menu", async ({ page }) => {
    await loginPage.login(loginUsers.standard.username, loginUsers.standard.password);
    await expect(page).toHaveURL(/\/inventory\.html$/);

    await loginPage.logout();

    await expect(page).toHaveURL(/\/$/);
    await expect(loginPage.usernameInput).toBeVisible();
    await expect(loginPage.passwordInput).toBeVisible();
    await expect(loginPage.loginButton).toBeVisible();
  });

  test("TC_LOGIN_023 - direct inventory access while logged out is rejected", async ({ page }) => {
    await page.goto("/inventory.html");

    await expect(loginPage.errorAlert).toHaveText(
      "Epic sadface: You can only access '/inventory.html' when you are logged in.",
    );
    await expect(page).toHaveURL(/\/$/);
    await expect(loginPage.usernameInput).toBeVisible();
  });

  test("TC_LOGIN_024 - inventory access after logout remains protected", async ({ page }) => {
    await loginPage.login(loginUsers.standard.username, loginUsers.standard.password);
    await expect(page).toHaveURL(/\/inventory\.html$/);

    await loginPage.logout();
    await expect(page).toHaveURL(/\/$/);

    await page.goto("/inventory.html");
    await expect(page).toHaveURL(/\/$/);
    await expect(loginPage.errorAlert).toHaveText(
      "Epic sadface: You can only access '/inventory.html' when you are logged in.",
    );
  });
});
