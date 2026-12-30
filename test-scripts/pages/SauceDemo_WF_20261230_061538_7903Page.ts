import { expect, type Locator, type Page } from '@playwright/test';

export class SauceDemoWF_20261230_061538_7903Page {
  readonly loginButton: Locator;
  readonly usernameInput: Locator;
  readonly passwordInput: Locator;
  readonly submitButton: Locator;
  readonly errorAlert: Locator;
  readonly inventoryPage: Locator;
  readonly productDetails: Locator;
  readonly cart: Locator;
  readonly cartItems: Locator;
  readonly checkoutForm: Locator;
  readonly firstNameInput: Locator;
  readonly lastNameInput: Locator;
  readonly postalCodeInput: Locator;
  readonly completeOrderButton: Locator;
  readonly orderConfirmation: Locator;

  constructor(private readonly page: Page) {
    this.loginButton = this.page.getByRole('button', { name: 'Login' });
    this.usernameInput = this.page.getByPlaceholder('Username');
    this.passwordInput = this.page.getByPlaceholder('Password');
    this.submitButton = this.page.getByRole('button', { name: 'Login' });
    this.errorAlert = this.page.locator('[data-test="error"]');
    this.inventoryPage = this.page.locator('[data-test="inventory"]');
    this.productDetails = this.page.locator('[data-test="product-details"]');
    this.cart = this.page.locator('[data-test="cart"]');
    this.cartItems = this.page.locator('[data-test="cart-items"]');
    this.checkoutForm = this.page.locator('[data-test="checkout-form"]');
    this.firstNameInput = this.page.locator('[data-test="first-name"]');
    this.lastNameInput = this.page.locator('[data-test="last-name"]');
    this.postalCodeInput = this.page.locator('[data-test="postal-code"]');
    this.completeOrderButton = this.page.locator('[data-test="complete-order"]');
    this.orderConfirmation = this.page.locator('[data-test="order-confirmation"]');
  }

  async open(): Promise<void> {
    await this.page.goto('/');
  }

  async login(username: string, password: string): Promise<void> {
    await this.usernameInput.fill(username);
    await this.passwordInput.fill(password);
    await this.submitButton.click();
  }

  async viewProductInventory(): Promise<void> {
    await this.inventoryPage.click();
  }

  async addProductToCart(productID: string): Promise<void> {
    await this.cartItems.locator('[data-test="product-' + productID + '"]').click();
    await this.cart.click();
  }

  async removeProductFromCart(productID: string): Promise<void> {
    await this.cartItems.locator('[data-test="product-' + productID + '"]').click();
    await this.cart.click();
    await this.cart.locator('[data-test="remove-product"]').click();
  }

  async validateRequiredCheckoutInformation(): Promise<void> {
    await this.checkoutForm.locator('[data-test="first-name"]').fill('John');
    await this.checkoutForm.locator('[data-test="last-name"]').fill('Doe');
    await this.checkoutForm.locator('[data-test="postal-code"]').fill('12345');
    await this.errorAlert.waitFor({ state: 'attached' });
    await expect(this.errorAlert).toHaveText('Invalid postal code');
  }

  async completeOrder(): Promise<void> {
    await this.checkoutForm.locator('[data-test="complete-order"]').click();
    await this.orderConfirmation.click();
  }
}
