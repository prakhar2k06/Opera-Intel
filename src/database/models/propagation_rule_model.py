from typing import TYPE_CHECKING, Any
from uuid import UUID

from sqlalchemy import ForeignKey, Uuid
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .relationship_type_model import RelationshipTypeModel


class PropagationRuleModel(Base):
    __tablename__ = "propagation_rules"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    relationship_type_id: Mapped[UUID] = mapped_column(
        ForeignKey("relationship_types.id")
    )
    relationship_type: Mapped["RelationshipTypeModel"] = relationship(
        back_populates="propagation_rules"
    )
    trigger: Mapped[dict[str, Any]] = mapped_column(JSONB)
    condition: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    action: Mapped[dict[str, Any]] = mapped_column(JSONB)
    priority: Mapped[int]
