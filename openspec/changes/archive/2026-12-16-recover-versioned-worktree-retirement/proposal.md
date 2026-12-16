# Reprendre le retrait d’une copie importée en CICD

## Why

Une livraison précédente peut projeter dans la copie principale un fichier importé plus tôt dans un worktree. Cette préimage attestée peut bloquer le retrait avant le premier envoi de la livraison suivante.

## What Changes

- Vérifier la préimage importée et le commit précédent attesté par les forges.
- Reprendre le reçu versionné avec le même commit et le même tag après contrôle des chemins et des effets aval.

## Capabilities

### Modified Capabilities

- `publication-cycle` couvre le retrait d’une préimage importée après commit versionné attesté.

## Impact

Extension de la continuation administrative existante, de son contrôle d’empreinte et du retrait Git. Les archives de reprise sur interruption et de projection locale sont conservées.
