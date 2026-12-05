from collections import deque
from uuid import UUID

from src.domain.relationships.relationship import Relationship

from ...domain.assets.asset import Asset
from ...domain.events.domain_event import DomainEvent
from ...domain.graph.operational_graph import OperationalGraph
from ...domain.propagation.propagation_rule import PropagationRule
from ...domain.propagation.propagation_rule_evaluator import PropagationRuleEvaluator
from ...domain.rules.rule_evaluator import RuleEvaluator
from .exceptions import CascadeLimitExceededException, InvalidEngineDefinition


class OperationalEngine:
    def __init__(self, max_events: int | None = 1000) -> None:
        if max_events is not None:
            if not isinstance(max_events, int) or max_events <= 0:
                raise InvalidEngineDefinition

            self.max_events: int = max_events
        else:
            self.max_events = float("inf")

        self.rule_evaluator: RuleEvaluator = RuleEvaluator()
        self.propagation_rule_evaluator: PropagationRuleEvaluator = (
            PropagationRuleEvaluator()
        )

    def process_events(
        self,
        events: list[DomainEvent],
        graph: OperationalGraph,
        propagation_rules_by_relationship_type: dict[UUID, list[PropagationRule]],
    ) -> set[Asset]:
        event_queue: deque[DomainEvent] = deque(events)
        events_processed: int = 0
        dirty_assets: set[Asset] = {event.asset for event in events}

        while event_queue:
            if events_processed >= self.max_events:
                raise CascadeLimitExceededException

            domain_event: DomainEvent = event_queue.popleft()
            events_processed += 1

            asset: Asset = domain_event.asset

            if self.rule_evaluator.evaluate(domain_event):
                dirty_assets.add(asset)

            event_queue.extend(asset.pull_domain_events())

            relationships: list[Relationship] = graph.get_outgoing(asset)

            for relationship in relationships:
                if relationship.source_asset != asset:
                    continue

                propagation_rules: list[PropagationRule] | None = (
                    propagation_rules_by_relationship_type.get(
                        relationship.relationship_type.id
                    )
                )

                if propagation_rules is None:
                    continue

                if self.propagation_rule_evaluator.evaluate(
                    domain_event, relationship, propagation_rules
                ):
                    target_asset: Asset = relationship.target_asset
                    dirty_assets.add(target_asset)
                    event_queue.extend(target_asset.pull_domain_events())

        return dirty_assets
