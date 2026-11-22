from dataclasses import dataclass

from ...assets.property import Property
from ..exceptions import InvalidPropagationActionDefinitionException
from .propagation_action import PropagationAction


@dataclass(frozen=True)
class ApplySourceDeltaAction(PropagationAction):
    property: Property

    def __post_init__(self) -> None:
        if not isinstance(self.property, Property):
            raise InvalidPropagationActionDefinitionException
