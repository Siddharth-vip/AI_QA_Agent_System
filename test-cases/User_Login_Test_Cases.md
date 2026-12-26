# SauceDemo - User Login Test Cases

## Requirement summary

No approved login requirement document was found in `requirements/`; the directory contains only `.gitkeep`.

The behavior below is therefore based on direct observation of `https://www.saucedemo.com/`, not on an approved business specification. The page itself exposes demo usernames and `secret_sauce` as the password for all listed users.

Observed behavior that differs from a requirement should be treated as an application finding, not an assumed requirement.

## Visible UI elements

- Page title: `Swag Labs`.
- Login form labelled `Login`.
- Username text field with placeholder `Username`.
- Password field with placeholder `Password`; password text is masked.
- Green `Login` button.
- `Accepted usernames are:` heading followed by:
  - `standard_user`
  - `locked_out_user`
  - `problem_user`
  - `performance_glitch_user`
  - `error_user`
  - `visual_user`
- `Password for all users:` heading followed by `secret_sauce`.
- Validation errors are displayed in an alert containing a red Dismiss (`X`) button.

## Observed login behavior

- Submitting with no credentials reports `Epic sadface: Username is required`.
- Username present and password empty reports `Epic sadface: Password is required`.
- Password present and username empty reports `Epic sadface: Username is required`.
- Unknown credentials report `Epic sadface: Username and password do not match any user in this service`.
- `locked_out_user` reports `Epic sadface: Sorry, this user has been locked out.`
- `standard_user`, `problem_user`, `performance_glitch_user`, `error_user`, and `visual_user` with `secret_sauce` navigate to `https://www.saucedemo.com/inventory.html`.
- Direct navigation to `/inventory.html` while logged out returns to the login page with `Epic sadface: You can only access '/inventory.html' when you are logged in.`
- Logout from the open menu returns to the login page.

## Modules identified

- Login page
- Credential input
- Validation and error handling
- Demo account authentication
- Post-login inventory navigation
- Protected-route handling
- Logout

## Test cases

