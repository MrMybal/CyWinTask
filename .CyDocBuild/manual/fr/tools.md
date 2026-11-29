---
id: tools
title: Console et réglages d’affichage
description: Utiliser un shell local persistant et régler langue, zoom et options de lancement.
section: Outils
order: 110
sourceRevision: 2
previous: operations
next: updates
---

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
