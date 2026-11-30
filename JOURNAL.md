# Journal des demandes à l'assistant de code

Ce journal note chaque demande importante faite à un assistant de code (opencode, puis Claude),
ce qu'il a produit et ce que j'ai vérifié ou corrigé moi-même.

---

## Étape 1 — Plan (opencode)

- **Tu es un developpeur web expérimenté en HTML, CSS, Javascript, et python avec 4 ans d'expérience. Ta tache est de réaliser une application de gestion de tâche en utilisant HTML, CSS pour le frontend et le  backend en Python, PHP** : [À COMPLÉTER] (plan de l'application : structure des fichiers, routes de l'API, modèle de données)
- **Résultat** : plan Flask + SQLite, API REST `/api/tasks`, front HTML/CSS/JS.
- **Relu / corrigé** : [À COMPLÉTER]

## Étape 2 — Squelette (opencode)

- **Demande** : [À COMPLÉTER]
- **Résultat** : structure `templates/`, `static/`, `tests/`, `requirements.txt`, `.gitignore`.
- **Vérifié** : le serveur démarre avec `python app.py`.
- **Commit** : « Squelette du projet : gitignore et dépendances »

## Étape 3 — Backend (opencode)

- **Demande** : [À COMPLÉTER]
- **Résultat** : API de création, lecture, modification, suppression, filtre et recherche (`app.py`, SQLite).
- **Vérifié** : [À COMPLÉTER] (test des routes à la main ou avec un outil de requêtes)
- **Commit** : « Backend : API REST des tâches avec SQLite et validation serveur »

## Étape 4 — Frontend (opencode)

- **Demande** : [À COMPLÉTER]
- **Résultat** : interface (liste, formulaire, filtres) reliée à l'API avec `fetch`.
- **Vérifié** : [À COMPLÉTER]
- **Commit** : « Frontend : interface HTML/CSS/JS reliée à l'API »

## Étape 5 — Validation et erreurs (Claude)

- **Demande** : vérifier les cas limites (titre vide, tâche inexistante, serveur éteint, caractères spéciaux).
- **Constats après relecture du code** :
  - côté serveur : titre vide, trop long, priorité, date et `completed` invalides sont déjà refusés avec un message clair ;
  - côté navigateur : le texte s'affiche avec `textContent`, donc les caractères spéciaux et le HTML ne sont pas exécutés ;
  - **défaut 1** : serveur éteint → message d'erreur en anglais du navigateur (« Failed to fetch ») ;
  - **défaut 2** : un titre fait uniquement d'espaces n'était pas bloqué côté client (seulement côté serveur).
- **Corrections** : message en français « Serveur injoignable… » dans `api()`, et vérification du titre dans les deux formulaires (`static/app.js`) ; correction d'une coquille dans la docstring de `validate_task` (`app.py`).
- **Commit** : « Validation : serveur éteint et titre d'espaces côté client »

## Étape 6 — Tests (Claude)

- **Demande** : ajouter des tests, puis vérifier qu'ils échouent quand le code est volontairement cassé.
- **Résultat** : 9 tests (titre vide ou d'espaces, longueurs, corps invalide, caractères spéciaux et injection SQL, tâche inexistante, PATCH partiel, filtres).
- **Vérification par casse volontaire** (code remis ensuite en état) :

  | Casse volontaire dans `app.py` | Résultat des tests |
  | --- | --- |
  | suppression de la vérification du titre vide | 2 échecs (`test_titre_vide_ou_espaces_refuse`) |
  | filtre `completed` inversé | 2 échecs (`test_filtres`, `test_create_list_update_delete`) |
  | `DELETE` d'un id inexistant ne renvoie plus 404 | 1 échec (`test_tache_inexistante`) |

  Une fois le code restauré : 9 tests, tous OK.
- **Commit** : « Tests : cas limites et vérification par casse volontaire »

## Étape 7 — Relecture finale (Claude)

- **Demande** : relire l'ensemble, supprimer le code inutile, finaliser le README.
- **Résultat** : aucun import ni fonction inutilisés dans `app.py` et `app.js` ; README complété (tests, usage d'un assistant, journal).
- **Vérification personnelle** : [À COMPLÉTER] (relecture de `git diff`, test manuel final)
- **Commit** : « README : tests et usage de l'assistant de code »

---

## Sécurité

Aucun secret, mot de passe ni donnée réelle dans le code ni dans les prompts.
