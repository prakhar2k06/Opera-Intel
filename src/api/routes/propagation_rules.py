from uuid import UUID

from fastapi import APIRouter

from ..schemas.propagation_rules import (
    CreatePropagationRuleRequest,
    PropagationRuleResponse,
)

router = APIRouter(prefix="/propagation_rules", tags=["propagation_rules"])
from ..dependencies import PropagationRuleServiceDep


@router.post("/")
def create_propagation_rule(
    request: CreatePropagationRuleRequest,
    propagation_rule_service: PropagationRuleServiceDep,
) -> PropagationRuleResponse:
    pass


@router.get("/{propagation_rule_id}")
def get_propagation_rule(
    propagation_rule_id: UUID, propagation_rule_service: PropagationRuleServiceDep
) -> PropagationRuleResponse:
    pass


@router.delete("/{propagation_rule_id}")
def delete(
    propagation_rule_id: UUID, propagation_rule_service: PropagationRuleServiceDep
) -> None:
    pass
