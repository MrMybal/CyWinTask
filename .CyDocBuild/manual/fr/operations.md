---
id: operations
title: Référence des opérations
description: Retrouver les mesures et commandes publiques exposées par le chat, le CLI et MCP.
section: Outils
parent: assistant
order: 100
sourceRevision: 1
previous: mcp
next: tools
---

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
