from dataclasses import dataclass, field
from uuid import UUID, uuid4

from src.domain.assets.asset_type import AssetType
from src.domain.assets.property import Property

from ..assets.property_type import PropertyType
from ..relationships.relationship_type import RelationshipType
from ..rules.conditions.condition import Condition
from .actions.apply_source_delta_action import ApplySourceDeltaAction
from .actions.copy_source_value_action import CopySourceValueAction
from .actions.propagation_action import PropagationAction
from .actions.scale_source_delta_action import ScaleSourceDeltaAction
from .actions.scale_source_value_action import ScaleSourceValueAction
from .actions.set_constant_action import SetConstantAction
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

        if not isinstance(self.priority, int) or isinstance(self.priority, bool):
            raise InvalidPropagationRuleDefinitionException

        source_type: AssetType = self.relationship_type.source_type
        target_type: AssetType = self.relationship_type.target_type
        source_property: Property | None = None

        if isinstance(
            self.action,
            ScaleSourceDeltaAction
            | ScaleSourceValueAction
            | ApplySourceDeltaAction
            | CopySourceValueAction,
        ) and not isinstance(self.trigger, PropertyChangedPropagationTrigger):
            raise InvalidPropagationRuleDefinitionException

        if isinstance(self.trigger, PropertyChangedPropagationTrigger):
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

        target_property: Property | None = target_type.properties.get(
            self.action.property.name
        )

        if target_property is None:
            raise InvalidPropagationRuleDefinitionException

        if target_property != self.action.property:
            raise InvalidPropagationRuleDefinitionException

        if isinstance(
            self.action, SetConstantAction
        ) and not target_property.property_type.validate(self.action.constant):
            raise InvalidPropagationRuleDefinitionException

        if isinstance(
            self.action,
            ApplySourceDeltaAction | ScaleSourceDeltaAction | ScaleSourceValueAction,
        ):
            if (
                not source_property.property_type.is_numeric()
                or not target_property.property_type.is_numeric()
            ):
                raise InvalidPropagationRuleDefinitionException

        if self.condition:
            for property in self.condition.get_referenced_properties():
                if property not in source_type.properties.values():
                    raise InvalidPropagationRuleDefinitionException

        if isinstance(self.action, CopySourceValueAction):
            if not target_property.property_type.can_accept_other(
                source_property.property_type
            ):
                raise InvalidPropagationRuleDefinitionException

        if isinstance(self.action, ScaleSourceValueAction | ScaleSourceDeltaAction):
            result = PropertyType.INTEGER

            if (
                isinstance(self.action.ratio, float)
                or source_property.property_type == PropertyType.FLOAT
            ):
                result = PropertyType.FLOAT

            if not target_property.property_type.can_accept_other(result):
                raise InvalidPropagationRuleDefinitionException

        if isinstance(self.action, ApplySourceDeltaAction):
            if not target_property.property_type.can_accept_other(
                source_property.property_type
            ):
                raise InvalidPropagationRuleDefinitionException

    def __eq__(self, other) -> bool:
        if not isinstance(other, PropagationRule):
            return False
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)
