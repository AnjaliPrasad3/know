from sqlalchemy import text
from app.database import engine


def execute_sql(query: str):

    with engine.connect() as conn:

        result = conn.execute(
            text(query)
        )

        return [
            dict(row._mapping)
            for row in result
        ]