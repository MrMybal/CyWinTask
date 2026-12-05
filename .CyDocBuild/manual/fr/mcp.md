---
id: mcp
title: Connecter un client MCP
description: Choisir un profil d’accès et distinguer les sessions graphique, HTTP et stdio.
section: Outils
parent: assistant
order: 90
sourceRevision: 4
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

`GET /.well-known/cymcp` est public dans les quatre profils. Il identifie `CyWinTask`, la version de serveur SDK `0.8.0`, le protocole `mcp`, le chemin `/mcp` et la nécessité d’un jeton ; il ne contient ni jeton ni catalogue d’outils. CyMCPHub peut le découvrir. CyWinTask ne scanne aucun port.

Le SDK prend en charge `server/discover`, `tools/list` et `tools/call`, avec le protocole MCP `2026-07-28`. La découverte a un TTL de 30 secondes ; CyWinTask ne met pas en cache les résultats des mesures et mutations. Utilisez `permissions.list` pour inspecter les droits effectifs. Free et Jeton seul demandent `pid` et `created` pour l’arrêt, sans fenêtre supplémentaire ni argument `confirm` ; `confirm:false` explicitement fourni est refusé.

Le point d’entrée SDK `/v1` conserve une authentification Bearer distincte et des droits contrôlés dans tous les profils. Free n’accorde aucun droit supplémentaire sur `/v1`. Consultez le [dépannage de connexion](doc:troubleshooting#mcp) pour les erreurs courantes de profil, port et permission.

Dans l’édition portable autonome, réglages et historique restent dans son propre dossier `UserData` ; les chemins des copies installées ne changent pas. Voir [stockage portable et déplacement](doc:updates#portable).

## Trouver et appeler une opération {#gateway}

L'application distribuée active cinq outils de découverte et Code Mode embarqué.
Appelez `cy_tools_search`
avec `{"view":"categories"}` pour les nombres de fonctions, puis
`{"category":"process","query":"name"}` pour affiner les résultats. Les catégories
utilisent `permissions`, `system`, `process` et le préfixe graphique `ui`.
Chargez le schéma choisi avec `cy_tools_describe({"name":"process.list"})`, puis :

```json
{"name":"cy_tools_call","arguments":{"name":"process.list","arguments":{"limit":5}}}
```

Ceci est le contenu de `tools/call`. Droits et validation restent appliqués.
Le CLI indépendant conserve ses commandes directes `list`, `describe` et `invoke`.

## Filtrer et poursuivre la lecture {#grep}

Ajoutez `"grep":{"text":"cpu_percent","limit":2,"context_lines":1}` à côté du nom
et des arguments de l’opération dans `cy_tools_call`. Le SDK natif renvoie les
lignes correspondantes et leur contexte, puis conserve temporairement le résultat
complet. Pour la suite, appelez `cy_resources_grep` avec le `resource.uri` reçu,
les mêmes options de recherche et `cursor:nextCursor`. Suivez les manifestes et
morceaux avec `cy_resources_read`. Conservez les mêmes identifiants de connexion.
Ne réexécutez jamais une opération pour en lire une autre page.

## Code Mode et documentation facultatifs {#optional}

Code Mode est actif par défaut et ajoute `cy_tools_execute` au catalogue.
Son JavaScript s'exécute dans CyWinTask :

```json
{"name":"cy_tools_execute","arguments":{"code":"const s = await tools.call('system.summary', {}); const p = await tools.call('process.list', {limit:3}); return {cpu:s.cpu_percent,processes:p.items.map(p=>({pid:p.pid,name:p.name}))};"}}
```

Seuls la valeur retournée et le nombre d’appels terminés parviennent à l’agent.
Une annulation ou un échec ne défait pas les actions déjà soumises. Les cinq
outils de découverte restent disponibles sans Code Mode.

L'index documentaire est actif par défaut. `cy_tools_search({"view":"documentation"})`
répertorie le guide et le manuel complet. Seules les entrées `readable:true`
se lisent avec `cy_resources_read` ; le lien CyDoc ouvre le lecteur. Un lien seul
ne télécharge aucun document. Le grep natif fonctionne aussi sur les manuels
textuels anglais et français.

Les deux options se désactivent dans la configuration des outils de l'hôte.
Aucun contenu documentaire n'est chargé avant une demande de lecture ou de grep.

Codex app-server et les connexions API acceptent directement les outils de
l’application. Les autres CLI et connexions ACP emploient leur configuration MCP
native. Renseignez-y l’adresse locale CyWinTask et le profil d’accès souhaité.
