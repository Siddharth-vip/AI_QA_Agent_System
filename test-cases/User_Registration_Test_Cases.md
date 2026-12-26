# E-commerce Website - User Registration Test Cases

## Requirement summary

The available registration specification states:

- Registration requires name, email, password, and confirm password.
- All four fields are mandatory.
- Email must be valid.
- Password must contain at least 8 characters.
- Password and confirm password must match.
- An email already registered cannot be used again.
- Successful registration displays a confirmation message.

## Source and traceability

`requirements/` contains only `.gitkeep`; it does not contain a registration requirement document or interface specification. The requirements above come from the existing registration test-case summary and are not independently approved requirements.

Test expectations marked with `Clarification required` in the requirement gaps section must not be executed until the missing rule is confirmed.

## Modules identified

- Registration form
- Required-field validation
- Email validation
- Password validation
- Duplicate-email validation
- Registration confirmation

## Test cases

| Test Case ID | Module | Test Scenario | Test Case Description | Preconditions | Test Steps | Test Data | Expected Result | Priority | Test Type | Source |
|---|---|---|---|---|---|---|---|---|---|---|
| TC_REG_001 | User Registration | Successful registration | Verify registration with valid values in every required field. | Registration page is open; email is not registered. | 1. Enter a name.<br>2. Enter an unused valid email.<br>3. Enter a valid password.<br>4. Enter the same value in confirm password.<br>5. Submit the form. | Name: `Alex Doe`; Email: unused address such as `alex.doe@example.com`; Password: `ValidPass123`; Confirm password: `ValidPass123` | Registration succeeds, the account is created for the supplied details, and a confirmation message is displayed. | High | Positive, Functional | Available registration summary |
| TC_REG_002 | Required-field validation | All fields empty | Verify that submitting an empty form is rejected. | Registration page is open. | 1. Leave name, email, password, and confirm password empty.<br>2. Submit the form. | All fields empty | No account is created and validation is displayed for every mandatory field. | High | Negative, Validation | Available registration summary |
| TC_REG_003 | Required-field validation | Name empty | Verify that name is mandatory. | Registration page is open. | 1. Leave name empty.<br>2. Enter valid, unused values in the remaining fields.<br>3. Submit the form. | Name: empty; Email: unused valid address; Password: `ValidPass123`; Confirm password: `ValidPass123` | Name validation is displayed and registration does not succeed. | High | Negative, Validation | R1: all fields mandatory |
| TC_REG_004 | Required-field validation | Email empty | Verify that email is mandatory. | Registration page is open. | 1. Enter a name and matching valid passwords.<br>2. Leave email empty.<br>3. Submit the form. | Name: `Alex Doe`; Email: empty; Password: `ValidPass123`; Confirm password: `ValidPass123` | Email validation is displayed and registration does not succeed. | High | Negative, Validation | R1: all fields mandatory |
| TC_REG_005 | Required-field validation | Password empty | Verify that password is mandatory. | Registration page is open. | 1. Enter a name and unused valid email.<br>2. Leave password empty.<br>3. Enter a value in confirm password.<br>4. Submit the form. | Name: `Alex Doe`; Email: unused valid address; Password: empty; Confirm password: `ValidPass123` | Password validation is displayed and registration does not succeed. | High | Negative, Validation | R1: all fields mandatory |
| TC_REG_006 | Required-field validation | Confirm password empty | Verify that confirm password is mandatory. | Registration page is open. | 1. Enter a name, unused valid email, and valid password.<br>2. Leave confirm password empty.<br>3. Submit the form. | Name: `Alex Doe`; Email: unused valid address; Password: `ValidPass123`; Confirm password: empty | Confirm-password validation is displayed and registration does not succeed. | High | Negative, Validation | R1: all fields mandatory |
| TC_REG_007 | Email validation | Email missing domain | Verify that an email without a domain is rejected. | Registration page is open. | 1. Enter a name and matching valid passwords.<br>2. Enter `alex.example` as email.<br>3. Submit the form. | Name: `Alex Doe`; Email: `alex.example`; Password: `ValidPass123`; Confirm password: `ValidPass123` | Email format validation is displayed and registration does not succeed. | High | Negative, Validation | R2: email must be valid |
| TC_REG_008 | Email validation | Email missing at sign | Verify that an email without `@` is rejected. | Registration page is open. | 1. Enter a name and matching valid passwords.<br>2. Enter `alex.example.com` as email.<br>3. Submit the form. | Name: `Alex Doe`; Email: `alex.example.com`; Password: `ValidPass123`; Confirm password: `ValidPass123` | Email format validation is displayed and registration does not succeed. | High | Negative, Validation | R2: email must be valid |
| TC_REG_009 | Email validation | Email missing local part | Verify that an email beginning with `@` is rejected. | Registration page is open. | 1. Enter a name and matching valid passwords.<br>2. Enter `@example.com` as email.<br>3. Submit the form. | Name: `Alex Doe`; Email: `@example.com`; Password: `ValidPass123`; Confirm password: `ValidPass123` | Email format validation is displayed and registration does not succeed. | High | Negative, Validation | R2: email must be valid |
| TC_REG_010 | Email validation | Email with multiple at signs | Verify that an email containing multiple `@` characters is rejected. | Registration page is open. | 1. Enter a name and matching valid passwords.<br>2. Enter `alex@@example.com` as email.<br>3. Submit the form. | Name: `Alex Doe`; Email: `alex@@example.com`; Password: `ValidPass123`; Confirm password: `ValidPass123` | Email format validation is displayed and registration does not succeed. | High | Negative, Validation | R2: email must be valid |
| TC_REG_011 | Email validation | Standard valid email | Verify that a conventional valid email can be registered. | Registration page is open; email is not registered. | 1. Enter valid name and matching password values.<br>2. Enter `alex.doe@example.com`.<br>3. Submit the form. | Name: `Alex Doe`; Email: `alex.doe@example.com`; Password: `ValidPass123`; Confirm password: `ValidPass123` | Registration succeeds and a confirmation message is displayed. | High | Positive, Equivalence Partitioning | R2: email must be valid |
| TC_REG_012 | Password validation | Password 7 characters | Verify that a password below the minimum length is rejected. | Registration page is open; email is not registered. | 1. Enter a name and unused valid email.<br>2. Enter `Abc1234` in password and confirm password.<br>3. Submit the form. | Name: `Alex Doe`; Email: unused valid address; Password: `Abc1234`; Confirm password: `Abc1234` | Password length validation is displayed and registration does not succeed. | High | Negative, Boundary Value | R3: password at least 8 characters |
| TC_REG_013 | Password validation | Password exactly 8 characters | Verify the inclusive minimum password length. | Registration page is open; email is not registered. | 1. Enter a name and unused valid email.<br>2. Enter `Abc12345` in password and confirm password.<br>3. Submit the form. | Name: `Alex Doe`; Email: unused valid address; Password: `Abc12345`; Confirm password: `Abc12345` | Registration succeeds and a confirmation message is displayed. | High | Positive, Boundary Value | R3: password at least 8 characters |
| TC_REG_014 | Password validation | Password more than 8 characters | Verify behavior for a password above the stated minimum, pending additional complexity rules. | Registration page is open; email is not registered. | 1. Enter a name and unused valid email.<br>2. Enter `ValidPass12345` in password and confirm password.<br>3. Submit the form. | Name: `Alex Doe`; Email: unused valid address; Password: `ValidPass12345`; Confirm password: `ValidPass12345` | **Execution blocked: the 8-character minimum does not exclude additional rules; password complexity or a maximum length may apply but is unspecified.** | Medium | Boundary, Clarification | R3: password at least 8 characters |
| TC_REG_015 | Password confirmation | Passwords do not match | Verify that different password values are rejected. | Registration page is open; email is not registered. | 1. Enter a name and unused valid email.<br>2. Enter `ValidPass123` as password.<br>3. Enter `DifferentPass123` as confirm password.<br>4. Submit the form. | Name: `Alex Doe`; Email: unused valid address; Password: `ValidPass123`; Confirm password: `DifferentPass123` | Password mismatch validation is displayed and registration does not succeed. | High | Negative, Validation | R4: password fields must match |
| TC_REG_016 | Password confirmation | Password mismatch by character case | Verify that matching is exact with respect to character case. | Registration page is open; email is not registered. | 1. Enter a name and unused valid email.<br>2. Enter `ValidPass123` as password.<br>3. Enter `validpass123` as confirm password.<br>4. Submit the form. | Password: `ValidPass123`; Confirm password: `validpass123` | Password mismatch validation is displayed and registration does not succeed. | High | Negative, Boundary Value | R4: password fields must match |
| TC_REG_017 | Duplicate email | Existing email rejected | Verify that an email already registered cannot be reused. | Registration page is open; an account exists for the test email. | 1. Enter a name and the existing email.<br>2. Enter matching passwords of at least 8 characters.<br>3. Submit the form. | Name: `Another Name`; Existing Email: approved test account email; Password: `ValidPass123`; Confirm password: `ValidPass123` | Registration is rejected and the existing account is not duplicated. | High | Negative, Functional | R5: duplicate email prohibited |
| TC_REG_018 | Duplicate email | Re-registration after success | Verify that a newly created account's email cannot be registered again immediately afterward. | One registration with a unique email has succeeded. | 1. Return to the registration page.<br>2. Enter another name and the just-created email.<br>3. Enter matching passwords of at least 8 characters.<br>4. Submit the form. | Email: email created in the preceding successful registration; Password: `ValidPass123`; Confirm password: `ValidPass123` | The second registration is rejected and no duplicate account is created. | High | Negative, Functional, Regression | R5: duplicate email prohibited |
| TC_REG_019 | Name validation | Name contains only spaces | Verify the behavior for a name that contains no meaningful characters. | Registration page is open. | 1. Enter only spaces in name.<br>2. Enter unused valid email and matching valid passwords.<br>3. Submit the form. | Name: spaces only; valid email; Password: `ValidPass123`; Confirm password: `ValidPass123` | **Execution blocked: requirement does not define whether whitespace-only names are valid or must be rejected.** | Medium | Negative, Validation, Clarification | Gap: name format/length unspecified |
| TC_REG_020 | Email validation | Email contains leading or trailing spaces | Verify handling of surrounding whitespace in email. | Registration page is open. | 1. Enter a name and matching valid passwords.<br>2. Enter a valid email with leading and trailing spaces.<br>3. Submit the form. | Name: `Alex Doe`; Email: `  alex.doe@example.com  `; Password: `ValidPass123`; Confirm password: `ValidPass123` | **Execution blocked: requirement does not define trimming or whether whitespace makes the email invalid.** | Medium | Negative, Validation, Clarification | Gap: email whitespace behavior unspecified |
| TC_REG_021 | Duplicate email | Email case and surrounding-space behavior | Verify duplicate detection when email text differs only by case or spaces. | A test account already exists for a known email. | 1. Open registration.<br>2. Enter valid name and matching passwords.<br>3. Re-enter the known email using an unconfirmed case/space variation.<br>4. Submit the form. | Existing email and unconfirmed case/space variation | **Execution blocked: requirement does not define email case normalization or trimming.** | Medium | Negative, Functional, Clarification | Gap: duplicate-email normalization unspecified |
| TC_REG_022 | Password validation | Additional password complexity | Verify whether passwords require characters beyond 8-character length. | Registration page is open. | 1. Enter a name and unused valid email.<br>2. Try approved category samples only after rules are provided.<br>3. Submit the form. | Pending: e.g., letters-only, digits-only, special-character combinations | **Execution blocked: no requirement defines uppercase, lowercase, number, symbol, or prohibited-character rules.** | Medium | Negative, Boundary, Clarification | Gap: password character requirements unspecified |

