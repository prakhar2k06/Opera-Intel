from fastapi import FastAPI

from .errors import register_exception_handlers
from .routes import (
    asset_types,
    assets,
    propagation_rules,
    relationship_types,
    relationships,
)

app = FastAPI()
register_exception_handlers(app)
app.include_router(asset_types.router)
app.include_router(assets.router)
app.include_router(relationship_types.router)
app.include_router(relationships.router)
app.include_router(propagation_rules.router)
