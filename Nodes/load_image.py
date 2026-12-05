from fileinput import filename
import json
import os
from pathlib import Path

import numpy as np
from ..utils.node_registry import ComfyNode
from ..utils.constants import CATEGORIES
from ..utils.anchor import (
    Anchors,
    GetShitReturn,
    load_json,
    get_shit,
    GetShitParams,
    find_prompt_text,
)
from nodes import LoadImage, SaveImage
import folder_paths
from PIL import Image, PngImagePlugin
from comfy.cli_args import args
import folder_paths

from ..utils.logger import logger


@ComfyNode(names=["Load Image"], category=CATEGORIES.UTILS)
class LoadImageNode(LoadImage):
    def __init__(self):
        pass

    RETURN_TYPES = LoadImage().RETURN_TYPES + ("SUPER_PARAMS",)

    FUNCTION = "run"

    # OUTPUT_NODE = False

    def run(self, image: str, **kwargs):
        print("Running Load Image node")
        print("Image path:", image)
        print("kwargs:", kwargs)

        anchors = Anchors(
            positive=["masterpiece", ".safetensors", "1girl"],
            negative=["bad quality", "civit_nsfw", "worst quality", "worst detail"],
            sampler="sampler",
            node_title=["Show Text 🐍", "Text Multiline"],
            node_type=["ShowText|pysssss", "Text Multiline"],
            lora_count_threshold=5,
            lora_positive_only=True,
        )
        image_path = folder_paths.get_annotated_filepath(image)
        with Image.open(image_path) as im:
            print(f"Image: {image_path}, Size: {im.size}, Mode: {im.mode}")
            info = dict(im.info)
            prompt = load_json(info, "prompt")
            if not prompt:
                raise ValueError("No ComfyUI 'prompt' metadata found")

            workflow = load_json(info, "workflow")
            if not workflow:
                raise ValueError("No ComfyUI 'workflow' metadata found")

            grand_metadata = get_shit(
                GetShitParams(
                    prompt=prompt,
                    workflow=workflow,
                    img=im,
                    comfy_base_dir=Path(r"G:\h\ai\comfy\models"),
                    positive_prompt=find_prompt_text(prompt, anchors.positive),
                ),
                anchors=anchors,
            )
        return super().load_image(image_path) + (grand_metadata,)


@ComfyNode(names=["Super Params To Data"], category=CATEGORIES.UTILS)
class SuperParamsToDataNode:
    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "super_params": ("SUPER_PARAMS", {"forceInput": True}),
            },
        }

    RETURN_TYPES = (
        "STRING",
        "STRING",
        "STRING",
    )
    RETURN_NAMES = (
        "checkpoint",
        "positive prompt",
        "negative prompt",
    )

    FUNCTION = "run"

    # OUTPUT_NODE = False

    def run(self, super_params: GetShitReturn):
        ckpt_dir = Path(folder_paths.models_dir) / "checkpoints"
        avaliable_checkpoints = folder_paths.get_filename_list("checkpoints")
        final_ckpt_path = ""

        print("Running Super Params To Data node")
        print("Super Params:", super_params)
        print("Checkpoint:", super_params.checkpoin_params)
        ckpt_name = super_params.checkpoin_params[0].strip("Model: ")
        ckpt_path = list(ckpt_dir.rglob(ckpt_name))

        # strip the base directory from the checkpoint path
        ckpt_path = [p.relative_to(ckpt_dir) for p in ckpt_path]
        if not ckpt_path:
            final_ckpt_path = ""
        else:
            # check if it is in the avaliable checkpoints
            if ckpt_path[0] in avaliable_checkpoints:
                final_ckpt_path = str(ckpt_path[0])

        print("Checkpoint path:", ckpt_path)
        return (
            final_ckpt_path,
            super_params.positive_prompt,
            super_params.negative_prompt,
        )


@ComfyNode(names=["Custom Save Image"], category=CATEGORIES.UTILS)
class CustomSaveImage(SaveImage):

    priority_to = [
        "To Original ExtraPngInfo",
        "To Existing ExtraPngInfo",
    ]

    def __init__(self):
        super().__init__()

        pass

    @classmethod
    def INPUT_TYPES(cls):
        original_types = super().INPUT_TYPES()
        original_types["optional"] = {
            "super_params": ("SUPER_PARAMS", {"forceInput": True}),
        }
        original_types["required"].update({"priority_to": (cls.priority_to,)})
        return original_types

    FUNCTION = "run"

    def run(self, **kwargs):
        images = kwargs.get("images")
        filename_prefix: str = kwargs.get("filename_prefix", "ComfyUI")
        prompt = kwargs.get("prompt")
        extra_pnginfo = kwargs.get("extra_pnginfo", {})
        super_params: GetShitReturn | None = kwargs.get("super_params", None)
        priority_to = kwargs.get("priority_to", self.priority_to[0])
        print("Running Custom Save Image node")
        print("Image path:", filename_prefix)

        if super_params is None:
            logger.info("No super params provided")
            return super().save_images(
                images=images,
                filename_prefix=filename_prefix,
                prompt=prompt,
                extra_pnginfo=extra_pnginfo,
            )

        if priority_to == self.priority_to[0]:  # "To Original ExtraPngInfo"
            logger.info("Adding super params to original extra_pnginfo")
            for key, value in super_params.to_dict().items():
                if key not in extra_pnginfo:
                    extra_pnginfo[key] = value

        if priority_to == self.priority_to[1]:  # "To Existing ExtraPngInfo"
            logger.info("Adding super params to existing extra_pnginfo")
            for key, value in super_params.to_dict().items():
                extra_pnginfo[key] = value

        # Save the image with the provided metadata
        return self.save_images2(
            images=images,
            filename_prefix=filename_prefix,
            prompt=prompt,
            extra_pnginfo=extra_pnginfo,
        )

    # copied from SaveImage.save_images() and modified to include extra_pnginfo
    def save_images2(
        self, images, filename_prefix="ComfyUI", prompt=None, extra_pnginfo=None
    ):
        filename_prefix += self.prefix_append
        full_output_folder, filename, counter, subfolder, filename_prefix = (
            folder_paths.get_save_image_path(
                filename_prefix, self.output_dir, images[0].shape[1], images[0].shape[0]
            )
        )
        results = list()
        for batch_number, image in enumerate(images):
            i = 255.0 * image.cpu().numpy()
            img = Image.fromarray(np.clip(i, 0, 255).astype(np.uint8))
            metadata = None
            if not args.disable_metadata:
                metadata = PngImagePlugin.PngInfo()
                if prompt is not None:
                    metadata.add_text("prompt", json.dumps(prompt))
                if extra_pnginfo is not None:
                    for x in extra_pnginfo:
                        if isinstance(extra_pnginfo[x], (dict, list)):
                            metadata.add_text(x, json.dumps(extra_pnginfo[x]))
                        else:
                            metadata.add_text(x, extra_pnginfo[x])

            filename_with_batch_num = filename.replace("%batch_num%", str(batch_number))
            file = f"{filename_with_batch_num}_{counter:05}_.png"
            img.save(
                os.path.join(full_output_folder, file),
                pnginfo=metadata,
                compress_level=self.compress_level,
            )
            results.append(
                {"filename": file, "subfolder": subfolder, "type": self.type}
            )
            counter += 1

        return {"ui": {"images": results}, "result": (images,)}

    pass
