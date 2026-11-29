---
id: overview
title: CyWinTask
description: Comprendre l’activité du système et choisir le bon parcours d’analyse.
section: Manuel
order: 0
sourceRevision: 2
previous:
next: quickstart
---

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
