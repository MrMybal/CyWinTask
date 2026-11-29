---
id: hardware
title: Matériel et températures
description: Examiner les processus GPU, les capteurs disponibles et l’inventaire matériel.
section: Manuel
parent: performance
order: 60
sourceRevision: 2
previous: investigate-gpu
next: assistant
---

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
