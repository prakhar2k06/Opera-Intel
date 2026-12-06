from typing import Annotated, Literal, TypeAlias
from uuid import UUID

from pydantic import BaseModel, Field

from .asset_types import (
    ConditionRequest,
    ConditionResponse,
    PropertyResponse,
    StateResponse,
)
from .relationship_types import RelationshipTypeResponse


class PropertyChangedPropagationTriggerResponse(BaseModel):
    type: Literal["property_changed_propagation_trigger"] = (
        "property_changed_propagation_trigger"
    )
    source_property: PropertyResponse


class StateChangedPropagationTriggerResponse(BaseModel):
    type: Literal["state_changed_propagation_trigger"] = (
        "state_changed_propagation_trigger"
    )
    from_state: StateResponse | None = None
    to_state: StateResponse | None = None


PropagationTriggerResponse: TypeAlias = Annotated[
    PropertyChangedPropagationTriggerResponse | StateChangedPropagationTriggerResponse,
    Field(discriminator="type"),
]

PropertyChangedPropagationTriggerResponse.model_rebuild()
StateChangedPropagationTriggerResponse.model_rebuild()


class ApplySourceDeltaActionResponse(BaseModel):
    type: Literal["apply_source_delta_action"] = "apply_source_delta_action"
    property: PropertyResponse


class CopySourceValueActionResponse(BaseModel):
    type: Literal["copy_source_value_action"] = "copy_source_value_action"
    property: PropertyResponse


class ScaleSourceDeltaActionResponse(BaseModel):
    type: Literal["scale_source_delta_action"] = "scale_source_delta_action"
    property: PropertyResponse
    ratio: float | int


class ScaleSourceValueActionResponse(BaseModel):
    type: Literal["scale_source_value_action"] = "scale_source_value_action"
    property: PropertyResponse
    ratio: float | int


class SetConstantActionResponse(BaseModel):
    type: Literal["set_constant_action"] = "set_constant_action"
    property: PropertyResponse
    constant: object


PropagationActionResponse: TypeAlias = Annotated[
    ApplySourceDeltaActionResponse
    | CopySourceValueActionResponse
    | ScaleSourceDeltaActionResponse
    | ScaleSourceValueActionResponse
    | SetConstantActionResponse,
    Field(discriminator="type"),
]

ApplySourceDeltaActionResponse.model_rebuild()
CopySourceValueActionResponse.model_rebuild()
ScaleSourceDeltaActionResponse.model_rebuild()
ScaleSourceValueActionResponse.model_rebuild()
SetConstantActionResponse.model_rebuild()


class PropagationRuleResponse(BaseModel):
    id: UUID
    relationship_type: RelationshipTypeResponse
    trigger: PropagationTriggerResponse
    condition: ConditionResponse | None = None
    action: PropagationActionResponse
    priority: int


class PropertyChangedPropagationTriggerRequest(BaseModel):
    type: Literal["property_changed_propagation_trigger"] = (
        "property_changed_propagation_trigger"
    )
    property_name: str


class StateChangedPropagationTriggerRequest(BaseModel):
    type: Literal["state_changed_propagation_trigger"] = (
        "state_changed_propagation_trigger"
    )
    from_state_name: str | None = None
    to_state_name: str | None = None


PropagationTriggerRequest: TypeAlias = Annotated[
    PropertyChangedPropagationTriggerRequest | StateChangedPropagationTriggerRequest,
    Field(discriminator="type"),
]

PropertyChangedPropagationTriggerRequest.model_rebuild()
StateChangedPropagationTriggerRequest.model_rebuild()


class ApplySourceDeltaActionRequest(BaseModel):
    type: Literal["apply_source_delta_action"] = "apply_source_delta_action"
    property_name: str


class CopySourceValueActionRequest(BaseModel):
    type: Literal["copy_source_value_action"] = "copy_source_value_action"
    property_name: str


class ScaleSourceDeltaActionRequest(BaseModel):
    type: Literal["scale_source_delta_action"] = "scale_source_delta_action"
    property_name: str
    ratio: float | int


class ScaleSourceValueActionRequest(BaseModel):
    type: Literal["scale_source_value_action"] = "scale_source_value_action"
    property_name: str
    ratio: float | int


class SetConstantActionRequest(BaseModel):
    type: Literal["set_constant_action"] = "set_constant_action"
    property_name: str
    constant: object


PropagationActionRequest: TypeAlias = Annotated[
    ApplySourceDeltaActionRequest
    | CopySourceValueActionRequest
    | ScaleSourceDeltaActionRequest
    | ScaleSourceValueActionRequest
    | SetConstantActionRequest,
    Field(discriminator="type"),
]

ApplySourceDeltaActionRequest.model_rebuild()
CopySourceValueActionRequest.model_rebuild()
ScaleSourceDeltaActionRequest.model_rebuild()
ScaleSourceValueActionRequest.model_rebuild()
SetConstantActionRequest.model_rebuild()


class CreatePropagationRuleRequest(BaseModel):
    relationship_type_id: UUID
    trigger: PropagationTriggerRequest
    condition: ConditionRequest | None = None
    action: PropagationActionRequest
    priority: int
