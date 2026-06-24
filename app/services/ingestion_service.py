# List[dict]
#  ↓
# PostgreSQL

from sqlalchemy.orm import Session

from app.database import SessionLocal

from app.models.project import Project
from app.models.category import Category
from app.models.boq_item import BOQItem

from app.services.excel_parser import parse_excel


def save_records_to_db(records, project_name):

    db = SessionLocal()

    try:

        project = (
            db.query(Project)
            .filter(Project.name == project_name)
            .first()
        )

        if not project:

            project = Project(
                name=project_name
            )

            db.add(project)

            db.commit()

            db.refresh(project)

        for item in records:

            category_name = item.get("category")

            category = (
                db.query(Category)
                .filter(
                    Category.project_id == project.id,
                    Category.category_name == category_name
                )
                .first()
            )

            if not category:

                category = Category(
                    project_id=project.id,
                    category_name=category_name,
                    sheet_name=item.get("sheet"),
                    subtotal=0
                )

                db.add(category)

                db.commit()

                db.refresh(category)

            boq_item = BOQItem(
                project_id=project.id,
                category_id=category.id,
                slno=item.get("slno"),
                description=item.get("description"),
                unit=item.get("unit"),
                quantity=item.get("quantity", 0),
                rate=item.get("rate", 0),
                amount=item.get("amount", 0),
                sheet_name=item.get("sheet")
            )

            print("\nINSERTING:")
            print(item)

            db.add(boq_item)

            try:

                db.flush()

            except Exception as ex:

                print("\nFAILED RECORD:")
                print(item)

                raise ex

        db.commit()

    except Exception as e:

        db.rollback()

        print("\nDATABASE ERROR:")
        print(str(e))

        raise e

    finally:

        db.close()


def process_excel(file_path):

    records, project_name = parse_excel(
        file_path
    )

    save_records_to_db(
        records,
        project_name
    )

    return {
        "message": "Excel processed successfully",
        "project": project_name,
        "records": len(records)
    }