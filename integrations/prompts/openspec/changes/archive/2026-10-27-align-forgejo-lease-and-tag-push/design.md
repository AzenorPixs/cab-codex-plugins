## Remote Forgejo local

Résoudre URL, nom du remote et branche depuis les seules variables Forgejo.
Si le remote local manque, l'ajouter. Sinon, comparer les URL de récupération
et de push à l'URL déclarée et réaligner seulement `remote.<nom>.url` et
`remote.<nom>.pushurl` avec `git config --local --replace-all` lorsqu'elles
diffèrent. Relire les deux URL pour confirmer la configuration effective.
Ne jamais placer d'identifiant dans les URL.

## Branche

Vérifier la joignabilité et relever les branches du remote avec `git ls-remote
--heads`. Si des références existent, les récupérer avec `git fetch --prune` ;
si le remote est vide, il n'y a rien à fetch et la branche déclarée est absente.
Pour une branche existante, pousser la branche locale vers le ref
déclaré avec `git push --force-with-lease --set-upstream <REMOTE>
<BRANCHE_LOCALE>:<BRANCHE_DISTANTE>`. Si elle est absente, utiliser
`--force-with-lease=refs/heads/<BRANCHE_DISTANTE>:` afin de refuser une
création concurrente. Après réussite, vérifier que la branche distante pointe
sur le SHA du commit local. Un lease refusé bloque Forgejo et les fournisseurs
suivants sans nouvelle tentative automatique.

## Tag annoté

Après réussite de la branche, publier le tag local associé au commit avec
`git push <REMOTE> refs/tags/<TAG>:refs/tags/<TAG>`, sans option de forçage.
Vérifier que le tag distant annoté est présent et que sa référence pelée pointe
sur le SHA local. Un échec laisse la branche déjà publiée, bloque les
fournisseurs suivants et se reprend uniquement à l'étape du tag si le commit
local est inchangé.

## Autres fournisseurs

GitHub et GitLab conservent leur méthode `git push --force` vers la seule
branche déclarée. Les variables absentes restent non applicables par fournisseur.
