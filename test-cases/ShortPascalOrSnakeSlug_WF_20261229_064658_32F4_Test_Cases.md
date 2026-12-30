# Sauce Demo — Manual Test Cases

## Requirement & Input Summary

- **Testing Mode**: document
- **Summary**: Sample Requirements Specification for Demo E-commerce Application

## Modules Identified

- Login
- Product Inventory
- Shopping Cart
- Checkout
- Order Completion

## Test Cases

| Test Case ID | Module | Test Scenario | Test Case Description | Preconditions | Test Steps | Test Data | Expected Result | Priority | Test Type | Source |
|---|---|---|---|---|---|---|---|---|---|---|
| TC_SHORTPAS_001 | Login | Valid login credentials | The user enters valid login credentials and clicks the login button. The application should display the inventory page. | The user is on the login page with valid credentials. | 1. Enter valid username and password<br>2. Click the login button | Valid username, Valid password | The inventory page is displayed. | High | Positive, Functional | Requirement-based |
| TC_SHORTPAS_002 | Login | Invalid login credentials | The user enters invalid login credentials and clicks the login button. The application should display an error message. | The user is on the login page with invalid credentials. | 1. Enter invalid username and password<br>2. Click the login button | Invalid username, Invalid password | An error message is displayed. | High | Negative, Validation | Requirement-based |
| TC_SHORTPAS_003 | Product Inventory | Viewing product inventory | The user views the product inventory after a successful login. The application should display the available products. | The user is logged in and on the inventory page. | 1. Click the inventory button<br>2. Verify the product list |  | The product list is displayed. | Medium | Positive, Functional | Requirement-based |
| TC_SHORTPAS_004 | Shopping Cart | Adding product to cart | The user adds a product to the cart. The application should display the added product. | The user is logged in and on the cart page. | 1. Click the add to cart button<br>2. Verify the product is added | Product ID | The product is added to the cart. | Medium | Positive, Functional | Requirement-based |
| TC_SHORTPAS_005 | Shopping Cart | Removing product from cart | The user removes a product from the cart. The application should display the updated product list. | The user is logged in and on the cart page. | 1. Click the remove button<br>2. Verify the product is removed | Product ID | The product is removed from the cart. | Medium | Positive, Functional | Requirement-based |
| TC_SHORTPAS_006 | Checkout | Validating checkout information | The user validates their checkout information. The application should display a confirmation message. | The user is logged in and on the checkout page. | 1. Enter first name, last name, and postal code<br>2. Click the continue button | First Name, Last Name, Postal Code | A confirmation message is displayed. | High | Positive, Functional | Requirement-based |
| TC_SHORTPAS_007 | Checkout | Invalid checkout information | The user enters invalid checkout information. The application should display an error message. | The user is logged in and on the checkout page. | 1. Enter invalid first name, last name, and postal code<br>2. Click the continue button | Invalid First Name, Invalid Last Name, Invalid Postal Code | An error message is displayed. | High | Negative, Validation | Requirement-based |

## Test Coverage Totals

- Total test cases: **7**
- Positive test cases: **5**
- Negative test cases: **2**
- Boundary test cases: **0**

## Missing or Ambiguous Requirements

| Gap ID | Description | Impact |
|---|---|---|
| GAP_001 | No visible validation or error message for invalid login credentials. | User may not be aware of incorrect login credentials. |
