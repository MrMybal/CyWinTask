---
id: assistant
title: Utiliser l’Assistant
description: Connecter un fournisseur, choisir les droits des outils et gérer l’historique du chat.
section: Outils
order: 70
sourceRevision: 2
previous: hardware
next: cli
---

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
