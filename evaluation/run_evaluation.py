"""Run the 20-question golden set and, when OPENAI_API_KEY is set, calculate RAGAS metrics."""
from pathlib import Path
import json, csv, os
from dotenv import load_dotenv
load_dotenv()

from knowledge_assistant.qa import KnowledgeAssistant
from knowledge_assistant.generation import FALLBACK

BASE = Path(__file__).resolve().parents[1]
questions = json.loads((BASE / "evaluation/golden_questions.json").read_text("utf-8"))
qa = KnowledgeAssistant(str(BASE / "indexes/chunks.json"))
rows, ragas_rows = [], []

for item in questions:
    retrieved = qa.retriever.search(item["question"])
    result = qa.ask(item["question"])
    contexts = [c["text"] for c in retrieved]
    rows.append({
        "question": item["question"], "expected": item["expected"],
        "answer": result["answer"], "answerable": item["answerable"],
        "grounded": result["grounded"], "source_count": len(result["sources"]),
        "confidence_heuristic": result["confidence"]
    })
    ragas_rows.append({
        "question": item["question"],
        "answer": result["answer"],
        "contexts": contexts or [FALLBACK],
        "ground_truth": item["expected"]
    })

csv_path = BASE / "evaluation" / "evaluation_results.csv"
with csv_path.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
print(f"Saved {csv_path}")

if not os.getenv("OPENAI_API_KEY"):
    print("RAGAS skipped: set OPENAI_API_KEY in .env to enable evaluator-based metrics.")
    print("The confidence_heuristic column is NOT a RAGAS score.")
    raise SystemExit(0)


try:
    from datasets import Dataset
    from ragas import evaluate
    from ragas.metrics import (
        faithfulness,
        answer_relevancy,
        context_precision,
        context_recall,
    )
    from langchain_openai import ChatOpenAI, OpenAIEmbeddings

    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv(
        "RAGAS_BASE_URL",
        "https://openrouter.ai/api/v1"
    )
    model_name = os.getenv(
        "RAGAS_EVALUATOR_MODEL",
        "openai/gpt-4o-mini"
    )
    embedding_model = os.getenv(
        "RAGAS_EMBEDDING_MODEL",
        "openai/text-embedding-3-small"
    )

    dataset = Dataset.from_list(ragas_rows)

    evaluator_llm = ChatOpenAI(
        model=model_name,
        api_key=api_key,
        base_url=base_url,
        temperature=0,
    )

    evaluator_embeddings = OpenAIEmbeddings(
        model=embedding_model,
        api_key=api_key,
        base_url=base_url,
    )

    print("Starting RAGAS evaluation...")
    print(f"Evaluator model: {model_name}")
    print(f"Evaluator endpoint: {base_url}")

    result = evaluate(
        dataset,
        metrics=[
            faithfulness,
            answer_relevancy,
            context_precision,
            context_recall,
        ],
        llm=evaluator_llm,
        embeddings=evaluator_embeddings,
    )

    result_df = result.to_pandas()

    result_csv = BASE / "evaluation" / "ragas_metrics.csv"
    result_df.to_csv(result_csv, index=False)

    print("\nRAGAS per-question metrics:")
    print(result_df)
    print(f"Saved: {result_csv}")

    summary = {}

    for metric in [
        "faithfulness",
        "answer_relevancy",
        "context_precision",
        "context_recall",
    ]:
        if metric in result_df.columns:
            summary[metric] = round(
                float(result_df[metric].mean()), 4
            )

    summary_path = BASE / "evaluation" / "ragas_summary.json"

    summary_path.write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )

    print("\nMean RAGAS metrics:")
    print(json.dumps(summary, indent=2))
    print(f"Saved: {summary_path}")

except Exception as exc:
    print(
        "RAGAS execution failed. Check RAGAS compatibility, "
        "OpenRouter model support, API key and network access."
    )
    print(f"Details: {type(exc).__name__}: {exc}")
    raise

