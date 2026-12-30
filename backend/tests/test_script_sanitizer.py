from app.services.orchestrator import _extract_pom_interface, _sanitize_ts_files


def test_sanitizer_removes_invalid_page_import_and_fixes_private_page_access():
    pom = """import type { Locator, Page } from '@playwright/test';

export class SamplePage {
  readonly errorAlert: Locator;
  constructor(private readonly page: Page) {
    this.errorAlert = page.locator('[data-test="error"]');
  }
  async open(): Promise<void> {
    await this.page.goto('/');
  }
  async login(username: string, password: string): Promise<void> {
    await this.page.fill('#user', username);
    await this.page.fill('#pass', password);
    await expect(this.errorAlert).toBeVisible();
  }
}
"""
    spec = """import { expect, test, page } from '@playwright/test';
import { SamplePage } from '../pages/SamplePage';

test('TC_001 - example', async () => {
  const pom = new SamplePage(page);
  await pom.open();
  await expect(pom.page.locator('[data-test="cart"]')).toHaveText('1');
  await expect(pom.page).toHaveURL('/');
  await expect(pom).toHaveURL('/inventory.html');
});
"""
    clean_pom, clean_spec = _sanitize_ts_files(pom, spec)

    assert "import { expect, type Locator, type Page } from '@playwright/test';" in clean_pom
    assert "import { expect, test } from '@playwright/test';" in clean_spec
    assert ", page" not in clean_spec.splitlines()[0]
    assert "pom.page" not in clean_spec
    assert "page.locator('[data-test=\"cart\"]')" in clean_spec
    assert "expect(page).toHaveURL('/')" in clean_spec
    assert "expect(page).toHaveURL('/inventory.html')" in clean_spec
    assert "async ({ page }) =>" in clean_spec


def test_extract_pom_interface_lists_methods_and_args():
    pom = """import { expect, type Locator, type Page } from '@playwright/test';

export class SaucePage {
  readonly usernameInput: Locator;
  readonly passwordInput: Locator;

  constructor(private readonly page: Page) {
    this.usernameInput = page.getByPlaceholder('Username');
    this.passwordInput = page.getByPlaceholder('Password');
  }

  async open(): Promise<void> {
    await this.page.goto('/');
  }

  async login(username: string, password: string): Promise<void> {
    await this.usernameInput.fill(username);
    await this.passwordInput.fill(password);
  }
}
"""
    summary = _extract_pom_interface(pom)
    assert "usernameInput, passwordInput" in summary
    assert "open(): Promise<void>" in summary
    assert "login(username: string, password: string): Promise<void>" in summary
