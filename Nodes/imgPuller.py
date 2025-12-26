import json
from pathlib import Path
import numpy as np
from sympy import im
import torch
from PIL import Image, ImageOps
import folder_paths
import os


class ImgDataPuller:
    NAME = "Img Data Puller"

    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(s):
        input_dir = folder_paths.get_input_directory()
        ImgDataPuller.files = sorted(
            [
                f
                for f in os.listdir(input_dir)
                if os.path.isfile(os.path.join(input_dir, f))
            ]
        )
        return {
            "required": {
                # "img": ("IMAGE", {"forceInput": True}),
                "img": (ImgDataPuller.files, {"image_upload": True}),
                "val1": ("STRING", {"default": ""}),
                "val2": ("STRING", {"default": ""}),
                "val3": ("STRING", {"default": ""}),
                "val4": ("STRING", {"default": ""}),
                "val5": ("STRING", {"default": ""}),
                "val6": ("STRING", {"default": ""}),
                "val7": ("STRING", {"default": ""}),
                "val8": ("STRING", {"default": ""}),
                "val9": ("STRING", {"default": ""}),
                # "loras": ("STRING", {"forceInput": True}),
                # "keyword_on_lora": ("STRING", {"default": "chara", "multiline": False}),
                # "default_value": ("STRING", {"default": "random/Comfyui", "multiline": False}),
            },
            # "hidden": {"prompt": "PROMPT", "extra_pnginfo": "EXTRA_PNGINFO"},
        }

    RETURN_TYPES = (
        "IMAGE",
        "ANY",
        "ANY",
        "ANY",
        "ANY",
        "ANY",
        "ANY",
        "ANY",
        "ANY",
    )
    RETURN_NAMES = (
        "image",
        "val 1",
        "val 2",
        "val 3",
        "val 4",
        "val 5",
        "val 6",
        "val 7",
        "val 8",
        "val 9",
    )

    FUNCTION = "run"

    OUTPUT_NODE = True

    CATEGORY = f"MyCustomNodes/{NAME}"

    def get_img(self, image: str):
        if image in ImgDataPuller.files:
            image_path = folder_paths.get_annotated_filepath(image)
        elif image.startswith("pasted/"):
            image_path = folder_paths.get_annotated_filepath(image)
        else:
            image_path = image
        i = Image.open(image_path)
        i = ImageOps.exif_transpose(i)
        img = i.convert("RGB")
        img = np.array(img).astype(np.float32) / 255.0
        img = torch.from_numpy(img)[None,]
        if "A" in i.getbands():
            mask = np.array(i.getchannel("A")).astype(np.float32) / 255.0
            mask = 1.0 - torch.from_numpy(mask)
        else:
            mask = torch.zeros((64, 64), dtype=torch.float32, device="cpu")

        file_path = Path(image_path)
        return img, mask, file_path

    def process(self, prompt_data: dict, workflow_nodes: dict) -> dict:
        """Process nodes and create the two-level structure."""
        nodes_data = {}

        for node_id, node_info in prompt_data.items():
            # Extract node name
            node_name = node_info.get("_meta", {}).get(
                "title", node_info.get("class_type", "Unknown")
            )

            node_obj = {}

            # Add inputs as properties
            inputs = node_info.get("inputs", {})
            for input_name, input_value in inputs.items():
                node_obj[input_name] = input_value

            # Add prompt-level properties
            node_obj["$nodePromptProps"] = {
                "id": node_id,
                "class_type": node_info.get("class_type"),
                "title": node_name,
            }

            node_obj["$nodePrompt"] = node_info

            # Add workflow-level properties if available
            workflow_node = workflow_nodes.get(int(node_id))
            if workflow_node:
                node_obj["$nodeWorkflowProps"] = {
                    "type": workflow_node.get("type"),
                    "pos": workflow_node.get("pos"),
                    "size": workflow_node.get("size"),
                    "title": workflow_node.get("title"),
                }
                node_obj["$nodeWorkflow"] = workflow_node

            nodes_data[node_name] = node_obj

        return nodes_data

    def run(
        self,
        img: str,
        # vals from 1 to 9 are going to be json parsers
        # something like this ".Node Name.PropertyName"
        val1: str,
        val2: str,
        val3: str,
        val4: str,
        val5: str,
        val6: str,
        val7: str,
        val8: str,
        val9: str,
    ):
        image, mask, file_path = self.get_img(img)
        print(f"Loaded image from: {file_path}")
        print(f"Image tensor shape: {image.shape}")
        print(f"Mask tensor shape: {mask.shape}")
        pil_image = Image.open(file_path)
        print(f"PIL Image size: {pil_image.size}")
        print(f"PIL Image mode: {pil_image.mode}")
        print(f"PIL Image info: {len(pil_image.info.get('workflow', {}))}")
        print(f"PIL Image info: {len(pil_image.info.get('prompt', {}))}")
        prompt_str = pil_image.info.get("prompt", "")
        workflow_str = pil_image.info.get("workflow", "")
        prompt_json = json.loads(prompt_str) if prompt_str else {}
        workflow_json = json.loads(workflow_str) if workflow_str else {}
        something = self.process(prompt_json, workflow_json)
        print(f"Processed nodes: {len(something)}")
        print(something)
        return (
            image,
            img,
            img,
            img,
            img,
            img,
            img,
            img,
            img,
        )
