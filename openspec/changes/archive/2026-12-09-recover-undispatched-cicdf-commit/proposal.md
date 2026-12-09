# Précontrôler le moteur et reprendre le commit non dispatché

## Why

Le reçu CICDF 409 est passé à UNKNOWN après un import indisponible dans le moteur 4.0.4. Aucun effet de commit n’avait été créé. Le secours TED a repris le même reçu après comparaison du lot, de l’index et des références.

## What Changes

Refuser un moteur incomplet avant d’admettre la livraison. Permettre une reprise administrative corrélée lorsque l’arrêt de l’exécuteur et l’absence de dispatch sont prouvés.

Inclure les modifications et suppressions de tests suivis dans la capture et le commit complets de CICDF et GITF. Conserver l’exclusion des artefacts temporaires.
