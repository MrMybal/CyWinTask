---
id: investigate-slowdown
title: Tutoriel — analyser un ralentissement
description: Passer d’une charge durable à l’identité vérifiée d’un processus.
section: Manuel
parent: processes
order: 30
sourceRevision: 1
previous: processes
next: performance
---

## Objectif et préparation {#getting-started}

Repérez la ressource occupée et le processus à examiner davantage. Lancez CyWinTask avec la collecte réelle, laissez les mesures actives et reproduisez une activité familière. Cet exercice ne nécessite pas de droits administrateur et n’arrête aucun processus. Le mode démo sert à apprendre les commandes, mais ses valeurs fictives ne permettent pas de diagnostiquer votre ordinateur.

## Suivre les indices {#steps}

```steps
{"items":[{"title":"Repérer une activité durable","body":"Ouvrez **Performance** avec **Ctrl+2**. Observez plusieurs échantillons CPU, mémoire, disque, réseau et GPU. Lisez les unités et l’échelle temporelle.","result":"Vous pouvez nommer une ressource durablement active, ou constater que le ralentissement ne coïncide pas avec un pic de ressources.","troubleshooting":"Si les courbes n’avancent pas, reprenez la collecte. Pour les valeurs absentes, suivez [mesures indisponibles](doc:troubleshooting#missing-readings)."},{"title":"Inspecter un candidat","body":"Ouvrez **Processus**, triez selon la colonne CPU, mémoire ou GPU pertinente et sélectionnez une ligne. Pour un symptôme disque/réseau, gardez la vue globale comme contexte ; ne supposez pas que le tableau attribue les entrées/sorties à chaque processus.","result":"L’inspection présente un candidat identifiable, avec son PID et les informations disponibles sur l’exécutable."},{"title":"Vérifier l’activité associée","body":"Dépliez sa branche de processus associés et comparez les enfants. Pour le GPU, comparez liste plate et arbre avec [le tutoriel GPU](doc:investigate-gpu).","result":"Vous distinguez la tâche sélectionnée de ses enfants et évitez de compter deux fois une branche."},{"title":"Comparer après un changement normal","body":"Si cela convient, enregistrez le travail puis fermez normalement l’application soupçonnée. Revenez à **Performance** et observez de nouveaux échantillons sur un intervalle comparable.","result":"Vous pouvez indiquer si l’activité a diminué. Une corrélation est un indice à examiner, pas la preuve d’un défaut."}]}
```

## Formuler une observation utile {#result}

Par exemple : « Pendant la copie d’un fichier, l’activité disque est restée élevée ; après la copie, elle a diminué. » Précisez la ressource, l’intervalle et le changement visible. Un nom de processus ou une note de confiance ne suffit pas à expliquer un ralentissement. En l’absence de charge durable, examinez le travail effectué et les mesures disponibles avant de décider d’arrêter quoi que ce soit.
