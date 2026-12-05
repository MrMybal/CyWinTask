# Utiliser l’Assistant


## Connecter un fournisseur {#getting-started}

Ouvrez **Assistant** (**Ctrl+3**) ou lancez `CyWinTask.exe --assistant`. Choisissez un fournisseur et son modèle, puis **Connecter**. **Détecter** recherche les fournisseurs disponibles à la demande. Ollama et les fournisseurs locaux compatibles peuvent sélectionner un modèle si le champ reste vide. Les fournisseurs API demandent leur configuration habituelle ; le champ de clé d’environnement lit la clé depuis une variable d’environnement sans l’afficher.

Les messages arrivent progressivement. **Annuler** interrompt la génération ; les erreurs de connexion ou de génération apparaissent dans le panneau. En `--demo`, le panneau est visible, mais les connexions et actions réelles sont désactivées. La prise en charge des outils et pièces jointes dépend du fournisseur et du modèle.

## Choisir les droits {#permissions}

Ouvrez **Droits des outils** avant de demander une action. Chaque opération possède sa case. Les lectures de base sont actives au départ ; les rapports avancés, modifications d’interface, copie, Explorateur, inspection et arrêt sont désactivés. Les préréglages **Lecture seule**, **Contrôle de l’interface** et **Tout autoriser** règlent ces droits pour la session ouverte.

