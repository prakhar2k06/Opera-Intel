from uuid import UUID

from sqlalchemy.orm import Session

from ...domain.assets.asset import Asset
from ...domain.graph.operational_graph import OperationalGraph
from ...domain.relationships.relationship_type import RelationshipType
from .operational_graph_loader import OperationalGraphLoader


class OperationalGraphService:
    def __init__(self, session: Session) -> None:
        self.session: Session = session
        self.operational_graph_loader: OperationalGraphLoader = OperationalGraphLoader(
            session
        )

    def get_neighbors(self, asset_id: UUID) -> set[Asset]:
        with self.session.begin():
            graph: OperationalGraph
            assets_by_id: dict[UUID, Asset]
            relationship_types_by_id: dict[UUID, RelationshipType]
            graph, assets_by_id, relationship_types_by_id = (
                self.operational_graph_loader.load_graph()
            )

            asset: Asset = OperationalGraphLoader.resolve_asset(asset_id, assets_by_id)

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
            graph, assets_by_id, relationship_types_by_id = (
                self.operational_graph_loader.load_graph()
            )

            asset: Asset = OperationalGraphLoader.resolve_asset(asset_id, assets_by_id)

            relationship_types = None
            if relationship_type_ids:
                relationship_types: set[RelationshipType] = (
                    OperationalGraphLoader.resolve_relationship_types(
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
            graph, assets_by_id, relationship_types_by_id = (
                self.operational_graph_loader.load_graph()
            )

            asset: Asset = OperationalGraphLoader.resolve_asset(asset_id, assets_by_id)

            relationship_types = None
            if relationship_type_ids:
                relationship_types: set[RelationshipType] = (
                    OperationalGraphLoader.resolve_relationship_types(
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
            graph, assets_by_id, relationship_types_by_id = (
                self.operational_graph_loader.load_graph()
            )

            source_asset: Asset = OperationalGraphLoader.resolve_asset(
                source_id, assets_by_id
            )
            target_asset: Asset = OperationalGraphLoader.resolve_asset(
                target_id, assets_by_id
            )

            relationship_types = None
            if relationship_type_ids:
                relationship_types: set[RelationshipType] = (
                    OperationalGraphLoader.resolve_relationship_types(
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
            graph, assets_by_id, relationship_types_by_id = (
                self.operational_graph_loader.load_graph()
            )

            source_asset: Asset = OperationalGraphLoader.resolve_asset(
                source_id, assets_by_id
            )
            target_asset: Asset = OperationalGraphLoader.resolve_asset(
                target_id, assets_by_id
            )

            relationship_types = None
            if relationship_type_ids:
                relationship_types: set[RelationshipType] = (
                    OperationalGraphLoader.resolve_relationship_types(
                        relationship_type_ids, relationship_types_by_id
                    )
                )

            return graph.is_reachable(source_asset, target_asset, relationship_types)

    def has_cycle(self, relationship_type_ids: set[UUID] | None = None) -> bool:
        with self.session.begin():
            graph: OperationalGraph
            assets_by_id: dict[UUID, Asset]
            relationship_types_by_id: dict[UUID, RelationshipType]
            graph, assets_by_id, relationship_types_by_id = (
                self.operational_graph_loader.load_graph()
            )

            relationship_types = None
            if relationship_type_ids:
                relationship_types: set[RelationshipType] = (
                    OperationalGraphLoader.resolve_relationship_types(
                        relationship_type_ids, relationship_types_by_id
                    )
                )

            return graph.has_cycle(relationship_types)
