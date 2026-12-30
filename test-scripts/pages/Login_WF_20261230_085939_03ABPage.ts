import { expect, type Locator, type Page } from '@playwright/test';

export class LoginWF_20261230_085939_03ABPage {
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
    await this.page.goto('https://www.saucedemo.com/');
  }

  async login(username: string, password: string): Promise<void> {
    await this.usernameInput.fill(username);
    await this.passwordInput.fill(password);
    await this.submitButton.click();
  }

  async verifyLoginSuccess(): Promise<void> {
    const finalUrl = await this.page.url();
    expect(finalUrl).toBe('https://www.saucedemo.com/');
  }

  async verifyErrorAlert(): Promise<void> {
    const errorAlert = await this.errorAlert.first();
    expect(errorAlert).toBeVisible();
  }

  async verifyCartContents(): Promise<void> {
    const cartContents = await this.page.locator('div.cart-subtotal');
    expect(cartContents).toBeVisible();
  }
}
