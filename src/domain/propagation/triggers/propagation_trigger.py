from abc import ABC, abstractmethod

from ...events.domain_event import DomainEvent


class PropagationTrigger(ABC):
    @abstractmethod
    def matches(event: DomainEvent) -> bool:
        pass
