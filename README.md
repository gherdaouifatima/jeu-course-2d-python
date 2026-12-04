# Mario Kart 2D — Projet Python Master 1 Automatique et Robotique, parcours ROB

## Présentation du projet

Ce projet consiste à développer un jeu de course de voitures en 2D inspiré de Mario Kart, en utilisant Python et la bibliothèque Pygame.

Le jeu permet à deux joueurs de s'affronter sur différents circuits à l'aide d'un même clavier.

## Membres du projet

- **Fatima Zohra GHERDAOUI**
- **Sami CHETTI**
- **Cerine OUENNOUGHI**

## Installation et lancement du jeu

Python doit être installé sur votre ordinateur.

Depuis la racine du dépôt, accéder au dossier du jeu :

```powershell
cd marioo_kart
```

Installer les dépendances nécessaires :

```powershell
pip install -r requirements.txt
```

Lancer le jeu :

```powershell
python main.py
```
## Commandes du jeu

| Action               | Joueur 1 | Joueur 2 |
|----------------------|----------|----------|
| Accélérer            |     Z    |     ↑    |
| Freiner / Reculer    |     S    |     ↓    |
| Tourner à gauche     |     Q    |     ←    |
| Tourner à droite     |     D    |     →    |

### Navigation dans les menus

- Flèches du clavier : naviguer dans les menus.
- Entrée : valider une sélection.
- Échap : revenir en arrière ou mettre le jeu en pause.

## Fonctionnalités du jeu

- Deux joueurs sur un même clavier.
- Deux circuits différents, dont un circuit volcanique.
- Sélection du circuit avec aperçu.
- Dérapage automatique des voitures.
- Différents types de terrains : route, herbe, terre et glace.
- Blocs de vide et de lave.
- Checkpoints et boosts.
- Retour au dernier checkpoint en cas de passage sur un bloc de vide.
- Compteur de tours et chronomètre.
- Compte à rebours avant le départ.
- Menu principal et menu de pause.
- Affichage du gagnant à la fin de la course.

## Architecture du projet

Le projet est organisé selon l'architecture MVC
(Modèle-Vue-Contrôleur).

- `model/` : gestion de la logique du jeu, des voitures,
  des circuits, des terrains et des blocs.
- `view/` : gestion de l'affichage graphique du jeu.
- `controller/` : gestion des commandes des joueurs
  et du déroulement du jeu.
- `constants.py` : définition des constantes et des
  paramètres du jeu.
- `main.py` : point d'entrée du programme.

## Utilisation d'outils

Outils utilisés :

- Google Gemini
- ChatGPT
- Visual Studio Code
- YouTube

Dans le cadre de ce projet, nous avons utilisé l'IA pour traduire et expliquer le sujet afin de clarifier les consignes et les règles du jeu.

Nous l'avons également utilisée durant la phase de conception pour nous aider à réfléchir à l'organisation du jeu, aux interfaces graphiques et à la création des circuits.

Pour l'écriture du code, nous avons utilisé l'IA pour proposer des solutions,des ajustements sur plusieurs modules que nous avons ensuite relus et adaptés.

Nous l'avons aussi utilisée pour le débogage afin de résoudre des erreurs liées à l'environnement Python/Pygame et au comportement du code.

Enfin, l'IA nous a aidés à corriger les erreurs dans les commentaires et à rédiger les docstrings des classes et des méthodes.