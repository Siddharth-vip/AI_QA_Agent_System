const sharedPassword = process.env.SAUCEDEMO_PASSWORD ?? "secret_sauce";

export const loginUsers = {
  standard: {
    username: process.env.SAUCEDEMO_STANDARD_USERNAME ?? "standard_user",
    password: sharedPassword,
  },
  lockedOut: {
    username: process.env.SAUCEDEMO_LOCKED_USERNAME ?? "locked_out_user",
    password: sharedPassword,
  },
  problem: {
    username: "problem_user",
    password: sharedPassword,
  },
  performanceGlitch: {
    username: "performance_glitch_user",
    password: sharedPassword,
  },
  error: {
    username: "error_user",
    password: sharedPassword,
  },
  visual: {
    username: "visual_user",
    password: sharedPassword,
  },
  unknown: {
    username: "unknown_user",
    password: "wrong_password",
  },
  invalidPassword: "wrong_password",
  uppercaseUsername: "STANDARD_USER",
  uppercasePassword: "SECRET_SAUCE",
  spacedUsername: " standard_user ",
  spacedPassword: " secret_sauce ",
} as const;
