from uuid import UUID

from sqlalchemy.orm import Session

from src.domain.assets.state import State

from ...application.definitions.rule_definition import (
    AndConditionDefinition,
    ConditionDefinition,
    OrConditionDefinition,
    PropertyComparisonDefinition,
)
from ...database.repositories.propagation_rule_repository import (
    PropagationRuleRepository,
)
from ...database.repositories.relationship_type_repository import (
    RelationshipTypeRepository,
)
from ...domain.assets.asset_type import AssetType
from ...domain.assets.exceptions import PropertyNotInAssetTypeException
from ...domain.assets.property import Property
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
from ...domain.rules.conditions.condition import Condition
from ...domain.rules.conditions.or_condition import OrCondition
from ...domain.rules.conditions.property_comparison_condition import (
    PropertyComparisonCondition,
)
from ..definitions.propagation_rule_definition import (
    ApplySourceDeltaActionDefinition,
    CopySourceValueActionDefinition,
    PropagationActionDefinition,
    PropagationRuleDefinition,
    PropagationTriggerDefinition,
    PropertyChangedPropagationTriggerDefinition,
    ScaleSourceDeltaActionDefinition,
    ScaleSourceValueActionDefinition,
    SetConstantActionDefinition,
    StateChangedPropagationTriggerDefinition,
)


class PropagationRuleService:
    def __init__(self, session: Session) -> None:
        self.session: Session = session
        self.propagation_rule_repository: PropagationRuleRepository = (
            PropagationRuleRepository(session)
        )
        self.relationship_type_repository: RelationshipTypeRepository = (
            RelationshipTypeRepository(session)
        )

    def _build_propagation_trigger(
        self, relationship_type: RelationshipType, trigger: PropagationTriggerDefinition
    ) -> PropagationTrigger:
        source_asset_type: AssetType = relationship_type.source_type

        if isinstance(trigger, PropertyChangedPropagationTriggerDefinition):
            property: Property | None = source_asset_type.properties.get(
                trigger.property_name
            )

            if property is None:
                raise PropertyNotInAssetTypeException

            return PropertyChangedPropagationTrigger(property)

        elif isinstance(trigger, StateChangedPropagationTriggerDefinition):
            from_state: State | None = (
                source_asset_type.get_state_by_name(trigger.from_state)
                if trigger.from_state
                else None
            )
            to_state: State | None = (
                source_asset_type.get_state_by_name(trigger.to_state)
                if trigger.to_state
                else None
            )

            return StateChangedPropagationTrigger(from_state, to_state)

        raise ValueError(
            f"Unsupported PropagationTrigger definition -> {type(trigger)}"
        )

    def _build_condition(
        self, asset_type: AssetType, definition: ConditionDefinition
    ) -> Condition:
        if isinstance(definition, PropertyComparisonDefinition):
            property: Property | None = asset_type.properties.get(
                definition.property_name
            )

            if property is None:
                raise PropertyNotInAssetTypeException

            return PropertyComparisonCondition(
                property=property,
                comparison=definition.comparison,
                value=definition.value,
            )

        elif isinstance(definition, AndConditionDefinition):
            return AndCondition(
                condition_1=self._build_condition(asset_type, definition.left),
                condition_2=self._build_condition(asset_type, definition.right),
            )

        elif isinstance(definition, OrConditionDefinition):
            return OrCondition(
                condition_1=self._build_condition(asset_type, definition.left),
                condition_2=self._build_condition(asset_type, definition.right),
            )

        raise ValueError(f"Unsupported Condition definition -> {type(definition)}")

    def _build_action(
        self, relationship_type: RelationshipType, action: PropagationActionDefinition
    ) -> PropagationAction:
        target_asset_type: AssetType = relationship_type.target_type
        property: Property | None = target_asset_type.properties.get(
            action.property_name
        )

        if property is None:
            raise PropertyNotInAssetTypeException

        if isinstance(action, ApplySourceDeltaActionDefinition):
            return ApplySourceDeltaAction(property)

        elif isinstance(action, CopySourceValueActionDefinition):
            return CopySourceValueAction(property)

        elif isinstance(action, ScaleSourceDeltaActionDefinition):
            return ScaleSourceDeltaAction(property, action.ratio)

        elif isinstance(action, ScaleSourceValueActionDefinition):
            return ScaleSourceValueAction(property, action.ratio)

        elif isinstance(action, SetConstantActionDefinition):
            return SetConstantAction(property, action.constant)

        raise ValueError(f"Unsupported PropagationAction definition -> {type(action)}")

    def _build_propagation_rule(
        self,
        relationship_type: RelationshipType,
        propagation_rule_definition: PropagationRuleDefinition,
    ) -> PropagationRule:
        trigger: PropagationTrigger = self._build_propagation_trigger(
            relationship_type, propagation_rule_definition.trigger
        )
        condition: Condition | None = (
            self._build_condition(
                relationship_type.source_type, propagation_rule_definition.condition
            )
            if propagation_rule_definition.condition
            else None
        )
        action: PropagationAction = self._build_action(
            relationship_type, propagation_rule_definition.action
        )

        return PropagationRule(
            relationship_type,
            trigger=trigger,
            condition=condition,
            action=action,
            priority=propagation_rule_definition.priority,
        )

    def create(
        self, propagation_rule_definition: PropagationRuleDefinition
    ) -> PropagationRule:
        with self.session.begin():
            relationship_type: RelationshipType = (
                self.relationship_type_repository.get_by_id(
                    propagation_rule_definition.relationship_type_id
                )
            )
            propagation_rule: PropagationRule = self._build_propagation_rule(
                relationship_type, propagation_rule_definition
            )
            self.propagation_rule_repository.save(propagation_rule)
            return propagation_rule

    def get_by_id(self, propagation_rule_id: UUID) -> PropagationRule:
        return self.propagation_rule_repository.get_by_id(propagation_rule_id)

    def delete(self, propagation_rule_id: UUID) -> None:
        with self.session.begin():
            propagation_rule: PropagationRule = (
                self.propagation_rule_repository.get_by_id(propagation_rule_id)
            )
            self.propagation_rule_repository.delete(propagation_rule)
