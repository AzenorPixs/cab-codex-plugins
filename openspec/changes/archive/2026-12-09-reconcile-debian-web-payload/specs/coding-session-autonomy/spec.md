## MODIFIED Requirements

### Requirement: Profil TED pour le frontend du paquet CAB

TED MUST accepter les sources frontend cadrées seules ou avec les chemins Python du paquet CAB. Il MUST vérifier le manifeste, les charges utiles installées et le build Web de référence. Le build du candidat MUST s’exécuter dans l’atelier du RUN. CAB MUST lier ses ressources Web et son runtime Python à la même révision avant qualification, revue et report.

#### Scenario: Modification mixte des Incidents

- **WHEN** la version installée correspond aux sources et les chemins cadrés concernent le frontend et l’API des incidents
- **THEN** TED admet une copie privée contenant les deux parties et les essais navigateur utilisent le build et le runtime du même candidat

#### Scenario: Divergence et restauration

- **WHEN** le build ou un fichier de la copie diverge de l’empreinte retenue
- **THEN** CAB refuse la poursuite et préserve le paquet installé
- **AND** la restauration et le report utilisent les preuves du RUN et les réservations applicables

#### Scenario: Mise à niveau du Web installé
- **WHEN** dpkg a extrait les fichiers Web du paquet CAB
- **THEN** CAB vérifie le contenu exact des fichiers déclarés à partir du manifeste, puis active atomiquement cette seule génération avec des répertoires root en 0755 et des fichiers root en 0644
- **AND** CAB refuse de remplacer le Web lorsque le contenu déclaré ne correspond pas au manifeste.
