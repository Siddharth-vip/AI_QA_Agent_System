import { expect, type Locator, type Page } from '@playwright/test';

export class login_authenticationWF_20261229_063643_D0EEPage {
  readonly usernameInput: Locator;
  readonly passwordInput: Locator;
  readonly submitButton: Locator;
  readonly errorAlert: Locator;

  constructor(private readonly page: Page) {
    this.usernameInput = page.getByPlaceholder('Username');
    this.passwordInput = page.getByPlaceholder('Password');
    this.submitButton = page.getByRole('button', { name: 'Login' });
    this.errorAlert = page.locator('[data-test="error"]');
  }

  async open(): Promise<void> {
    await this.page.goto('/');
  }

  async login(username: string, password: string): Promise<void> {
    await this.usernameInput.fill(username);
    await this.passwordInput.fill(password);
    await this.submitButton.click();
  }

  async verifyLoginSuccess(): Promise<void> {
    await expect(this.page).toHaveURL('/inventory.html');
  }

  async verifyLoginFailure(): Promise<void> {
    await expect(this.errorAlert).toBeVisible();
  }

  async verifyEmptyUsernameError(): Promise<void> {
    await this.usernameInput.fill('');
    await expect(this.errorAlert).toBeVisible();
  }

  async verifyEmptyPasswordError(): Promise<void> {
    await this.passwordInput.fill('');
    await expect(this.errorAlert).toBeVisible();
  }

  async verifyLockedOutUserError(): Promise<void> {
    await this.usernameInput.fill('locked out user');
    await this.passwordInput.fill('locked out user');
    await expect(this.errorAlert).toBeVisible();
  }
}
