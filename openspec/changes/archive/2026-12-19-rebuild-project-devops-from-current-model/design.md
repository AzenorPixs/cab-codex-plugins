# Conception

Une génération prend le modèle général et son SHA-256 comme référence, puis y insère les collecteurs locaux. Le document présent fournit uniquement une empreinte de préimage et un signal de réconciliation.

CAB protège la publication par la révision du fichier et le remplacement atomique sous l’identité du projet. Les formats anciens, les blocs modifiés et le texte externe au bloc géré déclenchent la reprise, y compris si la référence du modèle est identique. Un échec conserve le fichier courant et la prochaine réconciliation reste possible. L’état PostgreSQL et la projection Electric portent sur le fichier courant.
