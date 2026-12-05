import { readFile, writeFile, copyFile, mkdir, readdir } from 'node:fs/promises';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { resolve, join } from 'node:path';

const workspace = fileURLToPath(new URL('.', import.meta.url));
const root = resolve(workspace, '..');
const config = JSON.parse(await readFile(join(workspace, 'cydoc.config.json'), 'utf8'));
const version = (await readFile(join(root, 'native/APP_VERSION'), 'utf8')).trim();
if (config.version !== version) throw new Error('Update the manual version in cydoc.config.json to match native/APP_VERSION.');
const result = spawnSync(process.execPath, [join(workspace, 'node_modules/cydoc/tools/cli.mjs'),
  process.argv.includes('--check') ? 'check' : 'build', join(workspace, 'cydoc.config.json')],
  { cwd: workspace, stdio: 'inherit' });
if (result.error) throw result.error;
if (result.status !== 0) process.exit(result.status ?? 1);
const output = join(root, 'Documentation');
// Adapt stock metadata at generation time; retain CyDoc's classic offline bootstrap.
const entry = join(output, 'Documentation.html');
const shell = (await readFile(entry, 'utf8'))
  .replace('<html lang="fr">', '<html lang="en">')
  .replace('CyDoc — votre documentation, partout. Lecteur local et multilingue pour vos applications.',
    'CyWinTask user manual / Manuel utilisateur — English &amp; Français')
  .replace('DocData/assets/favicon.svg" type="image/svg+xml',
    'DocData/assets/cywintask-logo-transparent.png" type="image/png')
  .replace('<title>CyDoc — Documentation</title>', '<title>CyWinTask — Documentation</title>')
  .replace('Activez JavaScript pour utiliser le lecteur de documentation CyDoc.',
    'Enable JavaScript to read this manual. Activez JavaScript pour lire ce manuel.');
await writeFile(entry, shell);
// The generated assistant guide stays outside the human page/search catalog.
const generated = await readFile(join(output, 'DocAI.md'), 'utf8');
await writeFile(join(output, 'DocAI.md'), generated + '\n' + await readFile(join(workspace, 'DocAI.md'), 'utf8'));
// Textual offline resources explicitly registered by the host MCP integration.
// The reader remains CyDoc; agents can read/grep these snapshots on demand.
const published = JSON.parse(await readFile(join(output, 'DocData/manifest.json'), 'utf8'));
for (const locale of ['en', 'fr']) {
  const folder = join(workspace, 'manual', locale);
  const pages = [];
  const publicIds = new Set(published.pages.filter(p => p.locale === locale).map(p => p.id));
  for (const file of (await readdir(folder)).filter(f => f.endsWith('.md') && f !== 'DocAI.md').sort()) {
    const source = await readFile(join(folder, file), 'utf8');
    const metadata = source.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n/)?.[1] ?? '';
    const id = metadata.match(/^id: (.+)$/m)?.[1].trim();
    if (!publicIds.has(id) || /^audience: (?:internal|ai)\s*$/m.test(metadata)) continue;
    const title = source.match(/^title: (.+)$/m)?.[1] ?? file;
    pages.push(`# ${title}\n\n` + source.replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n/, ''));
  }
  await writeFile(join(output, 'DocData', `manual-${locale}.md`), pages.join('\n\n'));
}
const notices = join(output, 'DocData', 'licenses');
await mkdir(notices, { recursive: true });
await copyFile(join(workspace, 'node_modules/cydoc/LICENSE'), join(notices, 'CyDoc.txt'));
await copyFile(join(workspace, 'vendor/provenance.json'), join(notices, 'CyDoc-provenance.json'));
