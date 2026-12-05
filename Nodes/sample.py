from ..utils.node_registry import ComfyNode
from ..utils.constants import CATEGORIES


@ComfyNode(names=["Sample Node"], category=CATEGORIES.UTILS)
class SampleNode:
    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "loras": ("STRING", {"forceInput": True}),
                # "keyword_on_lora": ("STRING", {"default": "chara", "multiline": False}),
                # "default_value": ("STRING", {"default": "random/Comfyui", "multiline": False}),
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("path",)

    FUNCTION = "run"

    # OUTPUT_NODE = False

    def run(self, loras):
        pass
