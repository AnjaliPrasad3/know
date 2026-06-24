from app.rag.sql_executor import execute_sql


result = execute_sql("""
SELECT COUNT(*)
FROM boq_items
""")

print(result)