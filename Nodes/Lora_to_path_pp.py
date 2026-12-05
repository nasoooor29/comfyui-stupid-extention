import hashlib
import csv
import os
from ..utils.logger import logger
from ..utils.node_registry import ComfyNode
from ..utils.constants import CATEGORIES


@ComfyNode(names=["Lora To Path PP", "LoraToPathPP"], category=CATEGORIES.LORAS)
class LoraToPathPP:
    csv_content = []

    def __init__(self):
        # Load the CSV content from the file
        try:
            # Get the directory of the current file and navigate to the data directory
            current_dir = os.path.dirname(os.path.abspath(__file__))
            parent_dir = os.path.dirname(current_dir)
            csv_file_path = os.path.join(parent_dir, "data", "lora_sorted.csv")

            with open(csv_file_path, "r", encoding="utf-8") as file:
                self.csv_content = file.readlines()
        except FileNotFoundError:
            logger.error(
                "CSV file not found. Please ensure 'lora_sorted.csv' exists in the data directory."
            )
            self.csv_content = []
        except Exception as e:
            logger.error(f"An error occurred while reading the CSV file: {e}")
            self.csv_content = []

    def parseCSVRow(self, row):
        # be careful of the format and the comma escape
        # character,copyright,trigger,core_tags,count,solo_count,url
        csv_reader = csv.reader([row])
        for parts in csv_reader:
            if len(parts) < 7:
                return None
            return {
                "character": parts[0].strip(),
                "copyright": parts[1].strip(),
                "trigger": parts[2].strip(),
                "core_tags": parts[3].strip(),
                "count": int(parts[4].strip()) if parts[4].strip().isdigit() else 0,
                "solo_count": (
                    int(parts[5].strip()) if parts[5].strip().isdigit() else 0
                ),
                "url": parts[6].strip(),
            }

    def findCharaFromCSVBinarySearch(self, character: str):
        target_char = character[0].lower() if character else ""
        if not target_char:
            return None
        low = 0
        high = len(self.csv_content) - 1

        while low <= high:
            mid = (low + high) // 2
            row = self.csv_content[mid].strip()

            row_char = row.split(",")[0].strip() if row else ""
            # print(f"f: {row_char}")
            # if row_char first chara is " or " ", skip it
            # print(f"{character}|{row_char}")
            if not row_char or row_char[0].lower() != target_char:
                # Skip rows where the first character doesn't match
                if row_char and row_char[0].lower() < target_char:
                    low = mid + 1
                else:
                    high = mid - 1
                continue

            # First character matches, do full comparison
            if row_char.lower() == character.lower():
                return self.parseCSVRow(row)
            elif row_char.lower() < character.lower():
                low = mid + 1
            else:
                high = mid - 1

        return None

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "isHashMode": ("BOOLEAN", {"default": False}),
                "prompt": ("STRING", {"forceInput": True}),
                "promptFilled": ("STRING", {"forceInput": True}),
                "hash_prefix": ("STRING", {"default": "", "multiline": False}),
                "hash_suffix": ("STRING", {"default": "", "multiline": False}),
                "normal_prefix": ("STRING", {"default": "", "multiline": False}),
                "normal_suffix": ("STRING", {"default": "", "multiline": False}),
                "csv_prefix": ("STRING", {"default": "", "multiline": False}),
                "csv_suffix": ("STRING", {"default": "", "multiline": False}),
                "keywords_on_lora": (
                    "STRING",
                    {"default": "chara,style,concept", "multiline": False},
                ),
                "defaultPath": (
                    "STRING",
                    {"default": "random/Comfyui", "multiline": False},
                ),
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("save path",)

    FUNCTION = "test"

    CATEGORY = "MyCustomNodes"

    def specialPathKeywords(self, prefix_or_suffix: str):
        if not prefix_or_suffix:
            return ""

        # if it contain %date% put the date
        if "%date%" in prefix_or_suffix:
            from datetime import datetime

            date_str = datetime.now().strftime("%Y-%m-%d")
            prefix_or_suffix = prefix_or_suffix.replace("%date%", date_str)
            return prefix_or_suffix
        # if it contain %time% put the time
        if "%time%" in prefix_or_suffix:
            from datetime import datetime

            time_str = datetime.now().strftime("%H-%M-%S")
            prefix_or_suffix = prefix_or_suffix.replace("%time%", time_str)
            return prefix_or_suffix
        # if it contain %unix% put the unix time
        if "%unix%" in prefix_or_suffix:
            import time

            unix_time = int(time.time())
            prefix_or_suffix = prefix_or_suffix.replace("%unix%", str(unix_time))
            return prefix_or_suffix

        return prefix_or_suffix

    def cleanPath(self, path: str):
        # Remove any invalid characters for file paths using regex
        import re

        # This regex matches any character that is not a letter, digit, underscore, hyphen, or space
        path = re.sub(r'[<>:"|?*]', "", path)
        path = path.replace(" ", "_")
        return path

    def test(
        self,
        prompt: str,
        promptFilled: str,
        hash_prefix: str,
        hash_suffix: str,
        normal_prefix: str,
        normal_suffix: str,
        csv_prefix: str,
        csv_suffix: str,
        keywords_on_lora: str,
        isHashMode: bool,
        defaultPath: str,
    ):
        # Process the special keywords in the prefixes and suffixes
        hash_prefix = self.specialPathKeywords(hash_prefix)
        hash_suffix = self.specialPathKeywords(hash_suffix)
        normal_prefix = self.specialPathKeywords(normal_prefix)
        normal_suffix = self.specialPathKeywords(normal_suffix)
        csv_prefix = self.specialPathKeywords(csv_prefix)
        csv_suffix = self.specialPathKeywords(csv_suffix)
        defaultPath = self.specialPathKeywords(defaultPath)

        if isHashMode:
            try:
                h: str = hashlib.sha256(prompt.encode("utf-8"))
                return (self.cleanPath(f"{hash_prefix}{h.hexdigest()}{hash_suffix}"),)
            except Exception as e:
                logger.error(e)
                return (self.cleanPath(defaultPath),)

        tags = promptFilled.split(",")
        for tag in tags:
            tag = tag.strip()
            if not tag:
                continue
            chara = self.findCharaFromCSVBinarySearch(
                tag.replace(" ", "_").replace("\\", "").lower()
            )
            if chara:
                return (
                    self.cleanPath(f"{csv_prefix}{chara['character']}{csv_suffix}"),
                )
        try:
            for lora in promptFilled.split(">"):
                loraArr = lora.split(">")[0].split(":")
                if len(loraArr) > 2:
                    loraName = loraArr[1].rsplit(".", 1)[0]
                    keywords = keywords_on_lora.split(",")
                    for keyword in keywords:
                        if keyword.lower() in loraName.lower():
                            return (
                                self.cleanPath(
                                    f"{normal_prefix}{loraName}{normal_suffix}"
                                ),
                            )
        except Exception as e:
            logger.error(e)
            return (self.cleanPath(defaultPath),)
        # check if the prompt contains a character name

        return (self.cleanPath(defaultPath),)
