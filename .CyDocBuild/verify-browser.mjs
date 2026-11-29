import assert from 'node:assert/strict';
import { readFile, mkdir, cp } from 'node:fs/promises';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { resolve, join } from 'node:path';
import { chromium } from 'playwright';
import { createLink } from 'cydoc';

const workspace = fileURLToPath(new URL('.', import.meta.url));
const root = resolve(workspace, '..');
const qa = join(workspace, '.cache/qa');
await mkdir(qa, { recursive: true });
const manifest = JSON.parse(await readFile(join(root, 'Documentation/DocData/manifest.json'), 'utf8'));
const browser = await chromium.launch({ channel: 'msedge', headless: true });
const errors = [];
const remoteRequests = [];
try {
  const context = await browser.newContext({ viewport: { width: 1440, height: 1000 } });
  await context.route(/^https?:/, async route => {
    remoteRequests.push(route.request().url());
    await route.abort();
  });
  const page = await context.newPage();
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', message => { if (message.type() === 'error') errors.push(message.text()); });
  const entry = pathToFileURL(join(root, 'Documentation/Documentation.html')).href;
  const open = async (locale, pageId, anchor, base = entry) => {
    await page.goto(createLink({ locale, pageId, ...(anchor ? { anchor } : {}) }, base));
    const expected = manifest.pages.find(p => p.id === pageId && p.locale === locale);
    await page.locator('.article-title h1').filter({ hasText: expected.title }).waitFor();
    assert.equal(await page.locator('.article-title h1').textContent(), expected.title);
    assert.equal(await page.locator('html').getAttribute('lang'), locale);
    if (anchor) await page.locator(`article [id="${anchor}"]`).waitFor();
    await page.waitForFunction(() => [...document.querySelectorAll('img')].every(img => img.complete && img.naturalWidth > 0));
  };

  for (const locale of ['en', 'fr']) {
    for (const source of manifest.pages.filter(p => p.locale === locale)) {
      await open(locale, source.id);
      for (const heading of source.headings) assert.equal(await page.locator(`article [id="${heading.id}"]`).count(), 1);
      if (['quickstart', 'performance', 'overview'].includes(source.id)) {
        if (source.id === 'overview') await page.locator('.graph-node').first().waitFor();
        await page.screenshot({ path: join(qa, `${locale}-${source.id}-desktop.png`), fullPage: true });
      }
    }
  }
  // Inline links, explicit learning path and native tree navigation.
  await open('en', 'overview');
  await page.locator('article a[href="#/en/quickstart"]').click();
  await page.locator('.article-title h1').filter({ hasText: 'Install and get started' }).waitFor();
  await page.locator('.pagination-next').click();
  await page.locator('.article-title h1').filter({ hasText: 'Inspect processes' }).waitFor();
  await page.locator('.side-nav [data-page="performance"]').click();
  await page.locator('.article-title h1').filter({ hasText: 'Read performance graphs' }).waitFor();
  // Locale switch retains a public section address.
  await open('en', 'performance', 'graphs');
  await page.locator('.locale-control select').selectOption('fr');
  await page.waitForURL(/#\/fr\/performance\/graphs$/);
  await page.locator('.article-title h1').filter({ hasText: 'Lire les graphiques' }).waitFor();
  // Header search and keyboard search use the real compiled section index.
  await page.locator('[data-header-search]').fill('mémoire');
  await page.locator('#search-results a').first().waitFor();
  await page.locator('#search-results a').first().click();
  await page.locator('article').waitFor();
  await page.keyboard.press('Control+k');
  await page.locator('#documentation-search[open]').waitFor();
  await page.keyboard.press('Escape');
  // Diagram enlargement remains inside the reader.
  await open('en', 'performance', 'measurement-sources');
  await page.getByRole('button', { name: /^Enlarge diagram:/ }).click();
  await page.locator('dialog[open] svg').waitFor();
  await page.screenshot({ path: join(qa, 'diagram-expanded.png') });
  await page.keyboard.press('Escape');
  assert.equal(await page.locator('dialog[open]').count(), 0);
  // Image module, zoom and in-window enlargement.
  await open('en', 'performance', 'getting-started');
  await page.locator('[data-cydoc-module="image"] .media-stage').waitFor();
  await page.locator('[data-cydoc-module="image"] [data-action="expand"]').focus();
  await page.keyboard.press('Enter');
  assert.equal(await page.locator('.media-expanded').count(), 1);
  await page.keyboard.press('Escape');
  assert.equal(await page.locator('.media-expanded').count(), 0);
  // Graph reading/exploration and its searchable text alternative.
  await open('en', 'overview', 'choose-a-task');
  await page.getByRole('button', { name: 'Explore graph', exact: true }).click();
  await page.keyboard.press('Escape');
  await page.getByText('Text view: nodes and connections', { exact: true }).click();
  await page.locator('[data-graph-search]').fill('GPU');
  await page.locator('.graph-node-list a').first().click();
  await page.locator('.article-title h1').filter({ hasText: 'Tutorial — explain GPU activity' }).waitFor();
  // Compact and touch-sized layouts, in both languages.
  for (const width of [760, 390]) {
    await page.setViewportSize({ width, height: 844 });
    for (const locale of ['en', 'fr']) {
      await open(locale, 'quickstart');
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 2), `${locale}: horizontal page overflow at ${width}`);
      await page.screenshot({ path: join(qa, `${locale}-quickstart-${width}.png`), fullPage: true });
      await page.locator('[data-menu]').click();
      await page.locator('.side-nav [data-page="processes"]').click();
      await page.locator('article').waitFor();
    }
  }
  // A copied folder with spaces and non-ASCII characters still opens through file://.
  const relocated = join(qa, 'copie aide é', 'Documentation');
  await cp(join(root, 'Documentation'), relocated, { recursive: true });
  await open('fr', 'hardware', 'gpu-processes', pathToFileURL(join(relocated, 'Documentation.html')).href);
  assert.deepEqual(errors, [], 'Reader console errors');
  assert.deepEqual(remoteRequests, [], 'Unexpected runtime network access');
  console.log('Verified 30 local pages, routes, language switch, search, tree, learning path, image/graph/diagram controls, compact layouts and relocated export; no runtime network requests.');
} finally {
  await browser.close();
}
