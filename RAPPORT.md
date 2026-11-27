# TP2 — Travail collaboratif avec GitLab

**Projet GitLab :** <https://gitlab.com/zyoussefxd123/tp2-dev>
**Application :** API REST FastAPI (`main.py`) — port **8008**
**Environnement :** Windows 11, Python 3.13.14, FastAPI 0.165.0, Uvicorn 0.54.0, Git 2.56.0

> **Remarque préalable — travail en solo.**
> Le TP prévoit des équipes de 3 (leader, dev1, dev2). N'ayant pas d'équipiers, les trois rôles
> sont simulés avec **un seul compte GitLab** et **une seule machine** :
> chaque « développeur » travaille sur sa propre branche, comme le demande le TP.
> Deux conséquences, assumées et documentées :
> 1. Les étapes 1–2 (ajout de dev1/dev2 comme membres) sont sans objet : le compte est déjà
>    Maintainer du projet.
> 2. GitLab **interdit d'approuver sa propre merge request**. Les MRs ont donc été relues
>    (diff vérifié) puis fusionnées **sans approbation formelle**. Toutes les autres étapes
>    (branches, MRs, conflit, tags, tests réseau) sont reproduites à l'identique.

---

## 1. Environnement et mise en place (étapes 1 à 4)

| Étape | Action | Commande / résultat |
| ----- | ------ | ------------------- |
| 1 | Projet `TP2-DEV` créé dans le groupe, compte Maintainer | <https://gitlab.com/zyoussefxd123/tp2-dev> |
| 2 | Vérification des accès | Sans objet (compte unique) |
| 3 | Clonage avec personal token | `git clone https://oauth2:<TOKEN>@gitlab.com/zyoussefxd123/tp2-dev.git` |
| 4 | Application FastAPI minimale | `main.py` : `GET /` → `{"message": "it works !"}` |

Le `README.md` contient la commande de lancement et la procédure de test :

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8008 --reload
# test : http://localhost:8008/   ou   curl http://localhost:8008/
# docs : http://localhost:8008/docs
```

> Le token personnel n'est **jamais** commité : il n'apparaît que dans l'URL du remote local
> (`.git/config`), conformément à la consigne du TP. Il est à **révoquer** une fois le TP terminé.

---

## 2. Simulation des développeurs (étape 5)

Chaque développeur récupère la dernière version et lance l'application :

```bash
git pull origin main
uvicorn main:app --host 0.0.0.0 --port 8008
```

Vérification : `GET /` renvoie bien `{"message": "it works !"}`.

---

## 3. Développement en parallèle et merge requests (étapes 6 à 8)

Les deux branches sont créées **à partir du même commit** (`7fa62ce`), ce qui garantit
la divergence exigée par le TP.

### Dev1 — `feature/addition`

```bash
git checkout -b feature/addition
# ajout de l'endpoint GET /addition
git add main.py
git commit -m "add addition endpoint"
git push origin feature/addition
```

```python
@app.get("/addition")
def addition(a: float, b: float):
    return {"result a+b =": a + b, "developer": "Dev1"}
