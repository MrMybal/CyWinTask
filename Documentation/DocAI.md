# Documentation integration notes for coding assistants

This file is for assistants working on the application's documentation. The human manual opens through Documentation.html. Do not import this file into its content, navigation or search index.

```json
{
  "application": "CyWinTask",
  "version": "0.13.0",
  "entry": "Documentation.html",
  "manifest": "DocData/manifest.json",
  "defaultLocale": "en",
  "publishedLocales": [
    "en",
    "fr"
  ],
  "modules": [
    "image",
    "graph"
  ]
}
```

## Human reader first

Write the manual for people using the application: clear tasks, useful examples, readable media captions and accessible controls. Preserve the application's own terminology and logo. Show complete labels in tooltips when space requires truncation.

Keep documentation build instructions, AI instructions, migration inventories, audit results and verification history outside the human manual. Store assistant guidance in this DocAI.md sidecar, and keep private working records in the source repository. Mark existing internal Markdown with audience: internal or audience: ai to exclude it from an export.

## Languages

English is the source/default language; a complete French translation is mandatory. Keep the same page IDs and explicit anchors across translations. Translate prose, titles, descriptions, captions, annotations and media explanations; code and API identifiers retain their proper spelling. Do not copy original-language prose into another locale, use placeholders, or declare a partially translated manual complete.

The build fails before publishing when English or French has missing/empty pages or explicitly outdated sourceRevision values. Additional incomplete locales are withheld. This structural check cannot judge translation quality: read the translations before publishing. Do not restore a mixed-language fallback banner or expose incomplete languages in the selector.

## Files and integration

Ship Documentation.html, this DocAI.md, and the complete DocData directory together. The HTML is the reader itself; all runtime scripts, media, styles, notices, manifests and optional version exports are inside DocData. Open the HTML through file:// with no web server, runtime CDN or remote font.

Source Markdown, asset inputs, tooling and the build configuration belong in App/.CyDocBuild/. The CLI looks for .CyDocBuild/cydoc.config.json by default; its output is the sibling App/Documentation/. Edit those inputs and rebuild. Do not edit generated data.js or manifest.json by hand. Authored media and logos use logical assets/ paths; do not prepend DocData in the source content. Custom readers use context.assetUrl for display and retain logical paths for binary providers and annotation identities.

Review documentation against the application's current UI, behavior and public APIs, then correct obsolete descriptions. Organize topics and subpages as a tree. Public function APIs, signatures, includes, imports and modules may be documented; never publish raw source listings or implementation bodies. apiIndex creates API-only references; the legacy sourceIndex option does not restore source browsing. Keep source trees outside the manual's assets.

Select only useful optional modules. A gallery also needs each item's reader; only mesh requires Three.js. Keep image enlargement inside the documentation window and preserve keyboard, touch and Escape controls.

Use Documentation.html#/LOCALE/PAGE/ANCHOR for contextual help, with correctly encoded stable IDs. Preserve existing deep links or add validated aliases. Legacy index.html files may remain solely as compatibility redirects. Test the exported manual and the application's help entry on the target platform; report only checks actually performed.

## Using CyWinTask tools

CyWinTask uses CyMCPSDK 0.8.0. The distributed application enables embedded Code Mode and the on-demand documentation index by default. Discover functions with `cy_tools_search`, optionally
`view:"categories"` for function counts, or `category:"process"` with `query`.
Categories are `permissions`, `system`, `process`, and `ui` in the graphical host.
Load the exact input/output schemas with `cy_tools_describe({name})`, then invoke
`cy_tools_call({name,arguments})`. All operations remain available subject to the
original access profile, permissions, validation and process identity checks.

Use `grep:{text,ignore_case,limit,context_lines}` on `cy_tools_call` for native
literal filtering. Keep `resource.uri`; continue with `cy_resources_grep` and the
same options plus `cursor:nextCursor`. Never rerun a command to read its next page.
Results are private to the principal, retained in bounded memory for five minutes;
grep cursors expire after 60 seconds. Never replay a mutation after an error.

When enabled, `cy_tools_execute` runs an async function body inside the application.
Use `await tools.call(name,args)` to chain operations, and return only useful data.
There is no Node.js, shell, module loader, network or filesystem API in that VM.
An error/cancellation cannot undo a native operation already submitted.

When configured, `cy_tools_search({view:"documentation"})` lists documentation
links without reading them. Only `readable:true` entries are registered text
resources; use `cy_resources_read` and follow any manifest/chunk links. The CyDoc
reader link opens the complete human manual; the English/French text resources
can be read or grepped offline through MCP. No document is automatically fetched.

