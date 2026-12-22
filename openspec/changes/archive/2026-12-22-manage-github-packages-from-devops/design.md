# Catalogue et opérations Github

Le catalogue CAB est stocké dans PostgreSQL sous `devops_github_packages`. Un paquet possède une configuration, un dernier état observé et des reçus. Les entrées par défaut sont Codex CLI et OpenCode CLI, limité à la majeure stable 2. DIU inspire les noms des artefacts et les contrôles de version. Les deux moteurs sont indépendants.

L’ajout utilise le nom d’affichage et une URL Github publique. L’overview choisit le canal, l’artefact et l’exécutable de l’archive. La confirmation d’installation est distincte de l’ajout au catalogue. Le moteur sélectionne une release stable compatible et vérifie le SHA-256 annoncé avant d’installer dans son répertoire géré. Les actions sont limitées aux installations gérées et les binaires externes détectés conservent leur état et leurs données.

La dernière vérification est horodatée. Les états et reçus sont persistants. Un échec de vérification est signalé indépendamment au niveau du paquet et conserve les derniers renseignements utiles.
