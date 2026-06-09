# AsMao Votechain

> Plateforme de vote en ligne sécurisé — Projet Semestre 2 · Licence 2 Informatique · ISI

---

## Présentation

AsMao Votechain est une application web de vote électronique développée avec Flask et MySQL. Elle permet à des électeurs inscrits de voter pour des candidats lors d'élections ouvertes, avec chiffrement des votes, traçabilité blockchain et tableau de bord administrateur.

---

## Fonctionnalités

- Inscription et connexion des électeurs
- Création et gestion des élections (ouvrir / fermer / supprimer)
- Ajout et suppression de candidats par élection
- Vote chiffré avec Fernet (cryptography)
- Traçabilité des votes via une blockchain maison
- Dashboard admin avec statistiques en temps réel
- Protection des routes par JWT stocké en cookie HTTP-only
- Blocage de compte après 5 tentatives de connexion échouées

---

## Stack technique

| Couche | Technologie |
|---|---|
| Backend | Python 3.14 · Flask 3.1 |
| Base de données | MySQL · SQLAlchemy 2.0 · Flask-Migrate |
| Authentification | PyJWT 2.11 · Werkzeug 3.1 (scrypt) |
| Chiffrement votes | Cryptography 46 (Fernet) |
| Frontend | Bootstrap 5 · HTML/CSS · Jinja2 |
| Connecteur MySQL | PyMySQL 1.1 |
| Variables d'env | python-dotenv |

---

## Structure du projet

```
asmao-votechain/
├── app.py                  # Point d'entrée Flask
├── config.py               # Configuration (charge .env)
├── extensions.py           # Initialisation SQLAlchemy
├── models.py               # Modèles : Electeur, Election, Candidat, Vote, Bloc
├── routes.py               # Routes publiques : login, register, vote
├── admin.py                # Routes admin : dashboard, candidats, élections
├── auth.py                 # Décorateurs JWT : token_required, admin_required
├── blockchain.py           # Blockchain maison pour traçabilité
├── crypto.py               # Chiffrement Fernet des votes
├── bootstrap/
│   ├── bootstrap.min.css
│   └── bootstrap.min.js
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── vote.html
│   ├── confirmation.html
│   └── admin/
│       ├── dashboard.html
│       ├── candidats.html
│       ├── electeurs.html
│       └── resultats.html
├── migrations/             # Migrations Alembic
├── .env                    # Variables secrètes (non versionné)
├── .gitignore
└── requierements.txt
```

---

## Installation

### Prérequis

- Python 3.10+
- MySQL Server démarré
- Git

### Étapes

**1. Cloner le dépôt**
```bash
git clone https://github.com/maoloudseye/asmao-votechain.git
cd asmao-votechain
```

**2. Créer et activer l'environnement virtuel**
```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # pour Mac ou Linux
```

**3. Installer les dépendances**
```bash
pip install -r requierements.txt
```

**4. Créer la base de données MySQL**
```sql
CREATE DATABASE votechain_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

**5. Configurer le fichier `.env`**
```env
DB_URI=mysql+pymysql://root:MOT_DE_PASSE@localhost/votechain_db  # penser à mettre le mot de passe s'il en existe ( exemple moi j'utilise Datagrip)
SECRET_KEY=une_cle_secrete_longue_et_aleatoire
JWT_SECRET=une_autre_cle_jwt_secrete
FERNET_KEY=ta_cle_fernet_base64
```

> Pour générer une FERNET_KEY :
> ```python
> from cryptography.fernet import Fernet
> print(Fernet.generate_key().decode())
> ```

**6. Créer les tables**
```bash
flask db upgrade
```
> Si erreur de migration, utilise à la place :
> ```bash
> flask shell
> >>> from extensions import db
> >>> db.create_all()
> >>> exit()
> ```

**7. Créer le compte administrateur**
> Ce compte se creer de maniere manuelle et non dans l'insterface car il est sensé etre protégé.
```bash
flask shell
```
```python
from extensions import db
from models import Electeur
admin = Electeur(nom="Admin", email="admin@votechain.com", role="admin")
admin.set_password("ton_mot_de_passe")
db.session.add(admin)
db.session.commit()
exit()
```

**8. Lancer l'application**
```bash
python app.py
```

Ouvre **http://127.0.0.1:5000** dans ton navigateur.

---

## Sécurités mises en place

| Menace | Protection | Système |
|---|---|---|
| Mot de passe en clair | Hachage scrypt | Werkzeug `generate_password_hash` |
| Brute force login | Blocage 15 min après 5 échecs | SQLAlchemy · logique Python |
| Accès routes sans connexion | Vérification cookie JWT | Décorateur `@token_required` |
| Accès admin par un électeur | Vérification du rôle dans le token | Décorateur `@admin_required` |
| Token falsifié | Signature HS256 vérifiée | PyJWT `jwt.decode()` |
| Double vote | Contrainte `UniqueConstraint` en BDD | SQLAlchemy · modèle `Vote` |
| Vote lisible en base | Chiffrement symétrique Fernet | Cryptography |
| Secrets en clair dans le code | Variables d'environnement | python-dotenv |
| Intégrité des votes | Chaîne de blocs avec hash SHA-256 | Blockchain custom |

---

## Tests Postman

Importe la collection et configure la variable d'environnement `base_url = http://127.0.0.1:5000`.

| # | Test | Méthode | Route | Résultat attendu |
|---|---|---|---|---|
| 1 | Login valide | POST | `/login` | 302 + cookie `token` |
| 2 | Mauvais mot de passe | POST | `/login` | 200 · message erreur |
| 3 | Brute force (5 essais) | POST | `/login` x5 | `Compte bloqué temporairement` |
| 4 | Route protégée sans token | GET | `/vote` | 302 → `/login` |
| 5 | Route admin sans token | GET | `/admin/` | 302 → `/login` |
| 6 | Token falsifié | GET | `/vote` | 302 → `/login` |
| 7 | Électeur → page admin | GET | `/admin/` | 403 `Accès refusé` |
| 8 | Double vote | POST | `/vote` x2 | `Vous avez déjà voté` |
| 9 | Admin → page vote | GET | `/vote` | 302 → `/admin/` |
| 10 | Email dupliqué | POST | `/register` | `Email déjà utilisé` |

---

## Auteur

**Madoloud Seye** et **Astou Mbacké Seck** — Étudiants en Licence 2 Informatique · ISI Dakar  
Projet Semestre 2 · 2025–2026

---

## Licence

Projet académique
