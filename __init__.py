from .utils.logger import logger
from .Nodes.rerouteMask import RerouteMask
from .Nodes.chooseAny import ChooseAny
from .Nodes.maskAdd import MaskAdd
from .Nodes.imgPuller import ImgDataPuller
from .Nodes.sample import SampleNode
from .Nodes.LorasToPath import LorasToPath
from .Nodes.DataGetter import DataGetter
from .Nodes.PromptToHash import PromptToHash
from .Nodes.Lora_to_path_pp import LoraToPathPP
from .Nodes.SimpleTextProcessor import SimpleTextProcessor
from .Nodes.WildcardThing import WildcardThing
from .Nodes.CutByMask import CutByMask
from .Nodes.ReadTextFile import ReadTextFile
from .Nodes.getChara import GetCharaClass
from .Nodes.LorasToPath import LorasToPath
from .Nodes.selectors import (
    ImageDuplicator,
    ImageSelector,
    LatentDuplicator,
    LatentSelector,
)
from server import PromptServer
from aiohttp import web


routes = PromptServer.instance.routes

# print all the routes for debugging
for route in routes:
    # if it contain stupid, print it
    if "stupid" in str(route):
        logger.debug(route)


# A dictionary that contains all nodes you want to export with their names
# NOTE: names should be globally unique
NODES = [
    LorasToPath,
    DataGetter,
    PromptToHash,
    LoraToPathPP,
    SimpleTextProcessor,
    WildcardThing,
    CutByMask,
    ReadTextFile,
    GetCharaClass,
    ImageSelector,
    ImageDuplicator,
    LatentSelector,
    LatentDuplicator,
    SampleNode,
    ImgDataPuller,
    MaskAdd,
    ChooseAny,
    RerouteMask,
]
# auto-generate the NODE_CLASS_MAPPINGS and NODE_DISPLAY_NAME_MAPPINGS
NODE_CLASS_MAPPINGS = {node.NAME: node for node in NODES}

NODE_DISPLAY_NAME_MAPPINGS = {
    name: f"(stupid): {name.replace('_', ' ').title()}"
    for name in NODE_CLASS_MAPPINGS.keys()
}
NODE_CLASS_MAPPINGS["lora to path"] = LorasToPath  # Special case for lora to path
NODE_DISPLAY_NAME_MAPPINGS["lora to path"] = "Lora To Path"

WEB_DIRECTORY = "./web"
__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]

logger.log("Custom Stupid Nodes initialized")
