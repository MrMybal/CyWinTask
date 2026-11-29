---
id: investigate-gpu
title: Tutoriel — expliquer l’activité GPU
description: Comparer un adaptateur et ses processus sans additionner des compteurs incompatibles.
section: Manuel
parent: performance
order: 50
sourceRevision: 1
previous: performance
next: hardware
---

## Objectif et préparation {#getting-started}

Identifiez un adaptateur et les processus qui l’utilisent. Il faut des compteurs GPU Windows disponibles et une activité graphique en cours. Si un compteur manque, le résultat utile consiste à identifier cette limite ; un tiret ne signifie pas que l’application n’utilise aucun GPU.

## Comparer les vues {#steps}

```steps
{"items":[{"title":"Choisir l’adaptateur","body":"Ouvrez **Performance**, choisissez un GPU et relevez son nom d’adaptateur, sa charge et ses mesures mémoire disponibles.","result":"Vous disposez d’une référence à l’échelle de l’adaptateur pour l’intervalle actuel."},{"title":"Trouver ses processus","body":"Ouvrez **Processus → Processus GPU**. Retrouvez le même groupe d’adaptateur et triez par GPU ou mémoire. Un clic inspecte la ligne ; un double-clic la retrouve dans la liste principale.","result":"Vous pouvez associer un processus à l’adaptateur. Un PID sur deux adaptateurs représente deux associations, pas nécessairement un doublon erroné."},{"title":"Vérifier le périmètre","body":"Comparez la valeur GPU en liste plate à son arbre de processus associés. La valeur plate concerne un seul processus ; la valeur du parent dans l’arbre inclut ses descendants.","result":"Vous pouvez expliquer quelle valeur représente une tâche et laquelle représente une branche."},{"title":"Séparer les compteurs mémoire","body":"Lisez VRAM locale, mémoire GPU partagée et mémoire GPU engagée comme des quantités distinctes. Comparez le même type de mesure sur un intervalle proche.","result":"Vous évitez de traiter la RAM partagée comme de la VRAM dédiée ou d’additionner des totaux qui se recoupent."}]}
```

## Expliquer un écart {#result}

Un parent hypothétique à 20 % et un enfant à 15 % n’impliquent pas 35 % pour la branche : la mesure du parent dans l’arbre inclut déjà ses descendants. Le pourcentage du moteur le plus chargé n’est pas un total additionnable de tous les moteurs. Les instants d’échantillonnage, le périmètre de l’adaptateur et les compteurs absents peuvent aussi expliquer les différences entre vues.

Pour les températures absentes, consultez les [prérequis matériels](doc:hardware#performance-and-sensors). Pour un compteur GPU absent, suivez le [dépannage](doc:troubleshooting#gpu).
