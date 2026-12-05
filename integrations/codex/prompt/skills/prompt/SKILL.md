---
name: prompt
description: Liste ou lance les prompts du catalogue CAB avec $prompt CODE ou /PROMPT CODE.
---

# PROMPT

Déterminer la racine réelle du projet courant. Demander le code s’il manque.
Utiliser la commande CAB avec la racine et le code comme deux arguments distincts.
Les codes sont les sigles du catalogue en majuscules.

```text
cab prompt CODE --project-root RACINE
```

Pour `RCF` et `RCFP`, exiger l’identifiant exact donné à l’invocation.
Transmettre cet identifiant comme argument séparé à `--change`. La réponse
`ready` restitue le change sélectionné avant l’ouverture du RUN.

Pour `LIST`, afficher les entrées retournées en français avec Code, Libellé,
Mode, Version et Statut. Cette consultation s’arrête au catalogue.
En cas d’erreur, restituer précisément le diagnostic CAB.

Pour un résultat `ready`, lire intégralement `prompt_text` et conserver sa
version et son SHA-256. Exécuter le processus dans le projet indiqué jusqu’à
son état terminal ou une décision exigée. Appliquer le profil CAB distribué
approprié au mode et à la procédure. Pour le pilotage, charger le skill CAB
et le noyau du protocole par son index distribué. Pour une session CAB directe,
suivre le profil direct du protocole. Les autorisations et validations restent
celles de la procédure et du développeur. La réponse `ready` atteste la résolution.

Résoudre également les renvois vers un autre prompt, dont ACSP, avec `cab prompt`
et la même racine. En cas de renvoi historique vers un dossier ou un index sous
DEVOPS.md, utiliser le catalogue CAB pour cette résolution. Consulter le
protocole technique dans la distribution CAB et les outils du projet dans son
inventaire DEVOPS.md. Lorsqu’un RUN est cadré avec `action_prompts`, vérifier que
les révisions effectivement retenues par CAB correspondent aux révisions lues
avant le premier effet. Signaler toute divergence au prévol du RUN.

`GCM` et `GCMP` résolvent `GSCM` et `GSCMP`. Les variantes numérotées CISM et
CISMP conservent le RUN retourné. Le préfixe `1` limite le cycle à un change,
avec archivage, statistiques et clôture selon les conditions de la procédure.

`RDB` est un diagnostic direct en lecture seule. L’exécuter dans la conversation
courante, sans créer de RUN.
