# DB Records
#     ↓
# Embeddings
#     ↓
# FAISS Index
#     ↓
# metadata.json

import json
import faiss
import numpy as np

from app.database import SessionLocal

from app.models.project import Project
from app.models.category import Category
from app.models.boq_item import BOQItem

from app.rag.embedder import create_embedding


INDEX_PATH = "faiss/boq.index"
METADATA_PATH = "faiss/metadata.json"


def build_embeddings():

    db = SessionLocal()

    try:

        items = (
            db.query(BOQItem)
            .join(Category)
            .join(Project)
            .all()
        )

        if not items:
            print("No BOQ items found")
            return

        vectors = []
        metadata = []

        for item in items:

            project = (
                item.project.name
                if item.project
                else ""
            )

            category = (
                item.category.category_name
                if item.category
                else ""
            )

            search_text = f"""
            Project: {project}
            Category: {category}
            Sheet: {item.sheet_name or ""}
            Description: {item.description or ""}
            Unit: {item.unit or ""}
            """

            embedding = create_embedding(
                search_text
            )

            vectors.append(embedding)

            metadata.append({

                "id": item.id,

                "project": project,

                "category": category,

                "sheet_name": item.sheet_name,

                "description": item.description,

                "unit": item.unit,

                "quantity": item.quantity,

                "rate": item.rate,

                "amount": item.amount
            })

        vectors = np.array(
            vectors,
            dtype="float32"
        )

        dimension = vectors.shape[1]

        index = faiss.IndexFlatIP(
            dimension
        )

        index.add(vectors)

        faiss.write_index(
            index,
            INDEX_PATH
        )

        with open(
            METADATA_PATH,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                metadata,
                f,
                indent=2,
                ensure_ascii=False
            )

        print(
            f"Indexed {len(metadata)} records"
        )

    finally:

        db.close()


if __name__ == "__main__":
    build_embeddings()