import os
import folder_paths
from aiohttp import web
from ..utils import routes
from ..utils.node_registry import ComfyNode
from ..utils.constants import CATEGORIES

WILDCARD_PATH = os.path.join(folder_paths.get_user_directory(), "wildcards")


# Register the route with auto hot-reload cleanup
@routes.get("/stupid/get_paths3")
async def get_version(request):
    return web.json_response({"paths": WildcardThing.crawl_wildcard_path()})


@ComfyNode(names=["Wildcard Thing"], category=CATEGORIES.WILDCARD)
class WildcardThing:

    def __init__(self):
        pass

    def crawl_wildcard_path():
        if not os.path.exists(WILDCARD_PATH):
            return []
        a1 = [
            os.path.join(root, file)
            for root, _, files in os.walk(WILDCARD_PATH)
            for file in files
        ]
        stripped_a1 = [os.path.relpath(path, WILDCARD_PATH) for path in a1]
        trimmed_ext = [
            file.split(".", -1)[0].replace("\\", "/") for file in stripped_a1
        ]
        return trimmed_ext

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "loras": ("STRING", {"forceInput": True}),
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("path",)

    FUNCTION = "test"

    # OUTPUT_NODE = False

    CATEGORY = "MyCustomNodes/WildcardThing"

    def test(self, loras):
        return loras
