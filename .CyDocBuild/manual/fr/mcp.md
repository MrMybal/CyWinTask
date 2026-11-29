---
id: mcp
title: Connecter un client MCP
description: Choisir un profil d’accès et distinguer les sessions graphique, HTTP et stdio.
section: Outils
parent: assistant
order: 90
sourceRevision: 2
previous: cli
next: operations
---

## Profils d’accès locaux {#profiles}

**Free est le profil par défaut.** Le point d’entrée HTTP MCP écoute uniquement sur `127.0.0.1`, chemin `/mcp`. En Free, tout processus de l’ordinateur peut appeler les opérations exposées, y compris les modifications d’interface et l’arrêt de processus, sans jeton ni confirmation SDK supplémentaire. La validation des arguments et les contrôles d’identité du collecteur restent appliqués.

| Profil | Connexion | Opérations |
| --- | --- | --- |
| Free | Adresse seule | Toutes les opérations enregistrées. |
| Local contrôlé | Adresse seule | Droits choisis dans l’Assistant. |
| Jeton seul | Adresse et jeton | Toutes les opérations enregistrées. |
| Protégé | Adresse et jeton | Droits choisis dans l’Assistant. |

Choisissez un profil dans **Assistant → Profil MCP**. Il est enregistré dans `%LOCALAPPDATA%\CyWinTask\mcp-access.json`. Les choix explicites `free`, `local_controlled`, `token_only` et `protected` sont conservés ; l’absence de choix explicite utilise Free. Modifier le profil redémarre le serveur local. Les profils à jeton utilisent un jeton généré ou `CYWINTASK_MCP_TOKEN` contenant au moins 32 caractères.

## Choisir le transport {#transports}

Pour **l’instance graphique ouverte**, activez **Serveur MCP local**, puis copiez son adresse et, si nécessaire, son jeton. Ce point d’entrée utilise le collecteur actuel de l’application et expose `ui.*`. `CyWinTask.exe --assistant --mcp-local 8765` démarre directement cette instance et son serveur local.

Pour **stdio**, configurez le client avec le chemin réel de l’exécutable :

```json
{"command":"C:\\Apps\\CyWinTask\\CyWinTaskCli.exe","args":["mcp"]}
```

Remplacez le chemin d’exemple par celui de votre installation. Stdio utilise les flux du processus enfant sans authentification réseau. Ses droits restent contrôlés : ajoutez `--allow-details` pour les rapports avancés ou `--allow-stop` pour l’arrêt sur cette instance. Un arrêt contrôlé exige également `confirm:true` et la date de création.

Pour un **collecteur HTTP indépendant** :

```powershell
.\CyWinTaskCli.exe serve 8765
.\CyWinTaskCli.exe serve 0 --profile protected
```

`0` choisit un port libre ; stderr affiche l’adresse exacte. Free est le profil par défaut. Jeton seul et Protégé exigent `CYWINTASK_MCP_TOKEN` d’au moins 32 caractères ; les clients le transmettent dans `Authorization: Bearer <jeton>`. Les serveurs autonomes contrôlés demandent `--allow-stop` pour autoriser un arrêt. Ils n’exposent pas les opérations d’une fenêtre graphique.

## Découverte et droits {#discovery}

`GET /.well-known/cymcp` est public dans les quatre profils. Il identifie `CyWinTask`, la version de serveur SDK `0.7.5`, le protocole `mcp`, le chemin `/mcp` et la nécessité d’un jeton ; il ne contient ni jeton ni catalogue d’outils. CyMCPHub peut le découvrir. CyWinTask ne scanne aucun port.

Le SDK prend en charge `server/discover`, `tools/list` et `tools/call`, avec le protocole MCP `2026-07-28`. La découverte a un TTL de 30 secondes ; CyWinTask ne met pas en cache les résultats des mesures et mutations. Utilisez `permissions.list` pour inspecter les droits effectifs. Free et Jeton seul demandent `pid` et `created` pour l’arrêt, sans fenêtre supplémentaire ni argument `confirm` ; `confirm:false` explicitement fourni est refusé.

Le point d’entrée SDK `/v1` conserve une authentification Bearer distincte et des droits contrôlés dans tous les profils. Free n’accorde aucun droit supplémentaire sur `/v1`. Consultez le [dépannage de connexion](doc:troubleshooting#mcp) pour les erreurs courantes de profil, port et permission.

Dans l’édition portable autonome, réglages et historique restent dans son propre dossier `UserData` ; les chemins des copies installées ne changent pas. Voir [stockage portable et déplacement](doc:updates#portable).
