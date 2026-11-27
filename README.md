# TP2-DEV — Application FastAPI

Application Python (FastAPI) servant de base au TP2 « Travail collaboratif avec GitLab ».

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
uvicorn main:app --host 0.0.0.0 --port 8008 --reload
```

L'application écoute sur le port **8008** et sur toutes les interfaces
(`0.0.0.0`), ce qui permet aux autres machines du réseau local de la joindre.

## Tester l'application

```bash
curl http://localhost:8008/
# {"message":"it works !"}
```

- Documentation interactive (Swagger) : <http://localhost:8008/docs>
- Depuis une autre machine : remplacer `localhost` par l'adresse IP du poste hôte
  (`ipconfig` sous Windows, `nmcli device show` sous Linux).

## Endpoints

| Méthode | Route | Paramètres | Description |
| ------- | ----- | ---------- | ----------- |
| GET | `/` | — | Vérifie que l'API fonctionne |
| GET | `/addition` | `?a=1&b=2` | Somme de `a` et `b` |
| GET | `/greeting` | `?name=X` | Message d'accueil + nom du poste + IP locale |
| POST | `/multiply` | `{"a": 6, "b": 7}` | Produit de `a` et `b` |
| POST | `/divide` | `{"a": 10, "b": 4}` | Quotient de `a` par `b` (400 si `b = 0`) |
| DELETE | `/remove/{item_id}` | — | Supprime un élément du magasin en mémoire |
| PUT | `/update/{item_id}` | `{"name": "nouveau"}` | Met à jour le nom d'un élément |

## Versions

| Tag | Contenu |
| --- | ------- |
| `v0.1` | Application minimale (`GET /`) |
| `v0.2` | `GET /addition` + `GET /greeting` |
| `v1.2` | `POST /multiply` + `POST /divide` |
| `v1.3` | `DELETE /remove/{id}` + `PUT /update/{id}` |

Voir [RAPPORT.md](RAPPORT.md) pour le détail des étapes, des merge requests et des tests.
