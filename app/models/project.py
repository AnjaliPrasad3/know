from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base


class Project(Base):

    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(
        String,
        unique=True,
        nullable=False
    )

    categories = relationship(
        "Category",
        back_populates="project",
        cascade="all, delete-orphan"
    )

    boq_items = relationship(
        "BOQItem",
        back_populates="project",
        cascade="all, delete-orphan"
    )