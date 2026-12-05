import os
import folder_paths
from ..utils.logger import logger
from ..utils.node_registry import ComfyNode
from ..utils.constants import CATEGORIES


@ComfyNode(names=["Get Characters"], category=CATEGORIES.LORAS)
class GetCharaClass:
    OUTPUT_NODE = True

    def __init__(self):
        pass

    # will return all loras like this [filename: lora_activation_word]
    # file would have something like this
    # <lora:filename:weight:weight> or <lora:filename:weight> then tag1,tag2,tag3
    # lora_activation_word is the tag1
    def get_all_loras():
        EXECLUDED_KEYWORDS = ["danny"]
        WILDCARD_PATH = os.path.join(
            folder_paths.get_user_directory(), "wildcards", "chara"
        )
        if not os.path.exists(WILDCARD_PATH):
            return {}
        lora_files = [
            os.path.join(root, file)
            for root, _, files in os.walk(WILDCARD_PATH)
            for file in files
        ]
        lora_files = [file for file in lora_files if "danny" not in file.lower()]
        lora_files = [i for i in lora_files if "all" in i]

        files: list[list[str]] = []
        for file in lora_files:
            with open(file, "r", encoding="utf-8") as f:
                files.append(f.readlines())

        character_map = {"None": ""}
        for file in files:
            for line in file:
                tags = line.split(",")
                tags = [s for s in tags if "<" not in s and ">" not in s]
                if tags:
                    for tag in tags:
                        tag = tag.strip()
                        if not tag:
                            continue
                        if tag not in character_map:
                            character_map[tag] = line.strip()
                            break

        return character_map

    @classmethod
    def INPUT_TYPES(self):
        self.loras = self.get_all_loras()
        logger.log(f"Found {len(self.loras)} loras")
        ch = list(self.loras.keys())
        return {
            "required": {
                "lora": ((ch),),
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("chara",)

    FUNCTION = "fn"

    # OUTPUT_NODE = False

    def fn(self, lora):
        """Return the character information for the selected lora"""
        if not lora or lora == "None":
            return ("",)
        if lora not in self.loras:
            logger.log(f"Character {lora} not found in loras")
            return ("",)
        return (self.loras[lora],)
        # if lora not in self.loras:
        #     print(f"Character {lora} not found in loras")
        #     return ("", )
        # return (self.loras[lora], )
