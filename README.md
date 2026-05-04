# 🎬 BigData Movies Project

Plateforme d’analyse et de recommandation de films construite autour d’une architecture **Medallion / Data Lakehouse**. Le projet couvre toute la chaîne: exploration, nettoyage, feature engineering, ingestion PostgreSQL et dashboard interactif Streamlit avec recommandations intelligentes.

## Vue d'ensemble

Le projet transforme un jeu de données de films en un produit analytique complet.

```text
Raw layer        -> Données brutes
Silver layer     -> Données nettoyées et standardisées
Gold layer       -> Données agrégées prêtes pour l'analyse
PostgreSQL       -> Stockage relationnel pour requêtes et dashboard
Streamlit        -> Interface web interactive
```

L’objectif est double:

1. construire un pipeline de données propre et reproductible;
2. offrir une expérience utilisateur moderne pour explorer les films et découvrir des recommandations similaires.

## Fonctionnalités principales

- Exploration des données brutes avec un script de contrôle rapide.
- Nettoyage complet des données movie-centric.
- Création de jeux de données analytiques Gold.
- Ingestion de la couche Silver dans PostgreSQL.
- Dashboard Streamlit moderne avec filtres, affiches TMDB et recommandations IA.
- Navigation fluide entre la liste des films et une vue de détails dédiée.
- Gestion des variables d’environnement pour la base de données et l’API TMDB.

## Architecture du projet

```text
bigdata-movies-project/
├── main.py
├── pyproject.toml
├── README.md
├── Data/
│   ├── Raw/
│   │   └── movies.csv
│   ├── Silver/
│   │   └── movies_clean.csv
│   └── Gold/
│       ├── avg_rating_year.csv
│       ├── films_per_year.csv
│       ├── popular_films.csv
│       └── top_films.csv
├── Docker/
│   └── docker-compose.yml
├── Scripts/
│   ├── clean_data.py
│   ├── dashboard.py
│   ├── feature_engineering.py
│   ├── ingest.py
│   ├── pipeline_db.py
│   └── test_load.py
└── Notebooks/
```

## Stack technique

- Python 3.11+
- pandas
- SQLAlchemy
- psycopg2
- Streamlit
- Plotly
- scikit-learn
- requests
- python-dotenv
- PostgreSQL 15
- Docker / Docker Compose
- uv pour la gestion des dépendances

## Pipeline de données

### 1. Exploration initiale

Script: `Scripts/test_load.py`

Ce script sert à vérifier rapidement le jeu de données source et à afficher:

- le nombre de lignes et de colonnes;
- les types de colonnes;
- un aperçu des premières lignes;
- les champs présents dans le fichier brut.

### 2. Nettoyage Raw -> Silver

Script: `Scripts/clean_data.py`

Ce script prépare les données pour l’analyse:

- suppression des colonnes inutiles comme `index`, `homepage` et `crew`;
- retrait des lignes incomplètes sur les champs critiques;
- conversion de `release_date` en format date;
- suppression des doublons;
- export dans `Data/Silver/movies_clean.csv`.

### 3. Feature Engineering Silver -> Gold

Script: `Scripts/feature_engineering.py`

Ce script produit quatre datasets analytiques:

- `top_films.csv` pour les meilleurs films selon la note moyenne;
- `popular_films.csv` pour les films les plus populaires;
- `films_per_year.csv` pour suivre la production annuelle;
- `avg_rating_year.csv` pour analyser l’évolution des notes.

### 4. Ingestion PostgreSQL

Script: `Scripts/ingest.py`

Ce script charge les données Silver dans PostgreSQL:

- lecture de `Data/Silver/movies_clean.csv`;
- connexion via SQLAlchemy et psycopg2;
- test de connexion avec `SELECT 1`;
- écriture dans la table `movies_clean`.

Variables d’environnement utilisées si présentes:

- `PGUSER`
- `PGPASSWORD`
- `PGHOST`
- `PGPORT`
- `PGDATABASE`

### 5. Chargement optionnel des trois couches

Script: `Scripts/pipeline_db.py`

Ce script utilitaire charge les couches Raw, Silver et Gold dans PostgreSQL sous forme de tables séparées. Il est pratique pour tester des requêtes SQL sur plusieurs niveaux du pipeline.

## Dashboard Streamlit

Script: `Scripts/dashboard.py`

Le dashboard propose une interface visuelle pour explorer les films à partir de la base PostgreSQL.

### Ce que l’utilisateur peut faire

- filtrer les films par titre, genre, note minimale et tri;
- consulter les tendances et statistiques globales;
- visualiser les affiches via l’API TMDB;
- ouvrir une vue détaillée d’un film sélectionné;
- parcourir les recommandations similaires générées par TF-IDF et cosine similarity.

### Navigation

La navigation est pensée pour être fluide:

- page d’accueil avec grille des films;
- bouton d’accès à une vue détaillée;
- retour simple vers la liste;
- conservation du film sélectionné via `st.session_state`.

### Détails affichés sur la vue film

- titre;
- synopsis;
- note moyenne;
- popularité;
- nombre de votes;
- date de sortie;
- genres;
- réalisateur;
- films similaires recommandés.

## Base de données et Docker

Le projet utilise PostgreSQL 15 via Docker. La configuration actuelle évite le conflit avec un PostgreSQL local en exposant le service sur le port hôte `5433`.

Fichier: `Docker/docker-compose.yml`

### Démarrer la base

```bash
cd Docker
docker compose up -d
```

### Vérifier le conteneur

```bash
docker ps
```

### Voir les logs

```bash
docker logs --tail 50 movies_db
```

## Installation

### 1. Créer l’environnement virtuel

```bash
uv venv
```

PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 2. Installer les dépendances

```bash
uv sync
```

## Exécution du projet

### Pipeline complet

```bash
python Scripts/test_load.py
python Scripts/clean_data.py
python Scripts/feature_engineering.py
python Scripts/ingest.py
```

### Lancer le dashboard

```bash
streamlit run Scripts/dashboard.py
```

## Configuration `.env`

Pour activer l’affichage des affiches TMDB et sécuriser les paramètres de connexion, vous pouvez créer un fichier `.env` à la racine:

```env
TMDB_API_KEY=your_api_key_here
PGUSER=admin
PGPASSWORD=admin
PGHOST=127.0.0.1
PGPORT=5433
PGDATABASE=movies_db
```

## Dépendances principales

Les dépendances sont définies dans `pyproject.toml`:

- pandas
- plotly
- psycopg2
- python-dotenv
- requests
- scikit-learn
- sqlalchemy
- streamlit

## Résolution des problèmes connus

### Conflit PostgreSQL sur le port 5432

Si une base locale écoute déjà sur `5432`, Docker utilise `5433` côté machine hôte. C’est la configuration attendue du projet.

### Erreur Streamlit ou import manquant

Si le dashboard ne démarre pas:

1. vérifiez que l’environnement virtuel est activé;
2. relancez `uv sync`;
3. assurez-vous que PostgreSQL est actif;
4. vérifiez la présence de `scikit-learn`.

## Évolutions possibles

- ajout de tests unitaires;
- orchestration automatisée du pipeline;
- monitoring et logging;
- validation des données;
- séparation du code en package `src/`;
- nouvelles visualisations et filtres avancés;
- gestion multi-pages Streamlit plus poussée.

## Licence

Projet pédagogique et libre d’utilisation dans un cadre d’apprentissage.

## Statut

Projet en cours d’évolution, avec pipeline de données fonctionnel, base PostgreSQL opérationnelle et dashboard interactif déjà en place.
