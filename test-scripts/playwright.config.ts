import { defineConfig } from "@playwright/test";
import * as path from "node:path";

const projectRoot = path.resolve(__dirname, "..");
const testScriptsDir = __dirname;
const resultsRoot = path.join(projectRoot, "test-results");
const executionId = process.env.QA_EXECUTION_ID?.trim();

if (executionId && !/^QA_EXEC_\d{8}_\d{3,}$/.test(executionId)) {
  throw new Error(
    `Invalid QA_EXECUTION_ID "${executionId}". Use QA_EXEC_<UTC-YYYYMMDD>_<sequence>.`,
  );
}

const executionRoot = executionId
  ? path.join(resultsRoot, executionId)
  : undefined;

export default defineConfig({
  testDir: "./ui",
  outputDir: executionRoot
    ? path.join(executionRoot, "test-output")
    : path.join(testScriptsDir, "test-results"),
  fullyParallel: true,
  preserveOutput: "always",
  globalSetup: path.join(testScriptsDir, "verify-qa-execution.cjs"),
  reporter: [
    ["list"],
    [
      "html",
      {
        outputFolder: executionRoot
          ? path.join(executionRoot, "playwright-report")
          : path.join(testScriptsDir, "playwright-report"),
        open: "never",
      },
    ],
    [
      "json",
      {
        outputFile: executionRoot
          ? path.join(executionRoot, "results.json")
          : path.join(testScriptsDir, "test-results", "results.json"),
      },
    ],
  ],
  use: {
    baseURL:
      process.env.QA_TARGET_URL ??
      process.env.SAUCEDEMO_BASE_URL ??
      "https://www.saucedemo.com",
    browserName: "chromium",
    trace: "retain-on-failure",
  },
});
