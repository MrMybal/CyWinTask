---
id: reference
title: Référence des raccourcis et du lancement
description: Retrouver les touches de navigation, les arguments de lancement et les termes courants.
section: Aide
order: 140
sourceRevision: 1
previous: troubleshooting
next:
---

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
