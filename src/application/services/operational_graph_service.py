from uuid import UUID

from sqlalchemy.orm import Session

from src.domain.assets.asset import Asset
from src.domain.assets.asset_type import AssetType
from src.domain.relationships.relationship import Relationship
from src.domain.relationships.relationship_type import RelationshipType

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
from ...domain.graph.operational_graph import OperationalGraph


class OperationalGraphService:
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

    def get_neighbors(self, asset_id: UUID) -> set[Asset]:
        with self.session.begin():
            graph: OperationalGraph
            assets_by_id: dict[UUID, Asset]
            relationship_types_by_id: dict[UUID, RelationshipType]
            graph, assets_by_id, relationship_types_by_id = self._load_graph()

            asset: Asset = self._resolve_asset(asset_id, assets_by_id)

            return graph.get_neighbors(asset)

    def get_downstream(
        self,
        asset_id: UUID,
        relationship_type_ids: set[UUID] | None = None,
        max_depth: int | None = None,
    ) -> set[tuple[Asset, int]]:
        with self.session.begin():
            graph: OperationalGraph
            assets_by_id: dict[UUID, Asset]
            relationship_types_by_id: dict[UUID, RelationshipType]
            graph, assets_by_id, relationship_types_by_id = self._load_graph()

            asset: Asset = self._resolve_asset(asset_id, assets_by_id)

            relationship_types = None
            if relationship_type_ids:
                relationship_types: set[RelationshipType] = (
                    self._resolve_relationship_types(
                        relationship_type_ids, relationship_types_by_id
                    )
                )

            return graph.get_downstream(asset, relationship_types, max_depth)

    def get_upstream(
        self,
        asset_id: UUID,
        relationship_type_ids: set[UUID] | None = None,
        max_depth: int | None = None,
    ) -> set[tuple[Asset, int]]:
        with self.session.begin():
            graph: OperationalGraph
            assets_by_id: dict[UUID, Asset]
            relationship_types_by_id: dict[UUID, RelationshipType]
            graph, assets_by_id, relationship_types_by_id = self._load_graph()

            asset: Asset = self._resolve_asset(asset_id, assets_by_id)

            relationship_types = None
            if relationship_type_ids:
                relationship_types: set[RelationshipType] = (
                    self._resolve_relationship_types(
                        relationship_type_ids, relationship_types_by_id
                    )
                )

            return graph.get_upstream(asset, relationship_types, max_depth)

    def get_path(
        self,
        source_id: UUID,
        target_id: UUID,
        relationship_type_ids: set[UUID] | None = None,
    ) -> list[Asset] | None:
        with self.session.begin():
            graph: OperationalGraph
            assets_by_id: dict[UUID, Asset]
            relationship_types_by_id: dict[UUID, RelationshipType]
            graph, assets_by_id, relationship_types_by_id = self._load_graph()

            source_asset: Asset = self._resolve_asset(source_id, assets_by_id)
            target_asset: Asset = self._resolve_asset(target_id, assets_by_id)

            relationship_types = None
            if relationship_type_ids:
                relationship_types: set[RelationshipType] = (
                    self._resolve_relationship_types(
                        relationship_type_ids, relationship_types_by_id
                    )
                )

            return graph.get_path(source_asset, target_asset, relationship_types)

    def is_reachable(
        self,
        source_id: UUID,
        target_id: UUID,
        relationship_type_ids: set[UUID] | None = None,
    ) -> bool:
        with self.session.begin():
            graph: OperationalGraph
            assets_by_id: dict[UUID, Asset]
            relationship_types_by_id: dict[UUID, RelationshipType]
            graph, assets_by_id, relationship_types_by_id = self._load_graph()

            source_asset: Asset = self._resolve_asset(source_id, assets_by_id)
            target_asset: Asset = self._resolve_asset(target_id, assets_by_id)

            relationship_types = None
            if relationship_type_ids:
                relationship_types: set[RelationshipType] = (
                    self._resolve_relationship_types(
                        relationship_type_ids, relationship_types_by_id
                    )
                )

            return graph.is_reachable(source_asset, target_asset, relationship_types)

    def has_cycle(self, relationship_type_ids: set[UUID] | None = None) -> bool:
        with self.session.begin():
            graph: OperationalGraph
            assets_by_id: dict[UUID, Asset]
            relationship_types_by_id: dict[UUID, RelationshipType]
            graph, assets_by_id, relationship_types_by_id = self._load_graph()

            relationship_types = None
            if relationship_type_ids:
                relationship_types: set[RelationshipType] = (
                    self._resolve_relationship_types(
                        relationship_type_ids, relationship_types_by_id
                    )
                )

            return graph.has_cycle(relationship_types)

    def _load_graph(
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

    def _resolve_asset(asset_id: UUID, assets_by_id: dict[UUID, Asset]) -> Asset | None:
        asset: Asset | None = assets_by_id.get(asset_id)

        if asset is None:
            raise AssetNotFoundException

        return asset

    def _resolve_relationship_types(
        self,
        relationship_type_ids: set[UUID],
        relationship_types_by_id: dict[UUID, RelationshipType],
    ) -> set[RelationshipType] | None:
        relationship_types: set = set()
        for relationship_type_id in relationship_type_ids:
            relationship_type: RelationshipType | None = relationship_types_by_id.get(
                relationship_type_id
            )

            if not relationship_type:
                raise RelationshipTypeNotFoundException

            relationship_types.add(relationship_type)

        return relationship_types
