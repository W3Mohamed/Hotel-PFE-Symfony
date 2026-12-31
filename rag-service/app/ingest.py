import os
import re
import uuid
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct

load_dotenv()

KNOWLEDGE_DIR = Path(__file__).parent.parent / "knowledge"
COLLECTION = os.getenv("COLLECTION_NAME", "hotel_knowledge")
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
EMBEDDING_MODEL = "text-embedding-3-small"   # 1536 dimensions
VECTOR_SIZE = 1536

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
qdrant = QdrantClient(url=QDRANT_URL)


def parse_front_matter(text: str):
    """Extrait le bloc YAML entre --- et --- et le reste du texte."""
    match = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.DOTALL)
    if not match:
        return {}, text
    raw_meta, body = match.group(1), match.group(2)
    meta = {}
    for line in raw_meta.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"')
    return meta, body.strip()


def chunk_by_section(body: str, source: str, meta: dict):
    """Découpe le markdown par section ## (un chunk = une section)."""
    sections = re.split(r"\n(?=## )", body)
    chunks = []
    for sec in sections:
        sec = sec.strip()
        if not sec:
            continue
        # Titre du chunk = première ligne (## ...)
        first_line = sec.splitlines()[0].lstrip("# ").strip()
        chunks.append({
            "text": sec,
            "source": source,
            "section": first_line,
            "type": meta.get("type", "unknown"),
            "language": meta.get("language", "fr"),
        })
    return chunks


def embed(texts: list[str]) -> list[list[float]]:
    """Calcule les embeddings via l'API OpenAI (batch)."""
    resp = client.embeddings.create(model=EMBEDDING_MODEL, input=texts)
    return [item.embedding for item in resp.data]


def ensure_collection():
    """Crée la collection Qdrant si elle n'existe pas."""
    existing = [c.name for c in qdrant.get_collections().collections]
    if COLLECTION not in existing:
        qdrant.create_collection(
            collection_name=COLLECTION,
            vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
        )
        print(f"✔ Collection '{COLLECTION}' créée")
    else:
        print(f"ℹ Collection '{COLLECTION}' existe déjà")


def ingest():
    ensure_collection()
    all_chunks = []

    for md_file in sorted(KNOWLEDGE_DIR.rglob("*.md")):
        raw = md_file.read_text(encoding="utf-8")
        meta, body = parse_front_matter(raw)
        chunks = chunk_by_section(body, source=md_file.name, meta=meta)
        all_chunks.extend(chunks)
        print(f"  {md_file.name}: {len(chunks)} chunks")

    print(f"\nTotal : {len(all_chunks)} chunks à indexer")

    # Embeddings par batch de 50 (limite API)
    points = []
    for i in range(0, len(all_chunks), 50):
        batch = all_chunks[i:i + 50]
        vectors = embed([c["text"] for c in batch])
        for chunk, vector in zip(batch, vectors):
            points.append(PointStruct(
                id=str(uuid.uuid4()),
                vector=vector,
                payload={
                    "text": chunk["text"],
                    "source": chunk["source"],
                    "section": chunk["section"],
                    "type": chunk["type"],
                    "language": chunk["language"],
                },
            ))
        print(f"  Embeddings {i + len(batch)}/{len(all_chunks)}")

    qdrant.upsert(collection_name=COLLECTION, points=points)
    print(f"\n✅ {len(points)} chunks indexés dans '{COLLECTION}'")


if __name__ == "__main__":
    ingest()