The standalone CLI keeps `list`, `describe` and direct `invoke`. MCP clients see
five gateway tools, or six with Code Mode. Codex app-server and API adapters accept
host tools. Other CLI/ACP adapters require their actual native MCP configuration;
configure the CyWinTask endpoint and intended access profile in that client.
Never request termination without explicit user intent. Controlled termination
requires its grant, `pid`, `created`, `confirm:true` and any host confirmation.

## CyWinTask maintenance guidance

This section is for coding assistants and maintainers, outside the human manual.

- Respect the host project's instructions and the user's scope. Inspect the existing working tree and preserve unrelated edits. Do not publish or trigger GitHub Actions without authorization.
- CyDoc is pinned to 0.2.0 at commit `9837f815cdaa67e3206f68e15d04f4700f040dbf`. Read its packaged `ai/README.md`, `UPDATE.md`, `INTEGRATION.md` and `AUTHORING.md` before changes.
- Author in `.CyDocBuild/manual/en` and `manual/fr`; use matching page IDs, explicit anchors, media/node/port IDs, parents and previous/next destinations. Increment English `revision` for meaning changes and update French `sourceRevision` after translation.
- Keep the historical `docs/*.fr.md`, README headings and their links available. They predate this reader. Add links to the corresponding reader routes rather than removing existing destinations.
- Verify behavior against the native application, not the historical WPF prototype. The released version is 0.13.0. CyInstaller uses explicit GitHub mode with no signing key; portable copies own UserData and _cyinstall. Free is the current MCP default; retain its permission implications accurately.
- From `.CyDocBuild`, run `npm ci --cache .cache/npm-cache`, `npm run check` and `npm run check:browser`. Node.js 22+ is a build requirement. The browser check uses headless Microsoft Edge and local file URLs; it does not control the desktop.
- The CLI's `check` command also generates output. Modify sources and regenerate; do not repair `DocData` bundles/manifests by hand. `build.mjs` adds this authored sidecar and the CyDoc notice/provenance after generation.
- Ship the entire `Documentation` folder. `native/Build-Native.ps1` and `packaging/Build-Release.ps1` call `.CyDocBuild/Copy-Documentation.ps1` to include it, without shipping the authoring workspace.
- Human pages contain product usage. Keep build instructions, audits and test results outside their content roots. Reuse only the existing fictional demo screenshots; never add real process inventories or machine diagnostics to the public manual.

## Consignes de maintenance CyWinTask

Cette section s’adresse aux assistants et responsables de maintenance, hors du manuel humain.

- Respecter les consignes du projet et le périmètre demandé ; préserver les modifications existantes. Ne pas publier ni déclencher GitHub Actions sans autorisation.
- CyDoc est figé en 0.2.0 au commit `9837f815cdaa67e3206f68e15d04f4700f040dbf`. Lire les guides `ai/README.md`, `UPDATE.md`, `INTEGRATION.md` et `AUTHORING.md` du paquet.
- Écrire dans `.CyDocBuild/manual/en` et `manual/fr` avec les mêmes IDs, ancres, médias, nœuds, ports, parents et destinations précédent/suivant. Actualiser `revision`, puis `sourceRevision` après traduction complète.
- Conserver les anciens guides `docs/*.fr.md`, les titres des README et leurs liens. Ajouter des accès aux routes du lecteur sans supprimer les destinations historiques.
- Vérifier les faits dans l’application native. La version publiée est 0.13.0. CyInstaller utilise explicitement le mode GitHub sans clé ; les portables possèdent UserData et _cyinstall. Le profil MCP actuel par défaut est Free ; expliquer fidèlement ses droits.
- Depuis `.CyDocBuild`, lancer `npm ci --cache .cache/npm-cache`, `npm run check` et `npm run check:browser` avec Node.js 22+. Le contrôle navigateur utilise Edge sans interface, en `file://`, sans prise de contrôle du bureau.
- `check` génère également l’export. Corriger les sources, puis régénérer. Le script ajoute ce guide séparé, la notice et la provenance CyDoc.
- Distribuer tout `Documentation`, sans `.CyDocBuild`. Les deux scripts de construction et paquetage utilisent `Copy-Documentation.ps1` pour l’inclure.
- Réserver le manuel à l’usage du produit ; garder maintenance et rapports de contrôle hors des pages humaines. Réutiliser les captures de démo fictives existantes, sans publier de données réelles de la machine.
