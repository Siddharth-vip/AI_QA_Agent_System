from unittest.mock import AsyncMock

import pytest

from app.services.orchestrator import (
    _find_unsupported_playwright_methods,
    _generate_and_validate_scripts,
    _generated_bundle_issues,
    _is_repairable_runtime_failure,
    _repair_made_progress,
    _repair_expect_text_content_chains,
    _repair_page_locator_actions,
    _repair_page_object_page_references,
    _repair_runtime_script_bundle,
    _validation_error_fingerprint,
    _repair_wait_for_assertion_chains,
    _repair_wait_for_exist,
)


def test_wait_for_exist_is_repaired_as_a_playwright_dom_presence_wait():
    source = (
        "await this.submitButton.waitForExist();\n"
        "await this.checkoutForm.waitForExist({ timeout: 5000 });\n"
    )

    repaired = _repair_wait_for_exist(source)

    assert "waitForExist" not in repaired
    assert "this.submitButton.waitFor({ state: 'attached' })" in repaired
    assert "this.checkoutForm.waitFor({ state: 'attached', timeout: 5000 })" in repaired
    assert _find_unsupported_playwright_methods(repaired) == []


def test_unsupported_webdriverio_and_selenium_apis_are_rejected():
    source = """
import { remote } from 'webdriverio';
await this.loginButton.waitForDisplayed();
await this.username.setValue('qa-user');
await driver.findElement(By.css('#login'));
"""

    unsupported = _find_unsupported_playwright_methods(source)

    assert "waitForDisplayed" in unsupported
    assert "setValue" in unsupported
    assert "findElement" in unsupported
    assert "Selenium By locators" in unsupported
    assert "framework import webdriverio" in unsupported


def test_wait_for_assertion_chains_are_repaired_to_playwright_expect_matchers():
    source = (
        "await this.errorBanner.waitFor({ state: 'visible' }).not.toBeVisible();\n"
        "await this.submitButton.waitFor({ state: 'visible' }).toBeVisible();\n"
    )

    repaired = _repair_wait_for_assertion_chains(source)

    assert "await expect(this.errorBanner).not.toBeVisible();" in repaired
    assert "await expect(this.submitButton).toBeVisible();" in repaired
    assert "await await" not in repaired
    assert "assertion chained to Locator.waitFor()" not in _find_unsupported_playwright_methods(repaired)


def test_text_assertions_and_page_object_references_are_repaired_deterministically():
    source = (
        "expect(await this.page.locator('[data-test=\"error\"]')).textContent().toBe('Invalid');\n"
        "await page.locator('[data-test=\"inventory\"]').waitFor({ state: 'attached' });\n"
    )

    repaired = _repair_expect_text_content_chains(source)
    repaired = _repair_page_object_page_references(repaired)

    assert "await expect(this.page.locator('[data-test=\"error\"]')).toHaveText('Invalid')" in repaired
    assert "await this.page.locator('[data-test=\"inventory\"]').waitFor" in repaired


def test_page_selector_actions_use_known_pom_locators_directly():
    source = """
await page.fill(pom.usernameInput, testData.TC_001.username);
await page.click(pom.submitButton, { timeout: 5000 });
await page.type(pom.passwordInput, testData.TC_001.password);
await page.fill('#username', 'qa-user');
await page.fill(pom.unknownProperty, 'unchanged');
"""

    repaired = _repair_page_locator_actions(
        source,
        {"usernameInput", "passwordInput", "submitButton"},
    )

    assert "await pom.usernameInput.fill(testData.TC_001.username);" in repaired
    assert "await pom.submitButton.click({ timeout: 5000 });" in repaired
    assert "await pom.passwordInput.pressSequentially(testData.TC_001.password);" in repaired
    assert "await page.fill('#username', 'qa-user');" in repaired
    assert "await page.fill(pom.unknownProperty, 'unchanged');" in repaired


def test_whitespace_only_repair_is_not_counted_as_progress():
    assert not _repair_made_progress("locator.waitForExist();", "locator.waitForExist( );")
    assert _repair_made_progress(
        "locator.waitForExist();",
        "locator.waitFor({ state: 'attached' });",
    )


def _generated_bundle(selector: str, data_field: str = "username"):
    return [
        {
            "relative_path": "pages/LoginPage.ts",
            "file_role": "page_object",
            "content": (
                "import type { Locator, Page } from '@playwright/test';\n"
                "export class LoginPage {\n"
                "  readonly usernameInput: Locator;\n"
                "  constructor(private readonly page: Page) {\n"
                f"    this.usernameInput = this.page.locator('{selector}');\n"
                "  }\n"
                "  async open(): Promise<void> { await this.page.goto('/'); }\n"
                "}\n"
            ),
        },
        {
            "relative_path": "test-data/loginData.ts",
            "file_role": "test_data",
            "content": (
                "export const testData = {\n"
                "  TC_LOGIN_001: { username: 'qa-user', password: 'secret' },\n"
                "} as const;\n"
            ),
        },
        {
            "relative_path": "ui/login.spec.ts",
            "file_role": "spec",
            "content": (
                "import { test } from '@playwright/test';\n"
                "test('TC_LOGIN_001 - valid login', async ({ page }) => {\n"
                "  const pom = new LoginPage(page);\n"
                f"  await pom.usernameInput.fill(testData.TC_LOGIN_001.{data_field});\n"
                "});\n"
            ),
        },
    ]


