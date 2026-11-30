# Journal des demandes à l'assistant de code

Ce journal note chaque demande importante faite à un assistant de code (opencode, puis Claude),
ce qu'il a produit et ce que j'ai vérifié ou corrigé moi-même.

> Les demandes sont citées telles qu'envoyées, ou résumées fidèlement lorsqu'elles étaient longues.
> Les vérifications marquées « assistant » ont été exécutées par l'assistant ; celles marquées
> « à faire » restent à réaliser par moi.

---

## Chronologie des demandes importantes

| Date | Demande | Résultat / action | Trace |
| --- | --- | --- | --- |
| 30/11/2026 | Mettre le projet sur GitHub (`echo`, `git init`, `git add`, `git commit`, `git branch`, `git remote`, `git push`) | Dépôt initialisé, branche `main`, premier commit poussé | `3096bca` |
| 30/11/2026 | « Tu es un développeur web expérimenté en HTML, CSS, Javascript, et python avec 4 ans d'expérience » | Cadrage du rôle ; aucune production de code à ce stade | — |
| 30/11/2026 | « Ta tâche est de réaliser une application de gestion de tâche en utilisant HTML, CSS pour le frontend et le backend en Python, PHP » | Clarification de la stack (Python/Flask + SQLite), puis génération complète du projet | `ec94def` → `c8feef3` |
| 30/11/2026 | « montre moi le rendu dans le local » | Serveur Flask démarré, page ouverte et vérifiée sur `http://localhost:5000` | tests 2/2 OK à ce stade (9/9 après l'étape 6) |
| 30/11/2026 | « fais le journal qui contient chaque demande importante à l'assistant » | Rédaction / complétion de ce journal | ce fichier |
| 30/11/2026 | « rend la page plus belle avec de belles couleurs tout ça et autres pour qu'elle soit plus attrayante en mettant à jour le journal bien sur » | Refonte visuelle du front (dégradés, cartes, typographie, états interactifs) + journal/README mis à jour | `c1e37ea` |
| 30/11/2026 | « il doit y avoir un mode clair et un mode sombre et les deux modes doivent être vraiment beaux et met à jour le journal » | Ajout du toggle clair/sombre, thème persistant, palettes dédiées light/dark | ce commit |
| 30/11/2026 | Validation et erreurs (Claude) | Corrections serveur injoignable et titre composé d'espaces (voir étape 5) | `994df0a` |
| 30/11/2026 | Tests (Claude) | 9 tests, vérification par casse volontaire (voir étape 6) | `1c6a175` |
| 30/11/2026 | Relecture finale (Claude) | Nettoyage et README enrichi (voir étape 7) | ce commit |

---

## Étape 1 — Plan (opencode)

- **Demande** : « Ta tâche est de réaliser une application de gestion de tâche en utilisant HTML, CSS pour le frontend et le backend en Python, PHP. » Aucun plan séparé n'a été demandé : le plan a été établi au moment de la clarification de la stack.
- **Résultat** : plan Flask + SQLite, API REST `/api/tasks`, front HTML/CSS/JS.
- **Relu / corrigé** : stack validée par l'utilisateur (Python/Flask plutôt que PHP, stockage SQLite) ; arborescence retenue : `app.py`, `templates/index.html`, `static/styles.css`, `static/app.js`, `tests/`.

## Étape 2 — Squelette (opencode)

- **Demande** : incluse dans la demande de réalisation ci-dessus (pas de prompt séparé).
- **Résultat** : structure `templates/`, `static/`, `tests/`, `requirements.txt`, `.gitignore`.
- **Vérifié** : serveur démarré avec un Python portable (Python absent du système) ; `http://localhost:5000` répond et la page se charge sans erreur console.
- **Commit** : `ec94def` « Squelette du projet : gitignore et dépendances »

## Étape 3 — Backend (opencode)

- **Demande** : incluse dans la demande de réalisation ; back-end Python/Flask + SQLite retenu.
- **Résultat** : API de création, lecture, modification, suppression, filtre et recherche (`app.py`, SQLite).
- **Vérifié** : `python -m unittest discover -s tests -t .` → 2/2 OK au premier passage ; routes également exercées depuis l'interface (ajout, cochage, filtre).
- **Commit** : `9c18e0b` « Backend : API REST des tâches avec SQLite et validation serveur »

## Étape 4 — Frontend (opencode)

- **Demande** : incluse dans la demande de réalisation ; contrôle visuel demandé par « montre moi le rendu dans le local ».
- **Résultat** : interface (liste, formulaire, filtres) reliée à l'API avec `fetch`.
- **Vérifié** : 3 tâches d'exemple ajoutées via l'API ; cochage d'une tâche → compteurs à jour (2 en cours / 1 terminée) ; filtre « Terminées » → 1 seule tâche ; aucune erreur console.
- **Commit** : `4212154` « Frontend : interface HTML/CSS/JS reliée à l'API »

## Étape 5 — Validation et erreurs (Claude)

- **Demande** : vérifier les cas limites (titre vide, tâche inexistante, serveur éteint, caractères spéciaux).
- **Constats après relecture du code** :
  - côté serveur : titre vide, trop long, priorité, date et `completed` invalides sont déjà refusés avec un message clair ;
  - côté navigateur : le texte s'affiche avec `textContent`, donc les caractères spéciaux et le HTML ne sont pas exécutés ;
  - **défaut 1** : serveur éteint → message d'erreur en anglais du navigateur (« Failed to fetch ») ;
  - **défaut 2** : un titre fait uniquement d'espaces n'était pas bloqué côté client (seulement côté serveur).
- **Corrections** : message en français « Serveur injoignable… » dans `api()`, et vérification du titre dans les deux formulaires (`static/app.js`) ; correction d'une coquille dans la docstring de `validate_task` (`app.py`).
- **Commit** : `994df0a` « Validation : serveur éteint et titre d'espaces côté client »

## Étape 6 — Tests (Claude)

- **Demande** : ajouter des tests, puis vérifier qu'ils échouent quand le code est volontairement cassé.
- **Résultat** : 9 tests (titre vide ou d'espaces, longueurs, corps invalide, caractères spéciaux et injection SQL, tâche inexistante, PATCH partiel, filtres).
- **Vérification par casse volontaire** (code remis ensuite en état) :

  | Casse volontaire dans `app.py` | Résultat des tests |
  | --- | --- |
  | suppression de la vérification du titre vide (`or not title.strip()`) | 2 échecs (`test_titre_vide_ou_espaces_refuse`) |
  | filtre `completed` inversé | 2 échecs (`test_filtres`, `test_create_list_update_delete`) |
  | `DELETE` d'un id inexistant ne renvoie plus 404 | 1 échec (`test_tache_inexistante`) |

  Les trois cassures ont été rejouées indépendamment sur des copies temporaires (opencode, 30/11/2026) :
  2, 2 et 1 échecs, conformes au tableau. Une fois le code restauré : 9 tests, tous OK.
- **Commit** : `1c6a175` « Tests : cas limites et vérification par casse volontaire »

## Étape 7 — Relecture finale (Claude)

- **Demande** : relire l'ensemble, supprimer le code inutile, finaliser le README.
- **Résultat** : aucun import ni fonction inutilisés dans `app.py` et `app.js` ; README complété (tests, usage d'un assistant, journal).
- **Vérification personnelle** : à faire par moi — relire `git diff`, lancer `python app.py`, puis tester manuellement l'ajout, la modification, la suppression et le filtre. Côté assistant : diff relu et tests relancés (9/9 OK).
- **Commit** : `5f39958` « README et journal : tests et usage de l'assistant de code »

## Étape 8 — Refonte visuelle (opencode)

- **Demande** : « rend la page plus belle avec de belles couleurs tout ça et autres pour qu'elle soit plus attrayante en mettant à jour le journal bien sur »
- **Résultat** : refonte de `templates/index.html` et `static/styles.css` (sans changer la logique métier) :
  - fond dégradé avec halo violet/rose/vert, panneaux glassmorphism ;
  - typographie Plus Jakarta Sans (Google Fonts) ;
  - cartes statistiques colorées, titres avec accent dégradé ;
  - boutons, filtres, champs et tâches avec états hover/focus/disabled plus marqués ;
  - barre de couleur par priorité sur les tâches, badges et dialog/toast retravaillés ;
  - responsive conservé + `prefers-reduced-motion`.
- **Vérifié** : `node --check static/app.js` OK ; `python -m unittest discover -s tests -t .` → 9/9 OK ; page rechargée sur `http://localhost:5000`.
- **Commit** : `c1e37ea` « UI : refonte visuelle plus attrayante et journal mis à jour »

## Étape 9 — Mode clair / sombre (opencode)

- **Demande** : « il doit y avoir un mode clair et un mode sombre et les deux modes doivent être vraiment beaux et met à jour le journal »
- **Résultat** : ajout d'un toggle de thème dans l'en-tête (`templates/index.html`, `static/app.js`, `static/styles.css`) :
  - détection du thème préféré (`localStorage`, puis `prefers-color-scheme`) ;
  - bascule clair/sombre avec icône soleil/lune, `aria-label`/`aria-pressed` mis à jour ;
  - palette claire lumineuse (dégradés indigo/rose/vert, surfaces claires, verre dépoli) ;
  - palette sombre profonde (fond bleu nuit, surfaces sombres translucides, accents néon doux, contrastes soignés) ;
  - couleurs des badges, inputs, dialog, toast et boutons adaptées aux deux thèmes.
- **Vérifié** : `node --check static/app.js` OK ; `python -m unittest discover -s tests -t .` → 9/9 OK ; captures plein écran prises en mode clair et en mode sombre sur `http://localhost:5000`.
- **Commit** : ce commit « UI : ajout du mode clair/sombre »

---

## Sécurité

Aucun secret, mot de passe ni donnée réelle dans le code ni dans les prompts.
