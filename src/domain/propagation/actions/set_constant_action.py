from dataclasses import dataclass

from ...assets.property import Property
from ..exceptions import InvalidPropagationActionDefinitionException
from .propagation_action import PropagationAction


@dataclass(frozen=True)
class SetConstantAction(PropagationAction):
    property: Property
    constant: object

    def __post_init__(self) -> None:
        if not isinstance(self.property, Property):
            raise InvalidPropagationActionDefinitionException
