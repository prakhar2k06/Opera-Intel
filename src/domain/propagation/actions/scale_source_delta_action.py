from dataclasses import dataclass

from ...assets.asset import Asset
from ...assets.property import Property
from ...assets.sentinel import Sentinel
from ...events.asset_property_changed_event import AssetPropertyChangedEvent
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

    def calculate_value(self, event: AssetPropertyChangedEvent, target_asset: Asset):
        if event.new_value is None or event.previous_value is None:
            return Sentinel.UNDEFINED

        source_property_delta = event.new_value - event.previous_value
        scaled_delta = self.ratio * source_property_delta

        current_target_property_value = target_asset.properties.get(self.property.name)

        if current_target_property_value is None:
            return Sentinel.UNDEFINED

        return current_target_property_value + scaled_delta
