# Installation et mises à jour avec CyInstaller

[English](CyInstaller.md) · [Manuel utilisateur — installation et mises à jour](../Documentation/Documentation.html#/fr/updates)

CyWinTask 0.12.0 utilise la release officielle CyInstaller 0.1.0 au commit `410d520f2f7298f61f8046b27d1e7ce0f338a37a`. L’identité permanente reste `mrmybal.cywintask` et le dépôt public de distribution reste `MrMybal/CyWinTask`.

## Installer et migrer

Le setup hors ligne propose `%LOCALAPPDATA%/Programs/CyWinTask` en périmètre personnel. Le périmètre machine propose `%ProgramFiles%/CyWinTask` et nécessite une élévation. `install.default_dir` est omis pour utiliser `{programs}/{app.name}` et `{programfiles}/{app.name}` ; `install.allow_custom_dir:true` conserve le choix d’autres destinations. Le nom du produit, les raccourcis et le nom affiché à la désinstallation restent **CyWinTask**. L’identité interne et les noms `_cyinstall` ne changent pas.

Si la destination normale contient une installation Inno Setup, la fermer, sauvegarder les données hors du dossier programme, exécuter sa procédure vérifiée de désinstallation/migration en conservant les données, puis vérifier que la cible est disponible avant de lancer le nouveau setup. Le refus d’une cible occupée précède les hooks anciens. Ne pas ajouter de suffixe ni écraser des fichiers inconnus pour contourner ce contrôle.

Une installation déjà gérée dans l’ancien dossier `CyWinTask-CyInstaller` conserve son emplacement enregistré lors des mises à jour ; changer les valeurs par défaut ne la déplace pas. Pour la déplacer, sauvegarder les données, la fermer, utiliser son propre moteur de confiance pour la désinstaller avec `--clean --keep config,data --yes` dans son périmètre actuel, puis réinstaller le setup de confiance corrigé dans ce même périmètre et vérifier les données conservées. Ne jamais renommer les dossiers installés ni fabriquer de reçus/entrées de registre. Les portables gardent leur mécanisme distinct de déplacement. Ces règles suivent les consignes actuelles d’[AGENTS.md](https://github.com/MrMybal/CyInstaller/blob/main/AGENTS.md) et du [guide d’intégration](https://github.com/MrMybal/CyInstaller/blob/main/Documentation/DocData/guides/CYINSTALLER-INTEGRATION.fr.md).

Les copies installées conservent réglages MCP et chat sous `%LOCALAPPDATA%/CyWinTask` et son dossier `chat`. Langue et zoom restent sous `HKCU/Software/CyWinTask`. Les exports restent aux emplacements choisis. Les portables autonomes gardent configuration, historique, cache et journaux dans leur propre `UserData` ; les réglages UI sont dans `UserData/config/ui.json`. Déplacer tout le dossier portable fermé conserve son indépendance. Aucun réglage global existant n’est importé ou supprimé automatiquement.

Les releases publiques jusqu’à 0.11.0 utilisaient Inno Setup et n’ont pas de politique de signature CyInstaller. Les paquets locaux expérimentaux 0.12.0 utilisaient Ed25519. Ces installations, ainsi que celles ayant une autorité racine, refusent une mise à jour ordinaire vers le mode GitHub. Sauvegarder les données, désinstaller la copie expérimentale avec son propre moteur de confiance en conservant config/data, puis effectuer une installation neuve avec le nouveau setup de confiance. Ne jamais modifier les reçus pour affaiblir la politique. Conserver les anciennes informations publiques de confiance avec les paquets expérimentaux gardés pour récupération.

## Utiliser les mises à jour

Toutes les entrées de mise à jour utilisent le moteur de la copie sous `_cyinstall` : recherches automatiques, bouton Mises à jour et `--check-updates`. Les portables incluent aussi `CyInstallerUpdate.exe`. Leur reçu possède `portable:true`, `install_dir:"."` et `_cyinstall/portable.json` ; les chemins partent de la racine de l’exécutable, jamais du dossier courant ou d’une recherche globale par identifiant.

L’application appelle `startup`, confirme après réception de vraies mesures et traite le code de retour arrière 103. L’updater vérifie et télécharge avant de demander la fermeture normale ; collecte, MCP et Console se ferment proprement, puis la relance reçoit `--cy-updated-from`. Les échecs restent visibles. Les compilations brutes de développement ne se mettent pas à jour automatiquement.

## Construire et signer localement

Le titre historique est conservé pour les liens existants. Cette release utilise le **mode GitHub sans étape de signature**, sans clé privée et sans paramètre `--key` :

```json
"signing": {"mode": "github"}
```

La vérification repose sur le dépôt GitHub configuré en HTTPS, les tailles attendues et les SHA-256. Ce n’est pas une signature Ed25519 de l’éditeur. Aucun `update.json.sig` ni jeton GitHub embarqué n’est produit. Protéger le dépôt et la distribution initiale. Les assets en ligne doivent être accessibles sans authentification ; ne pas changer la visibilité du dépôt pour contourner cette exigence.

```powershell
python packaging/Sync-CyInstaller.py
./packaging/Build-Release.ps1 -Checks -BuildDir artifacts/build-0.12.0
```

`CyInstaller-source.json` fige les SHA-256 de l’archive officielle et des exécutables ; le téléchargeur et le constructeur valident avant exécution. Les identifiants Git de maintenance peuvent lire le dépôt moteur privé mais ne sont jamais distribués. Le moteur est Windows x64. Cette application n’a pas de distribution Linux.

Le script compile les sources actuelles et embarque les deux runtimes .NET. `-AppDir` réutilise uniquement une version correspondante déjà construite depuis ces sources. Pour les versions suivantes, harmoniser `native/APP_VERSION`, les métadonnées, le changelog et les notes bilingues. Une release suivante en mode GitHub peut fournir `-Previous` vers le précédent update.json GitHub. Ne pas employer un ancien document Ed25519 pour abaisser la politique.

La correction du dossier en 0.12.0 réutilise uniquement les binaires validés : lancer `./packaging/Build-Release.ps1 -AppDir dist-native -ReleaseDir artifacts/releases/0.12.0-corrected`. La version applicative reste 0.12.0 ; la documentation, le manifeste et les empreintes régénérés remplacent les fichiers incorrects de la release dans un ensemble cohérent.

Publier toute la sortie : setup .exe hors ligne, websetup .exe, `*-portable.zip` utilisateur, `*-portable-payload.zip` updater, payload ZIP installé, moteur ZIP, `cyinstaller.json`, `update.json` et `SHA256SUMS.txt`. Le ZIP payload normal n’est pas un portable complet de premier usage. Conserver tout Documentation et les notices. Aucun GitHub Actions n’est nécessaire.

## Vérification et récupération

Les essais locaux utilisent la vraie application, les setups et deux copies portables dans le bac à sable du moteur. Vérifier démarrage/confirmation, mise à jour/relance, refus d’un fichier altéré, préservation des données, déplacement, isolation d’un second portable et d’une copie installée, et retour arrière. Rapports et diagnostics de la machine restent dans artifacts ignoré, hors des livrables.

Réparer les copies installées avec leur propre moteur/setup de confiance. Restaurer un portable endommagé depuis l’archive complète en préservant UserData sauvegardé. Ne pas fabriquer de métadonnées et ne pas emprunter le moteur d’une autre copie. Garder la release précédente jusqu’à vérification de la nouvelle et des empreintes publiées.
