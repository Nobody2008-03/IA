# IA — Application de gestion de tâches

Application web de gestion de tâches (« to-do list ») composée d'un front-end en **HTML / CSS / JavaScript** et d'un back-end **Python / Flask** avec persistance **SQLite**.

## Fonctionnalités

- Ajouter une tâche (titre, description, priorité, date d'échéance)
- Cocher / décocher une tâche comme terminée
- Modifier et supprimer une tâche
- Filtrer (toutes / en cours / terminées) et rechercher
- Supprimer toutes les tâches terminées
- Statistiques en temps réel et mise en évidence des échéances dépassées
- Validation côté serveur et API REST JSON

## Structure

```
IA/
├── app.py                 # Serveur Flask, API REST et accès SQLite
├── requirements.txt       # Dépendances Python
├── templates/
│   └── index.html         # Interface HTML
├── static/
│   ├── styles.css         # Styles CSS
│   └── app.js             # Logique côté navigateur (fetch API)
├── tests/
│   └── test_api.py        # Tests de l'API
├── JOURNAL.md             # Journal des demandes à l'assistant de code
└── data/
    └── tasks.db           # Base SQLite (créée automatiquement)
```

## Installation et lancement

Prérequis : Python 3.9 ou supérieur.

```bash
# 1. Créer un environnement virtuel
python -m venv .venv

# 2. L'activer
# Windows :
.venv\Scripts\activate
# macOS / Linux :
source .venv/bin/activate

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Lancer le serveur
python app.py
```

Ouvrir ensuite <http://127.0.0.1:5000>.

Sous Windows, si `python` n'est pas reconnu, utiliser `py -m venv .venv` puis `py -m pip install -r requirements.txt` et `py app.py`.

## API REST

| Méthode | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/api/tasks?filter=all\|active\|completed&q=texte` | Liste des tâches + statistiques |
| `POST` | `/api/tasks` | Créer une tâche |
| `PUT` / `PATCH` | `/api/tasks/<id>` | Mettre à jour une tâche |
| `DELETE` | `/api/tasks/<id>` | Supprimer une tâche |

Exemple de création :

```json
{
  "title": "Préparer la présentation",
  "description": "Slides + démo",
  "priority": "high",
  "due_date": "2026-12-05"
}
```

Priorités acceptées : `low`, `medium`, `high`. Format de date : `AAAA-MM-JJ`.

## Tests

```bash
python -m unittest discover -s tests -t .
```

Les 9 tests couvrent le cycle complet de l'API, la validation (titre vide ou d'espaces, longueurs,
priorité, date, corps invalide), les caractères spéciaux, les tâches inexistantes et les filtres.
Ils ont été vérifiés en cassant volontairement le code (voir `JOURNAL.md`).

## Utilisation d'un assistant de code

Le projet a été réalisé avec l'aide d'assistants de code (opencode puis Claude). Chaque demande importante,
ce qui a été généré et ce qui a été relu ou corrigé sont consignés dans [`JOURNAL.md`](JOURNAL.md).

## Design

L'interface a été retravaillée pour être plus attrayante : fond en dégradés colorés, panneaux avec effet
glassmorphism, typographie Plus Jakarta Sans, cartes statistiques colorées, badges de priorité, états
interactifs soignés et mise en page responsive.

## Stack technique

- **Backend** : Python, Flask, sqlite3 (bibliothèque standard)
- **Frontend** : HTML5, CSS3, JavaScript (Fetch API, `<dialog>`)
- **Données** : SQLite, fichier local `data/tasks.db`
