from collections import deque

from ...domain.assets.asset import Asset
from ...domain.events.domain_event import DomainEvent
from ...domain.propagation.propagation_rule_evaluator import PropagationRuleEvaluator
from ...domain.rules.rule_evaluator import RuleEvaluator


class OperationalEngine:
    def __init__(self, max_events: int | None = 1000) -> None:
        self.max_events: int | None = max_events
        self.rule_evaluator: RuleEvaluator = RuleEvaluator()
        self.propagation_rule_evaluator: PropagationRuleEvaluator = (
            PropagationRuleEvaluator()
        )

    def process_events(
        self, events, graph, propagation_rules_by_relationship_type
    ) -> set[Asset]:
        pass
