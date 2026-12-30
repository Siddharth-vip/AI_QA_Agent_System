# QA Run — https://www.saucedemo.com — Manual Test Cases

## Requirement & Input Summary

- **Testing Mode**: both
- **Summary**: QA Requirements Analysis

## Modules Identified

- Login
- Checkout
- Inventory

## Test Cases

| Test Case ID | Module | Test Scenario | Test Case Description | Preconditions | Test Steps | Test Data | Expected Result | Priority | Test Type | Source |
|---|---|---|---|---|---|---|---|---|---|---|
| TC_LOGIN_001 | Login | Valid login credentials | The test case verifies that a registered user can sign in with valid username and password. The test case will attempt to log in with a valid username and password, and verify that the application displays the inventory page. | The user is registered and has valid login credentials. | 1. Enter valid username and password<br>2. Click the login button<br>3. Verify that the inventory page is displayed | Valid username, Valid password | The inventory page is displayed | High | Positive, Functional | Both |
| TC_LOGIN_002 | Login | Invalid login credentials | The test case verifies that the application displays an error message when the user submits invalid login credentials. The test case will attempt to log in with invalid username and password, and verify that the application displays an error message. | The user is registered and has invalid login credentials. | 1. Enter invalid username and password<br>2. Click the login button<br>3. Verify that an error message is displayed | Invalid username, Invalid password | An error message is displayed | High | Negative, Validation | Both |
| TC_LOGIN_003 | Login | Boundary Value: Valid login credentials with special characters | The test case verifies that the application allows valid login credentials with special characters. The test case will attempt to log in with a valid username and password containing special characters, and verify that the application displays the inventory page. | The user is registered and has valid login credentials. | 1. Enter valid username with special characters<br>2. Enter valid password<br>3. Click the login button<br>4. Verify that the inventory page is displayed | Valid username with special characters, Valid password | The inventory page is displayed | Medium | Boundary Value | Both |
| TC_LOGIN_004 | Login | Boundary Value: Invalid login credentials with special characters | The test case verifies that the application displays an error message when the user submits invalid login credentials with special characters. The test case will attempt to log in with invalid username and password containing special characters, and verify that the application displays an error message. | The user is registered and has invalid login credentials. | 1. Enter invalid username with special characters<br>2. Enter invalid password<br>3. Click the login button<br>4. Verify that an error message is displayed | Invalid username with special characters, Invalid password | An error message is displayed | Medium | Boundary Value | Both |
| TC_CHECKOUT_001 | Checkout | Valid checkout information | The test case verifies that the application validates required checkout information. The test case will attempt to complete the checkout process with valid first name, last name, and postal code, and verify that the application displays the selected products, subtotal, tax, and total. | The user is registered and has valid login credentials. | 1. Enter valid first name<br>2. Enter valid last name<br>3. Enter valid postal code<br>4. Click the checkout button<br>5. Verify that the selected products, subtotal, tax, and total are displayed | Valid first name, Valid last name, Valid postal code | The selected products, subtotal, tax, and total are displayed | High | Positive, Functional | Both |
| TC_CHECKOUT_002 | Checkout | Invalid checkout information | The test case verifies that the application displays an error message when the user submits invalid checkout information. The test case will attempt to complete the checkout process with invalid first name, last name, and postal code, and verify that the application displays an error message. | The user is registered and has valid login credentials. | 1. Enter invalid first name<br>2. Enter invalid last name<br>3. Enter invalid postal code<br>4. Click the checkout button<br>5. Verify that an error message is displayed | Invalid first name, Invalid last name, Invalid postal code | An error message is displayed | High | Negative, Validation | Both |
| TC Cart_001 | Cart | Adding a product to the cart | The test case verifies that the user can add a product to the cart. The test case will attempt to add a product to the cart, and verify that the product is displayed in the cart. | The user is registered and has valid login credentials. | 1. Select a product<br>2. Click the add to cart button<br>3. Verify that the product is displayed in the cart | Product ID | The product is displayed in the cart | Medium | Positive, Functional | Both |
| TC Cart_002 | Cart | Removing a product from the cart | The test case verifies that the user can remove a product from the cart. The test case will attempt to remove a product from the cart, and verify that the product is no longer displayed in the cart. | The user is registered and has valid login credentials. | 1. Select a product<br>2. Click the remove from cart button<br>3. Verify that the product is no longer displayed in the cart | Product ID | The product is no longer displayed in the cart | Medium | Positive, Functional | Both |

## Test Coverage Totals

- Total test cases: **8**
- Positive test cases: **4**
- Negative test cases: **2**
- Boundary test cases: **2**

## Missing or Ambiguous Requirements

| Gap ID | Description | Impact |
|---|---|---|
| GAP_001 | No test notes provided for the 'Inventory' module | The 'Inventory' module is not thoroughly tested |
