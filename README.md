# 🏨 Système de Gestion Hôtelière — avec Assistant IA (RAG)

### 🎓 Projet de Fin d'Études (Licence en Systèmes d'Information)

Une application web complète conçue pour digitaliser les opérations hôtelières, allant de la réservation multi-chambres pour les clients à la gestion administrative automatisée. Ce projet met l'accent sur une logique métier robuste, une expérience utilisateur fluide et **un assistant conversationnel intelligent basé sur un pipeline RAG (Retrieval-Augmented Generation)**.

---

## 🚀 Fonctionnalités Clés

### 👤 Interface Client
* **Réservation Multi-Chambres :** Possibilité de réserver plusieurs chambres de types différents dans une seule et même commande.
* **Services Additionnels :** Intégration de services (spa, petit-déjeuner, transport) directement liés à la réservation.
* **Système d'Emailing Automatisé :**
  * Confirmation instantanée de réservation par mail.
  * Génération de liens sécurisés pour l'annulation directe via la boîte de réception.
* **Disponibilité Dynamique :** Vérification en temps réel des chambres et calcul automatique des tarifs.
* **Assistant IA (RAG) :** Chatbot intégré qui répond aux questions des clients à partir du corpus de connaissance de l'hôtel, avec citation des sources et persistance de la conversation.

### 🛠 Tableau de Bord Administrateur (Back-Office)
* **Propulsé par EasyAdmin :** Interface professionnelle permettant de piloter tout l'écosystème de l'hôtel.
* **Gestion des Réservations :** Suivi, validation ou modification des dossiers clients.
* **Inventaire des Chambres & Services :** Gestion complète (CRUD) des types de chambres, des prix et des prestations.
* **Relation Client :** Centralisation des messages de contact et des demandes spécifiques.

---

## 🤖 Assistant IA (RAG) — Vue d'ensemble

