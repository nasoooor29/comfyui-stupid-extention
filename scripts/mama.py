import csv
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.logger import logger

csv_content = []
# Load the CSV content from the file
try:
    with open(
        r"G:\h\ai\comfy\custom_nodes\comfyui-stupid-extention\lora_sorted.csv",
        "r",
        encoding="utf-8",
    ) as file:
        csv_content = file.readlines()
except FileNotFoundError:
    logger.error(
        "CSV file not found. Please ensure 'lora.csv' exists in the current directory."
    )
    exit(1)
except Exception as e:
    logger.error(f"An error occurred while reading the CSV file: {e}")
    exit(1)

prompt = "yue \(arifureta\), "
tags = prompt.strip().strip(",")


def parseCSVRow(row):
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
            "solo_count": int(parts[5].strip()) if parts[5].strip().isdigit() else 0,
            "url": parts[6].strip(),
        }


def findCharaFromCSVBinarySearch(character: str):
    target_char = character[0].lower() if character else ""
    if not target_char:
        return None
    low = 0
    high = len(csv_content) - 1

    while low <= high:
        mid = (low + high) // 2
        row = csv_content[mid].strip()

        row_char = row.split(",")[0].strip() if row else ""
        logger.debug(f"f: {row_char}")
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
            return parseCSVRow(row)
        elif row_char.lower() < character.lower():
            low = mid + 1
        else:
            high = mid - 1

    return None


ll = findCharaFromCSVBinarySearch(prompt.replace(" ", "_").replace("\\", "").lower())
logger.log(ll)
