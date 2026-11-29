# CyWinTask documentation sources

The human manual is generated with CyDoc 0.2.0, pinned to the official source commit in [vendor/provenance.json](vendor/provenance.json). The local package archive is built from that exact Git tree, not from the npm package registry. Node.js 22+ is required to generate; readers need only a browser.

```powershell
cd .CyDocBuild
npm ci --cache .cache/npm-cache
npm run build
npm run check
npm run check:browser
```

`build` and `check` both write `../Documentation`; `check` then verifies locale/anchor/media parity, public routes and assets. `check:browser` uses the installed Microsoft Edge in headless mode, reading actual `file://` URLs with network blocked. It saves local QA captures in ignored `.cache/qa/`. No desktop automation or GitHub Actions is used.

Edit the paired pages in `manual/en` and `manual/fr`. Preserve identifiers and explicit anchors. Keep the same revisions, parents and reading paths across languages. The generated `Documentation/DocAI.md` combines CyDoc's sidecar with [DocAI.md](DocAI.md). Build tooling and this guide are outside the human navigation/search.

Only image and graph readers are enabled. Static diagrams need no module. The images reuse the application's fictional demo captures; the logo belongs to CyWinTask. The output includes the CyDoc MIT notice, distinct from the application's AGPL license. Distribute the entire generated `Documentation` folder; the application build and release scripts copy it through [Copy-Documentation.ps1](Copy-Documentation.ps1).

The asset copies are losslessly encoded as PNG. The historical screenshot files have BMP payloads despite their `.png` names; their decoded pixels are preserved in the reader's PNG copies. The historical captures show an earlier layout, identified in the captions; current usage instructions follow the native sidebar interface.

Historical Markdown guides remain at their existing paths and retain their headings. The READMEs link to the corresponding language and task in the reader. No existing native Help/F1 binding was present; this documentation update adds no application feature or keyboard binding.

# Sources de la documentation CyWinTask

Le manuel est généré avec CyDoc 0.2.0, figé au commit officiel indiqué dans [vendor/provenance.json](vendor/provenance.json). L’archive locale provient exactement de cet arbre Git, sans utiliser un paquet homonyme du registre npm. Node.js 22+ sert à générer ; un navigateur suffit pour lire.

Les commandes ci-dessus installent l’outillage, génèrent et contrôlent l’export. `build` et `check` écrivent tous deux `../Documentation` ; `check` vérifie ensuite langues, ancres, médias, routes et ressources. `check:browser` ouvre de vrais liens `file://` dans Edge sans interface et avec le réseau bloqué. Les captures de contrôle restent dans `.cache/qa/`, ignoré par Git. Aucun contrôle du bureau ni GitHub Actions n’intervient.

Modifiez les pages par paires dans `manual/en` et `manual/fr`. Conservez les identifiants et ancres explicites, avec révisions, parents et parcours cohérents. Le guide IA exporté combine celui de CyDoc et [DocAI.md](DocAI.md). Outillage et consignes restent hors de la navigation/recherche humaine.

Seuls les modules image et graphe sont activés ; les schémas statiques n’en demandent pas. Les captures de démo fictives et le logo existants sont réutilisés. La notice MIT de CyDoc reste distincte de la licence AGPL de l’application. Distribuez tout `Documentation` ; les scripts de compilation et release le copient avec [Copy-Documentation.ps1](Copy-Documentation.ps1).

Les copies des ressources sont encodées en PNG sans perte. Les captures historiques contiennent des données BMP malgré leur extension `.png` ; leurs pixels décodés sont conservés dans les copies PNG du lecteur. Les légendes signalent leur ancienne disposition ; les consignes actuelles suivent l’interface native à barre latérale.

Les guides Markdown historiques conservent leurs chemins et titres. Les README dirigent vers la bonne langue et la bonne tâche. Aucun lien natif Aide/F1 n’existait ; cette mise à jour documentaire n’ajoute ni fonction d’application ni raccourci.
