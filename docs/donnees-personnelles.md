# Données personnelles — Académie IA

| Donnée | Finalité | Conservation |
|---|---|---|
| Identifiant aléatoire (UUID) généré dans le navigateur | Suivre la progression sans compte | 180 jours après la dernière activité |
| Métier (liste fermée) | Statistiques agrégées par équipe | idem |
| Résultats : modules terminés, scores aux quiz et à l'atelier | Progression et tableau de bord | idem |
| Jetons consommés par jour (sans lien avec une personne) | Maîtrise des coûts | idem |

Non conservés : questions posées au tuteur, demandes rédigées dans l'atelier, adresse IP
(utilisée uniquement en mémoire pour la limite de débit), nom, e-mail.

- Les textes saisis sont transmis à Azure OpenAI (ressource en Suède, déploiement « Global
  Standard » : le traitement peut avoir lieu hors de l'UE) pour produire la réponse, sauf
  s'ils contiennent une donnée personnelle détectée : ils sont alors bloqués avant envoi.
- L'apprenant peut effacer son identifiant depuis la page « À propos » ; ses résultats deviennent
  alors anonymes et sont supprimés au terme de la durée de conservation.
- Le tableau de bord « Organisation fictive » ne contient que des données simulées.
