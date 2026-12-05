import os
from ..utils.node_registry import ComfyNode
from ..utils.constants import CATEGORIES
import folder_paths


@ComfyNode(names=["Temp Wildcard"], category=CATEGORIES.UTILS)
class SampleNode:
    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "wildcard_path": ("STRING", {"default": "tmp/1"}),
                "content": ("STRING", {"multiline": True}),
                # "keyword_on_lora": ("STRING", {"default": "chara", "multiline": False}),
                # "default_value": ("STRING", {"default": "random/Comfyui", "multiline": False}),
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("path",)

    FUNCTION = "run"

    OUTPUT_NODE = False

    def run(self, wildcard_path, content):
        WILDCARD_PATH = os.path.join(folder_paths.get_user_directory(), "wildcards")
        full_path = os.path.join(WILDCARD_PATH, wildcard_path + ".txt")
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "w") as f:
            f.write(content)
        return (full_path,)
