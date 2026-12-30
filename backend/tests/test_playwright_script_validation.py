from app.services.orchestrator import (
    _find_unsupported_playwright_methods,
    _repair_made_progress,
    _repair_expect_text_content_chains,
    _repair_page_object_page_references,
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


def test_whitespace_only_repair_is_not_counted_as_progress():
    assert not _repair_made_progress("locator.waitForExist();", "locator.waitForExist( );")
    assert _repair_made_progress(
        "locator.waitForExist();",
        "locator.waitFor({ state: 'attached' });",
    )
