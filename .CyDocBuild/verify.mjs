import assert from 'node:assert/strict';
import { readFile, readdir, stat } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { resolve, join } from 'node:path';
import { createDocumentation, createLink, parseLink, hasAnchor } from 'cydoc';

const workspace = fileURLToPath(new URL('.', import.meta.url));
const root = resolve(workspace, '..');
const output = join(root, 'Documentation');
const json = async path => JSON.parse(await readFile(path, 'utf8'));
const manifest = await json(join(output, 'DocData/manifest.json'));
const config = await json(join(workspace, 'cydoc.config.json'));
const docs = createDocumentation(manifest);
assert.equal(manifest.defaultLocale, 'en');
assert.deepEqual(docs.availableLocales().map(l => l.code).sort(), ['en', 'fr']);
assert.deepEqual(config.modules, ['image', 'graph']);
assert.equal(manifest.version, (await readFile(join(root, 'native/APP_VERSION'), 'utf8')).trim());
const en = docs.pages('en');
const fr = docs.pages('fr');
assert.equal(en.length, 15);
assert.deepEqual(en.map(p => p.id).sort(), fr.map(p => p.id).sort());
const mediaIds = page => [...page.html.matchAll(/data-cydoc-id="([^"]+)"/g)].map(m => m[1]).sort();
for (const page of en) {
  const translated = fr.find(p => p.id === page.id);
  for (const field of ['parent', 'previous', 'next']) assert.equal(translated[field], page[field], `${page.id}: ${field}`);
  assert.equal(translated.sourceRevision, page.revision, `${page.id}: translation revision`);
  assert.deepEqual(translated.headings.map(h => h.id), page.headings.map(h => h.id), `${page.id}: anchors`);
  assert.deepEqual(mediaIds(translated), mediaIds(page), `${page.id}: media IDs`);
  assert.notEqual(page.text, translated.text, `${page.id}: copied translation`);
  for (const p of [page, translated]) {
    assert.ok(p.description && p.text.length > 400, `${p.id}: substantive content`);
    assert.equal(p.kind, 'guide');
    assert.ok(!/DocAI|\.CyDocBuild|npm (?:ci|run)|verification history|rapport de test/.test(p.text), `${p.id}: internal content`);
    for (const asset of p.assets || []) await stat(join(output, 'DocData', asset));
    for (const match of p.html.matchAll(/href="(#[^"]+)"/g)) {
      if (!match[1].startsWith('#/')) continue;
      const route = parseLink(match[1].replaceAll('&amp;', '&'));
      const target = docs.resolve(route.pageId, route.locale)?.page;
      assert.ok(target, `${p.id}: ${match[1]}`);
      if (route.anchor) assert.ok(hasAnchor(target, route.anchor), `${p.id}: ${route.anchor}`);
    }
    // Graph links live in JSON rather than HTML anchors; validate them explicitly.
    const source = await readFile(join(workspace, 'manual', p.locale, `${p.id}.md`), 'utf8');
    for (const block of source.matchAll(/```graph\r?\n([\s\S]*?)\r?\n```/g)) {
      const graph = JSON.parse(block[1]);
      for (const node of graph.nodes) if (node.link) {
        const [id, anchor] = node.link.replace(/^doc:/, '').split('#');
        const target = docs.resolve(id, p.locale)?.page;
        assert.ok(target && (!anchor || hasAnchor(target, anchor)), `${p.id}: graph link ${node.link}`);
      }
    }
  }
}
const contract = await json(join(workspace, 'legacy-links.json'));
for (const [file, headings] of Object.entries(contract)) {
  const text = await readFile(join(root, file), 'utf8');
  for (const heading of headings) assert.ok(text.split(/\r?\n/).includes(heading), `${file}: removed heading ${heading}`);
}
for (const file of ['README.md', 'README.fr.md', 'docs/Hardware.md', 'docs/Hardware.fr.md', 'docs/CyMCPSDK.md', 'docs/CyMCPSDK.fr.md', 'docs/CyInstaller.md', 'docs/CyInstaller.fr.md']) {
  const text = await readFile(join(root, file), 'utf8');
  const links = [...text.matchAll(/Documentation\/Documentation\.html(#[^\s"<>)]*)/g)];
  assert.ok(links.length, `${file}: manual entry`);
  for (const [, hash] of links) {
    const route = parseLink(hash);
    const target = docs.resolve(route.pageId, route.locale)?.page;
    assert.ok(target && (!route.anchor || hasAnchor(target, route.anchor)), `${file}: ${hash}`);
  }
}
const entry = await readFile(join(output, 'Documentation.html'), 'utf8');
assert.ok(!/type="module"|https?:\/\/|<iframe/i.test(entry));
for (const [, resource] of entry.matchAll(/(?:src|href)="(DocData\/[^"]+)"/g)) await stat(join(output, resource));
const files = (await readdir(join(output, 'DocData'))).filter(f => /^media-.*\.js$/.test(f)).sort();
assert.deepEqual(files, ['media-graph.js', 'media-image.js']);
assert.ok((await readFile(join(output, 'DocAI.md'), 'utf8')).includes('CyWinTask maintenance guidance'));
const provenance = await json(join(workspace, 'vendor/provenance.json'));
assert.equal(createHash('sha256').update(await readFile(join(workspace, 'vendor', provenance.archive))).digest('hex'), provenance.sha256);
assert.equal(provenance.commit, '9837f815cdaa67e3206f68e15d04f4700f040dbf');
await stat(join(output, 'DocData/licenses/CyDoc.txt'));
const base = pathToFileURL(join(root, 'test help é', 'Documentation.html')).href;
const link = createLink({ locale: 'fr', pageId: 'overview', anchor: 'getting-started' }, base);
assert.ok(link.includes('test%20help%20%C3%A9'));
assert.equal(parseLink(new URL(link).hash).anchor, 'getting-started');
assert.ok(docs.search('committed', 'en', 10).some(r => r.page.id === 'performance'));
assert.ok(docs.search('températures', 'fr', 10).length);
console.log(`Verified ${en.length} pages per language, matching anchors, navigation, local assets, legacy headings and CyDoc provenance.`);
