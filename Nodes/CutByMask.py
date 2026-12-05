from torchvision.ops import masks_to_boxes
import torchvision.transforms.functional as TF
import torch
from ..utils.node_registry import ComfyNode
from ..utils.constants import CATEGORIES

VERY_BIG_SIZE = 1024 * 1024


def tensor2rgb(t: torch.Tensor) -> torch.Tensor:
    size = t.size()
    if len(size) < 4:
        return t.unsqueeze(3).repeat(1, 1, 1, 3)
    if size[3] == 1:
        return t.repeat(1, 1, 1, 3)
    elif size[3] == 4:
        return t[:, :, :, :3]
    else:
        return t


def tensor2mask(t: torch.Tensor) -> torch.Tensor:
    size = t.size()
    if len(size) < 4:
        return t
    if size[3] == 1:
        return t[:, :, :, 0]
    elif size[3] == 4:
        # Not sure what the right thing to do here is. Going to try to be a little smart and use alpha unless all alpha is 1 in case we'll fallback to RGB behavior
        if torch.min(t[:, :, :, 3]).item() != 1.0:
            return t[:, :, :, 3]

    return TF.rgb_to_grayscale(
        tensor2rgb(t).permute(0, 3, 1, 2), num_output_channels=1
    )[:, 0, :, :]


def tensor2rgba(t: torch.Tensor) -> torch.Tensor:
    size = t.size()
    if len(size) < 4:
        return t.unsqueeze(3).repeat(1, 1, 1, 4)
    elif size[3] == 1:
        return t.repeat(1, 1, 1, 4)
    elif size[3] == 3:
        alpha_tensor = torch.ones((size[0], size[1], size[2], 1))
        return torch.cat((t, alpha_tensor), dim=3)
    else:
        return t


@ComfyNode(names=["Cut By Mask"], category=CATEGORIES.MASK)
class CutByMask:
    """
    Cuts the image to the bounding box of the mask. If force_resize_width or force_resize_height are provided, the image will be resized to those dimensions. The `mask_mapping_optional` input can be provided from a 'Separate Mask Components' node to cut multiple pieces out of a single image in a batch.
    """

    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE",),
                "mask": ("IMAGE",),
                "force_resize_width": (
                    "INT",
                    {"default": 0, "min": 0, "max": VERY_BIG_SIZE, "step": 1},
                ),
                "force_resize_height": (
                    "INT",
                    {"default": 0, "min": 0, "max": VERY_BIG_SIZE, "step": 1},
                ),
            },
            "optional": {
                "mask_mapping_optional": ("MASK_MAPPING",),
            },
        }

    RETURN_TYPES = ("IMAGE",)
    FUNCTION = "cut"

    def IS_CHANGED(cls, **kwargs):
        # always return unix time
        return int(torch.time.time())

    def cut(
        self,
        image,
        mask,
        force_resize_width,
        force_resize_height,
        mask_mapping_optional=None,
    ):
        if len(image.shape) < 4:
            C = 1
        else:
            C = image.shape[3]

        # We operate on RGBA to keep the code clean and then convert back after
        image = tensor2rgba(image)
        mask = tensor2mask(mask)

        if mask_mapping_optional is not None:
            image = image[mask_mapping_optional]

        # Scale the mask to be a matching size if it isn't
        B, H, W, _ = image.shape
        mask = torch.nn.functional.interpolate(
            mask.unsqueeze(1), size=(H, W), mode="nearest"
        )[:, 0, :, :]
        MB, _, _ = mask.shape

        if MB < B:
            assert B % MB == 0
            mask = mask.repeat(B // MB, 1, 1)

        # masks_to_boxes errors if the tensor is all zeros, so we'll add a single pixel and zero it out at the end
        is_empty = ~torch.gt(
            torch.max(torch.reshape(mask, [MB, H * W]), dim=1).values, 0.0
        )
        mask[is_empty, 0, 0] = 1.0
        boxes = masks_to_boxes(mask)
        mask[is_empty, 0, 0] = 0.0

        min_x = boxes[:, 0]
        min_y = boxes[:, 1]
        max_x = boxes[:, 2]
        max_y = boxes[:, 3]

        width = max_x - min_x + 1
        height = max_y - min_y + 1

        use_width = int(torch.max(width).item())
        use_height = int(torch.max(height).item())

        if force_resize_width > 0:
            use_width = force_resize_width

        if force_resize_height > 0:
            use_height = force_resize_height

        alpha_mask = torch.ones((B, H, W, 4))
        alpha_mask[:, :, :, 3] = mask

        image = image * alpha_mask

        result = torch.zeros((B, use_height, use_width, 4))
        for i in range(0, B):
            if not is_empty[i]:
                ymin = int(min_y[i].item())
                ymax = int(max_y[i].item())
                xmin = int(min_x[i].item())
                xmax = int(max_x[i].item())
                single = (image[i, ymin : ymax + 1, xmin : xmax + 1, :]).unsqueeze(0)
                resized = torch.nn.functional.interpolate(
                    single.permute(0, 3, 1, 2),
                    size=(use_height, use_width),
                    mode="bicubic",
                ).permute(0, 2, 3, 1)
                result[i] = resized[0]

        # Preserve our type unless we were previously RGB and added non-opaque alpha due to the mask size
        if C == 1:
            return (tensor2mask(result),)
        elif C == 3 and torch.min(result[:, :, :, 3]) == 1:
            return (tensor2rgb(result),)
        else:
            return (result,)
