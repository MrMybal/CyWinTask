---
id: updates
title: Installer, migrer et mettre à jour
description: Comprendre la migration CyInstaller 0.12.0 et résoudre les erreurs de mise à jour.
section: Manuel
parent: quickstart
order: 120
sourceRevision: 2
previous: tools
next: troubleshooting
---

## Quelle version est installée ? {#getting-started}

CyWinTask 0.12.0 introduit l’installation CyInstaller et les mises à jour portables autonomes. Téléchargez la [release Windows x64](https://github.com/MrMybal/CyWinTask/releases/tag/v0.12.0). La version de l’application est distincte de celle du moteur CyInstaller, 0.1.0.

## Migrer une ancienne installation {#migration}

Le setup hors ligne propose le périmètre personnel ; le périmètre machine nécessite une élévation. La première installation utilise le dossier stable `CyWinTask-CyInstaller`, à côté du dossier historique `CyWinTask`. La destination initiale doit être vide.

1. Fermez l’ancienne application et sauvegardez réglages et historique hors des deux dossiers du programme.
2. Lancez le nouveau setup de confiance dans sa destination distincte.
3. Vérifiez l’application et vos réglages avant de retirer l’ancienne installation Inno Setup avec son propre désinstalleur.

Les copies installées conservent les réglages MCP dans `%LOCALAPPDATA%\CyWinTask`, le chat dans son sous-dossier `chat`, et la langue/le zoom dans `HKCU\Software\CyWinTask`. Les exports de capteurs restent aux emplacements choisis. Aucun hook de migration ne déplace ou ne supprime ces données.

Les versions publiques 0.11.0 et antérieures utilisaient Inno Setup, sans signature CyInstaller. Une installation locale expérimentale 0.12.0 ayant adopté Ed25519 ne peut accepter cette release en mode GitHub par une mise à jour ordinaire. Sauvegardez les données, retirez cette installation gérée avec son propre moteur en conservant config/data, puis utilisez le nouveau setup de confiance. Ne modifiez pas les reçus et ne supprimez pas la politique de confiance pour contourner le refus. Une installation avec autorité racine a la même restriction.

## Utiliser une copie portable autonome {#portable}

Téléchargez `CyWinTask-0.12.0-win-x64-portable.zip`, extrayez toute l’archive et lancez `CyWinTask.exe`. Conservez `bridge`, `cyhwinfo-lhm`, `_cyinstall` et `CyInstallerUpdate.exe` ensemble. Chaque copie possède son updater et enregistre les réglages MCP dans `UserData/config`, le chat dans `UserData/data`, le cache dans `UserData/cache` et les journaux dans `UserData/logs`. Langue et zoom sont dans `UserData/config/ui.json`. Ces dossiers sont conservés pendant les mises à jour et retours arrière.

Fermez une copie avant de déplacer tout son dossier. Elle reste indépendante de CyWinTask installé et des autres copies portables après déplacement. Elle n’importe pas automatiquement AppData ni les réglages du registre. Pour reprendre des réglages d’un ancien portable, sauvegardez les données et copiez explicitement `mcp-access.json` dans le nouveau dossier config, puis le contenu de l’ancien dossier `chat` dans le nouveau dossier data, les deux programmes étant fermés. Les anciens fichiers globaux restent intacts.

Le `*-portable-payload.zip` sert à l’updater et n’est pas le téléchargement de premier usage. Utilisez le `*-portable.zip` complet pour créer une nouvelle copie. Les runtimes .NET nécessaires accompagnent l’application ; les capteurs privilégiés peuvent toujours demander le pilote PawnIO installé explicitement.

## Rechercher une mise à jour {#check-updates}

Utilisez **Mises à jour… → Rechercher et installer…**, `CyWinTask.exe --check-updates`, ou `CyInstallerUpdate.exe` de la copie portable. Chaque entrée utilise le moteur du dossier `_cyinstall` de cette copie. Il affiche les notes et gère recherche, téléchargement et installation. **Plus tard** conserve CyWinTask ouvert. Accepter une mise à jour demande la fermeture normale des sessions de collecte, MCP et Console ; enregistrez d’abord le travail de ces sessions.

Le moteur relance avec `--cy-updated-from` ; l’application saine confirme son démarrage et un retour arrière est disponible lorsqu’une version précédente a été conservée. Les recherches automatiques suivent les préférences du moteur. Un échec reste une erreur, pas un résultat « à jour ». Les compilations brutes de développement ne recherchent rien automatiquement.

## Comprendre la vérification GitHub {#verification}

Cette release utilise explicitement `signing.mode: github` : le dépôt GitHub configuré `MrMybal/CyWinTask` en HTTPS, les tailles attendues et les SHA-256 déterminent les téléchargements acceptés. Il n’y a ni signature Ed25519, ni clé d’éditeur, ni `update.json.sig`. Les empreintes vérifient l’intégrité par rapport aux métadonnées du dépôt ; elles ne constituent pas une signature cryptographique indépendante de l’éditeur. Aucun jeton GitHub n’est embarqué. Les recherches en ligne nécessitent des fichiers accessibles sans authentification.

## Récupérer après un échec {#recovery}

Lisez l’erreur dans **Mises à jour…** et réessayez après une panne réseau temporaire. Réparez une installation gérée avec son setup/moteur de confiance. Pour un portable endommagé, restaurez l’archive portable complète de confiance dans un dossier distinct et recopiez votre `UserData` sauvegardé ; ne fabriquez pas de reçu et n’empruntez pas le moteur d’une autre copie. Gardez les sauvegardes jusqu’à validation. Consultez le [dépannage](doc:troubleshooting#updates).
