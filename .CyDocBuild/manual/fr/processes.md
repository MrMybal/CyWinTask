---
id: processes
title: Inspecter les processus
description: Rechercher, trier et identifier les processus avant de choisir une action.
section: Manuel
parent: overview
order: 20
sourceRevision: 1
previous: quickstart
next: investigate-slowdown
---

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
