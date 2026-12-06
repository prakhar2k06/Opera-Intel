from uuid import UUID

from fastapi import APIRouter

from ...application.definitions.propagation_rule_definition import (
    PropagationRuleDefinition,
)
from ...domain.propagation.propagation_rule import PropagationRule
from ..mappers.propagation_rules import (
    create_propagation_rule_request_to_definition,
    propagation_rule_to_response,
)
from ..schemas.propagation_rules import (
    CreatePropagationRuleRequest,
    PropagationRuleResponse,
)

router = APIRouter(prefix="/propagation-rules", tags=["propagation-rules"])
from ..dependencies import PropagationRuleServiceDep


@router.post("/")
def create_propagation_rule(
    request: CreatePropagationRuleRequest,
    propagation_rule_service: PropagationRuleServiceDep,
) -> PropagationRuleResponse:
    propagation_rule_definition: PropagationRuleDefinition = (
        create_propagation_rule_request_to_definition(request)
    )
    propagation_rule: PropagationRule = propagation_rule_service.create(
        propagation_rule_definition
    )
    return propagation_rule_to_response(propagation_rule)


@router.get("/{propagation_rule_id}")
def get_propagation_rule(
    propagation_rule_id: UUID, propagation_rule_service: PropagationRuleServiceDep
) -> PropagationRuleResponse:
    propagation_rule: PropagationRule = propagation_rule_service.get_by_id(
        propagation_rule_id
    )
    return propagation_rule_to_response(propagation_rule)


@router.delete("/{propagation_rule_id}")
def delete(
    propagation_rule_id: UUID, propagation_rule_service: PropagationRuleServiceDep
) -> None:
    propagation_rule_service.delete(propagation_rule_id)
