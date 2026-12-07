# Mandats CAB

<!-- cab-test-policy -->
Le protocole CAB distribué définit la coordination des RUN et les règles
communes d’essai. Les procédures qui exécutent des tests écrivent dans
l’atelier du RUN sous /tmp et valident l’étape 10 Nettoyage.
<!-- /cab-test-policy -->

## Mandats disponibles

| Code | Libellé | Fichier | Périmètre | Application |
| --- | --- | --- | --- | --- |
| `CAB` | Cadrage CAB | `CAB.md` | Périmètre et critères du RUN | run |
| `PROMPT` | Résolution des prompts CAB | `PROMPT.md` | Catalogue de prompts CAB | host |
| `CABD` | Raccourci du daemon Codex | `CABD.md` | Configuration du lancement GNOME | host |
| `CABU` | Activation de CAB | `CABU.md` | Installation vérifiée sur l’hôte | host |
| `CCAB` | Correction d’un incident CAB | `CCAB.md` | Correctif, livraison et activation nécessaires | run |
| `CICD` | Livraison du change | `CICD.md` | Change préparé dans l’index CAB | run |
| `CICDF` | Livraison du projet | `CICDF.md` | Fichiers admissibles modifiés ou indexés du projet | run |
| `GIT` | Publication Git du change | `GIT.md` | Fichiers effectivement modifiés par le RUN, références Git uniquement | run |
| `GITF` | Publication Git du projet | `GITF.md` | Fichiers admissibles du projet, références Git uniquement | run |
| `NV` | No Version | `NV.md` | Version courante conservée et commits sans tag | run |
| `TED` | Travail En Direct | `TED.md` | Intervention sur le déploiement local du projet | run |
