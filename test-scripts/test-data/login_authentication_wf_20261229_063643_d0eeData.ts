export const testData = {
  TC_LOGIN_AU_001: {
    scenario: "Accessing the login page at the application root URL",
    test_data: "Application root URL",
    expected_result: "The login page is displayed at the application root URL.",
    test_type: "Positive, Functional"
  },
  TC_LOGIN_AU_002: {
    scenario: "Valid login credentials",
    test_data: "Valid username, Valid password",
    expected_result: "The user is logged in and navigated to /inventory.html.",
    test_type: "Positive, Functional"
  },
  TC_LOGIN_AU_003: {
    scenario: "Invalid login credentials",
    test_data: "Invalid username, Invalid password",
    expected_result: "A mismatch error message is displayed.",
    test_type: "Negative, Validation"
  },
  TC_LOGIN_AU_004: {
    scenario: "Empty username",
    test_data: "Empty username",
    expected_result: "A validation error is displayed.",
    test_type: "Boundary Value, Validation"
  },
  TC_LOGIN_AU_005: {
    scenario: "Empty password",
    test_data: "Empty password",
    expected_result: "A validation error is displayed.",
    test_type: "Boundary Value, Validation"
  },
  TC_LOGIN_AU_006: {
    scenario: "Locked out user",
    test_data: "Locked out user's username, Locked out user's password",
    expected_result: "An error message is displayed stating the user is locked out.",
    test_type: "Negative, Functional"
  }
} as const;
