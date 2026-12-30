# Live verification - SauceDemo login requirements — Manual Test Cases

## Requirement & Input Summary

- **Testing Mode**: both
- **Summary**: Login Module Requirements Summary

## Modules Identified

- Login

## Test Cases

| Test Case ID | Module | Test Scenario | Test Case Description | Preconditions | Test Steps | Test Data | Expected Result | Priority | Test Type | Source |
|---|---|---|---|---|---|---|---|---|---|---|
| TC_LOGIN_001 | Login | Accessing the login page | Verify that the login page can be accessed at the application root URL. | The application is launched and the user is not logged in. | 1. Launch the application and navigate to the login page.<br>2. Verify that the login page is displayed. | Application root URL | The login page is displayed. | High | Positive, Functional | Both |
| TC_LOGIN_002 | Login | Valid login credentials | Verify that a valid user can log in with the correct credentials. | The application is launched and the user is not logged in. | 1. Enter the valid username and password.<br>2. Click the login button.<br>3. Verify that the user is logged in and navigated to /inventory.html. | standard_user, secret_sauce | The user is logged in and navigated to /inventory.html. | High | Positive, Functional | Both |
| TC_LOGIN_003 | Login | Invalid login credentials | Verify that an invalid user is rejected with an error message. | The application is launched and the user is not logged in. | 1. Enter the invalid username and password.<br>2. Click the login button.<br>3. Verify that the user is rejected with an error message. | invalid_user, secret_sauce | The user is rejected with an error message. | Medium | Negative, Validation | Both |
| TC_LOGIN_004 | Login | Empty username | Verify that an empty username displays a validation error. | The application is launched and the user is not logged in. | 1. Enter an empty username and password.<br>2. Click the login button.<br>3. Verify that a validation error is displayed. |  | A validation error is displayed. | Medium | Boundary Value, Validation | Both |
| TC_LOGIN_005 | Login | Empty password | Verify that an empty password displays a validation error. | The application is launched and the user is not logged in. | 1. Enter a valid username and an empty password.<br>2. Click the login button.<br>3. Verify that a validation error is displayed. | standard_user, | A validation error is displayed. | Medium | Boundary Value, Validation | Both |
| TC_LOGIN_006 | Login | Locked out user | Verify that a locked out user is rejected with an error message. | The application is launched and the user is not logged in. | 1. Enter the locked out user's username and password.<br>2. Click the login button.<br>3. Verify that the user is rejected with an error message. | locked_out_user, secret_sauce | The user is rejected with an error message. | Medium | Negative, Validation | Both |

## Test Coverage Totals

- Total test cases: **6**
- Positive test cases: **2**
- Negative test cases: **2**
- Boundary test cases: **2**

## Missing or Ambiguous Requirements

| Gap ID | Description | Impact |
|---|---|---|
| GAP_001 | No gap found in the provided requirements and observed UI. | No impact found as the requirements and observed UI match. |
