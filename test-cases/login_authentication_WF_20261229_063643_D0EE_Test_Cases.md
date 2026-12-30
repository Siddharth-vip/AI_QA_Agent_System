# E2E Verification SauceDemo Login — Manual Test Cases

## Requirement & Input Summary

- **Testing Mode**: document
- **Summary**: Login authentication module requirements

## Modules Identified

- Login authentication

## Test Cases

| Test Case ID | Module | Test Scenario | Test Case Description | Preconditions | Test Steps | Test Data | Expected Result | Priority | Test Type | Source |
|---|---|---|---|---|---|---|---|---|---|---|
| TC_LOGIN_AU_001 | Login Authentication | Accessing the login page at the application root URL | Verify that users can access the login page at the application root URL. | The application is launched and the user is not logged in. | 1. Launch the application and navigate to the login page.<br>2. Verify that the login page is displayed at the application root URL. | Application root URL | The login page is displayed at the application root URL. | High | Positive, Functional | Requirement-based |
| TC_LOGIN_AU_002 | Login Authentication | Valid login credentials | Verify that a valid user can log in with the correct credentials. | The application is launched and the user has valid credentials. | 1. Enter the valid username and password.<br>2. Click the login button.<br>3. Verify that the user is logged in and navigated to /inventory.html. | Valid username, Valid password | The user is logged in and navigated to /inventory.html. | High | Positive, Functional | Requirement-based |
| TC_LOGIN_AU_003 | Login Authentication | Invalid login credentials | Verify that invalid login credentials display a mismatch error message. | The application is launched and the user has invalid credentials. | 1. Enter the invalid username and password.<br>2. Click the login button.<br>3. Verify that the user is not logged in and an error message is displayed. | Invalid username, Invalid password | A mismatch error message is displayed. | Medium | Negative, Validation | Requirement-based |
| TC_LOGIN_AU_004 | Login Authentication | Empty username | Verify that an empty username displays a validation error. | The application is launched and the user has an empty username. | 1. Enter an empty username.<br>2. Click the login button.<br>3. Verify that a validation error is displayed. | Empty username | A validation error is displayed. | Medium | Boundary Value, Validation | Requirement-based |
| TC_LOGIN_AU_005 | Login Authentication | Empty password | Verify that an empty password displays a validation error. | The application is launched and the user has an empty password. | 1. Enter an empty password.<br>2. Click the login button.<br>3. Verify that a validation error is displayed. | Empty password | A validation error is displayed. | Medium | Boundary Value, Validation | Requirement-based |
| TC_LOGIN_AU_006 | Login Authentication | Locked out user | Verify that a locked out user is rejected with an error message. | The application is launched and the user is locked out. | 1. Enter the locked out user's username and password.<br>2. Click the login button.<br>3. Verify that an error message is displayed stating the user is locked out. | Locked out user's username, Locked out user's password | An error message is displayed stating the user is locked out. | Medium | Negative, Functional | Requirement-based |

## Test Coverage Totals

- Total test cases: **6**
- Positive test cases: **2**
- Negative test cases: **2**
- Boundary test cases: **2**

## Missing or Ambiguous Requirements

| Gap ID | Description | Impact |
|---|---|---|
| GAP_001 | None | None |
