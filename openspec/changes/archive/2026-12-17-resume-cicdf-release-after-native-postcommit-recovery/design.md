# Preuves de la reprise postcommit native

Le marqueur `intent_id` renvoie à l’admission native d’une reprise du reçu et au journal de son démarrage. L’effet Git `EFFECT-<intent_id>` prouve le nouveau commit lorsqu’il est complet sur le même index et correspond exactement au reçu de l’étape. Le résultat global peut conserver un échec certain de continuation après ce commit.

Le marqueur conservatoire est admissible uniquement pour la même intention attestée. Les vérifications et le retrait doivent rester en attente, sans preuve d’effet. La release échouée conserve sa progression strictement bornée à la configuration. Les comparaisons du commit courant, du tag, de l’index, de l’image, des forges et du seul delta canonique du jalon s’appliquent à l’aperçu, sous verrou et avant reprise.

La recette utilise des dépôts, registres et une base isolés sur HVP1. Après deux releases acquises, seule la release bloquée est reprise, puis CAB vérifie les références et restitue l’index. L’acceptation du correctif et la reprise sur le poste du déclarant relèvent des décisions distinctes prévues au mandat.
