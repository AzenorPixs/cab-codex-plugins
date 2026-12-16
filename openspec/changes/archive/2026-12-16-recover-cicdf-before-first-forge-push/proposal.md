# Rapprocher les forges lors de la remédiation CICDF

## Why

Une livraison isolée peut échouer à la construction après le commit local.
Les forges peuvent alors conserver les références de l’admission initiale.

## What Changes

Revalider les références forge par forge à l’aperçu et avant l’effet de
remédiation. Conserver le même reçu et l’ordre des effets.
