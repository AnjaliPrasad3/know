# Responsible for deciding:
# Need SQL?
# Need Semantic?
# Need Both?
# and combining results.

from app.rag.semantic_search import (
    semantic_search
)

from app.rag.sql_search import (
    get_project_total
)

from app.rag.sql_search import (
    total_amount,
    count_items,
    category_summary
)


def hybrid_search(query):

    query_lower = query.lower()

    # structured queries

    if (
        "total cost" in query_lower
        or
        "project cost" in query_lower
    ):

        return {
            "source": "sql",
            "result": get_project_total(
                ""
            )
        }

    # semantic queries

    return {
        "source": "semantic",
        "result": semantic_search(
            query
        )
    }

def retrieve_context(
    question: str
):

    q = question.lower()

    # ------------------
    # SQL Queries
    # ------------------

    if "total amount" in q:

        return {
            "type": "sql",
            "data": total_amount()
        }

    if "how many items" in q:

        return {
            "type": "sql",
            "data": count_items()
        }

    if "category summary" in q:

        return {
            "type": "sql",
            "data": category_summary()
        }

    # ------------------
    # Semantic Queries
    # ------------------

    results = semantic_search(
        question
    )

    return {
        "type": "semantic",
        "data": results
    }