L'application intègre un **assistant conversationnel** capable de répondre aux questions des clients sur l'hôtel (horaires, tarifs, politique d'annulation, services, guide local, etc.). Il s'appuie sur un pipeline **RAG (Retrieval-Augmented Generation)** : les questions sont enrichies avec les passages pertinents d'un corpus de connaissance avant d'être envoyées au LLM.

### Architecture

```
Navigateur (widget de chat Twig)
        │  POST /api/chat
        ▼
Symfony (ChatController)
        │  HTTP POST http://127.0.0.1:8001/chat
        ▼
Microservice RAG (Python + FastAPI)
        │
        ├── 1. embed_question()     → OpenAI text-embedding-3-small
        ├── 2. retrieve(top_k=8)   → Qdrant (recherche vectorielle)
        ├── 3. build_context()     → assemblage des chunks
        ├── 4. LLM generation      → gpt-4o-mini (réponse citée)
        └── 5. retourne { answer, sources }
```

### Stack Technique du RAG

| Brique | Technologie | Rôle |
|---|---|---|
| **Microservice** | Python 3.14 + FastAPI | Expose `POST /chat`, orchestre le pipeline |
| **Base vectorielle** | Qdrant (Docker) | Stocke les 92 chunks et leurs embeddings |
| **Embeddings** | OpenAI `text-embedding-3-small` (1536 dims) | Transforme texte → vecteur sémantique |
| **LLM** | OpenAI `gpt-4o-mini` (`temperature=0.2`) | Génère la réponse à partir du contexte |
| **Évaluation** | RAGAS 0.4.4 (25 questions de référence) | Mesure faithfulness, recall, relevancy |
| **Corpus** | 26 fichiers Markdown versionnés | Source de vérité de la connaissance |

### Le corpus de connaissance

Le corpus est constitué de **26 fichiers Markdown** dans `rag-service/knowledge/`, versionnés dans Git, avec un front-matter YAML (`type`, `language`, `sources`, `reviewed`). Il couvre :

- **Chambres** : Standard, De luxe, Économique, Familiale, Vue Mer, Suite Présidentielle
- **Services** : Wi-Fi, parking, petit-déjeuner, restauration, spa, salle de sport, pension complète
- **Réservation** : processus, politique d'annulation, modification, tarifs et paiement
- **Informations pratiques** : horaires, accessibilité, événements, guide local, FAQ, conditions générales

Chaque fichier est découpé par section `##` → **92 chunks** indexés dans Qdrant.

### Pipeline RAG (3 étapes)

1. **Ingestion** (`app/ingest.py`) — Lit les markdown, découpe par section `##`, calcule les embeddings via OpenAI, stocke dans Qdrant avec métadonnées (`text`, `source`, `section`, `type`, `language`).
2. **Retrieval** (`app/rag.py:retrieve`) — Transforme la question en embedding, cherche les **8 chunks** les plus proches dans Qdrant (`query_points`), retourne texte + source + score.
3. **Génération** (`app/rag.py:answer`) — Construit un prompt avec `SYSTEM_PROMPT` (règles strictes : répondre uniquement à partir des extraits, citer les sources, ne jamais inventer) + question + contexte, appelle `gpt-4o-mini`, retourne `{ answer, sources }`.

### Intégration Symfony

- **`src/Controller/ChatController.php`** : route `POST /api/chat`, appelle le microservice Python via `HttpClient`, retourne la réponse JSON au front. Gère proprement le cas où le microservice est indisponible (503).
- **`templates/chat_widget.html.twig`** : widget flottant (bouton 💬 en bas à droite), design aligné sur la charte de l'app (beige/noir), **animation d'écriture lettre par lettre**, **persistance de la conversation via `localStorage`** (survit au changement de page), gestion des sources citées.
- **`templates/base.html.twig`** : inclut le widget sur toutes les pages via `{% include 'chat_widget.html.twig' %}`.

---

## 📊 Évaluation du RAG (RAGAS)

L'évaluation a été réalisée avec **RAGAS 0.4.4** sur **25 questions de référence** (22 factuelles + 3 pièges dont la réponse est absente du corpus), avec un LLM-juge `gpt-4o-mini`.

### Métriques

| Métrique | Définition | TOP_K=4 | TOP_K=8 | Cible production |
|---|---|---|---|---|
| **Faithfulness** | La réponse est-elle supportée par les chunks récupérés ? (détecte les hallucinations) | 0.793 | **0.938** | 0.85+ |
| **Context Recall** | Les chunks récupérés contiennent-ils l'information nécessaire ? (détecte les échecs de retrieval) | 0.847 | **0.960** | 0.85+ |
| **Answer Relevancy** | La réponse répond-elle vraiment à la question ? (détecte les réponses hors-sujet) | NaN* | **0.715** | 0.80+ |

\* *NaN dû à un bug de compatibilité entre RAGAS 0.4.x et LangChain sur Python 3.14 (`OpenAIEmbeddings.embed_query` manquant). Corrigé par un wrapper d'embeddings custom (`OpenAIEmbeddingsWrapper`) qui appelle directement l'API OpenAI.*

### Démarche d'amélioration

1. **Première évaluation (TOP_K=4)** : faithfulness 0.793, recall 0.847, answer_relevancy NaN.
2. **Diagnostic** :
   - La question *"Vous avez une option économique pour deux personnes, combien coûte-t-elle ?"* échouait (context_recall 0.0) : le retrieval ne trouvait pas `chambre-economique.md`, focalisé sur "deux personnes" (fréquent dans le corpus).
   - `answer_relevancy` était NaN à cause du bug RAGAS/LangChain sur Python 3.14.
3. **Corrections** :
   - Passage de `TOP_K=4` à `TOP_K=8` → plus de contexte pour le LLM, le retrieval trouve les bons chunks.
   - Wrapper d'embeddings custom (`OpenAIEmbeddingsWrapper`) qui appelle directement l'API OpenAI, contournant le bug de compatibilité.
4. **Deuxième évaluation (TOP_K=8)** : faithfulness **0.938** (+14.5 pts), recall **0.960** (+11.3 pts), answer_relevancy **0.715**.

### Ce que l'évaluation a révélé

- **Le retrieval est excellent** (recall 0.96) : les bons chunks sont presque toujours trouvés.
- **La fidélité est excellente** (faithfulness 0.94) : le LLM n'invente pas, il s'appuie sur les sources.
- **La pertinence des réponses est correcte** (0.715) : c'est la métrique la plus dure, elle juge la pertinence sémantique de la réponse. Piste d'amélioration : ajuster le `SYSTEM_PROMPT` pour des réponses plus directes et concises.

---

## 💻 Stack Technique

### Application principale
* **Backend :** Symfony (PHP)
* **Panel Admin :** EasyAdmin Bundle
* **Frontend :** JavaScript (Vanilla), Tailwind CSS, HTML5
* **Base de données :** MySQL
* **Mailing :** Système basé sur PHP (PHPMailer / Symfony Mailer)

### Assistant IA (RAG)
* **Microservice :** Python 3.14 + FastAPI
* **Base vectorielle :** Qdrant (Docker)
* **Embeddings & LLM :** OpenAI (`text-embedding-3-small`, `gpt-4o-mini`)
* **Évaluation :** RAGAS 0.4.4
* **Corpus :** 26 fichiers Markdown versionnés (Git)

---

## ⚙️ Configuration locale

### Application Symfony

Le fichier `.env` fournit les valeurs locales utilisées par Symfony. Il est ignoré par Git :

* `DATABASE_URL` : connexion MySQL. Créez une base `hotel` dans phpMyAdmin et adaptez les identifiants et la version MySQL à votre installation WAMP.
* `APP_SECRET` : secret local Symfony, déjà généré dans le `.env`.
* `MAILER_DSN` : serveur SMTP local sur le port `1025` (Mailpit/MailHog). Configurez un SMTP réel si vous voulez envoyer des e-mails hors développement.
* `SITE_URL` : URL publique du site, à adapter si l'adresse locale diffère.
* `CHARGILY_SECRET_KEY` et `CHARGILY_PUBLIC_KEY` : clés de test du compte Chargily, nécessaires pour les paiements.
* `MESSENGER_TRANSPORT_DSN` : transport des e-mails/messages via Doctrine et MySQL.

À noter : `compose.yaml` démarre actuellement PostgreSQL, alors que les migrations du projet ciblent MySQL. La configuration `.env` est donc préparée pour MySQL/WAMP.

### Assistant IA (RAG)

Le microservice RAG est dans `rag-service/`. Il nécessite :

1. **Docker Desktop** démarré (pour Qdrant)
2. **Python 3.14** avec les dépendances installées
3. **Une clé API OpenAI** dans `rag-service/.env` (non versionné — voir `rag-service/.env.example`)

**Lancer le microservice :**

```bash
cd rag-service
docker compose up -d              # démarre Qdrant sur :6333
pip install -r requirements.txt
python app/ingest.py              # ingestion du corpus (à faire une fois)
uvicorn app.main:app --reload --port 8001
```

**Lancer l'évaluation :**

```bash
python eval/evaluate.py           # calcule les 3 métriques RAGAS sur 25 questions
```

**Tester l'endpoint :**

```bash
curl -X POST http://127.0.0.1:8001/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "À quelle heure est le check-in ?"}'
```

---

## 🧩 Points Forts Techniques

* **Architecture Relationnelle :** Schéma MySQL optimisé pour gérer les relations complexes (Many-to-Many) entre Réservations, Chambres et Services.
* **Sécurité :** Mise en place de tokens uniques et sécurisés pour les processus d'annulation par email.
* **Design Moderne :** Interface responsive conçue avec Tailwind CSS pour une accessibilité mobile optimale.
* **Architecture microservice :** le RAG est isolé dans un microservice Python (FastAPI), appelé par Symfony via HTTP. Cette séparation permet de scaler indépendamment l'IA et l'application métier.
* **RAG évalué :** le pipeline a été mesuré avec RAGAS sur 25 questions de référence, avec une démarche d'amélioration documentée (TOP_K=4 → 8, correction d'un bug de compatibilité).

