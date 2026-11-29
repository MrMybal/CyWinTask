---
id: troubleshooting
title: Résolution de problèmes
description: Partir d’un symptôme, vérifier sa cause et reconnaître une résolution réussie.
section: Aide
order: 130
sourceRevision: 2
previous: updates
next: reference
---

## Démarrage ou tableau des processus vide {#startup}

**Symptôme :** la collecte échoue ou aucun processus n’apparaît après le lancement. Vérifiez que tout le ZIP est extrait, avec `bridge` à côté de l’exécutable. Effacez les filtres de recherche/type et reprenez la collecte si elle est en pause. Le premier échantillon demande un délai. Restaurez les fichiers absents en extrayant de nouveau tout le paquet de confiance. **Réussite :** le tableau se remplit et de nouveaux échantillons arrivent.

## Mesures ou températures absentes {#missing-readings}

**Symptôme :** un champ affiche indisponible ou un tiret. Distinguez d’abord donnée absente et zéro mesuré. Ouvrez la ressource concernée et laissez arriver les échantillons. Pour les capteurs avancés, vérifiez le runtime .NET 8, le dossier `cyhwinfo-lhm` et la prise en charge matérielle/pilote du capteur. Certains demandent PawnIO installé explicitement ; redémarrer en administrateur peut améliorer l’accès sans garantir la prise en charge. **Réussite :** les capteurs compatibles retournent des mesures, les autres restent clairement indisponibles. Les mesures natives peuvent fonctionner indépendamment.

## Les valeurs GPU divergent {#gpu}

Vérifiez le nom d’adaptateur, l’intervalle et le périmètre : un processus ou une branche. Le pourcentage du moteur le plus chargé n’est pas une somme additionnable. Un même PID peut légitimement apparaître sur plusieurs adaptateurs. Distinguez mémoires locale, partagée et engagée. **Réussite :** les valeurs comparées ont le même périmètre et la même unité ; un compteur non pris en charge reste indisponible. Consultez [l’exercice GPU](doc:investigate-gpu).

## Identité, confiance ou échec d’arrêt {#process}

Un processus protégé peut masquer son chemin ou ses modules. Une signature par catalogue non confirmée peut réduire la confiance locale sans établir de malveillance. Si un arrêt signale un processus introuvable ou un PID réutilisé, actualisez la liste et inspectez l’identité actuelle ; ne réessayez pas avec une ancienne date de création. En automatisation contrôlée, vérifiez droits, confirmation et arguments requis. **Réussite :** vous disposez d’éléments d’identité actuels et soit d’une action autorisée, soit d’un refus clair lié aux droits ou à l’identité.

## L’Assistant ne se connecte pas ou n’appelle pas d’outils {#assistant}

Vérifiez que le fournisseur fonctionne et est joignable, que le modèle existe et que sa variable de clé d’environnement est configurée. Utilisez **Détecter** au besoin, puis **Connecter**. Vérifiez la prise en charge des outils par le modèle, les droits de l’opération et l’activation éventuelle du mode démo. **Réussite :** une réponse progressive ou une erreur explicite apparaît ; un résultat d’outil doit contenir des éléments actuels, pas seulement une affirmation d’exécution.

## Connexion MCP ou permission refusée {#mcp}

Recopiez l’adresse actuelle après un redémarrage de serveur/profil, y compris `/mcp`. Utilisez le jeton pour les seuls profils qui le demandent. En cas de refus contrôlé, inspectez `permissions.list` et les cases de l’Assistant. Si `ui.*` manque, connectez-vous à l’instance graphique plutôt qu’au collecteur CLI indépendant. Stdio et `/v1` ont des règles distinctes. **Réussite :** la découverte fonctionne et une lecture autorisée renvoie un résultat. Consultez [profils et transports](doc:mcp).

## Mise à jour indisponible ou en échec {#updates}

Vérifiez le moteur `_cyinstall` de la copie et lisez le panneau d’erreur. Installations et portables complets se mettent à jour par leur propre moteur. Une compilation brute de développement n’a pas d’updater géré. Réessayez après une panne réseau ; un payload altéré doit être refusé. Une ancienne installation locale Ed25519 ne peut revenir au mode GitHub par une mise à jour ordinaire : suivez [migration et récupération](doc:updates#migration). **Réussite :** une mise à jour vérifiée démarre, ou l’erreur précise reste visible sans modifier les données ni une autre copie.

## Le manuel ou les notes ne se chargent pas {#manual}

Conservez `Documentation.html` et son dossier `DocData` complet ensemble. Ouvrez directement le HTML. Si une ancienne copie manque d’images ou de scripts, remplacez tout le dossier exporté. Si notes et favoris ne durent que la session, le navigateur peut refuser le stockage local : exportez vos données personnelles avant de fermer. **Réussite :** pages, images, schémas, liens du graphe et deux langues s’ouvrent localement. Le dossier doit rester disponible pour les favoris existants vers le manuel.

Dans l’édition portable autonome, réglages et historique restent dans son propre dossier `UserData` ; les chemins des copies installées ne changent pas. Voir [stockage portable et déplacement](doc:updates#portable).
