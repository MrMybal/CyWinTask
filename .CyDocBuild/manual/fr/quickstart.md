---
id: quickstart
title: Installer et démarrer
description: Lancer CyWinTask et comparer les premières mesures sans modifier les processus.
section: Manuel
parent: overview
order: 10
sourceRevision: 2
previous: overview#getting-started
next: processes
---

## Prérequis {#requirements}

Utilisez Windows x64 ; l’installateur publié cible Windows 10 ou plus récent. Le collecteur de processus embarque son runtime .NET. Les runtimes .NET 8 nécessaires sont inclus. Certains capteurs avancés nécessitent le [pilote PawnIO signé](https://pawnio.eu/). Installez explicitement ce pilote lorsque vous avez besoin des capteurs concernés. Les mesures natives restent disponibles sans le pont de capteurs avancés.

## Premier lancement {#getting-started}

Objectif : ouvrir l’application et repérer la ressource la plus active. Cet exercice ne demande ni arrêt de processus ni droits administrateur.

```steps
{"items":[{"title":"Obtenir la version publiée","body":"Ouvrez la [release 0.12.0](https://github.com/MrMybal/CyWinTask/releases/tag/v0.12.0) et choisissez l’installateur ou le ZIP portable. L’archive portable inclut son propre updater.","result":"Vous disposez d’un setup ou ZIP Windows x64 provenant de la page de release."},{"title":"Installer ou extraire","body":"Lancez l’installateur, ou extrayez tout le ZIP dans un dossier. Conservez `bridge`, `cyhwinfo-lhm`, `_cyinstall` et `CyInstallerUpdate.exe` à côté de `CyWinTask.exe`.","result":"L’exécutable et ses dossiers compagnons sont réunis.","troubleshooting":"Si la collecte échoue, consultez les [solutions au démarrage](doc:troubleshooting#startup) avant de déplacer des fichiers isolés."},{"title":"Relever une première mesure","body":"Lancez `CyWinTask.exe`, ouvrez **Performance** avec **Ctrl+2** et laissez arriver plusieurs échantillons. Comparez CPU, mémoire, GPU, disque et réseau.","result":"Les ressources accessibles affichent des mesures actuelles et un historique qui s’allonge. Les compteurs absents restent signalés comme indisponibles."},{"title":"Repérer un processus","body":"Ouvrez **Processus** avec **Ctrl+1**. Cliquez sur la colonne CPU ou mémoire pour trier, puis sélectionnez une ligne afin de l’inspecter.","result":"Le panneau latéral identifie le processus sélectionné. Poursuivez avec [l’analyse des processus](doc:processes) ou le [tutoriel sur les ralentissements](doc:investigate-slowdown)."}]}
```

## Adapter l’affichage {#display}

Choisissez English ou Français dans la barre latérale. Réglez la taille du texte avec **Ctrl++**, **Ctrl+-** ou les boutons de zoom ; **Ctrl+0** rétablit 115 %. Dans une fenêtre étroite, la barre latérale devient une rangée d’icônes et **Affichage et langue** regroupe ces options. Le thème et la densité se règlent au lancement ; consultez [la référence](doc:reference#launch-options).

## Garder l’aide à portée de main {#help}

Ouvrez `Documentation/Documentation.html` dans le dossier de l’application. Conservez son dossier `DocData` complet à côté lorsque vous copiez le manuel. Celui-ci s’ouvre directement depuis les fichiers locaux. Le [guide d’installation et de mise à jour](doc:updates) explique la migration, les données portables et la vérification GitHub.

Dans l’édition portable autonome, réglages et historique restent dans son propre dossier `UserData` ; les chemins des copies installées ne changent pas. Voir [stockage portable et déplacement](doc:updates#portable).
