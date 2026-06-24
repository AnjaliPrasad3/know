from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import Float
from sqlalchemy import ForeignKey

from sqlalchemy.orm import relationship

from app.database import Base


class Category(Base):

    __tablename__ = "categories"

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

    category_name = Column(
        String,
        nullable=False
    )

    sheet_name = Column(
        String,
        nullable=True
    )

    subtotal = Column(
        Float,
        default=0
    )

    project = relationship(
        "Project",
        back_populates="categories"
    )

    boq_items = relationship(
        "BOQItem",
        back_populates="category",
        cascade="all, delete-orphan"
    )