## Copies locales

CAB lie la confirmation aux chemins et à l’état local observés. Docker Compose et Dive autonomes sont adoptables aux chemins standard sous réserve d’une préimage sûre et d’une propriété vérifiée. La version GitHub est vérifiée avant tout remplacement. CAB préserve les fichiers étrangers et restaure le binaire et les liens précédents en cas d’échec de validation.

## Paquet Dive

Quand dpkg atteste que dive possède la commande, CAB utilise APT pour le retrait. Pour la mise à jour, CAB vérifie le .deb GitHub pour la version et l’architecture prévues, contrôle le nom du paquet et refuse tout plan APT entraînant une autre modification. La copie demeure gérée dans la base dpkg.

## Présentation et recette

La carte Docker affiche ses deux dernières lignes dans l’ordre Docker Compose, Drivers Nvidia. Les confirmations indiquent la version, le chemin local et l’action. La recette couvre la dérive des préimages, le conflit de chemin, la restauration après échec et les effets APT limités à Dive.
