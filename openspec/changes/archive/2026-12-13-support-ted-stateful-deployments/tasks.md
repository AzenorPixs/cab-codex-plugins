## Déploiement TED

- [x] 1.1 Déclarer et vérifier l’adaptateur de confiance, la cible et la restauration.
- [x] 1.2 Lier la révision Web, le runtime, le schéma et les essais au même reçu.
- [x] 1.3 Protéger les interruptions, la reprise et la restauration des données visées.

## Qualification

- [x] 2.1 Qualifier la mutation et le retour arrière sur un service actif de recette avec PostgreSQL et Electric.
- [x] 2.2 Vérifier le contrat avec un consommateur indépendant et les régressions du Web statique.
- [x] 2.3 Aligner le mandat TED et les documents, vérifier OpenSpec et préparer l’archivage.

## État de la qualification

Le reçu CAB 2419 atteste la mutation sur un consommateur de recette avec
PostgreSQL 17 et Electric, la reprise après interruption, le retour arrière
sans perte des données préexistantes et la compatibilité du profil Web.
Il atteste aussi la reprise du contrôleur livré, avec le même journal et
sans rejouer l’application, sur une cible indépendante du portail CAB.

Le portail CAB dispose d’un témoin Web, runtime et schéma. Son adaptateur
intégré utilise le contrôleur livré et exige une déclaration de confiance
pour le plan de migration de la cible. La qualification de l’épinglage
sur la cible active relève du change métier correspondant.
