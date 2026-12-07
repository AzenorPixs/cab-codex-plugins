# Complément des spécifications du projet

Version : 0.1.1

## Applicabilité

Identifie le projet réel, les règles, le framework spécificatif et les
cadrages validés. Corrobore l’état `specifying` ou un état ultérieur avec le
parcours CAB et la présence de travail spécificatif. Un référentiel initial
jamais engagé relève de `SIP`. Une demande portant uniquement sur des changes
manquants relève de `GSCM` en mode couverture.

## Contrat métier commun avec CSPP

1. Inventorie sur le périmètre demandé les besoins validés, capacités,
   exigences, scénarios, changes et archives encore applicables. Repère les
   écarts réels et conserve la provenance des preuves.
2. Présente les compléments nécessaires et réutilise les capacités existantes.
   Des exigences contradictoires ou nouvelles nécessitent un arbitrage avant
   l’écriture concernée. L’invocation autorise les seuls compléments
   documentaires justifiés par les cadrages et décisions déjà validés.
3. Écris selon le framework réellement utilisé. Mets à jour les renvois et
   scénarios concernés sans dupliquer les deltas de changes cohérents.
4. Valide les artefacts et leurs relations avec le référentiel. Rends la
   matrice des écarts traités, les contrôles exécutés et les besoins restant
   soumis à arbitrage.

Exécute CSP directement. Le périmètre couvre les spécifications et leurs
contrôles documentaires. Les changes d’implémentation, le code, l’archivage,
Git et `PROJECT_STATE` restent hors de ce mandat. En cas de besoin combiné de
compléter le canon et de préparer des changes, recommande `GSCM` en mode
référentiel explicitement demandé.

À la restitution, CSP et CSPP réévaluent le jalon avec CAB à partir des
compléments effectivement validés. Un projet déjà en exploitation peut
conserver son jalon. L’écriture d’une transition suit le mandat du protocole.
