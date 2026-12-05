# failed node because they remove all metadata before processing so we have nothing to work with
import torch
from ..utils.node_registry import ComfyNode
from ..utils.constants import CATEGORIES


@ComfyNode(names=["Add Metadata"], category=CATEGORIES.UTILS)
class AddMetadataNode:
    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "img": ("IMAGE", {"forceInput": True}),
                # "keyword_on_lora": ("STRING", {"default": "chara", "multiline": False}),
                # "default_value": ("STRING", {"default": "random/Comfyui", "multiline": False}),
            },
            "hidden": {
                "extra_pnginfo": "EXTRA_PNGINFO",
            },
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("img",)

    FUNCTION = "run"

    # OUTPUT_NODE = False

    def _tensor_to_pil(self, img: torch.Tensor):
        from PIL import Image

        if img.dim() == 4:
            if img.shape[0] < 1:
                raise ValueError("Input image batch is empty")
            img = img[0]
        elif img.dim() != 3:
            raise ValueError(
                f"Expected image tensor with 3 or 4 dimensions, got {img.dim()}"
            )

        img = img.detach().cpu().clamp(0, 1)
        return Image.fromarray((img.numpy() * 255).astype("uint8"))

    def run(self, img: torch.Tensor, extra_pnginfo: dict | None = None):
        # print("Add Metadata Node: run() called with img:", img)
        # print("img type:", type(img))
        if isinstance(img, torch.Tensor):
            pil_img = self._tensor_to_pil(img)
        else:
            from PIL import Image

            if not isinstance(img, Image.Image):
                raise ValueError("Input must be a torch.Tensor or PIL.Image.Image")
            pil_img = img

        # print the original image metadata
        if hasattr(pil_img, "info"):
            print("Original image metadata:", pil_img.info)

        return (img,)
