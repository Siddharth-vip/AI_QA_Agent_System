export const testData: Record<string, { username: string; password: string }> = {
  TC_LOGIN_001: { username: "", password: "" },
  TC_LOGIN_002: { username: "standard_user", password: "secret_sauce" },
  TC_LOGIN_003: { username: "invalid_user", password: "secret_sauce" },
  TC_LOGIN_004: { username: "", password: "" },
  TC_LOGIN_005: { username: "standard_user", password: " " },
  TC_LOGIN_006: { username: "locked_out_user", password: "secret_sauce" },
};
