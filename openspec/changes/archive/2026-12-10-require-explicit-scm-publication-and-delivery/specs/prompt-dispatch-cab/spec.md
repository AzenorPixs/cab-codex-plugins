## ADDED Requirements

### Requirement: Autorisations de commit, de publication et de livraison sous SCM et SCMP

L’invocation de SCM ou SCMP et la validation du périmètre de travail MUST NOT
autoriser à elles seules un commit, une publication ou une livraison. Le commit
local seul MUST être demandé explicitement par le développeur. La publication
ou la livraison MUST être autorisée par le mandat applicable donné par le
développeur ou par sa demande explicite. CAB MUST respecter la portée de cette
autorisation et les protections du RUN.

#### Scenario: Session de codage sans effet autorisé

- **WHEN** le développeur invoque SCM ou SCMP et valide le périmètre sans demander de commit, de publication ni de livraison
- **THEN** la session applique le parcours local sans commit, tag, envoi ni livraison

#### Scenario: Demande de commit local uniquement

- **WHEN** le développeur demande uniquement un commit local
- **THEN** cette demande autorise le commit dans son périmètre et MUST NOT autoriser tag, envoi ou déploiement

#### Scenario: Mandat de publication ou de livraison explicite

- **WHEN** le développeur autorise la publication Git ou la livraison
- **THEN** la session cadre et exécute uniquement les effets autorisés et conserve leurs preuves
