from dataclasses import dataclass

from ...assets.state import State
from ...events.asset_state_changed_event import AssetStateChangedEvent
from ...events.domain_event import DomainEvent
from ..exceptions import InvalidPropagationTriggerDefinitionException
from .propagation_trigger import PropagationTrigger


@dataclass(frozen=True)
class StateChangedPropagationTrigger(PropagationTrigger):
    from_state: State | None
    to_state: State | None

    def __post_init__(self) -> None:
        if self.from_state and not isinstance(self.from_state, State):
            raise InvalidPropagationTriggerDefinitionException

        if self.to_state and not isinstance(self.to_state, State):
            raise InvalidPropagationTriggerDefinitionException

    def matches(self, event: DomainEvent) -> bool:
        if not isinstance(event, AssetStateChangedEvent):
            return False

        return (
            self.from_state is None or event.previous_state == self.from_state
        ) and (self.to_state is None or event.new_state == self.to_state)
