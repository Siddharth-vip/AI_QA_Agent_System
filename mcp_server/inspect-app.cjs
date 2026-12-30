const fs = require("node:fs");
const path = require("node:path");
const { createRequire } = require("node:module");

const projectRoot = path.resolve(__dirname, "..");
const testScriptsRequire = createRequire(
  path.join(projectRoot, "test-scripts", "package.json"),
);
const { chromium } = testScriptsRequire("playwright");

async function main() {
  const targetUrl = process.argv[2];
  const screenshotPath = process.argv[3] || "";

  if (!targetUrl) {
    console.error(JSON.stringify({ ok: false, error: "Target URL is required." }));
    process.exit(1);
  }

  let browser;
  try {
    browser = await chromium.launch({ headless: true });
    const context = await browser.newContext({ viewport: { width: 1280, height: 800 } });
    const page = await context.newPage();

    const consoleErrors = [];
    const pageErrors = [];
    page.on("console", (msg) => {
      if (msg.type() === "error") {
        consoleErrors.push(msg.text());
      }
    });
    page.on("pageerror", (err) => {
      pageErrors.push(String(err));
    });

    const response = await page.goto(targetUrl, {
      waitUntil: "domcontentloaded",
      timeout: 30000,
    });
    await page.waitForLoadState("networkidle", { timeout: 5000 }).catch(() => {});

    const domSnapshot = await page.evaluate(() => {
      const clean = (s) => (s || "").replace(/\s+/g, " ").trim();
      const getLabelFor = (el) => {
        if (el.id) {
          const explicit = document.querySelector(`label[for="${CSS.escape(el.id)}"]`);
          if (explicit) return clean(explicit.textContent);
        }
        const parentLabel = el.closest("label");
        return parentLabel ? clean(parentLabel.textContent) : "";
      };

      const headings = Array.from(document.querySelectorAll("h1, h2, h3"))
        .map((el) => ({ tag: el.tagName.toLowerCase(), text: clean(el.textContent) }))
        .filter((h) => h.text)
        .slice(0, 25);

      const forms = Array.from(document.querySelectorAll("form"))
        .map((f) => ({
          id: f.id || null,
          name: f.getAttribute("name") || null,
          action: f.getAttribute("action") || null,
          method: (f.getAttribute("method") || "get").toLowerCase(),
        }))
        .slice(0, 15);

      const inputs = Array.from(document.querySelectorAll("input, textarea"))
        .map((el) => ({
          tag: el.tagName.toLowerCase(),
          type: el.getAttribute("type") || (el.tagName.toLowerCase() === "textarea" ? "textarea" : "text"),
          name: el.getAttribute("name") || null,
          id: el.id || null,
          placeholder: el.getAttribute("placeholder") || null,
          ariaLabel: el.getAttribute("aria-label") || null,
          labelText: getLabelFor(el) || null,
          dataTest: el.getAttribute("data-test") || null,
          dataTestId: el.getAttribute("data-testid") || null,
          required: el.hasAttribute("required"),
          disabled: el.hasAttribute("disabled"),
        }))
        .slice(0, 50);

      const selects = Array.from(document.querySelectorAll("select"))
        .map((el) => ({
          name: el.getAttribute("name") || null,
          id: el.id || null,
          ariaLabel: el.getAttribute("aria-label") || null,
          dataTest: el.getAttribute("data-test") || null,
          dataTestId: el.getAttribute("data-testid") || null,
          options: Array.from(el.options)
            .map((opt) => ({ value: opt.value, text: clean(opt.textContent) }))
            .slice(0, 20),
        }))
        .slice(0, 15);

      const buttons = Array.from(
        document.querySelectorAll('button, input[type="submit"], input[type="button"], [role="button"]'),
      )
        .map((el) => ({
          tag: el.tagName.toLowerCase(),
          type: el.getAttribute("type") || null,
          text: clean(el.textContent || el.getAttribute("value") || ""),
          id: el.id || null,
          name: el.getAttribute("name") || null,
          ariaLabel: el.getAttribute("aria-label") || null,
          dataTest: el.getAttribute("data-test") || null,
          dataTestId: el.getAttribute("data-testid") || null,
          disabled: el.hasAttribute("disabled"),
        }))
        .slice(0, 40);

      const links = Array.from(document.querySelectorAll("a[href]"))
        .map((el) => ({
          text: clean(el.textContent),
          href: el.getAttribute("href"),
          ariaLabel: el.getAttribute("aria-label") || null,
        }))
        .filter((l) => l.href)
        .slice(0, 40);

      const alerts = Array.from(document.querySelectorAll('[role="alert"], .error, .alert, [data-test="error"]'))
        .map((el) => clean(el.textContent))
        .filter(Boolean)
        .slice(0, 10);
      const alertElements = Array.from(
        document.querySelectorAll('[role="alert"], .error, .alert, [data-test="error"]'),
      )
        .map((el) => ({
          text: clean(el.textContent),
          role: el.getAttribute("role") || null,
          id: el.id || null,
          dataTest: el.getAttribute("data-test") || null,
          dataTestId: el.getAttribute("data-testid") || null,
        }))
        .filter((el) => el.text)
        .slice(0, 10);

      return {
        title: document.title || "",
        headings,
        forms,
        inputs,
        selects,
        buttons,
        links,
        alerts,
        alert_elements: alertElements,
        visible_text_excerpt: (document.body?.innerText || "").slice(0, 4000),
      };
    });

    let savedScreenshot = null;
    if (screenshotPath) {
      fs.mkdirSync(path.dirname(screenshotPath), { recursive: true });
      await page.screenshot({ path: screenshotPath, fullPage: true });
      savedScreenshot = path.relative(projectRoot, screenshotPath).replace(/\\/g, "/");
    }

    const result = {
      ok: true,
      requested_url: targetUrl,
      final_url: page.url(),
      http_status: response ? response.status() : null,
      ...domSnapshot,
      console_errors: consoleErrors.slice(0, 20),
      page_errors: pageErrors.slice(0, 20),
      screenshot_path: savedScreenshot,
    };

    console.log(JSON.stringify(result));
  } catch (err) {
    console.log(
      JSON.stringify({
        ok: false,
        requested_url: targetUrl,
        error: err && err.message ? err.message : String(err),
      }),
    );
    process.exitCode = 1;
  } finally {
    if (browser) {
      await browser.close().catch(() => {});
    }
  }
}

main();
