from collections import defaultdict
from uuid import UUID

from sqlalchemy.orm import Session

from src.domain.propagation.propagation_rule import PropagationRule

from ...database.repositories.asset_repository import AssetRepository
from ...database.repositories.asset_type_repository import AssetTypeRepository
from ...database.repositories.exceptions import AssetNotFoundException
from ...database.repositories.propagation_rule_repository import (
    PropagationRuleRepository,
)
from ...domain.assets.asset import Asset
from ...domain.assets.asset_type import AssetType
from ...domain.assets.state import State
from ...domain.graph.operational_graph import OperationalGraph
from ...domain.relationships.relationship_type import RelationshipType
from ..engine.operational_engine import OperationalEngine
from .operational_graph_loader import OperationalGraphLoader


class AssetService:
    def __init__(self, session: Session) -> None:
        self.session: Session = session
        self.asset_repository: AssetRepository = AssetRepository(session)
        self.asset_type_repository: AssetTypeRepository = AssetTypeRepository(session)
        self.propagation_rule_repository = PropagationRuleRepository(session)
        self.graph_loader = OperationalGraphLoader(session)
        self.operational_engine: OperationalEngine = OperationalEngine()

    def create(self, name: str, asset_type_id: UUID, properties: dict) -> Asset:
        with self.session.begin():
            asset_type: AssetType = self.asset_type_repository.get_by_id(asset_type_id)
            asset = Asset(name, asset_type, properties)
            self.asset_repository.save(asset)
        return asset

    def get_by_id(self, asset_id: UUID) -> Asset:
        return self.asset_repository.get_by_id(asset_id)

    def transition(self, asset_id: UUID, state_name: str) -> Asset:
        with self.session.begin():
            graph: OperationalGraph
            assets_by_id: dict[UUID, Asset]
            propagation_rules_by_relationship_type: defaultdict[UUID, list]

            (
                graph,
                assets_by_id,
                propagation_rules_by_relationship_type,
            ) = self._load_operational_context()

            asset: Asset | None = assets_by_id.get(asset_id)

            if not asset:
                raise AssetNotFoundException

            state: State = asset.asset_type.get_state_by_name(state_name)
            asset.transition(state)

            initial_events: list = asset.pull_domain_events()

            modified_assets: set[Asset] = self.operational_engine.process_events(
                initial_events, graph, propagation_rules_by_relationship_type
            )

            self._save_assets(modified_assets)

        return asset

    def update_property(self, asset_id: UUID, property_name: str, value) -> Asset:
        with self.session.begin():
            graph: OperationalGraph
            assets_by_id: dict[UUID, Asset]
            propagation_rules_by_relationship_type: defaultdict[UUID, list]

            (
                graph,
                assets_by_id,
                propagation_rules_by_relationship_type,
            ) = self._load_operational_context()

            asset: Asset | None = assets_by_id.get(asset_id)

            if not asset:
                raise AssetNotFoundException

            asset.update_property(property_name, value)

            initial_events: list = asset.pull_domain_events()

            modified_assets: set[Asset] = self.operational_engine.process_events(
                initial_events, graph, propagation_rules_by_relationship_type
            )

            self._save_assets(modified_assets)

        return asset

    def delete(self, asset_id: UUID) -> None:
        with self.session.begin():
            asset: Asset = self.get_by_id(asset_id)
            self.asset_repository.delete(asset)

    def _load_operational_context(
        self,
    ) -> tuple[
        OperationalGraph,
        dict[UUID, Asset],
        dict[UUID, RelationshipType],
        defaultdict[UUID, list],
    ]:
        graph: OperationalGraph
        assets_by_id: dict[UUID, Asset]
        relationship_types_by_id: dict[UUID, RelationshipType]

        graph, assets_by_id, relationship_types_by_id = self.graph_loader.load_graph()

        propagation_rules: list[PropagationRule] = (
            self.propagation_rule_repository.get_all(relationship_types_by_id)
        )

        propagation_rules_by_relationship_type: defaultdict[
            UUID, list[PropagationRule]
        ] = defaultdict(list)

        for propagation_rule in propagation_rules:
            propagation_rules_by_relationship_type[
                propagation_rule.relationship_type.id
            ].append(propagation_rule)

        for propagation_rules in propagation_rules_by_relationship_type.values():
            propagation_rules.sort(key=lambda x: (x.priority, x.id))

        return (
            graph,
            assets_by_id,
            propagation_rules_by_relationship_type,
        )

    def _save_assets(self, assets: set[Asset]) -> None:
        for asset in assets:
            self.asset_repository.save(asset)
