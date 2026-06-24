from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import Float
from sqlalchemy import ForeignKey

from sqlalchemy.orm import relationship

from app.database import Base


class BOQItem(Base):

    __tablename__ = "boq_items"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    project_id = Column(
        Integer,
        ForeignKey("projects.id"),
        nullable=False
    )

    category_id = Column(
        Integer,
        ForeignKey("categories.id"),
        nullable=False
    )

    slno = Column(String)

    description = Column(
        String,
        nullable=False
    )

    unit = Column(String)

    quantity = Column(
        Float,
        default=0
    )

    rate = Column(
        Float,
        default=0
    )

    amount = Column(
        Float,
        default=0
    )

    sheet_name = Column(String)

    project = relationship(
        "Project",
        back_populates="boq_items"
    )

    category = relationship(
        "Category",
        back_populates="boq_items"
    )