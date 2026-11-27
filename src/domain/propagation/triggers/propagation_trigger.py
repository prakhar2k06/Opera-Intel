from abc import ABC, abstractmethod

from ...events.domain_event import DomainEvent


class PropagationTrigger(ABC):
    @abstractmethod
    def matches(self, event: DomainEvent) -> bool:
        pass
