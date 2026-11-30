# Conception

Après épuisement des unités indépendantes, présenter au développeur le blocage
et les effets connus des choix pause et arrêt. Sans décision explicite, ne pas
choisir de branche et préserver les protections des effets incertains.

La pause préserve les éléments de reprise, sans clôture ni désarmement du RUN.
Si la pause sûre ne peut être établie, signaler le blocage. La reprise demande
une instruction explicite et la vérification des preuves. Une notification ne
lève pas la pause. L'arrêt suit les rapports et la clôture réconciliée déjà
prévus. Dans les deux cas, le change incomplet reste ouvert.

Le mécanisme de notification intersession est suivi séparément dans CAB et
n'est pas une condition de ce choix. Aucune interface nouvelle n'est présumée.
