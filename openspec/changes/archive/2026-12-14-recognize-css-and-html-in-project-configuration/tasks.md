## Réalisation

- [x] Ajouter les logos officiels CSS et HTML et leurs liens dans le registre partagé.
- [x] Qualifier le portail actif, puis reporter les octets vérifiés vers le projet.
- [x] Vérifier le delta OpenSpec et les reprises partielles avant archivage.

## Vérifications

- Contrôle du registre dans le bundle réellement servi, sur la génération TED active. Reçu CAB `STAGE-1149-9-logos-portail-actif`.
- OpenSpec strict réussi pour ce change. Reçu CAB `scm-logos-openspec-strict`.
- Chromium 156 a rendu les ressources de cette génération dans une fiche de recette. Les images CSS et HTML sont chargées, les liens correspondent aux références officielles, la touche Tab passe de CSS à HTML, l’ordre des langages et le texte de secours sont conservés.
- La fiche active affiche une connexion dans un navigateur sans session. Le témoin HTTP TED a vérifié la génération sur le portail actif et CAB a reporté le fichier source avec l’empreinte `1660d25cb6e7afdc513ecd4409bd97790feee8744de4da649ea800d772d75758`.
