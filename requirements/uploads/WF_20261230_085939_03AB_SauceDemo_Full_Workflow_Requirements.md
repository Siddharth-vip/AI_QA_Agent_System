# SauceDemo QA Requirements

## Scope

Application under test: https://www.saucedemo.com/

This sample requirements document covers the publicly accessible SauceDemo
shopping workflow. Use only the site's published demo accounts and test data.
Do not submit real financial information or make purchases outside the site's
simulated checkout.

## Requirements

### REQ-AUTH-01 — User login and authentication

- An accepted demo user can sign in with valid credentials and reach the
  product inventory.
- Invalid credentials are rejected with a visible error; the user remains on
  the login page.
- Required login fields must be validated. Do not assume exact copy unless
  confirmed from the running application.

### REQ-PROD-01 — Product inventory and details

- An authenticated user can view the available product inventory.
- A user can open a product's details and see its name, description, price,
  and image when those details are present in the application.
- Returning from product details preserves a usable inventory view.

### REQ-CART-01 — Add and remove products

- A user can add an available product to the cart.
- The cart indicator and cart contents reflect the added item.
- A user can remove an item from the cart, and the cart contents and indicator
  reflect its removal.

### REQ-CART-02 — Cart validation

- The cart displays the selected product names, quantities, and prices.
- The user can continue shopping from the cart and return to the inventory.
- The user can proceed to checkout when the cart contains an item.
- Empty-cart checkout behavior is not specified; record the observed behavior
  rather than assuming an expected business rule.

### REQ-CHK-01 — Checkout process

- A user can begin checkout from a non-empty cart.
- Checkout requires the customer information fields presented by the
  application.
- The user can review the order summary, including item total and any displayed
  tax/total values, before placing the simulated order.
- Validation behavior for missing or invalid customer information must be
  recorded from observed application behavior.

### REQ-ORD-01 — Order completion and confirmation

- A user can complete the simulated checkout from the order summary.
- The application displays a completion/confirmation state after the order is
  placed.
- The confirmation state provides a way to return to the product inventory.

## Test-data and safety notes

- Use only a published SauceDemo demo account; obtain exact credentials from
  the application's visible demo credentials or existing approved project
  test data.
- Use synthetic customer details, such as Alex Tester, 100 Main Street,
  Testville, CA 90001.
- Keep all purchase actions within SauceDemo's simulated checkout.
- Requirements for locked users, inventory manipulation, cross-browser
  support, persistence across sessions, and backend/API behavior are outside
  this document unless explicitly added to the test cases.

## Traceability

Generated test cases must reference the applicable requirement IDs above and
identify whether expectations come from this document, live application
observations, or both. Where this document is silent, do not invent expected
behavior.
