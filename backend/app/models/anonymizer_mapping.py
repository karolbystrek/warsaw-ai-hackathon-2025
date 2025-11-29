from sqlalchemy import Integer
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database import Base


class AnonymizerMapping(Base):
    __tablename__ = "anonymizer_mappings"

    entity: Mapped[str] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column()
