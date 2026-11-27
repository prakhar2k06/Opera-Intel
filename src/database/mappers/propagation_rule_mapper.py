from datetime import datetime

from ...domain.assets.exceptions import StateNotInAssetTypeException
from ...domain.assets.property import Property
from ...domain.assets.property_type import PropertyType
from ...domain.assets.state import State
from ...domain.propagation.actions.apply_source_delta_action import (
    ApplySourceDeltaAction,
)
from ...domain.propagation.actions.copy_source_value_action import CopySourceValueAction
from ...domain.propagation.actions.propagation_action import PropagationAction
from ...domain.propagation.actions.scale_source_delta_action import (
    ScaleSourceDeltaAction,
)
from ...domain.propagation.actions.scale_source_value_action import (
    ScaleSourceValueAction,
)
from ...domain.propagation.actions.set_constant_action import SetConstantAction
from ...domain.propagation.exceptions import (
    InvalidPropagationActionDefinitionException,
    InvalidPropagationTriggerDefinitionException,
)
from ...domain.propagation.propagation_rule import PropagationRule
from ...domain.propagation.triggers.propagation_trigger import PropagationTrigger
from ...domain.propagation.triggers.property_changed_propagation_trigger import (
    PropertyChangedPropagationTrigger,
)
from ...domain.propagation.triggers.state_changed_propagation_trigger import (
    StateChangedPropagationTrigger,
)
from ...domain.relationships.relationship_type import RelationshipType
from ...domain.rules.conditions.and_condition import AndCondition
from ...domain.rules.conditions.comparison import Comparison
from ...domain.rules.conditions.condition import Condition
from ...domain.rules.conditions.or_condition import OrCondition
from ...domain.rules.conditions.property_comparison_condition import (
    PropertyComparisonCondition,
)
from ..models.propagation_rule_model import PropagationRuleModel
from ..models.relationship_type_model import RelationshipTypeModel


