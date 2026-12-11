## MODIFIED Requirements

### Requirement: Alignement final des versions TED

Dans un nouveau RUN, TED MUST vérifier que la version source et la version
du déploiement sont présentes et identiques au prévol, à la validation de la
qualification et immédiatement avant le report. TED MUST refuser l’effet si
l’égalité ne tient plus et MUST conserver la protection des artefacts
installés et les preuves de la révision qualifiée.

#### Scenario: Report TED sans publication

- **WHEN** TED qualifie puis reporte les fichiers autorisés avec des versions égales
- **THEN** le report et la clôture MUST NOT modifier la version source ni celle du déploiement

#### Scenario: Écart avant le report

- **WHEN** une version diverge ou manque entre la qualification et le report
- **THEN** CAB MUST refuser le report avant toute écriture dans les sources

#### Scenario: Publication versionnée après TED

- **WHEN** GIT, GITF, CICD ou CICDF impose un changement de version après le report
- **THEN** la publication applique sa propre politique de versionnage
- **AND** la clôture TED MUST NOT écrire la version du déploiement ou des sources

#### Scenario: Incrément avec ou sans livraison

- **WHEN** un RUN antérieur reprend une transition de version TED déjà entamée
- **THEN** CAB poursuit uniquement la transition enregistrée selon le cadrage d’origine

#### Scenario: Conservation sous NV ou reprise

- **WHEN** un RUN antérieur a été cadré avec l’ancien alignement TED
- **THEN** CAB MUST reprendre la même transition sur ses preuves et refuser une valeur étrangère
