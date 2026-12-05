from dataclasses import dataclass
import hashlib
import csv
import os
from ..utils.logger import logger
from ..utils.node_registry import ComfyNode
from ..utils.constants import CATEGORIES
import time


@dataclass
class CsvRow:
    character: str
    copyright: str
    trigger: str
    core_tags: str
    count: int
    solo_count: int
    url: str


@ComfyNode(names=["Lora To Path PPP", "LoraToPathPPP"], category=CATEGORIES.LORAS)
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
            return CsvRow(
                character=parts[0].strip(),
                copyright=parts[1].strip(),
                trigger=parts[2].strip(),
                core_tags=parts[3].strip(),
                count=int(parts[4].strip()) if parts[4].strip().isdigit() else 0,
                solo_count=int(parts[5].strip()) if parts[5].strip().isdigit() else 0,
                url=parts[6].strip(),
            )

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
                "before_fillprompt": ("STRING", {"forceInput": True}),
                "after_fill_prompt": ("STRING", {"forceInput": True}),
                "hash_path": ("STRING", {"default": "", "multiline": False}),
                "normal_path": ("STRING", {"default": "", "multiline": False}),
                "csv_path": ("STRING", {"default": "", "multiline": False}),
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

    def resolve_keywords(
        self, path: str, pre_prompt: str, after_prompt: str, tags: list = []
    ):
        """
        Docstring for resolve_keywords

        :param path: the original path
        :type path: str
        :param pre_prompt: Description
        :type pre_prompt: str
        :param tags: Description
        :type tags: list
        """
        if not path:
            return path

        # 4 modes
        # normal mode: just resolve the date time unix
        # hash mode: resolve the hash
        # csv mode: resolved by the csv keyword
        # lora mode: resolved by the lora keyword

        from datetime import datetime

        now = datetime.now()
        keywords = {
            "%date%": now.strftime("%Y-%m-%d"),
            "%time%": now.strftime("%H-%M-%S"),
            "%unix%": str(int(time.time())),
            "%hash%": (
                hashlib.sha256(pre_prompt.encode("utf-8")).hexdigest()
                if pre_prompt
                else str(int(time.time()))
            ),
        }
        for keyword, value in keywords.items():
            path = path.replace(keyword, value)

        # resolve the csv keywords
        for tag in tags:
            chara = self.findCharaFromCSVBinarySearch(
                tag.replace(" ", "_").replace("\\", "").lower()
            )
            if chara:
                path = path.replace("%chara%", chara.character)
                path = path.replace("%copyright%", chara.copyright)
                path = path.replace("%trigger%", chara.trigger)
                path = path.replace("%core_tags%", chara.core_tags)
                break  # Only replace with the first matching character

        # resolve the lora keywords
        for lora in after_prompt.split(">"):
            loraArr = lora.split(">")[0].split(":")
            if len(loraArr) > 2:
                loraName = loraArr[1].rsplit(".", 1)[0]
                path = path.replace("%lora%", loraName)
                break  # Only replace with the first matching lora

        return path

    def cleanPath(self, path: str):
        # Remove any invalid characters for file paths using regex
        import re

        # This regex matches any character that is not a letter, digit, underscore, hyphen, or space
        path = re.sub(r'[<>:"|?*]', "", path)
        path = path.replace(" ", "_")
        return path

    def test(
        self,
        *args,
        **kwargs,
    ):

        # Process the special keywords in the prefixes and suffixes
        isHashMode: bool = kwargs.get("isHashMode", False)
        before_fillprompt: str = kwargs.get("before_fillprompt", "")
        after_fill_prompt: str = kwargs.get("after_fill_prompt", "")
        hash_path: str = kwargs.get("hash_path", "")
        normal_path: str = kwargs.get("normal_path", "")
        csv_path: str = kwargs.get("csv_path", "")
        keywords_on_lora: str = kwargs.get("keywords_on_lora", "chara,style,concept")
        defaultPath: str = kwargs.get("defaultPath", "random/Comfyui")

        tags = [
            i.strip()
            for i in ",".join(after_fill_prompt.split("\n")).split(",")
            if i.strip()
        ]

        if isHashMode:
            try:
                hash_template = hash_path if hash_path else "%hash%"
                hash_result = self.resolve_keywords(
                    hash_template,
                    before_fillprompt,
                    after_fill_prompt,
                    tags,
                )
                return (self.cleanPath(hash_result),)
            except Exception as e:
                logger.error(e)
                fallback = self.resolve_keywords(
                    defaultPath, before_fillprompt, after_fill_prompt, tags
                )
                return (self.cleanPath(fallback),)

        for tag in tags:
            normalized_tag = tag.replace(" ", "_").replace("\\", "").lower()
            chara = self.findCharaFromCSVBinarySearch(normalized_tag)
            if not chara:
                continue

            try:
                csv_template = csv_path if csv_path else "random/chara/%chara%"
                csv_result = self.resolve_keywords(
                    csv_template,
                    before_fillprompt,
                    after_fill_prompt,
                    [tag],
                )
                return (self.cleanPath(csv_result),)
            except Exception as e:
                logger.error(e)
                fallback = self.resolve_keywords(
                    defaultPath, before_fillprompt, after_fill_prompt, tags
                )
                return (self.cleanPath(fallback),)

        try:
            for lora in after_fill_prompt.split(">"):
                loraArr = lora.split(">")[0].split(":")
                if len(loraArr) > 2:
                    loraName = loraArr[1].rsplit(".", 1)[0]
                    keywords = [
                        k.strip().lower()
                        for k in keywords_on_lora.split(",")
                        if k.strip()
                    ]
                    for keyword in keywords:
                        if keyword in loraName.lower():
                            normal_template = normal_path if normal_path else "%lora%"
                            normal_result = self.resolve_keywords(
                                normal_template,
                                before_fillprompt,
                                after_fill_prompt,
                                tags,
                            )
                            normal_result = normal_result.replace("%lora%", loraName)
                            return (self.cleanPath(normal_result),)
        except Exception as e:
            logger.error("using fallback because: " + str(e))
            fallback = self.resolve_keywords(
                defaultPath, before_fillprompt, after_fill_prompt, tags
            )
            return (self.cleanPath(fallback),)

        fallback = self.resolve_keywords(
            defaultPath, before_fillprompt, after_fill_prompt, tags
        )
        return (self.cleanPath(fallback),)
