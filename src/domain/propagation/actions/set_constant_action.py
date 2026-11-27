from dataclasses import dataclass

from ...assets.asset import Asset
from ...assets.property import Property
from ...events.asset_property_changed_event import AssetPropertyChangedEvent
from ...events.asset_state_changed_event import AssetStateChangedEvent
from ..exceptions import InvalidPropagationActionDefinitionException
from .propagation_action import PropagationAction


@dataclass(frozen=True)
class SetConstantAction(PropagationAction):
    property: Property
    constant: object

    def __post_init__(self) -> None:
        if not isinstance(self.property, Property):
            raise InvalidPropagationActionDefinitionException

    def calculate_value(
        self,
        event: AssetPropertyChangedEvent | AssetStateChangedEvent,
        target_asset: Asset,
    ) -> object:
        return self.constant
