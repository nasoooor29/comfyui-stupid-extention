import os
from .Nodes.LorasToPath import LorasToPath
from .Nodes.DataGetter import DataGetter
from .Nodes.PromptToHash import PromptToHash
from .Nodes.Lora_to_path_pp import LoraToPathPP
from .Nodes.SimpleTextProcessor import SimpleTextProcessor
from .Nodes.WildcardThing import WildcardThing

import server
from aiohttp import web
import folder_paths

routes = server.PromptServer.instance.routes

@routes.get("/stupid/v2")
async def get_version(request):
    return web.json_response({"version": "1.1.0"})

WILDCARD_PATH = os.path.join(folder_paths.get_user_directory(), 'wildcards')
a1 = [os.path.join(root, file) for root, _, files in os.walk(WILDCARD_PATH) for file in files]
stripped_a1 = [os.path.relpath(path, WILDCARD_PATH) for path in a1]
print(f"Wildcard files: {stripped_a1}")
# A dictionary that contains all nodes you want to export with their names
# NOTE: names should be globally unique
NODES = [
    LorasToPath,
    DataGetter,
    PromptToHash,
    LoraToPathPP,
    SimpleTextProcessor,
    WildcardThing,
    
]
# auto-generate the NODE_CLASS_MAPPINGS and NODE_DISPLAY_NAME_MAPPINGS
NODE_CLASS_MAPPINGS = {node.NAME: node for node in NODES}

NODE_DISPLAY_NAME_MAPPINGS = {
    name: f"(stupid): {name.replace('_', ' ').title()}"
    for name in NODE_CLASS_MAPPINGS.keys()
}


WEB_DIRECTORY = "./web"
__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]