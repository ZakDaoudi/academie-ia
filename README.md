# Académie IA

Plateforme d'acculturation à l'IA générative pour les organisations : un parcours de formation
court, un tuteur IA qui répond **uniquement à partir du cours en citant ses sources**, un atelier
pour s'entraîner à formuler ses demandes, et un tableau de bord pour piloter l'adoption par équipe.

**Démo en ligne : https://lab.dakaa.fr**

Contexte : depuis le 2 février 2025, l'article 4 du règlement européen sur l'IA (AI Act) demande
aux organisations qui utilisent des systèmes d'IA de garantir un niveau suffisant de maîtrise de
l'IA à leur personnel. Ce projet montre, de bout en bout, à quoi peut ressembler un dispositif
outillé : contenu pédagogique, pratique guidée, garde-fous et mesure.

## Fonctionnalités

| Brique | Ce qu'elle fait | IA ? |
|---|---|---|
| Parcours | 5 modules (comprendre, bien formuler, sécurité/RGPD/AI Act, cas d'usage par métier, déployer) | Non : contenu rédigé et versionné |
| Quiz | 5 questions par module, correction expliquée avec renvoi vers la section à relire | Non : correction déterministe |
| Tuteur | Questions libres sur le cours ; réponse avec sources ; refus hors sujet | Oui : RAG hybride + gpt-5.4-mini |
| Atelier | Rédiger une demande pour un scénario métier ; note sur 5 critères, conseils, version améliorée | Oui : modèle évaluateur à grille fixe |
| Tableau de bord | Adoption par équipe : socle commun, quiz, progression à l'atelier, activité hebdomadaire | Non |

## Architecture

```
navigateur ──HTTPS──> Apache (reverse proxy) ──> conteneur FastAPI (127.0.0.1:8200)
                                                   ├─ contenu Markdown/YAML (dans l'image)
                                                   ├─ SQLite (volume) : progression pseudonyme
                                                   └─ Azure OpenAI : chat + embeddings
```

- **Tuteur (RAG)** : découpage du cours par section ; recherche hybride BM25 + embeddings
  `text-embedding-3-small`, fusion par rang réciproque (RRF) ; réponse en JSON strict
  (`answerable`, `answer`, `citations`) ; **les citations sont vérifiées par le code** (une
  réponse sans citation valide est remplacée par un refus) ; mode dégradé sans modèle (extraits).
- **Atelier** : grille rôle / contexte / tâche / contraintes / format notée 0-4 par le modèle ;
  le score /100 est calculé par le code, les notes hors barème sont bornées ; repli heuristique
  si le modèle est indisponible.
- **Garde-fous** : détection de données personnelles avant tout appel au modèle (e-mail,
  téléphone, IBAN, NIR, carte bancaire avec contrôle de Luhn) ; limite de débit par IP et
  plafond quotidien ; CSP stricte, rendu des sorties du modèle en texte brut (pas d'HTML).
- **Données** : aucun compte ; identifiant aléatoire stocké dans le navigateur ; seuls le métier
  (liste fermée) et les résultats sont conservés, 180 jours ; les questions ne sont pas stockées.
  Le tableau de bord « Organisation fictive » est simulé et régénéré à chaque démarrage.

## Qualité

- Tests (`pytest`) : cohérence contenu/quiz, détection de données personnelles, recherche,
  tuteur et atelier avec modèle simulé, parcours complet via l'API.
- Évaluation de la recherche sur 23 questions de référence (`eval/tutor_questions.json`) :
  rappel@3 = 0,91 et MRR = 0,86 en recherche lexicale seule. La CI échoue sous 0,85.
- CI/CD GitHub Actions : lint (ruff), tests, évaluation, image Docker publiée sur GHCR,
  déploiement SSH avec vérification de la version en ligne.

## Lancer en local

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env            # renseigner la clé Azure OpenAI (facultatif)
uvicorn academie.api.main:app --reload
pytest -q && python -m academie.evaluate
```

Ou avec Docker : `docker compose up --build` puis http://127.0.0.1:8200.

## Gouvernance

- [Fiche système](docs/fiche-systeme.md) : usages prévus, limites, évaluation, supervision.
- [Registre AI Act](docs/registre-ai-act.md) : qualification (risque limité, transparence).
- [Données personnelles](docs/donnees-personnelles.md) : minimisation, durée, droits.

## Licence

Code sous licence MIT. Contenu pédagogique (`content/`) sous licence CC BY 4.0.
