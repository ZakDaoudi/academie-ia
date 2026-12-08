---
id: m3
title: Utiliser l'IA en sécurité et en conformité
duration: 20 min
objectives:
  - Identifier les données à ne jamais confier à un outil d'IA non validé
  - Connaître les principes du RGPD appliqués à l'IA générative
  - Comprendre les grandes lignes du règlement européen sur l'IA (AI Act)
---

## Ce que deviennent les données que vous saisissez

Quand vous utilisez un service d'IA en ligne, le texte saisi et les fichiers déposés sont **envoyés aux serveurs de l'éditeur**. Selon l'offre et les réglages, ils peuvent être conservés, consultés pour la modération ou, pour certaines offres grand public, utilisés pour améliorer les modèles.

Les offres professionnelles (contrats entreprise) prévoient généralement des engagements plus protecteurs : pas de réutilisation pour l'entraînement, localisation et durée de conservation encadrées. C'est pourquoi votre organisation valide certains outils et en interdit d'autres.

Règle simple : **n'utilisez pour des données professionnelles que les outils autorisés par votre organisation**, et respectez sa politique d'usage de l'IA si elle en a une.

## Les données à ne jamais coller dans un outil non validé

- **Données personnelles** : noms associés à des informations sur une personne, coordonnées, numéro de sécurité sociale, données de santé, évaluations, salaires, données de candidats.
- **Secrets d'affaires** : stratégie, prix, marges, contrats, offres en cours, résultats non publiés.
- **Informations techniques sensibles** : code source propriétaire, mots de passe, clés d'API, schémas d'infrastructure.
- **Données couvertes par une obligation de confidentialité** : clients, patients, élèves, dossiers juridiques.

Si vous avez besoin de l'IA sur ce type de contenu : **anonymisez** (remplacez les noms par « Client A », supprimez les identifiants, arrondissez les montants) ou utilisez l'outil interne prévu à cet effet. L'atelier de cette plateforme détecte automatiquement certaines données personnelles et refuse de les transmettre au modèle, pour illustrer ce réflexe.

## Le RGPD s'applique aussi à l'IA

Le Règlement général sur la protection des données (RGPD) s'applique dès qu'un traitement porte sur des données personnelles, y compris quand il passe par un outil d'IA. Ses principes restent les mêmes :

- **finalité** : utiliser les données uniquement pour un objectif déterminé et légitime ;
- **minimisation** : ne fournir que les données strictement nécessaires ;
- **base légale** : le traitement doit reposer sur une base prévue par le RGPD (contrat, obligation légale, intérêt légitime, consentement…) ;
- **transparence et droits des personnes** : les personnes concernées doivent être informées et peuvent exercer leurs droits ;
- **sécurité** : protéger les données contre les accès non autorisés.

En France, la CNIL publie des recommandations sur l'IA. En cas de doute sur un usage impliquant des données personnelles, consultez votre délégué à la protection des données (DPO) **avant** de lancer le projet.

## Le règlement européen sur l'IA (AI Act) en bref

Le règlement (UE) 2024/1689, appelé AI Act, est entré en vigueur le 1er août 2024. Il classe les systèmes d'IA selon leur niveau de risque :

- **Risque inacceptable : interdit.** Par exemple la notation sociale, la manipulation exploitant les vulnérabilités, ou la reconnaissance des émotions sur le lieu de travail et dans l'enseignement (sauf raisons médicales ou de sécurité).
- **Haut risque : autorisé sous conditions strictes** (gestion des risques, qualité des données, documentation, contrôle humain…). On y trouve notamment des usages dans le recrutement et la gestion du personnel, l'éducation (admission, évaluation), l'accès au crédit ou à des services essentiels.
- **Risque limité : obligations de transparence.** Les personnes doivent savoir qu'elles interagissent avec une IA (chatbot), et certains contenus générés doivent être signalés comme tels.
- **Risque minimal : pas d'obligation spécifique** (filtre anti-spam, correcteur, la plupart des usages bureautiques).

L'application est progressive : interdictions et obligation de maîtrise de l'IA depuis le 2 février 2025, règles sur les modèles d'IA à usage général depuis le 2 août 2025, puis la plupart des autres obligations à partir d'août 2026 et août 2027. Une proposition de la Commission (« omnibus numérique », novembre 2025) prévoit d'ajuster certaines échéances : vérifiez toujours le calendrier en vigueur auprès de votre service juridique.

## L'obligation de maîtrise de l'IA (article 4)

L'article 4 de l'AI Act demande aux fournisseurs et aux utilisateurs professionnels (« déployeurs ») de systèmes d'IA de prendre des mesures pour garantir, dans la mesure du possible, **un niveau suffisant de maîtrise de l'IA** à leur personnel et aux personnes qui utilisent ces systèmes pour leur compte, en tenant compte de leurs connaissances, de leur expérience et du contexte d'utilisation.

Concrètement, une organisation qui déploie des outils d'IA doit former ses équipes : comprendre ce que fait l'outil, ses limites, ses risques et les bonnes pratiques. C'est précisément l'objet de ce type de parcours d'acculturation.

## Les bons réflexes de sécurité au quotidien

1. **Outil validé uniquement** pour les données professionnelles.
2. **Anonymiser** avant de coller un texte qui concerne des personnes ou des clients.
3. **Vérifier** les faits, chiffres et références avant tout usage externe.
4. **Signaler l'usage de l'IA** quand c'est attendu (contenu publié, échange avec un client, travail évalué).
5. **Ne pas laisser l'IA décider seule** d'une décision qui affecte une personne (recrutement, évaluation, attribution d'un droit).
6. **En cas de doute, demander** : référent IA, DPO, service juridique ou sécurité informatique.
