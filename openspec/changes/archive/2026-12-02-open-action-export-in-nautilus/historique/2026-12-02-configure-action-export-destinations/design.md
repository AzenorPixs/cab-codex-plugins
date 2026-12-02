## Configuration

Réutiliser l’entrée JSON PostgreSQL par administrateur. Les défauts prennent
la racine d’état CAB et les sous-dossiers `exports/mandates` et
`exports/prompts`. Si l’entrée contient le champ commun historique, prendre
ses sous-dossiers `mandates` et `prompts` jusqu’à l’enregistrement des deux
champs. Les fichiers déjà exportés restent sur place. Aucune migration de
schéma n’est nécessaire.

## Aperçu et application

Préserver les modes, l’aperçu des différences et la confirmation individuelle
des conflits. L’empreinte couvre les destinations, familles et fichiers du
plan. Les écritures dans un projet gardent les contrôles d’appartenance et de
réservation par fichier. Un export conjoint valide les deux destinations
avant écriture et refuse une collision effective entre familles.

## Explorateur

Ouvrir une vue en lecture seule pour la destination affichée et la famille
choisie. La vue liste les fichiers du catalogue exportables présents à cet
emplacement et permet de les lire. Elle utilise l’autorisation administrative
et les contrôles d’accès de l’export sur les chemins. Une simple consultation
sur un dossier d’état absent présente une vue vide.
