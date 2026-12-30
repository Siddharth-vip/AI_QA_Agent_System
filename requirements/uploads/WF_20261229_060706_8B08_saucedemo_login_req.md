# SauceDemo Login Module Requirements
1. Users can access the login page at the application root URL.
2. Login form provides Username input, Password input (masked), and Login button.
3. Valid user `standard_user` with password `secret_sauce` logs in and navigates to `/inventory.html`.
4. Locked user `locked_out_user` with password `secret_sauce` is rejected with an error message stating the user is locked out.
5. Submitting empty username or empty password displays a validation error and stays on the login page.
6. Invalid credentials display a mismatch error message and prevent access to `/inventory.html`.
