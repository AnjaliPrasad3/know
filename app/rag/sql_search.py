# Responsible for:
# Structured queries:
# Total amount
# Project cost
# Category subtotal
# Top 10 items
# Quantity > X
# using PostgreSQL.

from sqlalchemy import func

from app.database import SessionLocal

from app.models.project import Project
from app.models.category import Category
from app.models.boq_item import BOQItem


def get_project_total(project_name):

    db = SessionLocal()

    try:

        total = (
            db.query(
                func.sum(
                    BOQItem.amount
                )
            )
            .join(Project)
            .filter(
                Project.name.ilike(
                    f"%{project_name}%"
                )
            )
            .scalar()
        )

        return total or 0

    finally:

        db.close()


def get_category_total(
    category_name
):

    db = SessionLocal()

    try:

        total = (
            db.query(
                func.sum(
                    BOQItem.amount
                )
            )
            .join(Category)
            .filter(
                Category.category_name.ilike(
                    f"%{category_name}%"
                )
            )
            .scalar()
        )

        return total or 0

    finally:

        db.close()


def total_amount():

    db = SessionLocal()

    try:

        result = db.query(
            func.sum(
                BOQItem.amount
            )
        ).scalar()

        return result or 0

    finally:

        db.close()


def count_items():

    db = SessionLocal()

    try:

        return db.query(
            BOQItem
        ).count()

    finally:

        db.close()


def category_summary():

    db = SessionLocal()

    try:

        rows = (
            db.query(
                Category.category_name,
                func.count(BOQItem.id)
            )
            .join(BOQItem)
            .group_by(
                Category.category_name
            )
            .all()
        )

        return [

            {
                "category": r[0],
                "count": r[1]
            }

            for r in rows
        ]

    finally:

        db.close()