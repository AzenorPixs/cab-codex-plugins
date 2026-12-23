# Harmoniser les titres des pages CAB

## Why

Les pages du portail utilisent plusieurs tailles et graisses de titre. Modèles affiche actuellement le titre du tableau à la place du titre de la page projet.

## What Changes

- Reprendre sur les titres principaux la typographie responsive de Système et de la fiche projet CAB et préserver la personnalisation existante.
- Réduire de 6 px l’espace par défaut entre le menu horizontal de page et le titre.
- Afficher l’en-tête du projet sur Modèles comme sur Fabrique et présenter « Modèles du projet » dans le style du libellé de tableau de Sessions.

## Sources et couverture conservée

- `align-devops-package-pages-with-cab` fournit les titres DevOps alignés sur Incidents. Ses exigences sur les synthèses, états et onglets demeurent applicables.
- `align-apt-title-to-tabs-spacing` fournit la mesure sous le titre du catalogue APT. Conserver la parité avec Github et Flatpak.
- `configure-interface-component-appearance` porte la priorité des réglages d’interface.
- `add-live-project-template-catalog` et ses corrections de navigation portent le catalogue et les parcours des documents. La présente évolution complète l’en-tête de la liste.
