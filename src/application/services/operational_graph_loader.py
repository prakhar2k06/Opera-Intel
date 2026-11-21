from uuid import UUID

from sqlalchemy.orm import Session

from ...database.repositories.asset_repository import AssetRepository
from ...database.repositories.asset_type_repository import AssetTypeRepository
from ...database.repositories.exceptions import (
    AssetNotFoundException,
    RelationshipTypeNotFoundException,
)
from ...database.repositories.relationship_repository import RelationshipRepository
from ...database.repositories.relationship_type_repository import (
    RelationshipTypeRepository,
)
from ...domain.assets.asset import Asset
from ...domain.assets.asset_type import AssetType
from ...domain.graph.operational_graph import OperationalGraph
from ...domain.relationships.relationship import Relationship
from ...domain.relationships.relationship_type import RelationshipType


class OperationalGraphLoader:
    def __init__(self, session: Session) -> None:
        self.session: Session = session
        self.asset_repository: AssetRepository = AssetRepository(session)
        self.relationship_repository: RelationshipRepository = RelationshipRepository(
            session
        )
        self.asset_type_repository: AssetTypeRepository = AssetTypeRepository(session)
        self.relationship_type_repository: RelationshipTypeRepository = (
            RelationshipTypeRepository(session)
        )

    def load_graph(
        self,
    ) -> tuple[OperationalGraph, dict[UUID, Asset], dict[UUID, RelationshipType]]:
        asset_types: list[AssetType] = self.asset_type_repository.get_all()
        asset_types_by_id: dict[UUID, AssetType] = {
            asset_type.id: asset_type for asset_type in asset_types
        }

        relationship_types: list[RelationshipType] = (
            self.relationship_type_repository.get_all(asset_types_by_id)
        )
        relationship_types_by_id: dict[UUID, RelationshipType] = {
            relationship_type.id: relationship_type
            for relationship_type in relationship_types
        }

        assets: list[Asset] = self.asset_repository.get_all(asset_types_by_id)
        assets_by_id: dict[UUID, Asset] = {asset.id: asset for asset in assets}

        relationships: list[Relationship] = self.relationship_repository.get_all(
            assets_by_id, relationship_types_by_id
        )

        graph: OperationalGraph = OperationalGraph.reconstruct_graph(
            assets, relationships
        )

        return graph, assets_by_id, relationship_types_by_id

    @staticmethod
    def resolve_asset(asset_id: UUID, assets_by_id: dict[UUID, Asset]) -> Asset:
        asset: Asset | None = assets_by_id.get(asset_id)

        if asset is None:
            raise AssetNotFoundException

        return asset

    @staticmethod
    def resolve_relationship_types(
        relationship_type_ids: set[UUID],
        relationship_types_by_id: dict[UUID, RelationshipType],
    ) -> set[RelationshipType]:
        relationship_types: set = set()
        for relationship_type_id in relationship_type_ids:
            relationship_type: RelationshipType | None = relationship_types_by_id.get(
                relationship_type_id
            )

            if not relationship_type:
                raise RelationshipTypeNotFoundException

            relationship_types.add(relationship_type)

        return relationship_types