class PropagationRuleMapper:
    def __init__(self) -> None:
        self.comparison_to_name: dict[Comparison, str] = {
            Comparison.EQUAL: "equal",
            Comparison.NOT_EQUAL: "not_equal",
            Comparison.GREATER_THAN: "greater_than",
            Comparison.GREATER_THAN_OR_EQUAL: "greater_than_or_equal",
            Comparison.LESS_THAN: "less_than",
            Comparison.LESS_THAN_OR_EQUAL: "less_than_or_equal",
            Comparison.CONTAINS: "contains",
            Comparison.STARTS_WITH: "starts_with",
            Comparison.ENDS_WITH: "ends_with",
        }

        self.name_to_comparison: dict[str, Comparison] = {
            "equal": Comparison.EQUAL,
            "not_equal": Comparison.NOT_EQUAL,
            "greater_than": Comparison.GREATER_THAN,
            "greater_than_or_equal": Comparison.GREATER_THAN_OR_EQUAL,
            "less_than": Comparison.LESS_THAN,
            "less_than_or_equal": Comparison.LESS_THAN_OR_EQUAL,
            "contains": Comparison.CONTAINS,
            "starts_with": Comparison.STARTS_WITH,
            "ends_with": Comparison.ENDS_WITH,
        }

    def rule_condition_to_json(self, condition: Condition) -> dict:
        if isinstance(condition, PropertyComparisonCondition):
            comparison_name: str | None = self.comparison_to_name.get(
                condition.comparison
            )

            if not comparison_name:
                raise ValueError(f"Unsupported comparison -> {condition.comparison}")

            value: object = condition.value

            if isinstance(value, datetime):
                value = value.isoformat()

            return {
                "type": "property_comparison",
                "property": condition.property.name,
                "comparison": comparison_name,
                "value": value,
            }

        elif isinstance(condition, OrCondition):
            return {
                "type": "or",
                "left": self.rule_condition_to_json(condition.condition_1),
                "right": self.rule_condition_to_json(condition.condition_2),
            }

        elif isinstance(condition, AndCondition):
            return {
                "type": "and",
                "left": self.rule_condition_to_json(condition.condition_1),
                "right": self.rule_condition_to_json(condition.condition_2),
            }

        raise ValueError(f"Unsupported Condition -> {type(condition)}")

    def json_to_rule_condition(
        self, json: dict, properties: dict[str, Property]
    ) -> Condition:
        condition_type = json["type"]

        if condition_type == "property_comparison":
            property_name = json["property"]

            if property_name not in properties:
                raise ValueError(f"Rule does not support property -> {property_name}")

            property: Property = properties[property_name]

            comparison_name = json["comparison"]
            comparison: Comparison | None = self.name_to_comparison.get(comparison_name)

            if comparison is None:
                raise ValueError(f"Unsupported comparison -> {comparison_name}")

            value = json["value"]

            if property.property_type == PropertyType.DATETIME and isinstance(
                value, str
            ):
                value: datetime = datetime.fromisoformat(value)

            return PropertyComparisonCondition(
                property=property, comparison=comparison, value=value
            )

        elif condition_type == "or":
            return OrCondition(
                condition_1=self.json_to_rule_condition(json["left"], properties),
                condition_2=self.json_to_rule_condition(json["right"], properties),
            )

        elif condition_type == "and":
            return AndCondition(
                condition_1=self.json_to_rule_condition(json["left"], properties),
                condition_2=self.json_to_rule_condition(json["right"], properties),
            )

        raise ValueError(f"Unsupported condition type -> {condition_type}")

    def trigger_to_json(self, trigger: PropagationTrigger) -> dict:
        if isinstance(trigger, StateChangedPropagationTrigger):
            return {
                "type": "state_changed_propagation_trigger",
                "from_state": trigger.from_state.name if trigger.from_state else None,
                "to_state": trigger.to_state.name if trigger.to_state else None,
            }

        elif isinstance(trigger, PropertyChangedPropagationTrigger):
            return {
                "type": "property_changed_propagation_trigger",
                "source_property": trigger.source_property.name,
            }

        else:
            raise InvalidPropagationTriggerDefinitionException

    def json_to_trigger(
        self, json: dict, properties: dict[str, Property], states: set[State]
    ) -> PropagationTrigger:
        if json["type"] == "state_changed_propagation_trigger":
            from_state = None
            if json["from_state"]:
                for state in states:
                    if state.name == json["from_state"]:
                        from_state: State = state

                if from_state is None:
                    raise StateNotInAssetTypeException

            to_state = None
            if json["to_state"]:
                for state in states:
                    if state.name == json["to_state"]:
                        to_state: State = state

                if to_state is None:
                    raise StateNotInAssetTypeException

            return StateChangedPropagationTrigger(from_state, to_state)

        elif json["type"] == "property_changed_propagation_trigger":
            return PropertyChangedPropagationTrigger(
                properties[json["source_property"]]
            )

        else:
            raise InvalidPropagationTriggerDefinitionException

    def action_to_json(self, action: PropagationAction) -> dict:
        if isinstance(action, ApplySourceDeltaAction):
            return {
                "type": "apply_source_delta_action",
                "property": action.property.name,
            }

        elif isinstance(action, CopySourceValueAction):
            return {
                "type": "copy_source_value_action",
                "property": action.property.name,
            }

        elif isinstance(action, ScaleSourceDeltaAction):
            return {
                "type": "scale_source_delta_action",
                "property": action.property.name,
                "ratio": action.ratio,
            }

        elif isinstance(action, ScaleSourceValueAction):
            return {
                "type": "scale_source_value_action",
                "property": action.property.name,
                "ratio": action.ratio,
            }

        elif isinstance(action, SetConstantAction):
            return {
                "type": "set_constant_action",
                "property": action.property.name,
                "constant": action.constant.isoformat()
                if isinstance(action.constant, datetime)
                else action.constant,
            }

        else:
            raise InvalidPropagationActionDefinitionException

    def json_to_action(
        self, json: dict, properties: dict[str, Property]
    ) -> PropagationAction:
        if json["type"] == "apply_source_delta_action":
            return ApplySourceDeltaAction(properties[json["property"]])

        elif json["type"] == "copy_source_value_action":
            return CopySourceValueAction(properties[json["property"]])

        elif json["type"] == "scale_source_delta_action":
            return ScaleSourceDeltaAction(properties[json["property"]], json["ratio"])

        elif json["type"] == "scale_source_value_action":
            return ScaleSourceValueAction(properties[json["property"]], json["ratio"])

        elif json["type"] == "set_constant_action":
            property: Property = properties[json["property"]]
            value: datetime = datetime.fromisoformat(json["constant"])
            if property.property_type == PropertyType.DATETIME:
                value: datetime = datetime.fromisoformat(value)
            return SetConstantAction(property, value)

        else:
            raise InvalidPropagationActionDefinitionException

    def to_model(
        self,
        propagation_rule: PropagationRule,
        relationship_type_model: RelationshipTypeModel,
    ) -> PropagationRuleModel:
        return PropagationRuleModel(
            id=propagation_rule.id,
            relationship_type=relationship_type_model,
            trigger=self.trigger_to_json(propagation_rule.trigger),
            condition=self.rule_condition_to_json(propagation_rule.condition)
            if propagation_rule.condition
            else None,
            action=self.action_to_json(propagation_rule.action),
            priority=propagation_rule.priority,
        )

    def to_domain(
        self,
        propagation_rule_model: PropagationRuleModel,
        relationship_type: RelationshipType,
    ) -> PropagationRule:
        return PropagationRule(
            id=propagation_rule_model.id,
            relationship_type=relationship_type,
            trigger=self.json_to_trigger(
                propagation_rule_model.trigger,
                relationship_type.source_type.properties,
                relationship_type.source_type.states,
            ),
            condition=self.json_to_rule_condition(
                propagation_rule_model.condition,
                relationship_type.source_type.properties,
            )
            if propagation_rule_model.condition
            else None,
            action=self.json_to_action(
                propagation_rule_model.action, relationship_type.target_type.properties
            ),
            priority=propagation_rule_model.priority,
        )
