const fs = require("node:fs");
const path = require("node:path");

module.exports = async function verifyQaExecution() {
  const executionId = process.env.QA_EXECUTION_ID?.trim();
  if (!executionId || !/^QA_EXEC_\d{8}_\d{3,}$/.test(executionId)) {
    throw new Error(
      "Test execution requires a reserved QA_EXECUTION_ID. Run tests with `npm test` so the execution wrapper can allocate one.",
    );
  }

  const executionRoot = path.resolve(__dirname, "..", "test-results", executionId);
  const metadataPath = path.join(executionRoot, "execution.json");
  if (!fs.existsSync(metadataPath)) {
    throw new Error(
      `Execution metadata is missing at ${metadataPath}. Start tests through the execution wrapper.`,
    );
  }

  const metadata = JSON.parse(fs.readFileSync(metadataPath, "utf8"));
  if (
    metadata.execution_id !== executionId ||
    metadata.status !== "running"
  ) {
    throw new Error(
      `Execution metadata at ${metadataPath} does not match the active run "${executionId}".`,
    );
  }
};
