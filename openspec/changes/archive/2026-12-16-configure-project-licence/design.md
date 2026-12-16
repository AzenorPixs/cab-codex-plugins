# Conception

Les identifiants du catalogue sont enregistrés dans la variable publique `PROJECT_LICENCE`, sur une seule ligne et séparés par des virgules. L’éditeur utilise le contrôle de révision existant et valide les choix dans PostgreSQL avant toute écriture. Une sélection vide hérite de la préférence globale à la lecture. Les projets existants héritent sans migration.

Le bloc consulte la licence effective dans le périmètre d’accès au projet. L’éditeur administrateur utilise la même liste que la préférence globale. Chaque licence ouvre l’overview plein écran partagé avec la fiche Licences.