| Test Case ID | Module | Test Scenario | Test Case Description | Preconditions | Test Steps | Test Data | Expected Result | Priority | Test Type | Evidence |
|---|---|---|---|---|---|---|---|---|---|---|
| TC_LOGIN_001 | Login page | Visible login controls | Verify that the login page displays the required controls and demo credential hints. | Browser is open at `https://www.saucedemo.com/`. | 1. Observe the page title.<br>2. Inspect the login form.<br>3. Verify both credential fields and the Login button.<br>4. Verify the accepted-username and password hints. | Page at the login URL | The page title is `Swag Labs`; a username field, password field, and `Login` button are visible; the demo credential hints listed in this document are visible. | High | Positive, UI | Observed |
| TC_LOGIN_002 | Credential input | Password is masked | Verify that the password field masks entered text. | Login page is open. | 1. Enter a value in Password.<br>2. Inspect the rendered field value. | Password: `secret_sauce` | The Password field uses a password input and masks the entered characters. | Medium | Positive, UI | Observed |
| TC_LOGIN_003 | Required-field validation | Both fields empty | Verify submission with no credentials. | Login page is open; username and password are empty. | 1. Leave both fields empty.<br>2. Click `Login`. | Username: empty; Password: empty | Login does not succeed and the alert text is `Epic sadface: Username is required`. | High | Negative, Validation | Observed |
| TC_LOGIN_004 | Required-field validation | Password missing | Verify submission with a username but no password. | Login page is open. | 1. Enter `standard_user`.<br>2. Leave Password empty.<br>3. Click `Login`. | Username: `standard_user`; Password: empty | Login does not succeed and the alert text is `Epic sadface: Password is required`. | High | Negative, Validation | Observed |
| TC_LOGIN_005 | Required-field validation | Username missing | Verify submission with a password but no username. | Login page is open. | 1. Leave Username empty.<br>2. Enter `secret_sauce`.<br>3. Click `Login`. | Username: empty; Password: `secret_sauce` | Login does not succeed and the alert text is `Epic sadface: Username is required`. | High | Negative, Validation | Observed |
| TC_LOGIN_006 | Successful login | Standard account using button | Verify the standard account can log in by clicking the button. | Login page is open; user is logged out. | 1. Enter `standard_user`.<br>2. Enter `secret_sauce`.<br>3. Click `Login`. | Username: `standard_user`; Password: `secret_sauce` | The browser navigates to `/inventory.html` and the Swag Labs inventory page is displayed; no login error remains. | High | Positive, Functional | Observed |
| TC_LOGIN_007 | Successful login | Standard account using Enter | Verify the standard account can submit with the Enter key. | Login page is open; user is logged out. | 1. Enter `standard_user`.<br>2. Enter `secret_sauce`.<br>3. Press Enter while focused in Password or in the form. | Username: `standard_user`; Password: `secret_sauce` | The browser navigates to `/inventory.html` and the inventory page is displayed. | High | Positive, Functional | Observed |
| TC_LOGIN_008 | Failed login | Unknown username and password | Verify rejection of unknown credentials. | Login page is open. | 1. Enter `unknown_user`.<br>2. Enter `wrong_password`.<br>3. Click `Login`. | Username: `unknown_user`; Password: `wrong_password` | Login remains on the login page and the alert text is `Epic sadface: Username and password do not match any user in this service`. | High | Negative, Functional | Observed |
| TC_LOGIN_009 | Failed login | Known username with wrong password | Verify rejection of a valid username with an incorrect password. | Login page is open. | 1. Enter `standard_user`.<br>2. Enter `wrong_password`.<br>3. Click `Login`. | Username: `standard_user`; Password: `wrong_password` | Login remains on the login page and the alert text is `Epic sadface: Username and password do not match any user in this service`. | High | Negative, Functional | Observed |
| TC_LOGIN_010 | Failed login | Unknown username with correct password | Verify that a non-existent username is rejected even when the password matches a listed demo password. | Login page is open. | 1. Enter `unknown_user`.<br>2. Enter `secret_sauce`.<br>3. Click `Login`. | Username: `unknown_user`; Password: `secret_sauce` | Login remains on the login page and the generic credential mismatch alert is displayed. | High | Negative, Functional | Observed generic mismatch message |
| TC_LOGIN_011 | Locked account | Locked-out account | Verify the behavior of the visible locked demo account. | Login page is open. | 1. Enter `locked_out_user`.<br>2. Enter `secret_sauce`.<br>3. Click `Login`. | Username: `locked_out_user`; Password: `secret_sauce` | Login remains on the login page and the alert text is `Epic sadface: Sorry, this user has been locked out.` | High | Negative, Functional | Observed |
| TC_LOGIN_012 | Demo account | Problem account | Verify the listed problem account can authenticate. | Login page is open. | 1. Enter `problem_user`.<br>2. Enter `secret_sauce`.<br>3. Click `Login`. | Username: `problem_user`; Password: `secret_sauce` | The browser navigates to `/inventory.html` and no login error is displayed. | Medium | Positive, Functional | Observed |
| TC_LOGIN_013 | Demo account | Performance glitch account | Verify the listed performance-glitch account can authenticate. | Login page is open. | 1. Enter `performance_glitch_user`.<br>2. Enter `secret_sauce`.<br>3. Click `Login`. | Username: `performance_glitch_user`; Password: `secret_sauce` | The browser navigates to `/inventory.html` and no login error is displayed. Response delay behavior is not assigned an acceptance limit because none is specified. | Medium | Positive, Functional, Performance | Observed; timing requirement unspecified |
| TC_LOGIN_014 | Demo account | Error account | Verify the listed error account can authenticate. | Login page is open. | 1. Enter `error_user`.<br>2. Enter `secret_sauce`.<br>3. Click `Login`. | Username: `error_user`; Password: `secret_sauce` | The browser navigates to `/inventory.html` and no login error is displayed. | Medium | Positive, Functional | Observed |
| TC_LOGIN_015 | Demo account | Visual account | Verify the listed visual account can authenticate. | Login page is open. | 1. Enter `visual_user`.<br>2. Enter `secret_sauce`.<br>3. Click `Login`. | Username: `visual_user`; Password: `secret_sauce` | The browser navigates to `/inventory.html` and no login error is displayed. | Medium | Positive, Functional | Observed |
| TC_LOGIN_016 | Input validation | Username is case-sensitive | Verify uppercase username text is not accepted. | Login page is open. | 1. Enter `STANDARD_USER`.<br>2. Enter `secret_sauce`.<br>3. Click `Login`. | Username: `STANDARD_USER`; Password: `secret_sauce` | Login fails and displays `Epic sadface: Username and password do not match any user in this service`. | Medium | Negative, Equivalence | Observed |
| TC_LOGIN_017 | Input validation | Password is case-sensitive | Verify uppercase password text is not accepted. | Login page is open. | 1. Enter `standard_user`.<br>2. Enter `SECRET_SAUCE`.<br>3. Click `Login`. | Username: `standard_user`; Password: `SECRET_SAUCE` | Login fails and displays `Epic sadface: Username and password do not match any user in this service`. | Medium | Negative, Equivalence | Observed |
| TC_LOGIN_018 | Input validation | Leading/trailing username spaces | Verify surrounding username spaces are not silently normalized. | Login page is open. | 1. Enter ` standard_user ` including one leading and trailing space.<br>2. Enter `secret_sauce`.<br>3. Click `Login`. | Username: ` standard_user `; Password: `secret_sauce` | Login fails and displays `Epic sadface: Username and password do not match any user in this service`. | Medium | Negative, Boundary | Observed |
| TC_LOGIN_019 | Input validation | Leading/trailing password spaces | Verify surrounding password spaces are not silently normalized. | Login page is open. | 1. Enter `standard_user`.<br>2. Enter ` secret_sauce ` including one leading and trailing space.<br>3. Click `Login`. | Username: `standard_user`; Password: ` secret_sauce ` | Login fails and displays `Epic sadface: Username and password do not match any user in this service`. | Medium | Negative, Boundary | Observed |
| TC_LOGIN_020 | Error handling | Dismiss validation alert | Verify the visible Dismiss control clears an error. | Login page is open and an error alert is displayed. | 1. Submit empty credentials.<br>2. Click the Dismiss error button in the alert. | Empty credentials | The alert is removed and the login form remains visible. The submitted field values remain as before. | Medium | Positive, UI | Observed |
| TC_LOGIN_021 | Error handling | Fields remain after failed login | Verify that failed login does not clear entered credentials unexpectedly. | Login page is open. | 1. Enter `standard_user` and `wrong_password`.<br>2. Click `Login`.<br>3. Inspect both fields. | Username: `standard_user`; Password: `wrong_password` | The login page remains displayed, the mismatch alert is visible, and the entered values remain in the fields unless browser behavior is altered by a later requirement. | Medium | Negative, UI | Observed |
| TC_LOGIN_022 | Logout | Logout from inventory menu | Verify an authenticated user can log out. | User is logged in as `standard_user` and on `/inventory.html`. | 1. Open Menu.<br>2. Click `Logout`. | Standard demo user | The browser returns to `/` and the username, password, and Login controls are visible. | High | Positive, Functional | Observed |
| TC_LOGIN_023 | Session protection | Direct inventory access while logged out | Verify the inventory route rejects an unauthenticated direct visit. | No authenticated session; browser is open. | 1. Navigate directly to `https://www.saucedemo.com/inventory.html`. | Direct URL: `/inventory.html` | The browser returns to `/`, the login form is visible, and the alert text is `Epic sadface: You can only access '/inventory.html' when you are logged in.` | High | Negative, Security, Functional | Observed |
| TC_LOGIN_024 | Session protection | Inventory access after logout | Verify the inventory route cannot be revisited using browser state after logout. | User logged in and then logged out successfully. | 1. Complete logout.<br>2. Navigate directly to `/inventory.html`. | Direct URL: `/inventory.html` | The browser remains in a logged-out state and redirects or displays the login page with the observed logged-out inventory access error. | High | Negative, Security, Functional | Observed; browser back behavior not separately assumed |

