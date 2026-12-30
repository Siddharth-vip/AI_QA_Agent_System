import { expect, type Locator, type Page } from '@playwright/test';

export class LoginWF_20261230_051810_DB2FPage {
  readonly usernameInput: Locator;
  readonly passwordInput: Locator;
  readonly submitButton: Locator;
  readonly errorAlert: Locator;

  constructor(private readonly page: Page) {
    this.usernameInput = this.page.getByPlaceholder('Username');
    this.passwordInput = this.page.getByPlaceholder('Password');
    this.submitButton = this.page.getByRole('button', { name: 'Login' });
    this.errorAlert = this.page.locator('[data-test="error"]');
  }

  async open(): Promise<void> {
    await this.page.goto('https://www.saucedemo.com');
  }

  async enterUsername(username: string): Promise<void> {
    await this.usernameInput.fill(username);
  }

  async enterPassword(password: string): Promise<void> {
    await this.passwordInput.fill(password);
  }

  async submitForm(): Promise<void> {
    await this.submitButton.click();
  }

  async verifyErrorAlert(message: string): Promise<boolean> {
    await expect(this.errorAlert).toHaveText(message);
    return true;
  }
}
