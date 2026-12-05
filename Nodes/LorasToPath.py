import os
from ..utils.logger import logger
from ..utils.node_registry import ComfyNode
from ..utils.constants import CATEGORIES


@ComfyNode(
    names=["Lora To Path", "lora to path"],
    display_name="Lora To Path",
    category=CATEGORIES.LORAS,
)
class LorasToPath:

    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "loras": ("STRING", {"forceInput": True}),
                "keyword_on_lora": ("STRING", {"default": "chara", "multiline": False}),
                "default_value": (
                    "STRING",
                    {"default": "random/Comfyui", "multiline": False},
                ),
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("path",)

    FUNCTION = "test"

    # OUTPUT_NODE = False

    def test(self, loras, keyword_on_lora: str, default_value: str):
        try:
            for lora in loras.split(">"):
                loraArr = lora.split(">")[0].split(":")
                if len(loraArr) > 2:
                    loraName = loraArr[1].rsplit(".", 1)[0]
                    if keyword_on_lora.lower() in loraName.lower():
                        return (loraName,)
        except Exception as e:
            logger.error(e)
            return (default_value,)
        return (default_value,)
