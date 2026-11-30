## Purpose

Garantir que la maintenance des statistiques globales ne bloque pas les processus de change.

## ADDED Requirements

### Requirement: Maintenance globale facultative pour la clôture
Après un rapport individuel vérifié, les processus producteurs SHALL tenter la maintenance globale autorisée lorsqu’elle est possible. L’absence du rapport global ou tout échec de sa maintenance SHALL NOT empêcher, à lui seul, la finalisation du change, son archivage, le nettoyage, la clôture, la livraison autorisée ou le change suivant.

#### Scenario: Rapport absent
- **WHEN** le rapport global est absent
- **THEN** le processus ne le crée pas automatiquement et peut poursuivre sa clôture.

#### Scenario: Échec de maintenance
- **WHEN** une étape de récupération, verrouillage, diagnostic, calcul ou publication globale échoue ou est indisponible
- **THEN** le processus peut poursuivre ses opérations indépendantes et clôturer sans déclarer la maintenance réussie.

### Requirement: Diagnostic et invitation SGS
En cas d’absence ou d’impossibilité de mise à jour globale, le processus SHALL informer le développeur de l’état et du motif connu et l’inviter à mandater SGS pour régénérer les statistiques globales. Il SHALL NOT lancer automatiquement une reconstruction complète ni inventer un succès.

#### Scenario: Registre incompatible
- **WHEN** le registre global est incompatible
- **THEN** le processus signale le diagnostic et recommande un mandat SGS sans bloquer le change pour ce seul motif.

### Requirement: Protection des données et exigences individuelles
Le processus SHALL préserver le couple global et les transactions inachevées en cas d’échec et SHALL NOT contourner leur protection ni réappliquer aveuglément un delta. Les obligations de validation et de rapport statistique individuel du change SHALL rester distinctes et inchangées.

#### Scenario: Transaction non résolue
- **WHEN** une transaction globale ne peut pas être récupérée en sécurité
- **THEN** les données et preuves sont conservées et aucune nouvelle écriture non sûre sur le couple n’est effectuée.

#### Scenario: Rapport individuel absent
- **WHEN** un rapport individuel obligatoire est absent ou non vérifié
- **THEN** les règles applicables à ce rapport restent en vigueur.
