# Sauce Demo — Manual Test Cases

## Requirement & Input Summary

- **Testing Mode**: document
- **Summary**: Sample Requirements Specification for Demo E-commerce Application

## Modules Identified

- Login
- Inventory
- Shopping Cart
- Checkout

## Test Cases

| Test Case ID | Module | Test Scenario | Test Case Description | Preconditions | Test Steps | Test Data | Expected Result | Priority | Test Type | Source |
|---|---|---|---|---|---|---|---|---|---|---|
| TC_CHECKOUT_001 | Checkout | Valid login credentials | The user logs in with valid credentials and navigates to the inventory page. | The user is registered and has valid login credentials. | 1. Enter valid username and password.<br>2. Click login button.<br>3. Verify the inventory page is displayed. | Valid username, valid password | The inventory page is displayed. | High | Positive, Functional | Requirement-based |
| TC_CHECKOUT_002 | Checkout | Invalid login credentials | The user logs in with invalid credentials and verifies the error message. | The user is registered but has invalid login credentials. | 1. Enter invalid username and password.<br>2. Click login button.<br>3. Verify the error message is displayed. | Invalid username, invalid password | An error message is displayed. | High | Negative, Validation | Requirement-based |
| TC_CHECKOUT_003 | Checkout | Boundary Value: Valid login credentials with empty fields | The user logs in with valid credentials and leaves some fields empty. | The user is registered and has valid login credentials. | 1. Enter valid username and leave password field empty.<br>2. Click login button.<br>3. Verify the inventory page is displayed. | Valid username, empty password | The inventory page is displayed. | Medium | Boundary Value | Requirement-based |
| TC_CHECKOUT_004 | Checkout | Boundary Value: Invalid login credentials with empty fields | The user logs in with invalid credentials and leaves some fields empty. | The user is registered but has invalid login credentials. | 1. Enter invalid username and leave password field empty.<br>2. Click login button.<br>3. Verify the error message is displayed. | Invalid username, empty password | An error message is displayed. | Medium | Boundary Value | Requirement-based |
| TC_CHECKOUT_005 | Checkout | Validation: Required checkout fields | The user attempts to complete the checkout without filling in required fields. | The user has valid login credentials and has added products to the cart. | 1. Leave required fields empty.<br>2. Click continue button.<br>3. Verify the error message is displayed. | Empty first name, empty last name, empty postal code | An error message is displayed. | High | Validation | Requirement-based |
| TC_CHECKOUT_006 | Checkout | Functional: Completing the order | The user completes the checkout and verifies the order confirmation. | The user has valid login credentials and has added products to the cart. | 1. Fill in required fields.<br>2. Click complete order button.<br>3. Verify the order confirmation is displayed. | Valid first name, valid last name, valid postal code | The order confirmation is displayed. | High | Functional | Requirement-based |
| TC_CHECKOUT_007 | Checkout | Edge Case: No visible validation or error message for invalid login credentials | The user logs in with invalid credentials and verifies if there is a visible validation or error message. | The user is registered but has invalid login credentials. | 1. Enter invalid username and password.<br>2. Click login button.<br>3. Verify if there is a visible validation or error message. | Invalid username, invalid password | No visible validation or error message. | Medium | Edge Case | Requirement-based |

## Test Coverage Totals

- Total test cases: **7**
- Positive test cases: **1**
- Negative test cases: **1**
- Boundary test cases: **2**

## Missing or Ambiguous Requirements

| Gap ID | Description | Impact |
|---|---|---|
| GAP_001 | No visible validation or error message for invalid login credentials | Potential security risk |
