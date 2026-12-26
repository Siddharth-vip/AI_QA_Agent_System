import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./ui",
  fullyParallel: true,
  reporter: [
    ["list"],
    ["html", { outputFolder: "playwright-report", open: "never" }],
    ["json", { outputFile: "test-results/results.json" }],
  ],
  use: {
    baseURL: process.env.SAUCEDEMO_BASE_URL ?? "https://www.saucedemo.com",
    browserName: "chromium",
    trace: "retain-on-failure",
  },
});
