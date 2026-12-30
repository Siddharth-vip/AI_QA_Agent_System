const { spawn } = require("node:child_process");
const fs = require("node:fs");
const path = require("node:path");

const projectRoot = path.resolve(__dirname, "..");
const resultsRoot = path.join(projectRoot, "test-results");
const executionIdPattern = /^QA_EXEC_\d{8}_\d{3,}$/;
const args = process.argv.slice(2);
const inspectionArguments = new Set([
  "--help",
  "-h",
  "--list",
  "--show-report",
  "--version",
  "show-report",
]);

if (
  args.some(
    (argument) =>
      inspectionArguments.has(argument) ||
      argument === "-c" ||
      argument === "--config" ||
      argument.startsWith("--config="),
  )
) {
  console.error(
    "Inspection commands do not create execution IDs. Run them directly with `npx playwright test` or `npx playwright show-report`.",
  );
  process.exitCode = 2;
} else {
  runExecution();
}

function reserveExecutionRoot(executionId) {
  const executionRoot = path.join(resultsRoot, executionId);
  try {
    fs.mkdirSync(executionRoot);
    return executionRoot;
  } catch (error) {
    if (error && error.code === "EEXIST") {
      return undefined;
    }
    throw error;
  }
}

function createExecutionId() {
  const suppliedId = process.env.QA_EXECUTION_ID?.trim();
  if (suppliedId) {
    if (!executionIdPattern.test(suppliedId)) {
      throw new Error(
        `Invalid QA_EXECUTION_ID "${suppliedId}". Use QA_EXEC_<UTC-YYYYMMDD>_<sequence>.`,
      );
    }
    const executionRoot = reserveExecutionRoot(suppliedId);
    if (!executionRoot) {
      throw new Error(
        `Execution ID "${suppliedId}" already exists. Choose a new ID.`,
      );
    }
    return { executionId: suppliedId, executionRoot };
  }

  const now = new Date();
  const date = [
    now.getUTCFullYear(),
    String(now.getUTCMonth() + 1).padStart(2, "0"),
    String(now.getUTCDate()).padStart(2, "0"),
  ].join("");
  const prefix = `QA_EXEC_${date}_`;
  const existingSequences = fs
    .readdirSync(resultsRoot, { withFileTypes: true })
    .filter((entry) => entry.isDirectory())
    .map((entry) => entry.name.match(new RegExp(`^${prefix}(\\d{3,})$`)))
    .filter((match) => match !== null)
    .map((match) => Number(match[1]));

  let sequence =
    existingSequences.reduce((highest, current) => Math.max(highest, current), 0) +
    1;
  while (true) {
    const executionId = `${prefix}${String(sequence).padStart(3, "0")}`;
    const executionRoot = reserveExecutionRoot(executionId);
    if (executionRoot) {
      return { executionId, executionRoot };
    }
    sequence += 1;
  }
}

function runExecution() {
  try {
    fs.mkdirSync(resultsRoot, { recursive: true });
    const { executionId, executionRoot } = createExecutionId();
    const metadataPath = path.join(executionRoot, "execution.json");
    const metadata = {
      execution_id: executionId,
      created_at: new Date().toISOString(),
      application_url:
        process.env.QA_TARGET_URL ??
        process.env.SAUCEDEMO_BASE_URL ??
        "https://www.saucedemo.com",
      test_scope: args.length > 0 ? args.join(" ") : "all tests",
      status: "running",
    };

    fs.writeFileSync(
      metadataPath,
      `${JSON.stringify(metadata, null, 2)}\n`,
      { flag: "wx" },
    );

    const playwrightCli = path.join(
      __dirname,
      "node_modules",
      "@playwright",
      "test",
      "cli.js",
    );
    const child = spawn(
      process.execPath,
      [playwrightCli, "test", ...args],
      {
        cwd: __dirname,
        env: { ...process.env, QA_EXECUTION_ID: executionId },
        stdio: "inherit",
      },
    );
    let finished = false;

    function finish(exitCode, signal, error) {
      if (finished) {
        return;
      }
      finished = true;
      const finalMetadata = {
        ...metadata,
        status: exitCode === 0 ? "completed" : "failed",
        finished_at: new Date().toISOString(),
        exit_code: exitCode,
        ...(signal ? { signal } : {}),
        ...(error ? { error: error.message } : {}),
      };
      try {
        fs.writeFileSync(metadataPath, `${JSON.stringify(finalMetadata, null, 2)}\n`);
      } catch (writeError) {
        console.error(`Unable to update ${metadataPath}:`, writeError);
        process.exitCode = 1;
        return;
      }
      if (error) {
        console.error("Unable to start Playwright:", error);
      }
      process.exitCode = exitCode ?? 1;
    }

    child.on("error", (error) => finish(1, null, error));
    child.on("close", (exitCode, signal) =>
      finish(exitCode, signal, null),
    );
  } catch (error) {
    console.error("Unable to reserve QA execution:", error);
    process.exitCode = 1;
  }
}