## Test coverage totals

- Total test scenarios: **22**
- Total test cases: **22**
- Positive test cases: **3** (`TC_REG_001`, `TC_REG_011`, `TC_REG_013`)
- Negative test cases: **19**, including 5 clarification-blocked cases
- Executable after current requirements are read: **17**
- Clarification-blocked cases: **5** (`TC_REG_014`, `TC_REG_019` through `TC_REG_022`)

## Requirement gaps

| Gap ID | Missing or ambiguous requirement | Impact |
|---|---|---|
| GAP_REG_001 | Exact validation and confirmation message text is not specified. | Testers can verify the presence of user-visible validation/confirmation but not exact wording. |
| GAP_REG_002 | Name format, allowed characters, minimum length, maximum length, and whitespace handling are unspecified. | Name-boundary, Unicode, symbols, and leading/trailing-space cases cannot have deterministic expected results. |
| GAP_REG_003 | Email validation standard and normalizer are unspecified. | Plus-addressing, subdomains, domain rules, case sensitivity, trimming, and internationalized emails cannot be finalized. |
| GAP_REG_004 | Password complexity rules are unspecified beyond an 8-character minimum. | Uppercase, lowercase, digit, symbol, Unicode, and repeated-character requirements cannot be defined. |
| GAP_REG_005 | Maximum password length and password name restrictions are unspecified. | Boundary and security test limits cannot be set. |
| GAP_REG_006 | Duplicate-email comparison rules are unspecified. | Case sensitivity and whitespace normalization for existing accounts are unknown. |
| GAP_REG_007 | Registration page URL, field labels, submit control, UI layout, and redirect behavior are unspecified. | UI navigation and exact post-submit behavior cannot be finalized. |
| GAP_REG_008 | Verification, activation, terms acceptance, captcha, and consent requirements are unspecified. | Registration completion and account-state behavior may differ. |
| GAP_REG_009 | Account status after successful registration is unspecified. | It is unknown whether the account is active immediately or requires email verification. |
| GAP_REG_010 | Duplicate submission and repeated-click behavior is unspecified. | Behavior for network delay or repeated submit is unknown. |
| GAP_REG_011 | API endpoint, request contract, status codes, and response/error schema are unspecified. | API test cases cannot be generated safely. |
| GAP_REG_012 | Security requirements are unspecified. | No confirmed requirements exist for rate limits, lockout, CSRF, transport, enumeration protection, or password storage. |
| GAP_REG_013 | Supported browsers, devices, viewport sizes, and accessibility standards are unspecified. | UI compatibility and accessibility acceptance criteria cannot be finalized. |
| GAP_REG_014 | Confirmation email behavior is unspecified. | Delivery, retry, expiry, and confirmation-link behavior cannot be tested. |

## Missing requirement documents to obtain

- Approved functional requirement specification for User Registration.
- Registration UI specification or wireframes.
- Field validation rules for name, email, and password.
- Duplicate-account and email-normalization policy.
- Post-registration account and verification workflow.
- API contract, if registration is available through an API.
- Security and abuse-prevention policy.
- Accessibility, browser, and responsive-design requirements.
