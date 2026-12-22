## ADDED Requirements

### Requirement: Requalifier un report TED avant publication

CAB MUST permettre à l’autorité du RUN de reprendre un report TED attesté avant toute publication, à version identique ou après mise à jour CAB attestée. Le RUN, la provenance, le reçu antérieur et les données acquises MUST être conservés.

#### Scenario: Nouvel écart après report

- **GIVEN** un report réussi et des fichiers de travail qui correspondent à leurs empreintes attestées
- **WHEN** la demande autorisée fournit une identité stable et l’empreinte du report
- **THEN** CAB MUST préparer un nouveau candidat privé avec une référence vérifiée
- **AND** CAB MUST exiger la qualification de la nouvelle révision avant publication

#### Scenario: Reprise après mise à jour du moteur

- **WHEN** la preuve de report est antérieure au paquet CAB actif
- **THEN** CAB MUST comparer le Web de la nouvelle base, préserver le schéma acquis et réintégrer les fichiers reportés
- **AND** une migration déjà enregistrée MUST seulement être vérifiée et conservée comme fichier de runtime

#### Scenario: Effet protégé et réponse perdue

- **WHEN** le déploiement ou les fichiers divergent, une publication est émise ou un effet est indéterminé
- **THEN** CAB MUST refuser l’amendement
- **AND** une demande identique déjà admise MUST restituer son reçu.
