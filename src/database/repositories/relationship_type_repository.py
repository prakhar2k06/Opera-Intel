from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from src.domain.assets.asset_type import AssetType

from ...domain.relationships.relationship_type import RelationshipType
from ..mappers.relationship_type_mapper import RelationshipTypeMapper
from ..models.asset_type_model import AssetTypeModel
from ..models.relationship_type_model import RelationshipTypeModel
from .asset_type_repository import AssetTypeRepository
from .exceptions import (
    AssetTypeNotFoundException,
    RelationshipTypeAlreadyExistsException,
    RelationshipTypeNotFoundException,
)


class RelationshipTypeRepository:
    def __init__(self, session: Session) -> None:
        self.session: Session = session
        self.relationship_type_mapper = RelationshipTypeMapper()
        self.asset_type_repository = AssetTypeRepository(session)

    def save(self, relationship_type: RelationshipType) -> None:
        relationship_type_model: RelationshipTypeModel | None = self.session.get(
            RelationshipTypeModel,
            relationship_type.id,
        )

        if not relationship_type_model:
            query = select(
                exists().where(
                    RelationshipTypeModel.name == relationship_type.name,
                    RelationshipTypeModel.source_asset_type_id
                    == relationship_type.source_type.id,
                    RelationshipTypeModel.target_asset_type_id
                    == relationship_type.target_type.id,
                )
            )

            if self.session.scalar(query):
                raise RelationshipTypeAlreadyExistsException

            source_asset_type_model: AssetTypeModel | None = self.session.get(
                AssetTypeModel,
                relationship_type.source_type.id,
            )

            if not source_asset_type_model:
                raise AssetTypeNotFoundException

            target_asset_type_model: AssetTypeModel | None = self.session.get(
                AssetTypeModel,
                relationship_type.target_type.id,
            )

            if not target_asset_type_model:
                raise AssetTypeNotFoundException

            relationship_type_model = self.relationship_type_mapper.to_model(
                relationship_type,
                source_asset_type_model,
                target_asset_type_model,
            )

            self.session.add(relationship_type_model)

        else:
            if relationship_type.name != relationship_type_model.name:
                raise ValueError("Existing RelationshipType name does not match")

            if (
                relationship_type.source_type.id
                != relationship_type_model.source_asset_type_id
            ):
                raise ValueError(
                    "Existing RelationshipType source AssetType does not match"
                )

            if (
                relationship_type.target_type.id
                != relationship_type_model.target_asset_type_id
            ):
                raise ValueError(
                    "Existing RelationshipType target AssetType does not match"
                )

            if (
                relationship_type.is_bidirectional
                != relationship_type_model.is_bidirectional
            ):
                raise ValueError(
                    "Existing RelationshipType bidirectionality does not match"
                )

    def get_by_id(self, relationship_type_id: UUID) -> RelationshipType:
        relationship_type_model: RelationshipTypeModel | None = self.session.get(
            RelationshipTypeModel, relationship_type_id
        )

        if not relationship_type_model:
            raise RelationshipTypeNotFoundException

        source_asset_type: AssetType = self.asset_type_repository.get_by_id(
            relationship_type_model.source_asset_type_id
        )
        target_asset_type: AssetType = self.asset_type_repository.get_by_id(
            relationship_type_model.target_asset_type_id
        )

        return self.relationship_type_mapper.to_domain(
            relationship_type_model, source_asset_type, target_asset_type
        )

    def get_all(
        self, asset_types_by_id: dict[UUID, AssetType]
    ) -> list[RelationshipType]:
        relationship_type_models: Sequence[RelationshipTypeModel] = (
            self.session.scalars(select(RelationshipTypeModel)).all()
        )

        relationship_types: list[RelationshipType] = []

        for relationship_type_model in relationship_type_models:
            source_asset_type: AssetType = asset_types_by_id[
                relationship_type_model.source_asset_type_id
            ]
            target_asset_type: AssetType = asset_types_by_id[
                relationship_type_model.target_asset_type_id
            ]

            relationship_type: RelationshipType = (
                self.relationship_type_mapper.to_domain(
                    relationship_type_model, source_asset_type, target_asset_type
                )
            )

            relationship_types.append(relationship_type)

        return relationship_types

    def delete(self, relationship_type: RelationshipType) -> None:
        relationship_type_model: RelationshipTypeModel | None = self.session.get(
            RelationshipTypeModel, relationship_type.id
        )

        if not relationship_type_model:
            raise RelationshipTypeNotFoundException

        self.session.delete(relationship_type_model)
