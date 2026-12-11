# TP3-DEV — Intégration Continue (FastAPI + GitLab CI)

Application FastAPI du TP2, étendue dans le TP3 avec un endpoint de **soustraction**,
des **tests unitaires**, un calcul de **couverture de code** et un scan de **qualité (Pylint)**,
le tout automatisé dans un pipeline GitLab CI.

## Installation

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

## Lancer l'application

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8008 --reload
```

- API : <http://localhost:8008>
- Documentation interactive : <http://localhost:8008/docs>

## Endpoints

| Méthode | Route | Paramètres | Description |
| ------- | ----- | ---------- | ----------- |
| GET | `/` | — | Vérifie que l'API fonctionne |
| GET | `/addition` | `?a=1&b=2` | Somme de `a` et `b` |
| GET | `/soustraction` | `?a=5&b=3` | Différence `a - b` (**nouveau TP3**) |
| GET | `/greeting` | `?name=X` | Message d'accueil + nom du poste + IP locale |
| POST | `/multiply` | `{"a": 6, "b": 7}` | Produit de `a` et `b` |
| POST | `/divide` | `{"a": 10, "b": 4}` | Quotient de `a` par `b` (400 si `b = 0`) |
| DELETE | `/remove/{item_id}` | — | Supprime un élément du magasin en mémoire |
| PUT | `/update/{item_id}` | `{"name": "nouveau"}` | Met à jour le nom d'un élément |

## Tests unitaires

Les tests utilisent `fastapi.testclient.TestClient` (voir `test_main.py`) :

```bash
pytest -v
```

## Couverture de code

```bash
pytest -v --cov=app --cov-report=term --cov-report=xml:coverage.xml --cov-report=html
```

Le rapport HTML est généré dans `htmlcov/index.html` et permet d'identifier les lignes
non couvertes. Le projet atteint **100 %** de couverture sur `app/main.py`.

## Qualité du code (Pylint)

```bash
pylint app test_main.py
```

Score visé : **10.00/10**. La configuration se trouve dans `.pylintrc`
(`good-names` pour `a`, `b`, `app` imposés par l'API FastAPI, et
`too-few-public-methods` désactivé pour les modèles Pydantic).

## Pipeline d'intégration continue

Le fichier `.gitlab-ci.yml` définit deux stages exécutés dans cet ordre :

| Stage | Job | Rôle |
| ----- | --- | ---- |
| `code_quality` | `pylint` | Analyse statique, échoue si le score est insuffisant |
| `test` | `run-test` | Lance `pytest` et publie le rapport **JUnit XML** en artefact |
| `test` | `calculate-coverage` | Calcule la couverture, échoue sous **90 %**, publie `coverage.xml` et le pourcentage dans GitLab |

Chaque job tourne dans l'image `python:3.13-slim` et installe les dépendances de
`requirements.txt`.

### Exécution réelle sur GitHub Actions

> **Note :** GitLab.com refuse de créer les pipelines des comptes non vérifiés
> (« The pipeline failed due to the user not being verified »), y compris avec un runner
> auto-hébergé. Le même pipeline est donc exécuté sur GitHub Actions
> (`.github/workflows/ci.yml`), avec une stricte équivalence :

| Stage GitLab | Job GitLab | Job GitHub Actions |
| ------------ | ---------- | ------------------ |
| `code_quality` | `pylint` | `pylint` |
| `test` | `run-test` (JUnit XML) | `run-test` (artefact JUnit + rapport de tests) |
| `test` | `calculate-coverage` | `calculate-coverage` (résumé + `coverage.xml`) |

Les jobs s'enchaînent avec `needs:` (pylint → run-test → calculate-coverage), ce qui
reproduit l'ordre des stages GitLab. Le pourcentage de couverture est publié dans le
résumé du job (`GITHUB_STEP_SUMMARY`), GitHub n'ayant pas de colonne « Coverage » native.

### Interprétation de la couverture

`pytest --cov=app` indique le nombre d'instructions de `app/main.py` exécutées par les tests.
Une couverture de 100 % signifie que chaque ligne (y compris les branches d'erreur
`404`, `400` et le repli `OSError` de `get_local_ip`) est exécutée au moins une fois.

## Réponses aux questions de validation

**1. Pourquoi développe-t-on des tests unitaires et quel est leur impact sur la qualité du code ?**
Un test unitaire vérifie automatiquement le comportement d'une fonction isolée. Il documente
le contrat attendu, permet de refactoriser sans crainte et détecte immédiatement une
régression. Un code testé est plus fiable, plus lisible et plus simple à maintenir : la
qualité ne se limite pas au style, elle inclut la confiance dans le comportement.

**2. Comment la couverture de code aide-t-elle à détecter les régressions ?**
La couverture mesure la part du code réellement exécutée par les tests. Une ligne non
couverte n'est protégée par aucun test : une modification peut la casser sans que le
pipeline ne le signale. En suivant la couverture, on repère les zones à risque et on
complète les tests ; couplée à la CI, elle garantit que chaque push est vérifié avant
fusion, ce qui empêche les régressions d'atteindre `main`.

**3. Est-ce que le fait de créer un repository pour chaque développeur est une bonne pratique ?**
Non. Un dépôt par développeur isole le code, empêche l'intégration continue, duplique la
configuration et rend les revues et les fusions difficiles. La bonne pratique est un dépôt
commun avec une branche par fonctionnalité (`feature/...`) et des merge requests, ce qui
permet la revue de code et l'exécution du pipeline avant fusion.

**4. Faut-il merger le plus fréquemment sur `main` ou laisser le travail de chaque développeur sur une branche séparée ?**
Il faut intégrer fréquemment, par petites merge requests validées par le pipeline. Des
branches qui vivent trop longtemps divergent, provoquent des conflits et retardent la
détection des erreurs. Le bon équilibre : branches courtes, MR relues, pipeline vert, puis
fusion rapide dans `main`.


## TP4 - Docker et test de charge (Locust)

### Image Docker

```bash
docker build -t dockeryz123/tp3-dev:tp4 .
docker run -d -p 8080:8000 --name tp3-api dockeryz123/tp3-dev:tp4
curl http://localhost:8080/
```

L'application écoute sur le port **8000 dans le conteneur** ; `-p 8080:8000` le publie
sur **8080** de la machine. `--host 0.0.0.0` est obligatoire : `127.0.0.1` à
l'intérieur du conteneur n'est pas joignable depuis l'hôte.

### Tests exécutés dans l'image

```bash
docker run --rm dockeryz123/tp3-dev:tp4 pytest -q
```

### Test de charge avec Locust

```bash
pip install -r requirements-dev.txt
locust -f locustfile.py --host http://localhost:8080                # interface : http://localhost:8089
locust -f locustfile.py --host http://localhost:8080 --headless -u 20 -r 5 -t 30s --csv results/run
```

Ou avec Docker Compose : `docker compose up -d --build api` puis `docker compose up locust`.

### Résultats mesurés (20 s, machine de développement)

| Utilisateurs | Requêtes | Échecs | Débit | Médiane | p95 |
|---|---|---|---|---|---|
| 20 | 286 | 0 | 14,9 req/s | 10 ms | 53 ms |
| 100 | 1427 | 0 | 74,0 req/s | 11 ms | 69 ms |

Lecture : `p95` = 95 % des requêtes sont plus rapides que cette valeur ; un débit qui
plafonne alors que la latence augmente signale la saturation (un seul worker Uvicorn).
`/secure` répond 200 car l'en-tête `api-key` est envoyé dans `on_start`.
Attention : `ITEMS` est en mémoire, deux instances ne partagent donc pas leur état.