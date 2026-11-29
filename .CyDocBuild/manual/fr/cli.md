---
id: cli
title: Utiliser la ligne de commande
description: Lire les mesures structurées localement ou depuis l’application ouverte.
section: Outils
parent: assistant
order: 80
sourceRevision: 1
previous: assistant
next: mcp
---

## Lire un résumé local {#getting-started}

Conservez `CyWinTaskCli.exe` à côté de `CyWinTask.exe` et de `bridge`. Ouvrez PowerShell dans ce dossier. Le CLI ne lance pas l’interface graphique et démarre son propre collecteur lorsqu’une commande a besoin de mesures.

```powershell
.\CyWinTaskCli.exe --help
.\CyWinTaskCli.exe list
.\CyWinTaskCli.exe describe process.list
.\CyWinTaskCli.exe invoke system.summary '{}'
.\CyWinTaskCli.exe invoke process.list '{"query":"example","limit":10}'
```

`list` décrit le catalogue des opérations ; `describe` retourne le schéma d’un outil. `invoke` renvoie son résultat JSON. Remplacez la recherche fictive `example` par la tâche voulue. Les résultats vont sur stdout, les erreurs sur stderr. Le code de sortie `0` indique un succès, `1` un échec de l’opération ou du service et `2` une commande inconnue ou incomplète. JSON `null` indique une mesure indisponible.

## Inspecter précisément {#identity}

Utilisez `process.list` pour obtenir un PID actuel et sa valeur `created`, puis transmettez-les à `process.get`. Ne réutilisez pas un PID ou horodatage d’exemple provenant d’un document. `process.details` exige ces deux valeurs et `--allow-details` ; son rapport est paginé, avec au plus 8192 octets demandés par appel.

Les modes autonomes `invoke` et stdio conservent des droits contrôlés. Un arrêt demande `--allow-stop` pour cette invocation, le PID et la date de création actuels, et `confirm:true`. Il arrête un seul processus, pas son arbre. Préférez la fermeture normale de l’application lorsque c’est possible.

## Joindre la fenêtre ouverte {#remote}

Activez le serveur MCP local dans l’Assistant graphique et copiez son adresse. Pour Free ou Local contrôlé, aucun jeton n’est nécessaire :

```powershell
.\CyWinTaskCli.exe remote http://127.0.0.1:8765/mcp list
.\CyWinTaskCli.exe remote http://127.0.0.1:8765/mcp describe ui.navigate
.\CyWinTaskCli.exe remote http://127.0.0.1:8765/mcp invoke ui.navigate '{"page":"performance"}'
```

Remplacez `8765` par le port affiché. Le profil actif contrôle l’accès ; Local contrôlé doit autoriser la modification demandée. Jeton seul et Protégé demandent aussi `CYWINTASK_MCP_TOKEN` avec le jeton de la fenêtre. `remote invoke` retourne le résultat MCP complet, dont `structuredContent` ou `content`, et échoue lorsque l’outil renvoie `isError`.

Les opérations d’interface existent uniquement dans le registre de l’instance graphique. Appeler le collecteur du CLI indépendant ne peut pas modifier cette fenêtre. Consultez les [transports MCP](doc:mcp#transports) et les [opérations disponibles](doc:operations).
