# Qualification sur le portail actif

RUN `SCM-TED-LIVE-HOST-20261209`. Le portail CAB 4.1.1 est resté joignable
sur son adresse réelle après les redémarrages contrôlés. Chromium a affiché
la page TED chargée depuis ce service. Le catalogue actif a retourné TED
0.2.0 avec l’empreinte `d27e6dbf055642d318271d7359c6ac653f8fd709e61f2084962c89c2872044c2`.

Le service CAB actif a répondu depuis `/usr/lib/cab`. Le consommateur
`cab`, instance `1ecdc14d05b14683becdc39f864e6676`, a attesté
`d73f8ee295a751dfdf11695fa125453e058eaa398678239382dbf874f572f099`. La réponse fonctionnelle de `/ted-actif/` portait
l’empreinte `7f0d3e5efa5565c42f3923fe2808a8586e8d159ba577689cccb0d1239cd6c2b3`. Les contrôles ont rejeté
une autre révision, le report sans preuve et l’autorisation du paquet
donnée sous un compte codeur.

Un premier refus du témoin a déclenché la restauration vérifiée du portail.
Les fichiers du projet ont gardé leurs empreintes jusqu’à la réussite de
la recette active. Le report a conservé les modifications de l’épinglage
déjà publiées. Les preuves de CAB maintiennent séparément la publication
et le paquet installé.
