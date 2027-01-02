import os
import json
import sys
from pathlib import Path
import yaml

sys.path.insert(0, str(Path(__file__).parent.parent))
from app.rag import answer, retrieve

from datasets import Dataset
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy, context_recall
from ragas.embeddings import BaseRagasEmbeddings
from ragas.llms import BaseRagasLLM
from langchain_openai import ChatOpenAI
import openai

QUESTIONS_FILE = Path(__file__).parent / "questions.yaml"
RESULTS_FILE = Path(__file__).parent / "results.json"


# --- Wrapper d'embeddings qui utilise directement l'API OpenAI ---
class OpenAIEmbeddingsWrapper(BaseRagasEmbeddings):
    def __init__(self, model="text-embedding-3-small"):
        self.client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = model

    def embed_query(self, text: str) -> list[float]:
        resp = self.client.embeddings.create(model=self.model, input=[text])
        return resp.data[0].embedding

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        resp = self.client.embeddings.create(model=self.model, input=texts)
        return [item.embedding for item in resp.data]

    async def aembed_query(self, text: str) -> list[float]:
        return self.embed_query(text)

    async def aembed_documents(self, texts: list[str]) -> list[list[float]]:
        return self.embed_documents(texts)


# --- Wrapper de LLM pour RAGAS (utilise gpt-4o-mini) ---
def build_ragas_llm():
    return ChatOpenAI(
        model="gpt-4o-mini",
        api_key=os.getenv("OPENAI_API_KEY"),
        temperature=0,
    )


def load_questions():
    with open(QUESTIONS_FILE, encoding="utf-8") as f:
        return yaml.safe_load(f)


def run_eval():
    questions = load_questions()
    print(f"Évaluation sur {len(questions)} questions...\n")

    rows = {"question": [], "answer": [], "contexts": [], "ground_truth": []}
    for i, q in enumerate(questions, 1):
        print(f"[{i}/{len(questions)}] {q['question']}")
        chunks = retrieve(q["question"])
        result = answer(q["question"])
        rows["question"].append(q["question"])
        rows["answer"].append(result["answer"])
        rows["contexts"].append([c["text"] for c in chunks])
        rows["ground_truth"].append(q["expected_answer"])

    dataset = Dataset.from_dict(rows)

    print("\nCalcul des métriques RAGAS...")
    result = evaluate(
        dataset,
        metrics=[faithfulness, answer_relevancy, context_recall],
        llm=build_ragas_llm(),
        embeddings=OpenAIEmbeddingsWrapper(),
    )

    print("\n=== Résultats ===")
    print(result)

    df = result.to_pandas()
    df.to_json(RESULTS_FILE, orient="records", force_ascii=False, indent=2)
    print(f"\nRésultats détaillés sauvegardés dans {RESULTS_FILE}")

    print("\n=== Résumé ===")
    for m in ["faithfulness", "answer_relevancy", "context_recall"]:
        if m in df.columns:
            print(f"{m:20s}: {df[m].mean():.3f}")


if __name__ == "__main__":
    run_eval()