# Sauce Demo — Manual Test Cases

## Requirement & Input Summary

- **Testing Mode**: document
- **Summary**: Sample Requirements Specification for Demo E-commerce Application

## Modules Identified

- Login
- Inventory
- Shopping Cart
- Checkout
- Order Completion

## Test Cases

| Test Case ID | Module | Test Scenario | Test Case Description | Preconditions | Test Steps | Test Data | Expected Result | Priority | Test Type | Source |
|---|---|---|---|---|---|---|---|---|---|---|
| TC_SAUCEDEM_001 | Login | Valid login credentials | The user enters valid username and password and submits the form. The application should display the inventory page. | The user is on the login page with valid credentials. | 1. Enter valid username and password<br>2. Click the login button | Valid username, Valid password | The inventory page is displayed. | High | Positive, Functional | Requirement-based |
| TC_SAUCEDEM_002 | Login | Invalid login credentials | The user enters invalid username and password and submits the form. The application should display an error message. | The user is on the login page with invalid credentials. | 1. Enter invalid username and password<br>2. Click the login button | Invalid username, Invalid password | An error message is displayed. | High | Negative, Validation | Requirement-based |
| TC_SAUCEDEM_003 | Inventory | View product inventory | The user views the product inventory after successful login. | The user is logged in and on the inventory page. | 1. Click on a product<br>2. Verify product details | Product ID | Product details are displayed. | Medium | Functional | Requirement-based |
| TC_SAUCEDEM_004 | Shopping Cart | Add product to cart | The user adds a product to the cart. | The user is logged in and on the cart page. | 1. Click the add to cart button<br>2. Verify product added to cart | Product ID | Product is added to cart. | Medium | Functional | Requirement-based |
| TC_SAUCEDEM_005 | Shopping Cart | Remove product from cart | The user removes a product from the cart. | The user is logged in and on the cart page. | 1. Click the remove button<br>2. Verify product removed from cart | Product ID | Product is removed from cart. | Medium | Functional | Requirement-based |
| TC_SAUCEDEM_006 | Checkout | Validate required checkout information | The user validates required checkout information. | The user is logged in and on the checkout page. | 1. Enter first name, last name, and postal code<br>2. Verify validation error | First Name, Last Name, Postal Code | Validation error is displayed. | High | Validation | Requirement-based |
| TC_SAUCEDEM_007 | Checkout | Complete order | The user completes an order. | The user is logged in and on the checkout page. | 1. Click the complete order button<br>2. Verify order confirmation |  | Order confirmation is displayed. | High | Functional | Requirement-based |

## Test Coverage Totals

- Total test cases: **7**
- Positive test cases: **1**
- Negative test cases: **1**
- Boundary test cases: **0**

## Missing or Ambiguous Requirements

| Gap ID | Description | Impact |
|---|---|---|
| GAP_001 | No visible validation or error message for invalid login credentials. | User may not be aware of incorrect login credentials. |