def test_generated_bundle_accepts_exact_case_ids_and_observed_locator():
    bundle = _generated_bundle('input[name="username"]')
    issues = _generated_bundle_issues(
        bundle,
        ["TC_LOGIN_001"],
        {"inputs": [{"name": "username"}]},
    )

    assert issues == {}


def test_generated_bundle_rejects_near_miss_locator_and_test_data_field():
    bundle = _generated_bundle('input[name="username"]', data_field="user")
    issues = _generated_bundle_issues(
        bundle,
        ["TC_LOGIN_001"],
        {"inputs": [{"name": "user-name"}]},
    )

    assert any("observed DOM evidence" in message for message in issues["pages/LoginPage.ts"])
    assert any("fields absent" in message for message in issues["ui/login.spec.ts"])


def test_runtime_repair_is_limited_to_automation_locator_failures():
    assert _is_repairable_runtime_failure(
        {"test_outcomes": [{"status": "failed", "error_message": "waiting for locator('#user')"}]}
    )
    assert not _is_repairable_runtime_failure(
        {"test_outcomes": [{"status": "failed", "error_message": "Expected '/home', received '/login'"}]}
    )


def test_validation_error_fingerprint_ignores_changing_typescript_line_numbers():
    first = "ui/login.spec.ts(31,20): error TS2345: Locator is not assignable to string"
    second = "ui/login.spec.ts(42,19): error TS2345: Locator is not assignable to string"

    assert _validation_error_fingerprint(first) == _validation_error_fingerprint(second)


@pytest.mark.asyncio
async def test_generator_blocks_ui_script_creation_without_inspected_dom():
    llm = AsyncMock()
    cases = [{"tc_id": "TC_LOGIN_001", "test_data": "Valid username"}]

    scripts, manual_only = await _generate_and_validate_scripts(
        run_id="run-id",
        run_code="WF_TEST",
        application_url=None,
        extracted_context={},
        cases_list=cases,
        existing_artifacts={},
        script_agent_instructions="",
        llm=llm,
    )

    assert scripts == []
    assert manual_only == [
        {
            "tc_id": "TC_LOGIN_001",
            "reason": "No inspected application DOM is available; UI automation remains blocked until locator evidence is supplied.",
        }
    ]
    llm.generate_text.assert_not_awaited()


@pytest.mark.asyncio
async def test_runtime_repair_uses_observed_locator_and_preserves_case_assertions():
    original_pom = """import type { Locator, Page } from '@playwright/test';
export class LoginPage {
  readonly usernameInput: Locator;
  constructor(private readonly page: Page) {
    this.usernameInput = this.page.locator('input[name="username"]');
  }
  async open(): Promise<void> { await this.page.goto('/'); }
}
"""
    repaired_pom = """import type { Locator, Page } from '@playwright/test';
export class LoginPage {
  readonly usernameInput: Locator;
  constructor(private readonly page: Page) {
    this.usernameInput = this.page.getByPlaceholder('Username');
  }
  async open(): Promise<void> { await this.page.goto('/'); }
}
"""
    data_code = """export const testData = {
  TC_LOGIN_001: { username: 'standard_user', password: 'secret_sauce' },
} as const;
"""
    spec_code = """import { expect, test } from '@playwright/test';
import { LoginPage } from '../pages/LoginPage';
import { testData } from '../test-data/loginData';
test('TC_LOGIN_001 - valid login', async ({ page }) => {
  const pom = new LoginPage(page);
  await pom.open();
  await pom.usernameInput.fill(testData.TC_LOGIN_001.username);
  await expect(page).toHaveURL(/inventory/);
});
"""
    llm = AsyncMock(
        generate_text=AsyncMock(
            side_effect=[
                f"```typescript\n{repaired_pom}\n```",
                f"```typescript\n{spec_code}\n```",
            ]
        )
    )
    scripts = [
        {
            "file_path": "test-scripts/pages/LoginPage.ts",
            "file_role": "page_object",
            "content": original_pom,
        },
        {
            "file_path": "test-scripts/test-data/loginData.ts",
            "file_role": "test_data",
            "content": data_code,
        },
        {
            "file_path": "test-scripts/ui/login.spec.ts",
            "file_role": "spec",
            "content": spec_code,
        },
    ]

    repaired = await _repair_runtime_script_bundle(
        run_code="WF_TEST",
        written_scripts=scripts,
        cases_list=[
            {
                "tc_id": "TC_LOGIN_001",
                "test_data": "username: standard_user; password: secret_sauce",
                "expected_result": "Navigate to inventory.",
            }
        ],
        app_observation={"inputs": [{"placeholder": "Username"}]},
        metrics={
            "test_outcomes": [
                {
                    "tc_id": "TC_LOGIN_001",
                    "title": "valid login",
                    "status": "failed",
                    "error_message": "waiting for locator('input[name=\"username\"]')",
                }
            ]
        },
        script_agent_instructions="Use Playwright Test APIs.",
        llm=llm,
    )

    repaired_pom_result = next(item for item in repaired if item["file_role"] == "page_object")
    repaired_spec_result = next(item for item in repaired if item["file_role"] == "spec")
    assert "getByPlaceholder('Username')" in repaired_pom_result["content"]
    assert "await expect(page).toHaveURL(/inventory/)" in repaired_spec_result["content"]
    assert llm.generate_text.await_count == 2
