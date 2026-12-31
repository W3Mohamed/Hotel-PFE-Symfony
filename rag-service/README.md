# Hotel RAG Service

Microservice Python qui expose un assistant conversationnel pour l'application
de réservation d'hôtel. Il s'appuie sur un pipeline RAG (Retrieval-Augmented
Generation) : les questions des clients sont enrichies avec les passages
pertinents du corpus de connaissance de l'hôtel avant d'être envoyées au LLM.

## Architecture

corpus markdown → chunking → embeddings → Qdrant → retrieval → LLM → réponse citée

## Stack

- Python 3.11 + FastAPI
- Qdrant (base vectorielle, via Docker)
- OpenAI / Mistral (embeddings + génération)
- Corpus : fichiers Markdown versionnés dans `knowledge/`

## Lancer le service

    docker compose up -d           # démarre Qdrant
    pip install -r requirements.txt
    uvicorn app.main:app --reload  # démarre l'API sur :8000

## Endpoints

- `POST /chat` — { "question": "..." } → { "answer": "...", "sources": [...] }