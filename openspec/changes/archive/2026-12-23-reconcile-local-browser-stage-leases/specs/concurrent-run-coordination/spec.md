## ADDED Requirements

### Requirement: Restitution d’un navigateur local exécuté en atelier

CAB MUST corréler l’arrêt et la vérification des profils au navigateur local, au RUN et au passage d’origine. La restitution MUST préserver les navigateurs utilisateur, les autres RUN et le parcours des bancs externes.

#### Scenario: Isoler les deux baux navigateur

- **WHEN** les preuves locales sont admissibles pour Chromium et une utilisation de Firefox reste protégée
- **THEN** le moteur peut restituer seulement le bail Chromium, après vérification de son atelier
