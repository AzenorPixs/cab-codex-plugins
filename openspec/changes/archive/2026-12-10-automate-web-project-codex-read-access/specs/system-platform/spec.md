## ADDED Requirements

### Requirement: Association vérifiée des comptes Web et des profils Codex

CAB MUST permettre à un administrateur Web authentifié de gérer les associations entre un compte Web CAB et des profils Codex admissibles. CAB MUST requérir la preuve du profil destinataire avec son authentification CAB et la confirmation de l’administrateur. Les noms, chemins et identités Linux MUST NOT servir à déduire une association.

#### Scenario: Associer un profil Codex
- **WHEN** la demande active est confirmée par le profil ciblé puis validée par l’administrateur Web
- **THEN** CAB enregistre l’association comme vérifiée avec sa provenance

#### Scenario: Présenter les projets historiques à résoudre
- **WHEN** la création Web, le créateur, une association ou l’état d’une révocation historique ne peuvent pas être établis
- **THEN** CAB affiche le motif pertinent à l’administrateur et permet de renseigner la preuve administrative manquante
