from ..assets.sentinel import Sentinel
from ..events.domain_event import DomainEvent
from ..relationships.relationship import Relationship
from .propagation_rule import PropagationRule


class PropagationRuleEvaluator:
    def evaluate(
        self,
        domain_event: DomainEvent,
        relationship: Relationship,
        propagation_rules: list[PropagationRule],
    ) -> bool:
        for rule in propagation_rules:
            if not rule.trigger.matches(domain_event):
                continue

            if rule.condition and not rule.condition.evaluate(
                relationship.source_asset
            ):
                continue

            updated_value: object = rule.action.calculate_value(
                domain_event, relationship.target_asset
            )

            if updated_value is Sentinel.UNDEFINED:
                break

            if relationship.target_asset.update_property(
                rule.action.property.name, updated_value
            ):
                return True

            break

        return False