Ces droits s’appliquent au chat et aux profils HTTP MCP Local contrôlé / Protégé. Free et Jeton seul exposent toutes les opérations MCP enregistrées, indépendamment de ces cases. Consultez les [profils MCP](doc:mcp#profiles) avant de connecter un client.

Un arrêt autorisé depuis le chat ou une session MCP graphique contrôlée exige le PID, la date de création, `confirm:true` et une confirmation humaine dans une fenêtre modale. Le collecteur revérifie toujours l’identité. Annuler une génération ne peut pas défaire un arrêt déjà transmis au collecteur.

## Essayer une lecture {#first-request}

Demandez : « Lis le résumé CPU et mémoire actuel, puis liste les cinq processus les plus actifs que tu peux inspecter. » Vérifiez les outils réellement appelés par le fournisseur et les horodatages renvoyés. Le CLI autonome peut retourner une liste bornée de processus ; faire trier une liste par un modèle ne crée pas un nouveau compteur de l’application. Aucun fournisseur ne peut s’accorder de droits. Consultez la [référence des opérations](doc:operations) pour comprendre les lectures disponibles.

## Pièces jointes et historique {#history}

Choisissez manuellement les pièces jointes avec le bouton du chat et utilisez des formats acceptés par le fournisseur. L’historique local est facultatif et désactivé par défaut ; lorsqu’il est actif, il se trouve sous `%LOCALAPPDATA%\CyWinTask\chat`. Sa restauration est une option distincte. La taille du contexte en Kio se règle pour les fournisseurs compatibles ; `0` conserve leur comportement.

Pour les problèmes de connexion, suivez le [dépannage de l’Assistant](doc:troubleshooting#assistant). Pour travailler sans fournisseur de chat, utilisez [le CLI](doc:cli).

Dans l’édition portable autonome, réglages et historique restent dans son propre dossier `UserData` ; les chemins des copies installées ne changent pas. Voir [stockage portable et déplacement](doc:updates#portable).


# Utiliser la ligne de commande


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


# Matériel et températures


## Processus GPU {#gpu-processes}

Ouvrez **Processus → Processus GPU**. Chaque ligne associe un processus à un adaptateur GPU ; un même PID peut apparaître sur plusieurs GPU. Le tableau affiche l’utilisation du moteur le plus chargé et les mémoires GPU locale et partagée, ainsi que la confiance, le CPU et la mémoire du processus lorsque ces informations sont disponibles.

Cliquez sur un en-tête pour trier, puis de nouveau pour inverser le tri. Les mémoires sont triées selon leur quantité réelle entre KiB, MiB et GiB, et les mesures absentes restent en fin de tri numérique. Un clic ouvre l’inspection rapide ; un double-clic retrouve le processus dans le tableau principal. Le clic droit propose les actions disponibles.

VRAM locale, mémoire GPU partagée et mémoire GPU engagée sont des compteurs distincts. La mémoire partagée n’est pas de la VRAM dédiée supplémentaire. Windows expose ces mesures selon le matériel et les pilotes. Suivez [le tutoriel GPU](doc:investigate-gpu) avant de comparer les totaux d’un processus et d’un adaptateur.

## Performance et capteurs {#performance-and-sensors}

**Températures** (**Ctrl+5**) classe les capteurs par matériel dans une arborescence. La vue affiche les valeurs actuelle, minimale, maximale et moyenne lorsqu’elles sont fournies, avec les statistiques de session disponibles. Filtrez sur les capteurs disponibles si l’arbre complet est trop long. Un zéro valide reste une mesure.

CyHWInfo fournit l’inventaire CPU, GPU, mémoire et carte mère, la télémétrie GPU et les capteurs avancés accessibles. Son pont avancé nécessite .NET 8. Certains capteurs bas niveau demandent aussi le [pilote PawnIO signé](https://pawnio.eu/), installé explicitement. Si PawnIO manque ou reste inaccessible, les mesures natives fonctionnent tandis que les capteurs concernés sont indisponibles. Le redémarrage en administrateur peut exposer davantage de capteurs, sans garantir la prise en charge du pilote.

## Lire un journal CSV HWiNFO {#hwinfo-csv}

Choisissez l’option de journal CSV HWiNFO dans **Températures**, puis sélectionnez le journal enregistré avec HWiNFO. Cette source est distincte des mesures CyHWInfo en direct. Vérifiez le fichier et ses horodatages avant de le considérer comme actuel ; actualisez la vue du journal après avoir enregistré de nouvelles données. Si la lecture échoue, vérifiez qu’il s’agit d’un CSV HWiNFO accessible, et non d’une autre feuille de calcul.

## Consulter l’inventaire {#system-info}

Ouvrez **Système** (**Ctrl+6**) pour l’inventaire CPU, mémoire, carte mère et GPU. Les champs absents peuvent refléter les limites du firmware, des pilotes ou des droits. L’inventaire identifie le matériel installé ; utilisez **Performance** pour l’activité et **Températures** pour les capteurs. Consultez le [dépannage](doc:troubleshooting#missing-readings) si ces sources divergent ou restent indisponibles.

Dans l’édition portable autonome, réglages et historique restent dans son propre dossier `UserData` ; les chemins des copies installées ne changent pas. Voir [stockage portable et déplacement](doc:updates#portable).


# Tutoriel — expliquer l’activité GPU


## Objectif et préparation {#getting-started}

Identifiez un adaptateur et les processus qui l’utilisent. Il faut des compteurs GPU Windows disponibles et une activité graphique en cours. Si un compteur manque, le résultat utile consiste à identifier cette limite ; un tiret ne signifie pas que l’application n’utilise aucun GPU.

## Comparer les vues {#steps}

```steps
{"items":[{"title":"Choisir l’adaptateur","body":"Ouvrez **Performance**, choisissez un GPU et relevez son nom d’adaptateur, sa charge et ses mesures mémoire disponibles.","result":"Vous disposez d’une référence à l’échelle de l’adaptateur pour l’intervalle actuel."},{"title":"Trouver ses processus","body":"Ouvrez **Processus → Processus GPU**. Retrouvez le même groupe d’adaptateur et triez par GPU ou mémoire. Un clic inspecte la ligne ; un double-clic la retrouve dans la liste principale.","result":"Vous pouvez associer un processus à l’adaptateur. Un PID sur deux adaptateurs représente deux associations, pas nécessairement un doublon erroné."},{"title":"Vérifier le périmètre","body":"Comparez la valeur GPU en liste plate à son arbre de processus associés. La valeur plate concerne un seul processus ; la valeur du parent dans l’arbre inclut ses descendants.","result":"Vous pouvez expliquer quelle valeur représente une tâche et laquelle représente une branche."},{"title":"Séparer les compteurs mémoire","body":"Lisez VRAM locale, mémoire GPU partagée et mémoire GPU engagée comme des quantités distinctes. Comparez le même type de mesure sur un intervalle proche.","result":"Vous évitez de traiter la RAM partagée comme de la VRAM dédiée ou d’additionner des totaux qui se recoupent."}]}
```

## Expliquer un écart {#result}

Un parent hypothétique à 20 % et un enfant à 15 % n’impliquent pas 35 % pour la branche : la mesure du parent dans l’arbre inclut déjà ses descendants. Le pourcentage du moteur le plus chargé n’est pas un total additionnable de tous les moteurs. Les instants d’échantillonnage, le périmètre de l’adaptateur et les compteurs absents peuvent aussi expliquer les différences entre vues.

Pour les températures absentes, consultez les [prérequis matériels](doc:hardware#performance-and-sensors). Pour un compteur GPU absent, suivez le [dépannage](doc:troubleshooting#gpu).


# Tutoriel — analyser un ralentissement


## Objectif et préparation {#getting-started}

Repérez la ressource occupée et le processus à examiner davantage. Lancez CyWinTask avec la collecte réelle, laissez les mesures actives et reproduisez une activité familière. Cet exercice ne nécessite pas de droits administrateur et n’arrête aucun processus. Le mode démo sert à apprendre les commandes, mais ses valeurs fictives ne permettent pas de diagnostiquer votre ordinateur.

## Suivre les indices {#steps}

```steps
{"items":[{"title":"Repérer une activité durable","body":"Ouvrez **Performance** avec **Ctrl+2**. Observez plusieurs échantillons CPU, mémoire, disque, réseau et GPU. Lisez les unités et l’échelle temporelle.","result":"Vous pouvez nommer une ressource durablement active, ou constater que le ralentissement ne coïncide pas avec un pic de ressources.","troubleshooting":"Si les courbes n’avancent pas, reprenez la collecte. Pour les valeurs absentes, suivez [mesures indisponibles](doc:troubleshooting#missing-readings)."},{"title":"Inspecter un candidat","body":"Ouvrez **Processus**, triez selon la colonne CPU, mémoire ou GPU pertinente et sélectionnez une ligne. Pour un symptôme disque/réseau, gardez la vue globale comme contexte ; ne supposez pas que le tableau attribue les entrées/sorties à chaque processus.","result":"L’inspection présente un candidat identifiable, avec son PID et les informations disponibles sur l’exécutable."},{"title":"Vérifier l’activité associée","body":"Dépliez sa branche de processus associés et comparez les enfants. Pour le GPU, comparez liste plate et arbre avec [le tutoriel GPU](doc:investigate-gpu).","result":"Vous distinguez la tâche sélectionnée de ses enfants et évitez de compter deux fois une branche."},{"title":"Comparer après un changement normal","body":"Si cela convient, enregistrez le travail puis fermez normalement l’application soupçonnée. Revenez à **Performance** et observez de nouveaux échantillons sur un intervalle comparable.","result":"Vous pouvez indiquer si l’activité a diminué. Une corrélation est un indice à examiner, pas la preuve d’un défaut."}]}
```

## Formuler une observation utile {#result}

Par exemple : « Pendant la copie d’un fichier, l’activité disque est restée élevée ; après la copie, elle a diminué. » Précisez la ressource, l’intervalle et le changement visible. Un nom de processus ou une note de confiance ne suffit pas à expliquer un ralentissement. En l’absence de charge durable, examinez le travail effectué et les mesures disponibles avant de décider d’arrêter quoi que ce soit.


# Connecter un client MCP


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


# Référence des opérations


## Opérations communes {#common}

Ces sept opérations fonctionnent sans fenêtre graphique. Appelez `describe NOM` ou MCP `tools/list` pour le schéma exact des entrées/sorties. Les processus sont identifiés par PID et date de création. Une mesure indisponible vaut JSON `null`.

| Opération | Entrées | Résultat / usage |
| --- | --- | --- |
| `permissions.list` | `{}` | Droits effectifs actuels ; ne permet pas d’accorder des droits. |
| `system.summary` | `{}` | Horodatage, CPU, mémoire physique et nombre de processus. |
| `system.devices` | `kind`, `offset`, `limit` facultatifs | Métriques des périphériques ; limite 1–30, défaut 20. La collecte détaillée fonctionne à la demande pendant l’appel. |
| `process.list` | `query`, `offset`, `limit` facultatifs | Processus filtrés, total et position ; limite 1–100, défaut 50. |
| `process.get` | `pid`, `created` facultatif | Identité et chemin accessible ; `created` détecte un PID réutilisé. |
| `process.details` | `pid`, `created`, `offset`, `length` facultatifs | Rapport avancé borné, taille totale et position suivante ; longueur 1–8192 octets. Désactivé initialement en accès contrôlé. |
| `process.terminate` | `pid`, `created` ; `confirm:true` en accès contrôlé | Acceptation de l’arrêt d’un processus après revérification d’identité. |

Les rapports sont relus à chaque appel, sans stockage permanent. Le CLI autonome et l’instance graphique utilisent des sessions de collecte distinctes. Paginez les résultats plutôt que de supposer que la première page couvre toute la machine.

## Opérations de l’instance graphique {#ui}

Ces opérations nécessitent le chat ou le serveur MCP de l’application ouverte. Elles s’exécutent sur son thread UI et agissent sur les mêmes vues que les commandes manuelles. Utilisez `permissions.list` pour inspecter les droits avant de demander des modifications.

| Opération | Action |
| --- | --- |
| `ui.state` | Lire page, filtres, sélection, disposition, périphériques et fenêtres ouvertes. |
| `ui.navigate` | Choisir Processus, Performance, Assistant, Console, Températures ou Système, ainsi qu’une vue ou un périphérique pris en charge. |
| `ui.processes.configure` | Choisir `view: "all"` ou `"gpu"`, recherche, type, regroupement, arbre, densité, inspection et tri. |
| `ui.processes.select` | Sélectionner, ajouter ou retirer des lignes de processus. |
| `ui.processes.expand` | Déplier ou replier une branche de processus associés. |
| `ui.processes.inspect` | Ouvrir un rapport avancé de processus. |
| `ui.processes.trust` | Lire les éléments de confiance locale d’un processus. |
| `ui.processes.open_location` | Localiser son fichier dans l’Explorateur. |
| `ui.processes.copy` | Copier son chemin ou son nom/PID. |
| `ui.performance.configure` | Régler vue, colonnes, disposition en cartes/lignes et graphes des cœurs CPU. |
| `ui.performance.history` | Lire jusqu’à 120 points déjà mesurés pour une courbe. |
| `ui.window.set` | Ouvrir ou fermer le tableau de bord ou un graphique détaché. |
| `ui.pause` | Suspendre ou reprendre la collecte affichée. |
| `ui.scale` | Régler le zoom du texte de 100 à 170 %. |

L’historique lit les échantillons existants ; il n’ajoute pas d’enregistreur d’archives. Les options de lancement du thème et de la densité ne deviennent pas des réglages à chaud par ces opérations. Consultez [l’accès distant du CLI](doc:cli#remote) pour un exemple commençant par le schéma, et les [profils MCP](doc:mcp#profiles) pour le modèle de droits.


# CyWinTask


CyWinTask est un gestionnaire de tâches Windows x64 pour inspecter les processus et suivre l’activité CPU, mémoire, GPU, disque et réseau. Commencez par une vue d’ensemble, repérez les processus concernés, puis examinez leur identité et leurs mesures.

## Commencer ici {#getting-started}

- [Installer et relever les premières mesures](doc:quickstart).
- [Analyser un ralentissement](doc:investigate-slowdown) avec un exercice guidé court.
- [Comprendre l’activité GPU](doc:investigate-gpu), notamment la mémoire partagée et les groupes de processus.
- [Résoudre une mesure absente ou un problème de connexion](doc:troubleshooting).

## Choisir une tâche {#choose-a-task}

Cette carte relie les principales analyses. Faites défiler normalement pour poursuivre la lecture ; choisissez **Explorer le graphe** pour déplacer et zoomer la carte, ou suivez les mêmes liens dans sa vue textuelle.

```graph
{"id":"task-map","nodes":[{"id":"start","title":"Quel est votre besoin ?","description":"Choisir le symptôme ou la tâche à examiner.","x":0,"y":100,"outputs":[{"id":"next","label":"Choisir","type":"exec"}]},{"id":"slow","title":"Un ordinateur lent","description":"Comparer les charges, puis inspecter un processus.","x":330,"y":0,"inputs":[{"id":"in","label":"Début","type":"exec"}],"link":"doc:investigate-slowdown#getting-started"},{"id":"gpu","title":"L’activité GPU","description":"Distinguer les mesures du processus, de la branche et de l’adaptateur.","x":330,"y":160,"inputs":[{"id":"in","label":"Début","type":"exec"}],"link":"doc:investigate-gpu#getting-started"},{"id":"missing","title":"Une mesure absente","description":"Vérifier la collecte, les droits et la disponibilité des capteurs.","x":330,"y":320,"inputs":[{"id":"in","label":"Début","type":"exec"}],"link":"doc:troubleshooting#missing-readings"}],"links":[{"from":["start","next"],"to":["slow","in"]},{"from":["start","next"],"to":["gpu","in"]},{"from":["start","next"],"to":["missing","in"]}]}
```

## À quoi servent les pages ? {#pages}

| Page de l’application | Utilité |
| --- | --- |
| Processus | Rechercher, trier, inspecter une tâche et examiner les processus associés. |
| Performance | Comparer les ressources et lire jusqu’à 60 secondes d’historique mesuré. |
| Températures | Inspecter les capteurs disponibles ou un journal CSV HWiNFO distinct. |
| Système | Consulter l’inventaire CPU, mémoire, carte mère et GPU. |
| Assistant | Demander à un fournisseur configuré d’utiliser les opérations autorisées. |
| Console | Conserver une session CMD ou PowerShell locale entre les commandes. |

## Version et limites {#limits}

Ce manuel décrit CyWinTask 0.12.0, en éditions installée et portable autonome. Les mises à jour utilisent le dépôt GitHub configuré en HTTPS et les SHA-256, sans signature Ed25519. Les compteurs et capteurs disponibles dépendent de Windows, du matériel, des pilotes et des droits. Une mesure absente ne prouve pas une activité nulle.

CyWinTask ne remplace pas le Gestionnaire de tâches Windows ni ses raccourcis. L’historique des applications, la gestion du démarrage et celle des services ne sont pas encore inclus. Sa note de confiance locale décrit des observations sur un fichier et ne constitue pas un verdict antivirus. CyWinTask est sous licence GNU AGPL v3.0 ; les composants tiers conservent leurs propres conditions.

## Lire ce manuel {#reader}

Utilisez l’arbre, le sommaire de la page et les liens précédent/suivant pour parcourir un sujet. **Ctrl+K** recherche dans le manuel. Le sélecteur de langue conserve la page et la section explicite lors du passage entre anglais et français. Les schémas et images peuvent être agrandis dans le lecteur ; **Échap** ferme cette vue. **Mon espace** rassemble favoris et notes. Leur conservation dépend du stockage local autorisé par le navigateur ; exportez vos données personnelles avant de fermer si ce stockage est indisponible.

Dans l’édition portable autonome, réglages et historique restent dans son propre dossier `UserData` ; les chemins des copies installées ne changent pas. Voir [stockage portable et déplacement](doc:updates#portable).


# Lire les graphiques de performance


## Comparer les ressources {#getting-started}

Ouvrez **Performance** (**Ctrl+2**) et attendez les premiers échantillons. Les cartes compactes réunissent CPU, mémoire physique, mémoire virtuelle engagée, disques, réseau et GPU. Choisissez des lignes pleine largeur pour gagner de la place, sélectionnez une ressource pour ses détails ou détachez un graphique afin de le comparer à une autre vue.

```image
{"id":"performance-dashboard","src":"assets/performance.png","alt":"Tableau de bord Performance de CyWinTask avec historiques CPU, mémoire, GPU, disque et réseau, capturé avec des mesures de démonstration fictives et une interface en anglais.","controls":"minimal"}
```

Cette ancienne capture de `--demo` illustre les graphiques avec des mesures fictives. Les versions actuelles utilisent une barre latérale à la place de la navigation supérieure visible ici. Les mesures ne constituent pas une référence pour votre matériel.

## Interpréter une courbe {#graphs}

Lisez l’échelle et l’unité avant de comparer les hauteurs. Survolez pour obtenir une valeur et utilisez les repères temporels pour comparer le même intervalle. L’historique contient jusqu’à 60 secondes d’échantillons mesurés ; une ressource nouvellement ouverte peut demander un délai pour accumuler des données. Un pic bref se distingue d’une charge durable. **Mettre en pause** suspend la collecte pour l’inspection ; reprenez-la avant une nouvelle comparaison.

| Mesure | Signification |
| --- | --- |
| Mémoire physique | RAM utilisée par rapport à la capacité physique installée ou disponible. |
| Mémoire virtuelle engagée | Engagements mémoire ; il s’agit d’une quantité différente de l’utilisation de RAM physique. |
| Pourcentage GPU | Activité exposée par les compteurs GPU disponibles ; un processus utilise son moteur le plus chargé. |
| Absent / indisponible | Aucune mesure exploitable ; ne pas l’interpréter comme un zéro. |
| Zéro mesuré | Zéro valide fourni par un compteur ou capteur disponible. |

## Origine des mesures {#measurement-sources}

CyHWInfo fournit l’activité CPU/RAM, la télémétrie GPU et les capteurs avancés disponibles ; les compteurs Windows servent de repli. Le collecteur de processus séparé fournit les mesures des processus. Ce schéma explique pourquoi une température absente peut coexister avec un tableau des processus fonctionnel.

```diagram
{"type":"flow","title":"Deux parcours de mesure","description":"Les mesures des processus et les capteurs matériels avancés ont des dépendances distinctes et se rejoignent dans l’interface.","nodes":[{"id":"process","label":"Collecteur de processus Windows","x":0,"y":0},{"id":"sensors","label":"CyHWInfo et capteurs disponibles","x":0,"y":150},{"id":"ui","label":"Vues de CyWinTask","x":330,"y":70}],"edges":[{"from":"process","to":"ui","label":"Processus"},{"from":"sensors","to":"ui","label":"Capteurs"}]}
```

Pour les prérequis des capteurs, consultez [matériel et températures](doc:hardware). Pour passer des mesures à une analyse, suivez [le tutoriel sur les ralentissements](doc:investigate-slowdown).


# Inspecter les processus


## Rechercher et sélectionner {#getting-started}

Ouvrez **Processus** (**Ctrl+1**). **Ctrl+F** active la recherche par nom ou PID. Cliquez sur l’en-tête d’une colonne pour trier, puis de nouveau pour inverser l’ordre. Les filtres de type et le regroupement facultatif permettent de réduire la liste. Effacez la recherche et les filtres lorsqu’une tâche connue semble absente.

Sélectionnez une ligne pour afficher le panneau d’inspection. Utilisez **Ctrl** pour ajouter ou retirer des sélections et **Maj** pour une plage. Le clic droit propose les actions disponibles ; les détails avancés apportent davantage d’informations lorsque Windows l’autorise. Les processus protégés peuvent masquer leur chemin, leur icône ou leurs modules.

```image
{"id":"process-table","src":"assets/processes.png","alt":"Ancienne disposition de Processus dans CyWinTask, avec arbre de processus associés, colonnes de ressources et inspection sous le tableau, données fictives et interface en anglais.","controls":"minimal"}
```

Cette ancienne capture de l’application utilise `--demo` : noms de processus et mesures sont fictifs. Les versions actuelles utilisent une barre latérale et placent l’inspection à côté du tableau. La capture illustre les relations entre processus et les colonnes de ressources, pas les mesures d’un ordinateur réel.

## Lire l’arborescence {#process-tree}

Dépliez un parent pour voir les enfants associés. En liste plate, la colonne GPU mesure le processus seul. Dans l’arbre, le parent inclut l’activité GPU de ses descendants. N’additionnez pas le total de branche à la valeur de chaque enfant : cela compterait deux fois la même activité. Le pourcentage GPU correspond au moteur le plus chargé, pas à la somme de tous les moteurs. Consultez le [tutoriel GPU](doc:investigate-gpu).

## Comprendre la confiance {#trust}

La note de confiance repose sur la vérification Authenticode locale et l’emplacement de l’exécutable. La vérification se fait en arrière-plan sans requête de révocation en ligne ; les signatures par catalogue Windows peuvent ne pas être confirmées. Survolez la note ou consultez l’inspection pour lire les éléments disponibles. Une note absente ou faible ne prouve pas qu’un fichier est malveillant, et une note élevée ne prouve pas qu’il est sûr.

## Choisir une action {#actions}

Utilisez l’inspection ou le menu contextuel pour copier l’identité, localiser l’exécutable ou consulter les détails. Préférez la fermeture normale d’une application lors de l’analyse d’un ralentissement. Arrêter un processus peut faire perdre son travail non enregistré.

Pour un arrêt manuel, CyWinTask demande confirmation et revérifie le PID et la date de création avant d’agir. Un PID réutilisé ne doit pas viser un autre processus. Les enfants ne sont jamais arrêtés implicitement. Les droits automatisés varient selon le [profil MCP](doc:mcp#profiles) ; Free et Jeton seul exposent l’arrêt sans la confirmation supplémentaire des profils contrôlés.


# Installer et démarrer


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


# Référence des raccourcis et du lancement


## Raccourcis de l’application {#shortcuts}

| Touches | Action |
| --- | --- |
| Ctrl+1 / Ctrl+2 | Processus / Performance. |
| Ctrl+3 / Ctrl+4 | Assistant / Console. |
| Ctrl+5 / Ctrl+6 | Températures / Système. |
| Ctrl+F dans Processus | Activer la recherche de processus. |
| Ctrl+clic / Maj+clic | Inverser une sélection / sélectionner une plage. |
| Ctrl++ / Ctrl+- | Augmenter / réduire le zoom du texte. |
| Ctrl+0 | Rétablir le zoom du texte à 115 %. |

Dans ce manuel, **Ctrl+K** ouvre la recherche et **Échap** ferme les médias agrandis et dialogues. Dans un graphe en cours d’exploration, Échap quitte d’abord l’exploration. Les raccourcis de l’application et du lecteur appartiennent à leurs fenêtres respectives.

## Options de lancement {#launch-options}

Lancez depuis le dossier d’installation. Ces options sélectionnent des vues existantes ; elles n’installent pas les dépendances.

| Argument | Effet |
| --- | --- |
| `--performance` / `--performance-details` | Ouvrir Performance / sa vue détaillée. |
| `--assistant` | Ouvrir l’Assistant. |
| `--console` | Ouvrir la Console. |
| `--temperatures` / `--system-info` | Ouvrir Températures / Système. |
| `--mcp-local PORT` | Démarrer le serveur MCP local de l’instance graphique ; `0` demande un port libre. |
| `--check-updates` | Ouvrir la fenêtre de mise à jour CyInstaller d’une installation gérée. |
| `--theme navy` | Choisir un thème de lancement ; navy est la valeur par défaut. |
| `--density compact` | Utiliser la densité compacte ; confortable est la valeur par défaut. |
| `--demo` | Afficher des données de démonstration fictives ; connexions/actions réelles de l’Assistant désactivées. |

## Termes {#terms}

| Terme | Signification |
| --- | --- |
| PID | Identifiant de processus Windows ; il peut être réutilisé après la fin d’un processus. |
| `created` | Date de création utilisée avec le PID pour distinguer les instances d’un processus. |
| Branche | Processus parent et ses descendants associés. |
| VRAM / mémoire GPU partagée | Mémoire locale dédiée au GPU / mémoire système accessible au GPU. |
| Engagement mémoire | Engagements de mémoire, distincts de la RAM physique utilisée actuellement. |
| MCP | Protocole permettant aux clients externes de découvrir et appeler les outils exposés. |

Revenez à [la présentation](doc:overview#getting-started) pour choisir une autre tâche.


# Console et réglages d’affichage


## Utiliser la Console {#console}

Ouvrez **Console** (**Ctrl+4**) et choisissez CMD ou PowerShell. La session persiste entre les commandes : son dossier courant et son état restent disponibles. Pour une vérification sans modification, saisissez `pwd` dans PowerShell ou `cd` dans CMD ; la sortie indique le dossier courant.

Le shell utilise les droits de l’application. **Effacer l’affichage** efface la sortie visible ; **Redémarrer la session** lance un nouveau shell. **Copier la sortie** récupère le texte affiché. Haut/Bas rappelle l’historique des commandes. Le mode démo n’exécute pas de commandes réelles. Si la session est indisponible, redémarrez-la et vérifiez que le shell choisi est installé.

## Langue et zoom {#display}

Choisissez English ou Français dans la barre latérale. Le zoom du texte va de 100 à 170 % ; **Ctrl++** l’augmente, **Ctrl+-** le réduit et **Ctrl+0** rétablit 115 %. Dans une fenêtre étroite, utilisez **Affichage et langue**. La langue et le zoom sont enregistrés sous `HKCU\Software\CyWinTask`.

## Options de lancement {#launch-options}

Le thème et la densité se choisissent au lancement, sans changement à chaud. Par exemple, depuis le dossier de l’application :

```powershell
.\CyWinTask.exe --performance --theme navy --density compact
```

Cet exemple ouvre Performance avec le thème navy et la densité compacte. Consultez [la référence des raccourcis et du lancement](doc:reference) pour les autres pages. Le thème, le zoom et la langue du manuel appartiennent au lecteur ; ils ne configurent pas CyWinTask.

Dans l’édition portable autonome, réglages et historique restent dans son propre dossier `UserData` ; les chemins des copies installées ne changent pas. Voir [stockage portable et déplacement](doc:updates#portable).


# Résolution de problèmes


## Démarrage ou tableau des processus vide {#startup}

**Symptôme :** la collecte échoue ou aucun processus n’apparaît après le lancement. Vérifiez que tout le ZIP est extrait, avec `bridge` à côté de l’exécutable. Effacez les filtres de recherche/type et reprenez la collecte si elle est en pause. Le premier échantillon demande un délai. Restaurez les fichiers absents en extrayant de nouveau tout le paquet de confiance. **Réussite :** le tableau se remplit et de nouveaux échantillons arrivent.

## Mesures ou températures absentes {#missing-readings}

**Symptôme :** un champ affiche indisponible ou un tiret. Distinguez d’abord donnée absente et zéro mesuré. Ouvrez la ressource concernée et laissez arriver les échantillons. Pour les capteurs avancés, vérifiez le runtime .NET 8, le dossier `cyhwinfo-lhm` et la prise en charge matérielle/pilote du capteur. Certains demandent PawnIO installé explicitement ; redémarrer en administrateur peut améliorer l’accès sans garantir la prise en charge. **Réussite :** les capteurs compatibles retournent des mesures, les autres restent clairement indisponibles. Les mesures natives peuvent fonctionner indépendamment.

## Les valeurs GPU divergent {#gpu}

Vérifiez le nom d’adaptateur, l’intervalle et le périmètre : un processus ou une branche. Le pourcentage du moteur le plus chargé n’est pas une somme additionnable. Un même PID peut légitimement apparaître sur plusieurs adaptateurs. Distinguez mémoires locale, partagée et engagée. **Réussite :** les valeurs comparées ont le même périmètre et la même unité ; un compteur non pris en charge reste indisponible. Consultez [l’exercice GPU](doc:investigate-gpu).

## Identité, confiance ou échec d’arrêt {#process}

Un processus protégé peut masquer son chemin ou ses modules. Une signature par catalogue non confirmée peut réduire la confiance locale sans établir de malveillance. Si un arrêt signale un processus introuvable ou un PID réutilisé, actualisez la liste et inspectez l’identité actuelle ; ne réessayez pas avec une ancienne date de création. En automatisation contrôlée, vérifiez droits, confirmation et arguments requis. **Réussite :** vous disposez d’éléments d’identité actuels et soit d’une action autorisée, soit d’un refus clair lié aux droits ou à l’identité.

## L’Assistant ne se connecte pas ou n’appelle pas d’outils {#assistant}

Vérifiez que le fournisseur fonctionne et est joignable, que le modèle existe et que sa variable de clé d’environnement est configurée. Utilisez **Détecter** au besoin, puis **Connecter**. Vérifiez la prise en charge des outils par le modèle, les droits de l’opération et l’activation éventuelle du mode démo. **Réussite :** une réponse progressive ou une erreur explicite apparaît ; un résultat d’outil doit contenir des éléments actuels, pas seulement une affirmation d’exécution.

## Connexion MCP ou permission refusée {#mcp}

Recopiez l’adresse actuelle après un redémarrage de serveur/profil, y compris `/mcp`. Utilisez le jeton pour les seuls profils qui le demandent. En cas de refus contrôlé, inspectez `permissions.list` et les cases de l’Assistant. Si `ui.*` manque, connectez-vous à l’instance graphique plutôt qu’au collecteur CLI indépendant. Stdio et `/v1` ont des règles distinctes. **Réussite :** la découverte fonctionne et une lecture autorisée renvoie un résultat. Consultez [profils et transports](doc:mcp).

## Mise à jour indisponible ou en échec {#updates}

Vérifiez le moteur `_cyinstall` de la copie et lisez le panneau d’erreur. Installations et portables complets se mettent à jour par leur propre moteur. Une compilation brute de développement n’a pas d’updater géré. Réessayez après une panne réseau ; un payload altéré doit être refusé. Une ancienne installation locale Ed25519 ne peut revenir au mode GitHub par une mise à jour ordinaire : suivez [migration et récupération](doc:updates#migration). **Réussite :** une mise à jour vérifiée démarre, ou l’erreur précise reste visible sans modifier les données ni une autre copie.

## Le manuel ou les notes ne se chargent pas {#manual}

Conservez `Documentation.html` et son dossier `DocData` complet ensemble. Ouvrez directement le HTML. Si une ancienne copie manque d’images ou de scripts, remplacez tout le dossier exporté. Si notes et favoris ne durent que la session, le navigateur peut refuser le stockage local : exportez vos données personnelles avant de fermer. **Réussite :** pages, images, schémas, liens du graphe et deux langues s’ouvrent localement. Le dossier doit rester disponible pour les favoris existants vers le manuel.

Dans l’édition portable autonome, réglages et historique restent dans son propre dossier `UserData` ; les chemins des copies installées ne changent pas. Voir [stockage portable et déplacement](doc:updates#portable).


# Installer, migrer et mettre à jour


## Quelle version est installée ? {#getting-started}

CyWinTask 0.12.0 introduit l’installation CyInstaller et les mises à jour portables autonomes. Téléchargez la [release Windows x64](https://github.com/MrMybal/CyWinTask/releases/tag/v0.13.0). La version de l’application est distincte de celle du moteur CyInstaller, 0.1.0.

## Migrer une ancienne installation {#migration}

Le setup hors ligne propose le périmètre personnel dans `%LOCALAPPDATA%\Programs\CyWinTask` ; le périmètre machine propose `%ProgramFiles%\CyWinTask` et nécessite une élévation. Vous pouvez choisir un autre emplacement avec les permissions nécessaires. Le dossier final proposé porte toujours le nom `CyWinTask`. Une destination de première installation doit être vide.

1. Fermez l’ancienne application et sauvegardez réglages et historique hors des dossiers du programme. Vérifiez la restauration de la sauvegarde.
2. Si une installation Inno Setup occupe la cible proposée, utilisez sa procédure vérifiée de désinstallation/migration en conservant les données, puis vérifiez que la cible est disponible. Faites-le avant de lancer le nouveau setup : ses hooks de migration ne peuvent pas vider une cible ancienne déjà occupée. Ne supprimez pas de fichiers utilisateur non identifiés et n’inventez pas de suffixe pour contourner le refus.
3. Installez le nouveau setup de confiance dans le dossier normal ou une autre destination vide de votre choix, puis vérifiez l’application et vos réglages. Si l’ancienne installation se trouve ailleurs, vérifiez que son désinstalleur ne peut retirer la nouvelle destination ni les données partagées avant de la supprimer.

Les premiers paquets 0.12.0 proposaient `CyWinTask-CyInstaller`. La correction du dossier par défaut ne déplace aucune installation gérée : son moteur continue d’utiliser le chemin, le périmètre et l’identité enregistrés. Vous pouvez la conserver à cet emplacement. Pour changer d’emplacement, sauvegardez les données, fermez l’application, désinstallez-la avec son propre moteur CyInstaller en **conservant config/data**, puis réinstallez le setup de confiance corrigé dans le même périmètre. Vérifiez la nouvelle copie avant de retirer les sauvegardes. Ne renommez jamais manuellement un dossier installé et ne réécrivez ni reçus ni chemins de registre. Le déplacement d’un portable suit la procédure distincte ci-dessous.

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
