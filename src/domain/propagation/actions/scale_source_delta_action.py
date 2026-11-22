from dataclasses import dataclass

from ...assets.property import Property
from ..exceptions import InvalidPropagationActionDefinitionException
from .propagation_action import PropagationAction


@dataclass(frozen=True)
class ScaleSourceDeltaAction(PropagationAction):
    property: Property
    ratio: float | int

    def __post_init__(self) -> None:
        if not isinstance(self.property, Property):
            raise InvalidPropagationActionDefinitionException

        if not isinstance(self.ratio, float | int) or isinstance(self.ratio, bool):
            raise InvalidPropagationActionDefinitionException
