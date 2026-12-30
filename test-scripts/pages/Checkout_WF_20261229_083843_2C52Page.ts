import { expect, type Locator, type Page } from '@playwright/test';

export class CheckoutWF_20261229_083843_2C52Page {
  readonly usernameInput: Locator;
  readonly passwordInput: Locator;
  readonly submitButton: Locator;
  readonly errorAlert: Locator;
  readonly inventoryPage: Locator;
  readonly firstNameInput: Locator;
  readonly lastNameInput: Locator;
  readonly postalCodeInput: Locator;
  readonly confirmOrderButton: Locator;

  constructor(private readonly page: Page) {
    this.usernameInput = this.page.getByPlaceholder('Username');
    this.passwordInput = this.page.getByPlaceholder('Password');
    this.submitButton = this.page.getByRole('button', { name: 'Login' });
    this.errorAlert = this.page.locator('[data-test="error"]');
    this.inventoryPage = this.page.locator('[data-test="inventory"]');
    this.firstNameInput = this.page.getByPlaceholder('First name');
    this.lastNameInput = this.page.getByPlaceholder('Last name');
    this.postalCodeInput = this.page.getByPlaceholder('Postal code');
    this.confirmOrderButton = this.page.getByRole('button', { name: 'Confirm order' });
  }

  async open(): Promise<void> {
    await this.page.goto('/');
  }

  async login(username: string, password: string): Promise<void> {
    await this.usernameInput.fill(username);
    await this.passwordInput.fill(password);
    await this.submitButton.click();
  }

  async verifyInventoryPage(): Promise<void> {
    await expect(this.inventoryPage).toBeVisible();
  }

  async fillFirstName(firstName: string): Promise<void> {
    await this.firstNameInput.fill(firstName);
  }

  async fillLastName(lastName: string): Promise<void> {
    await this.lastNameInput.fill(lastName);
  }

  async fillPostalCode(postalCode: string): Promise<void> {
    await this.postalCodeInput.fill(postalCode);
  }

  async confirmOrder(): Promise<void> {
    await this.confirmOrderButton.click();
  }

  async verifyErrorAlert(): Promise<void> {
    await expect(this.errorAlert).toBeVisible();
  }

  async verifyNoErrorAlert(): Promise<void> {
    await expect(this.errorAlert).not.toBeVisible();
  }
}
