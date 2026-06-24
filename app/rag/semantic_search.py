# query
#  ↓
# embedding
#  ↓
# FAISS search
#  ↓
# metadata lookup
#  ↓
# top-k results

import json
import faiss
import numpy as np

from app.rag.embedder import create_embedding


INDEX_PATH = "faiss/boq.index"
METADATA_PATH = "faiss/metadata.json"


index = faiss.read_index(
    INDEX_PATH
)

with open(
    METADATA_PATH,
    "r",
    encoding="utf-8"
) as f:

    metadata = json.load(f)


def semantic_search(
    query: str,
    k: int = 10
):

    query_embedding = create_embedding(
        query
    )

    query_vector = np.array(
        [query_embedding],
        dtype="float32"
    )

    scores, indices = index.search(
        query_vector,
        k
    )

    results = []

    for score, idx in zip(
        scores[0],
        indices[0]
    ):

        if idx == -1:
            continue

        item = metadata[idx]

        results.append({

            "score": float(score),

            "description": item["description"],

            "category": item["category"],

            "project": item["project"],

            "amount": item["amount"],

            "quantity": item["quantity"]
        })

    return results


