from dataclasses import dataclass, field
from uuid import UUID, uuid4

from src.domain.assets.asset_type import AssetType
from src.domain.assets.property import Property

from ..relationships.relationship_type import RelationshipType
from ..rules.conditions.condition import Condition
from .actions.propagation_action import PropagationAction
from .exceptions import InvalidPropagationRuleDefinitionException
from .triggers.propagation_trigger import PropagationTrigger
from .triggers.property_changed_propagation_trigger import (
    PropertyChangedPropagationTrigger,
)
from .triggers.state_changed_propagation_trigger import StateChangedPropagationTrigger


@dataclass(frozen=True, eq=False)
class PropagationRule:
    relationship_type: RelationshipType
    trigger: PropagationTrigger
    condition: Condition | None
    action: PropagationAction
    priority: int
    id: UUID = field(default_factory=uuid4)

    def __post_init__(self) -> None:
        if not isinstance(self.relationship_type, RelationshipType):
            raise InvalidPropagationRuleDefinitionException

        if not isinstance(self.trigger, PropagationTrigger):
            raise InvalidPropagationRuleDefinitionException

        if self.condition and not isinstance(self.condition, Condition):
            raise InvalidPropagationRuleDefinitionException

        if not isinstance(self.action, PropagationAction):
            raise InvalidPropagationRuleDefinitionException

        if not isinstance(self.priority, int):
            raise InvalidPropagationRuleDefinitionException

        if isinstance(self.trigger, PropertyChangedPropagationTrigger):
            source_type: AssetType = self.relationship_type.source_type
            source_property: Property | None = source_type.properties.get(
                self.trigger.source_property.name
            )

            if source_property is None:
                raise InvalidPropagationRuleDefinitionException

            if source_property != self.trigger.source_property:
                raise InvalidPropagationRuleDefinitionException

        if isinstance(self.trigger, StateChangedPropagationTrigger) and (
            (
                self.trigger.from_state
                and self.trigger.from_state
                not in self.relationship_type.source_type.states
            )
            or (
                self.trigger.to_state
                and self.trigger.to_state
                not in self.relationship_type.source_type.states
            )
        ):
            raise InvalidPropagationRuleDefinitionException

    def __eq__(self, other) -> bool:
        if not isinstance(other, PropagationRule):
            return False
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)
