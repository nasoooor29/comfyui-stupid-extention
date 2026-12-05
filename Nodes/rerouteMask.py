import torch
from ..utils.node_registry import ComfyNode
from ..utils.constants import CATEGORIES


@ComfyNode(names=["Reroute Mask"], category=CATEGORIES.MASK)
class RerouteMask:

    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "mask": ("MASK", {"forceInput": True}),
                # "keyword_on_lora": ("STRING", {"default": "chara", "multiline": False}),
                # "default_value": ("STRING", {"default": "random/Comfyui", "multiline": False}),
            },
        }

    RETURN_TYPES = ("MASK",)
    RETURN_NAMES = ("mask",)

    FUNCTION = "run"

    # OUTPUT_NODE = False

    def run(self, mask: torch.Tensor):
        # mask is always have a value because of forceInput
        # but if the mask is empty, it will be a tensor of zeros
        # if mask is empty, return None
        if torch.sum(mask) == 0:
            return (None,)
        return (mask,)
