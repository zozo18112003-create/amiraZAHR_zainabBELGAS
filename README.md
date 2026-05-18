# 🏛️ Hespress Intelligence Center

> **Plateforme d’ingestion massive, d’orchestration Medallion et d’analyse sémantique en temps réel**
> *Projet Académique — Spécialisation Data Engineering & Architecture de Données*
> *Année Universitaire : 2025 - 2026*

---

# 📚 Table des Matières

* [📅 1. Plan de la Soutenance (Oral)](#-1-plan-de-la-soutenance-oral)
* [👥 2. Équipe Projet & Répartition des Rôles](#-2-équipe-projet--répartition-des-rôles)
* [📐 3. Architecture Technique et Flux de Données](#-3-architecture-technique-et-flux-de-données)
* [💾 4. Schémas et Spécification des Couches de Données](#-4-schémas-et-spécification-des-couches-de-données)
* [🐳 5. Fichiers de Déploiement (Docker & Kubernetes)](#-5-fichiers-de-déploiement-docker--kubernetes)
* [🚀 6. Guide d’Installation Rapide (Windows)](#-6-guide-dinstallation-rapide-windows)
* [🖥️ 7. Scénario Stratégique pour le Jour de la Démo](#️-7-scénario-stratégique-pour-le-jour-de-la-démo)
* [🛠️ 8. Stack Technologique](#️-8-stack-technologique)
* [📂 9. Structure Recommandée du Projet](#-9-structure-recommandée-du-projet)
* [✅ 10. Résultat Final Attendu](#-10-résultat-final-attendu)

---

# 📅 1. Plan de la Soutenance (Oral)

Ce projet est structuré pour être présenté devant le jury selon le déroulé stratégique suivant :

1. **Contexte & Problématique**
   Les défis de la capture de l’information en continu et du traitement automatique de la langue arabe (NLP).

2. **Architecture Technique & Structure Medallion**
   Présentation du cycle de vie de la donnée à travers les compartiments isolés :

   * Bronze
   * Silver
   * Gold

3. **Répartition Ingénierie & DevOps**
   Valorisation de la collaboration du binôme et gestion des fichiers de déploiement Docker/Kubernetes.

4. **Démonstration en Direct (Live Demo)**
   Activation du pipeline et observation de la mise à jour asynchrone du Dashboard.

---

# 👥 2. Équipe Projet & Répartition des Rôles

Afin de maximiser l’efficacité du développement de ce prototype Big Data, les tâches d’ingénierie ont été réparties de manière équilibrée au sein du binôme.

---

## 👩‍💻 Amira Zahr — Spécialiste Ingestion & Orchestration

### Responsabilités principales

* Conception et écriture de l’agent de Scraping résilient pour le site Hespress.
* Configuration, déploiement et monitoring des workflows d’automatisation sous Apache Airflow.
* Gestion et structuration du stockage des objets bruts dans la couche Bronze de MinIO.

### Compétences mobilisées

* Web Scraping
* Apache Airflow
* Orchestration de pipelines
* Gestion des workflows
* Stockage objet S3

---

## 👩‍💻 Zainab Belgas — Spécialiste Transformation & Valorisation

### Responsabilités principales

* Implémentation des scripts de nettoyage, tokenisation et normalisation linguistique.
* Modélisation de l’entrepôt relationnel PostgreSQL (Gold).
* Développement et stylisation du Dashboard Streamlit.
* Gestion du rafraîchissement asynchrone des visualisations.

### Compétences mobilisées

* NLP Arabe
* PostgreSQL
* Streamlit
* Data Visualization
* ETL & Agrégation

---

# 📐 3. Architecture Technique et Flux de Données

Le pipeline applique les principes d’une architecture moderne en couches afin d’isoler les environnements et de garantir la traçabilité complète de la donnée.

---

## 🧱 Architecture Medallion

```text
[ SOURCE : Web Scraping Hespress ]
                │
                ▼ (Orchestré par Apache Airflow)

┌────────────────────────────────────────────────────────┐
│             DATA LAKE S3 COMPATIBLE (MinIO)           │
│                                                        │
│  🥉 Couche BRONZE : Stockage des fichiers JSON bruts   │
│         │                                              │
│         ▼ (Script : bronze_to_silver.py)              │
│                                                        │
│  🥈 Couche SILVER : Textes nettoyés                    │
│         │                                              │
└─────────┬──────────────────────────────────────────────┘
          │
          ▼ (Script : silver_to_gold.py)

┌────────────────────────────────────────────────────────┐
│             DATA WAREHOUSE RELATIONNEL                 │
│                                                        │
│  🥇 Couche GOLD (PostgreSQL Store)                     │
│     - Table optimisée : top_keywords                  │
└─────────┬──────────────────────────────────────────────┘
          │
          ▼ (Requêtes analytiques via psycopg2)

┌────────────────────────────────────────────────────────┐
│             INTERFACE UTILISATEUR VISU                 │
│                                                        │
│  📊 DASHBOARD STREAMLIT                                │
│     Auto-refresh 10 secondes + Recherche              │
└────────────────────────────────────────────────────────┘
```

---

## ⚙️ Justification des Choix Technologiques

### Apache Airflow

* Gestion des DAGs
* Retries automatiques
* Monitoring centralisé
* Tolérance aux pannes

### MinIO

* Compatible S3
* Isolation des couches Bronze/Silver
* Haute performance
* Stockage immuable

### PostgreSQL

* Support UTF-8 natif
* Optimisé pour les agrégations SQL
* Gestion performante des statistiques

### Streamlit & Plotly

* Développement rapide d’interfaces
* Visualisation interactive
* Rafraîchissement temps réel
* Intégration Python native

---

# 💾 4. Schémas et Spécification des Couches de Données

---

## 🥉 4.1 Couche BRONZE — Données Brutes

### Description

Objets JSON immuables stockés dans le bucket :

```text
hespress-bronze
```

### Exemple JSON

```json
{
  "article_id": "hesp_2026_05_18_10214",
  "title": "اختتام فعاليات المعرض الدولي للنشر والكتاب",
  "category": "Maroc",
  "content_raw": "شهدت العاصمة الرباط اليوم اختتام فعاليات المعرض الدولي...",
  "scraped_at": "2026-05-18T10:15:00Z"
}
```

---

## 🥈 4.2 Couche SILVER — Normalisation NLP

### Description

Transformation linguistique :

* suppression de la ponctuation
* suppression des mots vides
* normalisation arabe
* tokenisation

### Bucket cible

```text
hespress-silver
```

### Exemple JSON

```json
{
  "article_id": "hesp_2026_05_18_10214",
  "cleaned_tokens": [
    "اختتام",
    "فعاليات",
    "المعرض",
    "الدولي",
    "النشر",
    "الكتاب",
    "الرباط"
  ],
  "process_timestamp": "2026-05-18T10:16:00Z"
}
```

---

## 🥇 4.3 Couche GOLD — Agrégation SQL

### Structure SQL

```sql
CREATE TABLE top_keywords (
    id SERIAL PRIMARY KEY,
    keyword VARCHAR(255) NOT NULL,
    frequency INT NOT NULL DEFAULT 1,
    last_update TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Indexation

```sql
CREATE INDEX idx_keywords_freq
ON top_keywords(frequency DESC);
```

---

# 🐳 5. Fichiers de Déploiement (Docker & Kubernetes)

---

## 🐋 5.1 Infrastructure Locale — Docker Compose

### Fichier : `docker-compose.yml`

```yaml
version: '3.8'

services:

  postgres:
    image: postgres:15-alpine
    container_name: news-platform-postgres-1

    environment:
      POSTGRES_DB: newsdb
      POSTGRES_USER: newsuser
      POSTGRES_PASSWORD: newspass

    ports:
      - "5432:5432"

    volumes:
      - pgdata:/var/lib/postgresql/data

    networks:
      - news-network

  minio:
    image: minio/minio
    container_name: news-platform-minio-1

    environment:
      MINIO_ROOT_USER: minioadmin
      MINIO_ROOT_PASSWORD: minioadminpassword

    ports:
      - "9000:9000"
      - "9001:9001"

    volumes:
      - miniodata:/data

    command: server /data --console-address ":9001"

    networks:
      - news-network

networks:
  news-network:
    driver: bridge

volumes:
  pgdata:
  miniodata:
```

---

## ☸️ 5.2 Orchestration Production — Kubernetes

### Fichier : `k8s/postgres.yaml`

```yaml
apiVersion: v1
kind: PersistentVolumeClaim

metadata:
  name: postgres-pvc

spec:
  accessModes:
    - ReadWriteOnce

  resources:
    requests:
      storage: 1Gi

---

apiVersion: apps/v1
kind: Deployment

metadata:
  name: postgres-deployment

spec:
  replicas: 1

  selector:
    matchLabels:
      app: postgres

  template:
    metadata:
      labels:
        app: postgres

    spec:
      containers:
        - name: postgres

          image: postgres:15-alpine

          env:
            - name: POSTGRES_DB
              value: "newsdb"

            - name: POSTGRES_USER
              value: "newsuser"

            - name: POSTGRES_PASSWORD
              value: "newspass"

          ports:
            - containerPort: 5432

          volumeMounts:
            - name: postgres-storage
              mountPath: /var/lib/postgresql/data

      volumes:
        - name: postgres-storage
          persistentVolumeClaim:
            claimName: postgres-pvc

---

apiVersion: v1
kind: Service

metadata:
  name: postgres-service

spec:
  selector:
    app: postgres

  ports:
    - protocol: TCP
      port: 5432
      targetPort: 5432
```

---

# 🚀 6. Guide d’Installation Rapide (Windows)

---

## 📦 Étape 1 — Démarrer l’Infrastructure Docker

```powershell
docker-compose up -d
```

### Vérification MinIO

Accéder à :

```text
http://localhost:9001
```

### Identifiants

```text
Utilisateur : minioadmin
Mot de passe : minioadminpassword
```

---

## 🐍 Étape 2 — Configurer l’Environnement Python

```powershell
python -m venv .venv

.venv\Scripts\Activate.ps1

pip install streamlit pandas psycopg2-binary minio plotly streamlit-autorefresh
```

---

## 🔄 Étape 3 — Lancer le Watcher de Traitement

```powershell
python run_pipeline.py
```

---

## 📊 Étape 4 — Lancer le Dashboard Streamlit

Dans un second terminal :

```powershell
streamlit run dashboard/app.py
```

### URL d’accès

```text
http://localhost:8501
```

---

# 🖥️ 7. Scénario Stratégique pour le Jour de la Démo

Afin de capter immédiatement l’attention du jury, suivre précisément cette séquence.

---

## 🎯 Étape 1 — Prouver que la Base est Vide

Exécuter :

```powershell
docker exec -it news-platform-postgres-1 psql -U newsuser -d newsdb -c "TRUNCATE TABLE top_keywords;"
```

Objectif :

* prouver qu’aucune donnée n’est préchargée
* démontrer un pipeline entièrement dynamique

---

## 🚀 Étape 2 — Déclencher le DAG Airflow

Depuis l’interface Airflow :

```text
pipeline_actualites_maroc
```

### Montrer :

* tâches en cours
* tâches réussies
* dépôt des JSON dans Bronze

---

## 👀 Étape 3 — Observer le Pipeline Temps Réel

Sur le terminal `run_pipeline.py`, afficher :

```text
289 articles lus depuis Bronze...
58 articles nettoyés...
Données Gold chargées dans PostgreSQL !
```

---

## ✨ Étape 4 — Effet “Wow” Streamlit

Sans interaction :

* le dashboard se met à jour automatiquement
* les graphiques Plotly évoluent
* les mots-clés montent dynamiquement

### Exemples de mots-clés

```text
المغرب
أخنوش
الصحراء
```

---

# 🛠️ 8. Stack Technologique

| Domaine             | Technologie                |
| ------------------- | -------------------------- |
| Scraping            | BeautifulSoup / Requests   |
| Orchestration       | Apache Airflow             |
| Data Lake           | MinIO                      |
| Base de Données     | PostgreSQL                 |
| Backend ETL         | Python                     |
| NLP                 | Regex + Tokenisation Arabe |
| Dashboard           | Streamlit                  |
| Visualisation       | Plotly                     |
| Conteneurisation    | Docker                     |
| Orchestration Cloud | Kubernetes                 |

---

# 📂 9. Structure Recommandée du Projet

```text
hespress-intelligence-center/
│
├── airflow/
│   └── dags/
│       └── pipeline_actualites_maroc.py
│
├── dashboard/
│   └── app.py
│
├── k8s/
│   └── postgres.yaml
│
├── scripts/
│   ├── bronze_to_silver.py
│   └── silver_to_gold.py
│
├── docker-compose.yml
├── run_pipeline.py
├── requirements.txt
└── README.md
```

---

# ✅ 10. Résultat Final Attendu

À l’issue de l’exécution complète du pipeline :

* les articles Hespress sont collectés automatiquement
* les données sont historisées dans MinIO
* les textes arabes sont nettoyés et normalisés
* les statistiques sont agrégées dans PostgreSQL
* le dashboard se met à jour automatiquement en temps réel

---

# 🎓 Conclusion

Le projet **Hespress Intelligence Center** démontre la mise en œuvre complète d’une architecture moderne de Data Engineering inspirée des standards industriels :

* Architecture Medallion
* Orchestration Airflow
* Data Lake S3
* Entrepôt PostgreSQL
* Pipeline ETL temps réel
* Dashboard analytique interactif

Ce prototype met en avant :

* la séparation des responsabilités
* la scalabilité de l’infrastructure
* la traçabilité complète de la donnée
* l’automatisation du traitement analytique


