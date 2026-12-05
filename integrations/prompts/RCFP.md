# Reprise complète pilotée d’un change pour refactorisation

Version : 0.0.1

Résoudre `RCFP` avec l’identifiant exact du change, puis charger le
contrat métier de RCF, le protocole CAB, le mandat CAB et le cadrage
`ACSP`. Transmettre au codeur la cible unique, les révisions actives,
le périmètre et les critères. Rattacher le nouveau RUN piloté sous NV
avec `action_prompts=["RCFP"]`. Vérifier les liaisons natives.

Le codeur prépare la classification des preuves et le cadrage métier
en lecture seule. L’orchestrateur obtenant l’accord du développeur
présente le prévol CAB, puis applique la remise à zéro avec son empreinte
et son reçu. Il contrôle la réouverture, les tâches décochées et la
réconciliation SGS avant de donner suite à la réalisation.

Le codeur réalise et qualifie le refactoring selon RCF. L’orchestrateur
vérifie les nouvelles preuves, la revue finale, le nouvel archivage et
les bornes statistiques. Annoncer les 12 étapes. Chaque essai, TED compris
s’il est invoqué, utilise l’atelier CAB sous `/tmp`. Vérifier son Nettoyage
à l’étape 10. À la clôture, attester sur reçus le nouveau rapport SGS,
la version conservée par NV et, si elle a été approuvée, la publication GIT
sans nouveau tag. Le développeur reste l’autorité de la remise à zéro.
