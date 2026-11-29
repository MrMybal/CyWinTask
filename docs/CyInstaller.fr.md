# Installation et mises à jour avec CyInstaller

[English](CyInstaller.md) · [Manuel utilisateur — installation et mises à jour](../Documentation/Documentation.html#/fr/updates)

CyWinTask 0.12.0 utilise la release officielle CyInstaller 0.1.0 au commit `410d520f2f7298f61f8046b27d1e7ce0f338a37a`. L’identité permanente reste `mrmybal.cywintask` et le dépôt public de distribution reste `MrMybal/CyWinTask`.

## Installer et migrer

Le setup hors ligne propose le périmètre personnel ; le périmètre machine demande une élévation. La première migration depuis Inno Setup utilise le dossier stable `CyWinTask-CyInstaller`, voisin de l’ancienne installation. Fermer l’ancien programme, sauvegarder les données, installer dans une destination vide et vérifier avant d’utiliser l’ancien désinstalleur.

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

Publier toute la sortie : setup .exe hors ligne, websetup .exe, `*-portable.zip` utilisateur, `*-portable-payload.zip` updater, payload ZIP installé, moteur ZIP, `cyinstaller.json`, `update.json` et `SHA256SUMS.txt`. Le ZIP payload normal n’est pas un portable complet de premier usage. Conserver tout Documentation et les notices. Aucun GitHub Actions n’est nécessaire.

## Vérification et récupération

Les essais locaux utilisent la vraie application, les setups et deux copies portables dans le bac à sable du moteur. Vérifier démarrage/confirmation, mise à jour/relance, refus d’un fichier altéré, préservation des données, déplacement, isolation d’un second portable et d’une copie installée, et retour arrière. Rapports et diagnostics de la machine restent dans artifacts ignoré, hors des livrables.

Réparer les copies installées avec leur propre moteur/setup de confiance. Restaurer un portable endommagé depuis l’archive complète en préservant UserData sauvegardé. Ne pas fabriquer de métadonnées et ne pas emprunter le moteur d’une autre copie. Garder la release précédente jusqu’à vérification de la nouvelle et des empreintes publiées.
