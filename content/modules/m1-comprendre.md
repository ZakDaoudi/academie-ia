---
id: m1
title: Comprendre l'IA générative
duration: 15 min
objectives:
  - Expliquer simplement comment fonctionne un grand modèle de langage
  - Connaître ses forces et ses limites (hallucinations, biais, date de connaissance)
  - Savoir quand l'IA générative est le bon outil, et quand elle ne l'est pas
---

## Ce qu'est (et n'est pas) un grand modèle de langage

Un grand modèle de langage (LLM, *Large Language Model*) est un programme entraîné sur de très grandes quantités de textes pour une tâche simple en apparence : **prédire la suite la plus probable d'un texte**. Le texte est découpé en petits morceaux appelés *tokens* (un mot, une partie de mot ou un signe de ponctuation). À chaque étape, le modèle calcule la probabilité de chaque token possible et en choisit un, puis recommence.

C'est cette mécanique, répétée des milliers de fois, qui produit des réponses fluides, des résumés ou du code. Un LLM ne « consulte » pas une base de faits et ne « comprend » pas au sens humain : il reproduit des régularités statistiques apprises. C'est pourquoi il peut être brillant sur la forme et faux sur le fond.

À retenir : un assistant comme ChatGPT, Copilot, Gemini, Le Chat ou Claude est une interface construite autour d'un LLM, à laquelle l'éditeur ajoute souvent d'autres fonctions (recherche web, lecture de fichiers, mémoire de conversation).

## Les forces : là où l'IA générative fait gagner du temps

L'IA générative est particulièrement utile pour les tâches où **un premier jet de qualité correcte a de la valeur** et où un humain peut vérifier rapidement le résultat :

- reformuler, résumer, traduire ou changer le ton d'un texte ;
- produire un brouillon (courriel, compte rendu, fiche de poste, plan de formation) ;
- structurer des idées : plan, tableau comparatif, liste de questions ;
- expliquer un concept, un message d'erreur ou un document technique ;
- écrire ou corriger du code, des formules de tableur, des requêtes SQL.

Le gain vient de la rapidité du premier jet, pas de l'exactitude garantie. La règle d'or : **l'humain reste responsable du résultat final**.

## Les limites : hallucinations, biais et date de connaissance

**Hallucinations.** Comme le modèle produit le texte le plus plausible, il peut inventer avec aplomb un chiffre, une référence juridique, une citation ou une source qui n'existe pas. Le risque augmente sur les sujets pointus, récents ou peu documentés.

**Date de connaissance.** Un modèle n'apprend rien après la fin de son entraînement. Sans accès à une recherche web ou à vos documents, il ignore les événements récents et les informations internes à votre organisation.

**Biais.** Les textes d'entraînement contiennent des stéréotypes ; le modèle peut les reproduire, par exemple dans une description de poste ou l'évaluation d'un profil.

**Variabilité.** La même question posée deux fois peut donner deux réponses différentes. Pour un usage professionnel, on cherche donc des consignes précises et on vérifie.

**Calcul et logique.** Les modèles récents raisonnent mieux qu'avant, mais peuvent encore se tromper sur un calcul ou un raisonnement long : pour les chiffres qui comptent, on vérifie avec un outil adapté.

## Assistants, RAG et agents : trois façons d'utiliser un LLM

**L'assistant conversationnel** répond à partir de ce qu'il a appris et de ce que vous lui donnez dans la conversation.

**Le RAG** (*Retrieval-Augmented Generation*, génération augmentée par la recherche) ajoute une étape : le système cherche d'abord les passages pertinents dans une base documentaire (procédures internes, contrats, documentation technique), puis demande au modèle de répondre **uniquement à partir de ces passages, en les citant**. C'est la méthode la plus courante pour un assistant d'entreprise fiable. Le tuteur de cette plateforme fonctionne ainsi.

**Les agents** vont plus loin : le modèle peut enchaîner des actions en appelant des outils (rechercher, calculer, interroger une base, remplir un formulaire). Ils sont puissants mais demandent un encadrement plus strict : périmètre limité, validation humaine des actions sensibles, journalisation.

## Le bon réflexe : choisir l'outil adapté à la tâche

Avant d'utiliser l'IA générative, posez-vous trois questions :

1. **Une erreur serait-elle grave ?** Si oui (décision juridique, médicale, financière, RH), l'IA peut aider à préparer, jamais décider seule.
2. **Puis-je vérifier le résultat facilement ?** Un résumé d'un document que vous avez sous les yeux se vérifie vite ; un chiffre « trouvé » par l'IA sans source, non.
3. **Les données que je vais fournir peuvent-elles sortir de l'entreprise ?** Si ce n'est pas le cas, utilisez uniquement l'outil validé par votre organisation (voir le module 3).

Pour des calculs exacts, des règles strictes ou des données de référence, un outil classique (tableur, logiciel métier, base de données) reste souvent préférable. L'IA générative est un excellent assistant, pas une source de vérité.
