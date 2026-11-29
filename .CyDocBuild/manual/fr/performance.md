---
id: performance
title: Lire les graphiques de performance
description: Comparer les historiques et interpréter les valeurs absentes ou qui se recoupent.
section: Manuel
parent: overview
order: 40
sourceRevision: 1
previous: investigate-slowdown
next: investigate-gpu
---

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
