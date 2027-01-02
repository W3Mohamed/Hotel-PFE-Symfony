import os
import json
import sys
from pathlib import Path
import yaml

# Permet d'importer app.rag
sys.path.insert(0, str(Path(__file__).parent.parent))
from app.rag import answer, retrieve

from datasets import Dataset
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy, context_recall

QUESTIONS_FILE = Path(__file__).parent / "questions.yaml"
RESULTS_FILE = Path(__file__).parent / "results.json"


def load_questions():
    with open(QUESTIONS_FILE, encoding="utf-8") as f:
        return yaml.safe_load(f)


def run_eval():
    questions = load_questions()
    print(f"Évaluation sur {len(questions)} questions...\n")

    rows = {
        "question": [],
        "answer": [],
        "contexts": [],
        "ground_truth": [],
    }

    for i, q in enumerate(questions, 1):
        question = q["question"]
        print(f"[{i}/{len(questions)}] {question}")
        chunks = retrieve(question)
        result = answer(question)

        rows["question"].append(question)
        rows["answer"].append(result["answer"])
        rows["contexts"].append([c["text"] for c in chunks])
        rows["ground_truth"].append(q["expected_answer"])

    dataset = Dataset.from_dict(rows)

    print("\nCalcul des métriques RAGAS...")
    result = evaluate(
        dataset,
        metrics=[faithfulness, answer_relevancy, context_recall],
    )

    print("\n=== Résultats ===")
    print(result)

    # Détail par question
    df = result.to_pandas()
    df.to_json(RESULTS_FILE, orient="records", force_ascii=False, indent=2)
    print(f"\nRésultats détaillés sauvegardés dans {RESULTS_FILE}")

    # Résumé
    print("\n=== Résumé ===")
    for m in ["faithfulness", "answer_relevancy", "context_recall"]:
        if m in df.columns:
            print(f"{m:20s}: {df[m].mean():.3f}")


if __name__ == "__main__":
    run_eval()