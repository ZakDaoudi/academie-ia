# Fiche système — Académie IA

## Finalité

Aider des collaborateurs non spécialistes à comprendre et utiliser l'IA générative de façon
utile et sûre. Deux fonctions utilisent un modèle de langage : le **tuteur** (questions sur le
cours) et l'**évaluation de l'atelier** (retour sur une demande rédigée par l'apprenant).

## Hors périmètre

- Aucune décision concernant une personne : les scores sont des retours pédagogiques, pas une
  évaluation professionnelle. Ils ne doivent pas servir à évaluer, classer ou sanctionner.
- Pas de conseil juridique : le module 3 présente le cadre ; il ne remplace pas un juriste ou
  le DPO.

## Modèles

| Usage | Modèle | Paramètres |
|---|---|---|
| Tuteur, évaluation de l'atelier | Azure OpenAI `gpt-5.4-mini` | effort de raisonnement « low », sortie JSON stricte |
| Recherche sémantique | Azure OpenAI `text-embedding-3-small` | index calculé au démarrage, mis en cache |

## Maîtrise des risques

| Risque | Mesure |
|---|---|
| Réponse inventée | Réponse limitée aux extraits fournis ; citations obligatoires et vérifiées par le code ; refus explicite sinon |
| Fuite de données personnelles | Détection avant appel au modèle (blocage) ; avertissement dans l'interface ; aucune conservation des textes saisis |
| Injection d'instructions | Contenu de référence et saisie séparés dans le message ; sortie contrainte par un schéma ; aucune action ni outil |
| Contenu malveillant affiché | Sorties du modèle insérées en texte brut ; CSP stricte |
| Coût / abus | Limite par IP, plafond quotidien, longueur des saisies bornée, suivi des jetons consommés |
| Indisponibilité du modèle | Mode dégradé : extraits du cours pour le tuteur, heuristique pour l'atelier |

## Évaluation

- Recherche : 23 questions de référence, rappel@3 = 0,91, MRR = 0,86 (lexical seul) ; seuil
  bloquant en CI : 0,85.
- Tuteur et atelier : tests automatisés avec modèle simulé (citations invalides écartées,
  notes bornées, blocage des données personnelles).

## Supervision

- Version déployée exposée sur `/version` ; journal des erreurs du conteneur.
- Consommation de jetons enregistrée par jour (table `llm_usage`).
