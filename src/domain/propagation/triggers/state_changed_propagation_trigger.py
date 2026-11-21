from dataclasses import dataclass

from ...assets.state import State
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