---

## 🔭 Perspectives d'amélioration

### RAG
- **Seuil de pertinence** : ajouter un score minimum (`score < 0.45`) pour éviter les réponses à partir de chunks non pertinents. Retour direct "je ne sais pas" sans appeler le LLM.
- **Re-ranking** : ajouter une étape de re-classement des chunks (par exemple avec `bge-reranker` ou `cohere-rerank`) pour améliorer la précision du retrieval.
- **Passage à Mistral** : l'architecture est agnostique — il suffit de changer l'URL et la clé API pour passer à Mistral (souveraineté des données, argument fort en France).
- **Persistance serveur** : remplacer `localStorage` par une table `chat_sessions` en BDD avec authentification pour une vraie persistance multi-appareils.
- **Brique MCP** : exposer les outils métier (vérifier disponibilité, créer réservation) via un serveur MCP, et ajouter le function calling pour passer du RAG à l'agent.

### Application
- **Dashboard admin des questions** : stocker les questions posées au chatbot pour analyser les tendances (questions fréquentes, sujets mal couverts par le corpus).
- **Multilingue** : le corpus a un champ `language`, le pipeline pourrait filtrer par langue pour répondre aux clients internationaux.

---

## 📄 Licence

Projet de fin d'études — Licence en Systèmes d'Information.