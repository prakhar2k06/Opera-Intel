from dataclasses import dataclass

from ...assets.property import Property
from ..exceptions import InvalidPropagationTriggerDefinitionException
from .propagation_trigger import PropagationTrigger


@dataclass(frozen=True)
class PropertyChangedPropagationTrigger(PropagationTrigger):
    source_property: Property

    def __post_init__(self) -> None:
        if not isinstance(self.source_property, Property):
            raise InvalidPropagationTriggerDefinitionException
