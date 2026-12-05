from dataclasses import dataclass
from typing import TypeAlias
from uuid import UUID

from .rule_definition import ConditionDefinition


@dataclass(frozen=True)
class PropertyChangedPropagationTriggerDefinition:
    property_name: str


@dataclass(frozen=True)
class StateChangedPropagationTriggerDefinition:
    from_state: str | None
    to_state: str | None


PropagationTriggerDefinition: TypeAlias = (
    StateChangedPropagationTriggerDefinition
    | PropertyChangedPropagationTriggerDefinition
)


@dataclass(frozen=True)
class ApplySourceDeltaActionDefinition:
    property_name: str


@dataclass(frozen=True)
class CopySourceValueActionDefinition:
    property_name: str


@dataclass(frozen=True)
class ScaleSourceDeltaActionDefinition:
    property_name: str
    ratio: float | int


@dataclass(frozen=True)
class ScaleSourceValueActionDefinition:
    property_name: str
    ratio: float | int


@dataclass(frozen=True)
class SetConstantActionDefinition:
    property_name: str
    constant: object


PropagationActionDefinition: TypeAlias = (
    ApplySourceDeltaActionDefinition
    | CopySourceValueActionDefinition
    | ScaleSourceDeltaActionDefinition
    | ScaleSourceValueActionDefinition
    | SetConstantActionDefinition
)


@dataclass(frozen=True)
class PropagationRuleDefinition:
    relationship_type_id: UUID
    trigger: PropagationTriggerDefinition
    condition: ConditionDefinition | None
    action: PropagationActionDefinition
    priority: int
