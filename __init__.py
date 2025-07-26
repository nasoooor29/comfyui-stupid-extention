from .Nodes.LorasToPath import LorasToPath
from .Nodes.DataGetter import DataGetter
from .Nodes.PromptToHash import PromptToHash
from .Nodes.Lora_to_path_pp import LoraToPathPP
from .Nodes.SimpleTextProcessor import SimpleTextProcessor

# A dictionary that contains all nodes you want to export with their names
# NOTE: names should be globally unique
NODES = [
    LorasToPath,
    DataGetter,
    PromptToHash,
    LoraToPathPP,
    SimpleTextProcessor,
]
# auto-generate the NODE_CLASS_MAPPINGS and NODE_DISPLAY_NAME_MAPPINGS
NODE_CLASS_MAPPINGS = {node.NAME: node for node in NODES}

NODE_DISPLAY_NAME_MAPPINGS = {
    name: f"(stupid): {name.replace('_', ' ').title()}"
    for name in NODE_CLASS_MAPPINGS.keys()
}


WEB_DIRECTORY = "./web"
__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]