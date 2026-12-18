import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

// demo файлыг file:// URL болгоно (зам дахь зай, кирилл үсгийг зөв кодлоно)
const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

// Аль хуудсыг шалгахаа орчны хувьсагчаар сольно:
//   DEMO=demo-v2.html npx playwright test
const DEMO = process.env.DEMO ?? 'demo-v1.html';

test(`id локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('#loginBtn').click();
});

// Ажил 3: AI-ийн санал болгосон (self-healing) локатор, prompts/ajil3.md.
// Энэ локатор v2-ийн DOM-д тусгайлсан (v1-д .auth-form алга), тиймээс хуудсыг v2 дээр тогтоов.
test('self-healing локатор (AI санал): demo-v2.html', async ({ page }) => {
  await page.goto(pageUrl('demo-v2.html'));
  await page.locator('form.auth-form button[type="submit"]').click();
});

// Ажил 3: семантик локатор нь хэрэглэгчийн хардаг утга (role + нэр)-аар хайна, v1, v2 хоёуланд ажиллана.
test(`семантик локатор: ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.getByRole('button', { name: 'Нэвтрэх' }).click();
});
