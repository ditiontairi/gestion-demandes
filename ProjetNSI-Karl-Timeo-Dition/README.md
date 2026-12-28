# Projet NSI Gestion de demandes clients

Application client/serveur en Python (PyQt5 + SQLite) qu'on a faite en équipe pour notre projet de NSI. Un client peut créer un compte et envoyer une demande, et le côté serveur permet de tout voir: accepter/refuser, modifier, supprimer.

## Auteurs
Karl Vang
Dition Tairi
Timéo Fourrier

### Contenu

- "client IHM.py" : l'interface côté client (inscription/connexion, ajout d'une demande avec vérification d'email et de date, et liste de ses propres demandes).
- "server IHM.py" : l'interface côté serveur pour gérer les demandes recues et voir les projets acceptés.
- "CRUD.py" : toutes les fonctions de la base SQLite ("BDDPROJETNSI"). Si le fichier n'existe pas encore il est cree automatiquement avec les tables "Clients" et "Demandes" au premier lancement.

#### Lancer le projet

Il faut installer les dépendances puis lancer les deux scripts:

```bash
pip install -r requirements.txt
python "client IHM.py"
python "server IHM.py"