## Test coverage totals

- Total test scenarios: **24**
- Total test cases: **24**
- Positive test cases: **10** (`TC_LOGIN_001`, `002`, `006`, `007`, `012`-`015`, `020`, `022`)
- Negative test cases: **14** (`TC_LOGIN_003`-`005`, `008`-`011`, `016`-`019`, `021`, `023`, `024`)

## Missing or ambiguous requirements

| Gap ID | Missing or ambiguous requirement | Impact |
|---|---|---|
| GAP_LOGIN_001 | There is no approved login requirement document in `requirements/`. | Observed demo behavior cannot be labeled as an approved business requirement. |
| GAP_LOGIN_002 | Session duration, cookie lifetime, and concurrent-session behavior are unspecified. | Session timeout and concurrency test expectations cannot be finalized. |
| GAP_LOGIN_003 | Account lockout threshold, duration, and unlock workflow are unspecified. | The app's visible locked demo account should not be generalized to a real lockout policy. |
| GAP_LOGIN_004 | Authentication rate limiting and brute-force protections are unspecified. | Security automation limits and expected responses cannot be defined. |
| GAP_LOGIN_005 | Credential normalization rules are unspecified. | The observed case/space behavior is demo behavior, not an approved policy. |
| GAP_LOGIN_006 | Exact accessibility and keyboard acceptance criteria are unspecified. | Only observed keyboard submission is included; WCAG conformance cannot be claimed. |
| GAP_LOGIN_007 | Expected performance thresholds are unspecified. | A performance-glitch account can be used for smoke observations, but no response-time pass/fail limit exists. |
| GAP_LOGIN_008 | Expected behavior for browser back/forward after login or logout is unspecified. | Only direct navigation and observed logout behavior are documented. |
| GAP_LOGIN_009 | API endpoint and authentication contract are unspecified. | No API test cases are generated. |
| GAP_LOGIN_010 | Password reset, registration, remember-me, and MFA behavior are not visible or specified. | These workflows are not included or assumed. |
| GAP_LOGIN_011 | Supported browsers and viewport sizes are unspecified. | Cross-browser and responsive-login acceptance criteria cannot be finalized. |
| GAP_LOGIN_012 | Protected-route behavior for pages beyond `/inventory.html` is unspecified. | Only the observed `/inventory.html` redirect is documented. |

## Assumptions not made

- No lockout threshold or password policy was assumed.
- No session timeout or cookie lifetime was assumed.
- No password-reset or MFA behavior was assumed.
- No API contract was assumed.
- No exact back/forward behavior was assumed.
- The special demo accounts are documented as observed authentication accounts, not as business-approved roles.
