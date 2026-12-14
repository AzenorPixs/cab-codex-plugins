# Conception

- La projection du worktree réutilise le filtre commun des rapports de statistiques. Les chemins qui ne relèvent pas de la projection restent protégés.
- L’aperçu post-commit existant vérifie la politique du reçu, le commit et l’index, le reçu d’interruption ainsi que les branches et les tags observés. La conservation de version s’appuie sur les reçus de dispense et l’empreinte de configuration.
- Après accord, l’admission relit l’aperçu sous verrou et réutilise le worker qui continue au-delà du commit. Le reçu d’origine et les preuves déjà acquises sont conservés.
- La reprise concurrente après interblocage garde ses conditions historiques. La publication sans tag porte la preuve du seul commit et de la conservation des références de tags sur les forges.
