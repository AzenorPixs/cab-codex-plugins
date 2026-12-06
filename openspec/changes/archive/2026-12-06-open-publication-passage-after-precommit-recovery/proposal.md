# Ouvrir le passage Publication d’une reprise de commit

## Why

Une reprise réussie du commit peut échouer au premier envoi lorsque son passage Publication d’origine est déjà fermé. Les opérations aval doivent être rattachées à un passage propre à la reprise.

## What Changes

Créer le passage Publication après le commit récupéré, avant l’enregistrement de sa réussite et l’émission des étapes aval. Conserver le passage et les reçus de l’échec d’origine sur la même livraison.
