import hashlib
from ..utils.logger import logger
from ..utils.node_registry import ComfyNode
from ..utils.constants import CATEGORIES


@ComfyNode(names=["Prompt To Hash"], category=CATEGORIES.UTILS)
class PromptToHash:

    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(s):

        return {
            "required": {
                "prompt": ("STRING", {"forceInput": True}),
                "defaultPath": (
                    "STRING",
                    {"default": "random/Comfyui", "multiline": False},
                ),
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("hash",)

    FUNCTION = "test"

    def test(self, prompt: str, defaultPath: str):
        try:
            h: str = hashlib.sha256(prompt.encode("utf-8"))
            return (h.hexdigest(),)
        except Exception as e:
            logger.error(e)
            return (defaultPath,)