```

### Dev2 — `feature/greeting`

```bash
git checkout main
git checkout -b feature/greeting
# ajout de l'endpoint GET /greeting
git add main.py
git commit -m "add greeting endpoint"
git push origin feature/greeting
```

```python
def get_local_ip() -> str:
    """Return the local IP of the interface used to reach the internet."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("8.8.8.8", 80))
        return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        sock.close()


@app.get("/greeting")
def greeting(name: str):
    return {
        "message": f"Hello, {name}",
        "developer": "Dev2",
        "hostname": socket.gethostname(),
        "IP": get_local_ip(),
    }
```

### Merge requests

| MR | Branche source | Auteur simulé | Résultat |
| -- | -------------- | ------------- | -------- |
| !1 | `feature/addition` | Dev1 | **Fusionnée** |
| !2 | `feature/greeting` | Dev2 | **Conflit** → résolu → fusionnée |

### Le conflit (étape 8) — interprétation

Après la fusion de !1, la branche `feature/greeting` est en retard d'un commit. Les deux
développeurs ont ajouté du code **au même endroit** : à la fin de `main.py`, juste après
l'endpoint racine. Git ne peut pas décider quel bloc garder :

```
Auto-merging main.py
CONFLICT (content): Merge conflict in main.py
Automatic merge failed; fix conflicts and then commit the result.
```

GitLab bloque alors la fusion : `merge_status: cannot_be_merged`, `has_conflicts: true`.

**Résolution :** fusion de `main` dans la branche source, conservation des **deux** endpoints
(addition *et* greeting), puis commit de résolution :

```bash
git checkout feature/greeting
git merge origin/main          # conflit
# édition manuelle de main.py : on garde addition + greeting, sans marqueurs
git add main.py
git commit -m "Merge branch 'main' into feature/greeting (resolve conflict)"
git push origin feature/greeting
```

La MR !2 devient fusionnable et est fusionnée ; la branche est supprimée.

---

## 4. Version v0.2 (étapes 9 et 10)

```bash
git checkout main
git pull origin main
```

Tests sur la machine « leader » :

| Requête | Résultat |
| ------- | -------- |
| `GET /` | `{"message":"it works !"}` |
| `GET /addition?a=1&b=2` | `{"result a+b =":3.0,"developer":"Dev1"}` |
| `GET /greeting?name=Dev` | `{"message":"Hello, Dev","developer":"Dev2","hostname":"DESKTOP-C6T4LNO","IP":"10.26.13.187"}` |

Adresse IP partagée avec les développeurs : `10.26.13.187` (port 8008), obtenue par
`ipconfig`. Les tests via cette IP sont concluants (voir §7).

```bash
git tag -a v0.2 -m "Version 0.2 : endpoints addition et greeting integres"
git push origin v0.2
```

> `v0.1` a été créée **a posteriori** sur le premier commit (`e600ba5`, étape 4) afin de
> rendre possible la comparaison `git diff v0.1 v1.2` demandée à l'étape 13.

---

## 5. Endpoints arithmétiques (étapes 11 à 13)

Un modèle commun `Operands` est ajouté sur `main` avant de créer les branches, afin que
les deux développeurs ne redéfinissent pas la même classe (source de conflit inutile).

```python
class Operands(BaseModel):
    a: float
    b: float
```

### Dev1 — `feature/multiply`

```python
@app.post("/multiply")
def multiply(payload: Operands):
    return {"result a*b =": payload.a * payload.b, "developer": "Dev1"}
```

### Dev2 — `feature/divide`

```python
@app.post("/divide")
def divide(payload: Operands):
    if payload.b == 0:
        raise HTTPException(status_code=400, detail="Division by zero is not allowed")
    return {"result a/b =": payload.a / payload.b, "developer": "Dev2"}
```

MRs !3 et !4 : `mergeable`, fusionnées, branches supprimées.

Tag **v1.2** :

```bash
git tag -a v1.2 -m "Version 1.2 : endpoints multiply et divide integres"
git push origin v1.2
```

Comparaison des versions :

```bash
git diff --stat v0.1 v1.2
#  .gitignore       |  6 +++++-
#  main.py          | 51 +++++++++++++++++++++++++++++++++++++++++++++++++--
#  requirements.txt |  2 ++
#  3 files changed, 56 insertions(+), 3 deletions(-)
```

**Changements v0.1 → v1.2 :** ajout des endpoints `/addition`, `/greeting`, `/multiply`,
`/divide`, du helper `get_local_ip()`, du modèle `Operands`, de `requirements.txt` et
complétion du `.gitignore`.

---

## 6. Suppression et mise à jour (étapes 14 à 17)

Un magasin en mémoire et le modèle `ItemUpdate` sont ajoutés sur `main` avant les branches :

```python
class ItemUpdate(BaseModel):
    name: str


ITEMS: dict[int, dict] = {
    1: {"id": 1, "name": "item-1"},
    2: {"id": 2, "name": "item-2"},
}
```

| Branche | Endpoint | Résultat |
| ------- | -------- | -------- |
| `feature/delete` | `DELETE /remove/{item_id}` | MR !5 fusionnée |
| `feature/update` | `PUT /update/{item_id}` | MR !6 fusionnée |

```python
@app.delete("/remove/{item_id}")
def remove(item_id: int):
    if item_id not in ITEMS:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    return {"deleted": ITEMS.pop(item_id), "developer": "Dev1"}


@app.put("/update/{item_id}")
def update(item_id: int, payload: ItemUpdate):
    if item_id not in ITEMS:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    ITEMS[item_id]["name"] = payload.name
    return {"updated": ITEMS[item_id], "developer": "Dev2"}
```

Tag **v1.3** (annoté, étape 17) :

```bash
git tag -a v1.3 -m "Version stable après ajout des fonctionnalités."
git push origin v1.3
```

---

## 7. Campagne de tests finale (étapes 13 et 16)

Tests exécutés sur `main` après toutes les fusions :

| # | Requête | Réponse | Statut |
| - | ------- | ------- | ------ |
| 1 | `GET /` | `{"message":"it works !"}` | ✅ |
| 2 | `GET /addition?a=1&b=2` | `{"result a+b =":3.0,"developer":"Dev1"}` | ✅ |
| 3 | `GET /greeting?name=Dev` | `{"message":"Hello, Dev","developer":"Dev2","hostname":"DESKTOP-C6T4LNO","IP":"10.26.13.187"}` | ✅ |
| 4 | `POST /multiply` `{"a":6,"b":7}` | `{"result a*b =":42.0,"developer":"Dev1"}` | ✅ |
| 5 | `POST /divide` `{"a":10,"b":4}` | `{"result a/b =":2.5,"developer":"Dev2"}` | ✅ |
| 6 | `POST /divide` `{"a":10,"b":0}` | `{"detail":"Division by zero is not allowed"}` — HTTP 400 | ✅ |
| 7 | `DELETE /remove/1` | `{"deleted":{"id":1,"name":"item-1"},"developer":"Dev1"}` | ✅ |
| 8 | `DELETE /remove/99` | `{"detail":"Item 99 not found"}` — HTTP 404 | ✅ |
| 9 | `PUT /update/2` `{"name":"item-2-renamed"}` | `{"updated":{"id":2,"name":"item-2-renamed"},"developer":"Dev2"}` | ✅ |
| 10 | `PUT /update/99` `{"name":"x"}` | `{"detail":"Item 99 not found"}` — HTTP 404 | ✅ |

Tests via l'adresse réseau du poste « leader » (et non `localhost`), l'application étant
lancée avec `--host 0.0.0.0` :

```bash
curl http://10.26.13.187:8008/addition?a=1&b=2
# {"result a+b =":3.0,"developer":"Dev1"}
curl -X POST http://10.26.13.187:8008/multiply -H "Content-Type: application/json" -d '{"a":3,"b":4}'
# {"result a*b =":12.0,"developer":"Dev1"}
```

Aucune régression : les endpoints des étapes précédentes répondent toujours correctement.

---

## 8. Tags et retour arrière (étape 18)

```bash
git tag -a v1.3 -m "Version stable après ajout des fonctionnalités."
git show v1.3
```

Retour à une version antérieure :

```bash
git checkout v1.2      # detached HEAD : code sans /remove et /update
git checkout main      # retour à la version courante
```

Un tag Git est une **référence figée** vers un commit. Contrairement à une branche, il ne
bouge pas quand de nouveaux commits arrivent : il permet de retrouver, compiler ou déployer
exactement l'état du code à un instant donné (ici `v0.2`, `v1.2`, `v1.3`).

---

## 9. `git reset` (étape 19)

Démonstration sur une branche jetable (`demo-reset`) :

```bash
git checkout -b demo-reset
# commit volontairement indésirable
git commit -m "temp: commit à annuler"

git reset --soft HEAD~1     # annule le commit, garde les changements dans l'index (staged)
git status                  # -> les modifications sont toujours prêtes à être commitées

git commit -m "temp: commit à annuler"
git reset --hard HEAD~1     # annule le commit ET supprime les modifications
git status                  # -> working tree propre
```

| Option | Commit | Index (staging) | Working tree |
| ------ | ------ | --------------- | ------------ |
| `--soft` | annulé | conservé | conservé |
| `--mixed` (défaut) | annulé | vidé | conservé |
| `--hard` | annulé | vidé | **supprimé** |

`--hard` est destructif : à n'utiliser que sur du travail dont on ne veut vraiment plus.

---

## 10. Réponses aux questions de validation

**1. Pourquoi créer des merge requests ?**
Pour relire et valider le code avant qu'il n'entre dans `main` : la MR affiche le diff,
permet les commentaires, les tests automatiques (CI) et garde une trace de *qui* a proposé
*quoi* et *pourquoi*. Elle protège la branche principale et documente l'historique des
intégrations.

**2. Pourquoi tester depuis un PC connecté au réseau ? Le test local ne suffit-il pas ?**
Le test local valide la logique métier, mais pas le déploiement : le serveur peut n'écouter
que sur `127.0.0.1` (`--host` mal configuré), un pare-feu peut bloquer le port 8008, ou le
code peut dépendre de ressources propres à la machine du développeur. Tester via l'IP du
poste hôte vérifie que l'application est réellement joignable par les autres membres de
l'équipe, dans les conditions d'utilisation réelles.

**3. Pourquoi utiliser un personal token lors du clone ?**
Parce que GitLab n'accepte plus le mot de passe du compte pour les opérations Git en HTTPS
(et la double authentification l'interdit). Le token est un secret dédié, limité à des
scopes précis et révocable indépendamment : on peut le supprimer sans changer le mot de
passe, et il évite de ressaisir ses identifiants à chaque `push`/`pull`.

**4. Qu'est-ce qu'une régression ?**
C'est la réapparition d'un bug, ou la casse d'une fonctionnalité qui fonctionnait
auparavant, à cause d'une modification ultérieure du code. Dans ce TP, une régression
serait par exemple que l'ajout de `/divide` casse `/addition`. D'où l'intérêt de rejouer
toute la campagne de tests après chaque fusion (étape 16) et de comparer les versions
(`git diff v0.1 v1.2`).

---

## 11. Bilan

- 6 merge requests créées, dont une bloquée par un conflit puis résolue.
- 4 tags : `v0.1`, `v0.2`, `v1.2`, `v1.3`.
- 7 endpoints fonctionnels, testés en local et via l'adresse IP du réseau.
- Historique Git linéaire côté `main`, branches supprimées après fusion.
- Écart assumé : travail en solo (pas d'approbation de MR possible, pas d'ajout de membres).
