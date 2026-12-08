---
id: m2
title: Bien formuler ses demandes
duration: 20 min
objectives:
  - Construire une demande (un « prompt ») complète et précise
  - Utiliser le contexte, les exemples et le format attendu pour fiabiliser le résultat
  - Itérer et faire vérifier plutôt que de tout attendre d'un seul essai
---

## Pourquoi la formulation change tout

Un modèle de langage ne connaît ni votre métier, ni votre interlocuteur, ni vos attentes implicites. Une demande vague (« fais-moi un mail pour le client ») donne un résultat générique, qu'il faudra entièrement réécrire. Une demande précise donne un premier jet presque utilisable.

Bien formuler n'est pas une technique d'expert : c'est **donner au modèle les informations qu'on donnerait à un nouveau collègue** à qui l'on confie la tâche. Plus le contexte est clair, moins le modèle a besoin de deviner, et moins il invente.

## Les cinq ingrédients d'une bonne demande

Une demande efficace contient en général :

1. **Le rôle** : « Tu es chargé de clientèle dans une PME industrielle. » Le rôle oriente le vocabulaire et le niveau d'expertise.
2. **Le contexte** : la situation, le public visé, ce qui s'est passé avant. « Le client attend une pièce depuis trois semaines ; le retard vient de notre fournisseur. »
3. **La tâche** : un verbe d'action précis. « Rédige un courriel d'excuses qui propose une solution. »
4. **Les contraintes** : longueur, ton, éléments obligatoires ou interdits. « 120 mots maximum, ton professionnel et chaleureux, ne promets pas de date sans réserve. »
5. **Le format de sortie** : liste, tableau, plan, objet + corps du courriel, JSON. « Donne d'abord l'objet du courriel, puis le texte. »

Il n'est pas obligatoire de tout mettre à chaque fois, mais il est rare qu'une demande professionnelle soit bonne sans contexte ni format.

## Donner des exemples et des documents de référence

**Les exemples** sont l'un des moyens les plus efficaces pour obtenir le style voulu. Montrer un ou deux exemples de ce que l'on attend (un compte rendu type, une réponse client réussie) aide le modèle à reproduire la structure et le ton. On parle de demande « avec exemples » (*few-shot*).

**Les documents de référence** permettent de limiter les inventions : collez le texte source (s'il ne contient pas de données confidentielles, voir le module 3) et demandez explicitement : « Réponds uniquement à partir du texte fourni. Si l'information n'y figure pas, dis-le. »

Cette consigne simple réduit fortement les hallucinations, parce qu'elle autorise le modèle à répondre « je ne sais pas ».

## Itérer : la conversation est un outil de travail

Le premier résultat est rarement le bon. Plutôt que de recommencer de zéro, **affinez dans la conversation** :

- « Plus court, et supprime le jargon technique. »
- « Garde la structure mais adapte le ton pour un directeur financier. »
- « Propose trois variantes d'accroche. »
- « Qu'est-ce qui manque dans ce plan pour un public débutant ? »

Pour une tâche complexe, **découpez-la en étapes** : d'abord le plan, puis chaque partie, puis la relecture. Le modèle fait moins d'erreurs sur des étapes courtes et vous gardez la main sur la direction.

## Faire vérifier et se relire

Le modèle peut aussi aider à contrôler son propre travail, à condition de le lui demander explicitement :

- « Relis ta réponse et signale les affirmations que je dois vérifier. »
- « Liste les hypothèses que tu as faites. »
- « Quelles sont les limites de cette analyse ? »

Ce contrôle ne remplace pas votre relecture : il la guide. Avant d'envoyer ou de publier, vérifiez toujours les chiffres, les noms, les dates, les références réglementaires et le ton. **Vous signez le résultat, pas l'IA.**

## Les erreurs les plus fréquentes

- **Demande trop vague** : « Aide-moi pour la réunion. » → précisez l'objectif, les participants, la durée et le livrable attendu.
- **Trop de tâches à la fois** : un seul message qui demande d'analyser, de résumer, de traduire et de mettre en forme. → découpez.
- **Aucun format demandé** : on obtient un long paragraphe difficile à réutiliser. → demandez un tableau, une liste ou un plan.
- **Coller des données sensibles** : noms de clients, données de santé, salaires, informations stratégiques dans un outil non validé. → anonymisez ou utilisez l'outil autorisé (module 3).
- **Croire la première réponse** : surtout pour un chiffre, une date ou une référence juridique. → demandez la source et vérifiez.
