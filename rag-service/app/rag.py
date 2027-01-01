import os
from dotenv import load_dotenv
from openai import OpenAI
from qdrant_client import QdrantClient

load_dotenv()

COLLECTION = os.getenv("COLLECTION_NAME", "hotel_knowledge")
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
EMBEDDING_MODEL = "text-embedding-3-small"
CHAT_MODEL = "gpt-4o-mini"      # rapide et pas cher
TOP_K = 4                        # nombre de chunks à récupérer

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
qdrant = QdrantClient(url=QDRANT_URL)

SYSTEM_PROMPT = """Tu es l'assistant virtuel d'un hôtel. Tu réponds aux questions \
des clients en te basant UNIQUEMENT sur les extraits de documents fournis ci-dessous.

Règles strictes :
- Si l'information n'est pas dans les extraits, réponds "Je n'ai pas cette information, \
veuillez contacter la réception." N'invente JAMAIS.
- Cite tes sources entre parenthèses à la fin de chaque phrase factuelle, \
au format (source: nom_du_fichier.md).
- Réponds en français, de manière concise et professionnelle.
- Ne mentionne pas les extraits eux-mêmes, donne directement la réponse."""


def embed_question(question: str) -> list[float]:
    """Transforme la question en vecteur."""
    resp = client.embeddings.create(model=EMBEDDING_MODEL, input=[question])
    return resp.data[0].embedding


def retrieve(question: str, top_k: int = TOP_K) -> list[dict]:
    """Récupère les chunks les plus pertinents dans Qdrant."""
    vector = embed_question(question)
    results = qdrant.query_points(
        collection_name=COLLECTION,
        query=vector,
        limit=top_k,
    )
    return [
        {
            "text": hit.payload["text"],
            "source": hit.payload["source"],
            "section": hit.payload["section"],
            "score": round(hit.score, 3),
        }
        for hit in results.points
    ]

def build_context(chunks: list[dict]) -> str:
    """Formate les chunks en bloc de contexte pour le LLM."""
    parts = []
    for i, c in enumerate(chunks, 1):
        parts.append(f"[Extrait {i} — source: {c['source']}]\n{c['text']}")
    return "\n\n---\n\n".join(parts)


def answer(question: str) -> dict:
    """Pipeline RAG complet : retrieve → augment → generate."""
    chunks = retrieve(question)
    context = build_context(chunks)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Question : {question}\n\nExtraits :\n{context}"},
    ]

    resp = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=messages,
        temperature=0.2,      # peu de créativité = réponses factuelles
    )

    return {
        "answer": resp.choices[0].message.content,
        "sources": [
            {"source": c["source"], "section": c["section"], "score": c["score"]}
            for c in chunks
        ],
    }