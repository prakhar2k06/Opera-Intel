from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.domain.relationships.relationship_type import RelationshipType

from ...domain.propagation.propagation_rule import PropagationRule
from ..mappers.propagation_rule_mapper import PropagationRuleMapper
from ..models.propagation_rule_model import PropagationRuleModel
from ..models.relationship_type_model import RelationshipTypeModel
from .exceptions import (
    PropagationRuleNotFoundException,
    RelationshipTypeNotFoundException,
)
from .relationship_type_repository import RelationshipTypeRepository


class PropagationRuleRepository:
    def __init__(self, session: Session) -> None:
        self.session: Session = session
        self.propagation_rule_mapper = PropagationRuleMapper()
        self.relationship_type_repository = RelationshipTypeRepository(session)

    def save(self, propagation_rule: PropagationRule) -> None:
        propagation_rule_model: PropagationRuleModel | None = self.session.get(
            PropagationRuleModel, propagation_rule.id
        )

        if not propagation_rule_model:
            relationship_type_model: RelationshipTypeModel | None = self.session.get(
                RelationshipTypeModel, propagation_rule.relationship_type.id
            )

            if not relationship_type_model:
                raise RelationshipTypeNotFoundException

            propagation_rule_model = self.propagation_rule_mapper.to_model(
                propagation_rule, relationship_type_model
            )

            self.session.add(propagation_rule_model)

        else:
            if (
                propagation_rule.relationship_type.id
                != propagation_rule_model.relationship_type_id
            ):
                raise ValueError(
                    "Existing PropagationRule RelationshipType does not match"
                )

            trigger_json: dict = self.propagation_rule_mapper.trigger_to_json(
                propagation_rule.trigger
            )
            if trigger_json != propagation_rule_model.trigger:
                raise ValueError("Existing PropagationRule Trigger does not match")

            condition_json = None
            if propagation_rule.condition is not None:
                condition_json: dict = (
                    self.propagation_rule_mapper.rule_condition_to_json(
                        propagation_rule.condition
                    )
                )
            if condition_json != propagation_rule_model.condition:
                raise ValueError("Existing PropagationRule Condition does not match")

            action_json: dict = self.propagation_rule_mapper.action_to_json(
                propagation_rule.action
            )
            if action_json != propagation_rule_model.action:
                raise ValueError("Existing PropagationRule Action does not match")

            if propagation_rule.priority != propagation_rule_model.priority:
                raise ValueError("Existing PropagationRule priority does not match")

    def get_by_id(self, id: UUID) -> PropagationRule:
        propagation_rule_model: PropagationRuleModel | None = self.session.get(
            PropagationRuleModel, id
        )

        if propagation_rule_model is None:
            raise PropagationRuleNotFoundException

        relationship_type: RelationshipType = (
            self.relationship_type_repository.get_by_id(
                propagation_rule_model.relationship_type_id
            )
        )

        return self.propagation_rule_mapper.to_domain(
            propagation_rule_model, relationship_type
        )

    def get_all(
        self, relationship_types_by_id: dict[UUID, RelationshipType]
    ) -> list[PropagationRule]:
        propagation_rule_models: Sequence[PropagationRuleModel] = self.session.scalars(
            select(PropagationRuleModel)
        ).all()

        propagation_rules: list[PropagationRule] = []

        for propagation_rule_model in propagation_rule_models:
            relationship_type: RelationshipType = relationship_types_by_id[
                propagation_rule_model.relationship_type_id
            ]
            propagation_rule: PropagationRule = self.propagation_rule_mapper.to_domain(
                propagation_rule_model, relationship_type
            )
            propagation_rules.append(propagation_rule)

        return propagation_rules

    def delete(self, propagation_rule: PropagationRule) -> None:
        propagation_rule_model: PropagationRuleModel | None = self.session.get(
            PropagationRuleModel, propagation_rule.id
        )

        if propagation_rule_model is None:
            raise PropagationRuleNotFoundException

        self.session.delete(propagation_rule_model)
