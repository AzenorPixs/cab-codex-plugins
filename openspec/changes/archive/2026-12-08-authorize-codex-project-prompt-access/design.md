## Autorisation

L’administrateur CAB enregistre une autorisation révocable pour un projet et
une identité CAB de type Codex déjà enregistrée. Elle reste valable jusqu’à
révocation, tant que l’identité est active et le projet prêt. Le profil CAB
authentifié permet de retrouver cette identité. Les droits de travail et les
rattachements existants ne sont pas modifiés.

Le service vérifie l’association et le projet du chat lors de la résolution
et de la consultation MCP. Le SID du connecteur partagé provient du contexte
natif de l’appel et le travailleur est identifié par CAB. Le client CLI
transmet le SID natif disponible pour vérification dans l’index du compte.
Le SID, le chemin et les droits POSIX ne confèrent aucune autorisation.

## Compatibilité

La migration ajoute une relation vide. Le parcours des profils déjà autorisés
et les privilèges du moteur de RUN conservent leurs contrôles existants.
La révocation retire uniquement cette relation de consultation.
