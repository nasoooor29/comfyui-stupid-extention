import cv2
import numpy as np
import torch
from ..utils.logger import logger
from ..utils.node_registry import ComfyNode
from ..utils.constants import CATEGORIES


@ComfyNode(names=["Mask Add"], category=CATEGORIES.MASK)
class MaskAdd:

    def __init__(self):
        pass

    def add_masks(self, mask1, mask2):
        mask1 = mask1.cpu()
        mask2 = mask2.cpu()
        cv2_mask1 = np.array(mask1) * 255
        cv2_mask2 = np.array(mask2) * 255

        if cv2_mask1.shape == cv2_mask2.shape:
            cv2_mask = cv2.add(cv2_mask1, cv2_mask2)
            return torch.clamp(torch.from_numpy(cv2_mask) / 255.0, min=0, max=1)
        else:
            # do nothing - incompatible mask shape: mostly empty mask
            return mask1

    @classmethod
    def INPUT_TYPES(s):
        return {
            "optional": {
                "mask1": ("MASK",),
                "mask2": ("MASK",),
                "mask3": ("MASK",),
                "mask4": ("MASK",),
                "mask5": ("MASK",),
            },
        }

    RETURN_TYPES = ("MASK",)
    RETURN_NAMES = ("mask",)

    FUNCTION = "run"

    def run(self, mask1=None, mask2=None, mask3=None, mask4=None, mask5=None):
        masks = [m for m in [mask1, mask2, mask3, mask4, mask5] if m is not None]
        # print type of masks
        for i, m in enumerate(masks):
            logger.debug(f"Mask {i+1} type: {type(m)}")

        if not masks:
            raise ValueError("At least one mask must be provided")

        result = masks[0]

        # Add each remaining mask
        for mask in masks[1:]:
            result = self.add_masks(result, mask)

        return (result,)
