from .utils.logger import logger
from .utils.node_registry import get_registry
from server import PromptServer


import os
import importlib
from pathlib import Path

# Auto-import all Python files in Nodes directory to trigger decorator registration
nodes_dir = Path(__file__).parent / "Nodes"
for file in nodes_dir.glob("*.py"):
    if file.stem != "__init__" and not file.stem.startswith("_"):
        module_name = f".Nodes.{file.stem}"
        try:
            importlib.import_module(module_name, package=__package__)
            logger.debug(f"Imported node module: {module_name}")
        except Exception as e:
            logger.error(f"Failed to import {module_name}: {e}")


# Auto-import all Python files in Handlers directory to register routes
handlers_dir = Path(__file__).parent / "Handlers"
for file in handlers_dir.glob("*.py"):
    if file.stem != "__init__" and not file.stem.startswith("_"):
        module_name = f".Handlers.{file.stem}"
        try:
            importlib.import_module(module_name, package=__package__)
            logger.debug(f"Imported handler module: {module_name}")
        except Exception as e:
            logger.error(f"Failed to import {module_name}: {e}")

reg = get_registry()
# Generate mappings from registry
NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS = reg.get_mappings()
reg.generate_ts_names(os.path.join(os.path.dirname(__file__), "src/types/nodes.gen.ts"))


WEB_DIRECTORY = "./web"
__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]

routes = PromptServer.instance.routes

# print all the routes for debugging
for route in routes:
    # if it contain stupid, print it
    if "stupid" in str(route):
        logger.debug(f"Registered route: {route}")


logger.log("Custom Stupid Nodes initialized")
