# SauceDemo full shopping journey - fresh run — Manual Test Cases

## Requirement & Input Summary

- **Testing Mode**: both
- **Summary**: SauceDemo QA Requirements

## Modules Identified

- Login
- Inventory
- Cart
- Checkout
- Order Confirmation

## Test Cases

| Test Case ID | Module | Test Scenario | Test Case Description | Preconditions | Test Steps | Test Data | Expected Result | Priority | Test Type | Source |
|---|---|---|---|---|---|---|---|---|---|---|
| TC_LOGIN_001 | Login | Valid login credentials | Test that a user can log in successfully with valid credentials. | The user is on the login page with valid credentials. | 1. Enter valid username and password.<br>2. Click the login button. | Valid username, valid password | The user is redirected to the product inventory. | High | Positive, Functional | Both |
| TC_LOGIN_002 | Login | Invalid login credentials | Test that a user is rejected with an error when logging in with invalid credentials. | The user is on the login page with invalid credentials. | 1. Enter invalid username and password.<br>2. Click the login button. | Invalid username, invalid password | An error message is displayed on the login page. | High | Negative, Validation | Both |
| TC_LOGIN_003 | Login | Empty username or password | Test that a user is rejected with an error when logging in with empty username or password. | The user is on the login page with empty username or password. | 1. Enter empty username and password.<br>2. Click the login button. | Empty username, empty password | An error message is displayed on the login page. | Medium | Negative, Validation | Both |
| TC_LOGIN_004 | Login | Boundary value: valid username with empty password | Test that a user is rejected with an error when logging in with a valid username and empty password. | The user is on the login page with a valid username and empty password. | 1. Enter valid username and empty password.<br>2. Click the login button. | Valid username, empty password | An error message is displayed on the login page. | Medium | Boundary Value, Validation | Both |
| TC_LOGIN_005 | Login | Product inventory display | Test that the product inventory is displayed correctly after a successful login. | The user is on the product inventory page after a successful login. | 1. Verify the product inventory is displayed correctly. | None | The product inventory is displayed correctly. | Medium | Functional | Both |
| TC_LOGIN_006 | Login | Cart contents display | Test that the cart contents are displayed correctly after a successful login. | The user is on the cart page after a successful login. | 1. Verify the cart contents are displayed correctly. | None | The cart contents are displayed correctly. | Medium | Functional | Both |

## Test Coverage Totals

- Total test cases: **6**
- Positive test cases: **1**
- Negative test cases: **2**
- Boundary test cases: **1**

## Missing or Ambiguous Requirements

| Gap ID | Description | Impact |
|---|---|---|
| GAP_001 | The application does not display the product name, description, price, and image when opening a product's details. | This requirement is not met, and the application only displays the product name. |
