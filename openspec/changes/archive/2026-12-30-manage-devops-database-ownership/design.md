## Propriété et intégrité

CAB attribue la propriété dans la transaction PostgreSQL qui rend la base créée disponible. L’éditeur utilise le propriétaire courant et les rôles de connexion de l’instance. À l’enregistrement, CAB vérifie le nom, l’OID et le propriétaire attendu, puis confirme le résultat dans la transaction PostgreSQL. Les droits de propriétaire sont présentés dans le formulaire de création.

## Autorisation par base

La propriété et le drapeau DevOps partagent une garde par base. Elle exclut les modèles, postgres et la base applicative configurée sur le cluster CAB. Les mutations d’un rôle, et des réglages de l’instance conservent leurs gardes. La suppression confirmée réutilise la garde par base ordinaire et ajoute une vérification du drapeau Protégé. Le drapeau s’appuie sur la référence OID et nom déjà stockée. Le drapeau Protégé utilise également une référence OID et nom, sans migration, et bloque la suppression depuis CAB. Une modification effective de l’inventaire déclenche la génération existante du modèle général puis des relevés projet.

## Sources et preuves

Les archives create-devops-instance-database, fix-devops-database-table-actions-and-users, manage-devops-database-table et fix-devops-database-instance-navigation-and-protection fournissent les scénarios existants. La recette vérifie le transfert, le double sens du drapeau et les refus sur PostgreSQL isolé, puis le formulaire du portail actif.
