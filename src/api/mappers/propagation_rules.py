from src.domain.assets.property import Property

from ...application.definitions.propagation_rule_definition import (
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
from ..schemas.asset_types import PropertyResponse
from ..schemas.propagation_rules import (
    ApplySourceDeltaActionRequest,
    ApplySourceDeltaActionResponse,
    CopySourceValueActionRequest,
    CopySourceValueActionResponse,
    CreatePropagationRuleRequest,
    PropagationActionRequest,
    PropagationActionResponse,
    PropagationRuleResponse,
    PropagationTriggerRequest,
    PropagationTriggerResponse,
    PropertyChangedPropagationTriggerRequest,
    PropertyChangedPropagationTriggerResponse,
    ScaleSourceDeltaActionRequest,
    ScaleSourceDeltaActionResponse,
    ScaleSourceValueActionRequest,
    ScaleSourceValueActionResponse,
    SetConstantActionRequest,
    SetConstantActionResponse,
    StateChangedPropagationTriggerRequest,
    StateChangedPropagationTriggerResponse,
)
from .asset_types import (
    condition_request_to_definition,
    condition_to_response,
    property_to_response,
    state_to_response,
)
from .relationship_types import relationship_type_to_response


def propagation_trigger_to_response(
    propagation_trigger: PropagationTrigger,
) -> PropagationTriggerResponse:
    if isinstance(propagation_trigger, PropertyChangedPropagationTrigger):
        return PropertyChangedPropagationTriggerResponse(
            source_property=property_to_response(propagation_trigger.source_property)
        )

    elif isinstance(propagation_trigger, StateChangedPropagationTrigger):
        return StateChangedPropagationTriggerResponse(
            from_state=state_to_response(propagation_trigger.from_state)
            if propagation_trigger.from_state
            else None,
            to_state=state_to_response(propagation_trigger.to_state)
            if propagation_trigger.to_state
            else None,
        )

    raise ValueError(f"Unsupported PropagationTrigger -> {type(propagation_trigger)}")


def propagation_action_to_response(
    propagation_action: PropagationAction,
) -> PropagationActionResponse:
    property: PropertyResponse = property_to_response(propagation_action.property)

    if isinstance(propagation_action, ApplySourceDeltaAction):
        return ApplySourceDeltaActionResponse(property=property)

    elif isinstance(propagation_action, CopySourceValueAction):
        return CopySourceValueActionResponse(property=property)

    elif isinstance(propagation_action, ScaleSourceDeltaAction):
        return ScaleSourceDeltaActionResponse(
            property=property, ratio=propagation_action.ratio
        )

    elif isinstance(propagation_action, ScaleSourceValueAction):
        return ScaleSourceValueActionResponse(
            property=property, ratio=propagation_action.ratio
        )

    elif isinstance(propagation_action, SetConstantAction):
        return SetConstantActionResponse(
            property=property, constant=propagation_action.constant
        )

    raise ValueError(f"Unsupported PropagationAction -> {type(propagation_action)}")


def propagation_rule_to_response(
    propagation_rule: PropagationRule,
) -> PropagationRuleResponse:
    return PropagationRuleResponse(
        id=propagation_rule.id,
        relationship_type=relationship_type_to_response(
            propagation_rule.relationship_type
        ),
        trigger=propagation_trigger_to_response(propagation_rule.trigger),
        condition=condition_to_response(propagation_rule.condition)
        if propagation_rule.condition
        else None,
        action=propagation_action_to_response(propagation_rule.action),
        priority=propagation_rule.priority,
    )


def propagation_trigger_request_to_definition(
    trigger_request: PropagationTriggerRequest,
) -> PropagationTriggerDefinition:
    if isinstance(trigger_request, PropertyChangedPropagationTriggerRequest):
        return PropertyChangedPropagationTriggerDefinition(
            trigger_request.property_name
        )

    elif isinstance(trigger_request, StateChangedPropagationTriggerRequest):
        return StateChangedPropagationTriggerDefinition(
            from_state=trigger_request.from_state_name,
            to_state=trigger_request.to_state_name,
        )

    raise ValueError(f"Unsupported PropagationTrigger -> {type(trigger_request)}")


def propagation_action_request_to_definition(
    action_request: PropagationActionRequest,
) -> PropagationActionDefinition:
    property_name: str = action_request.property_name

    if isinstance(action_request, ApplySourceDeltaActionRequest):
        return ApplySourceDeltaActionDefinition(property_name=property_name)

    elif isinstance(action_request, CopySourceValueActionRequest):
        return CopySourceValueActionDefinition(property_name=property_name)

    elif isinstance(action_request, ScaleSourceDeltaActionRequest):
        return ScaleSourceDeltaActionDefinition(
            property_name=property_name, ratio=action_request.ratio
        )

    elif isinstance(action_request, ScaleSourceValueActionRequest):
        return ScaleSourceValueActionDefinition(
            property_name=property_name, ratio=action_request.ratio
        )

    elif isinstance(action_request, SetConstantActionRequest):
        return SetConstantActionDefinition(
            property_name=property_name, constant=action_request.constant
        )

    raise ValueError(f"Unsupported PropagationAction -> {type(action_request)}")


def create_propagation_rule_request_to_definition(
    request: CreatePropagationRuleRequest,
) -> PropagationRuleDefinition:
    return PropagationRuleDefinition(
        relationship_type_id=request.relationship_type_id,
        trigger=propagation_trigger_request_to_definition(request.trigger),
        condition=condition_request_to_definition(request.condition)
        if request.condition
        else None,
        action=propagation_action_request_to_definition(request.action),
        priority=request.priority,
    )
