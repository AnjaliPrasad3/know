import faiss
import json
import numpy as np

from app.rag.embedder import create_embedding

# ----------Verify FAISS Record Count----------
# index = faiss.read_index(
#     "faiss/boq.index"
# )

# print("Total vectors:", index.ntotal)


# ---------------Verify metadata count matches-------------
# with open(
#     "faiss/metadata.json",
#     "r",
#     encoding="utf-8"
# ) as f:
#     metadata = json.load(f)

# print("Metadata records:", len(metadata))



# ----------Verify Embedding Dimension----------
# index = faiss.read_index(
#     "faiss/boq.index"
# )

# print("Dimension:", index.d)


# ----------Actual Semantic Search----------
index = faiss.read_index(
    "faiss/boq.index"
)

with open(
    "faiss/metadata.json",
    "r",
    encoding="utf-8"
) as f:
    metadata = json.load(f)

query = "landscape"

query_vector = np.array(
    [create_embedding(query)],
    dtype="float32"
)

scores, indices = index.search(
    query_vector,
    5
)

for score, idx in zip(
    scores[0],
    indices[0]
):

    item = metadata[idx]

    print(f"Score: {score:.4f}")

    print(f"Category: {item['category']}")

    print(f"Description: {item['description']}")

    print("-" * 80)