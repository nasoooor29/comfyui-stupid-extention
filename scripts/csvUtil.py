import csv
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.logger import logger


def sortCSVfileBasedOnColNum(path: str):
    try:
        with open(path, "r", encoding="utf-8") as file:
            csv_content = file.readlines()
    except Exception as e:
        logger.error(f"An error occurred while reading the CSV file: {e}")
        exit(1)

    # Sort the CSV content based on the first column (character name)
    csv_content.sort(key=lambda x: x.split(",")[0].strip().lower())

    sorted_path = path.replace(".csv", "_sorted.csv")
    with open(sorted_path, "w", encoding="utf-8") as file:
        file.writelines(csv_content)


# character,copyright,trigger,core_tags,count,solo_count,url
def newCSVwithTriggerWordAndCoreTagsOnly(path: str):
    csv_content = []
    try:
        with open(path, "r", encoding="utf-8") as file:
            csv_content = file.readlines()
    except Exception as e:
        logger.error(f"An error occurred while reading the CSV file: {e}")
        exit(1)
    reader = csv.reader(csv_content)
    new_path = path.replace(".csv", "_trigger_core_tags.csv")
    with open(new_path, "w", encoding="utf-8") as file:
        for row in reader:
            if len(row) < 7:
                continue
            file.write(
                f"{row[2].strip()},{row[3].strip()}\n".replace(",", ", ").replace(
                    "  ", " "
                )
            )
            # new_row = [row[2].strip(), row[3].strip()]
            # new_csv_content.append(new_row)

    logger.log(f"New CSV file created at: {new_path}")


def getThesoloCounts(path: str):
    try:
        with open(path, "r", encoding="utf-8") as file:
            csv_content = file.readlines()
    except Exception as e:
        logger.error(f"An error occurred while reading the CSV file: {e}")
        exit(1)
    solo_counts = {0}
    reader = csv.reader(csv_content)
    for row in reader:
        if len(row) < 6:
            continue
        try:
            solo_counts.add(int(row[5]))
        except ValueError:
            logger.warning(f"Invalid solo count in row: {row}")
            continue
    logger.log(f"Unique solo counts found: {sorted(solo_counts)}")


def newCSVwithTriggerWordAndCoreTagsOnlyWithMinSoloCount(
    path: str, min_solo_count: int
):
    csv_content = []
    try:
        with open(path, "r", encoding="utf-8") as file:
            csv_content = file.readlines()
    except Exception as e:
        logger.error(f"An error occurred while reading the CSV file: {e}")
        exit(1)
    reader = csv.reader(csv_content)
    new_path = path.replace(".csv", f"_trigger_core_tags_min_{min_solo_count}.csv")
    with open(new_path, "w", encoding="utf-8") as file:
        for row in reader:
            try:
                if len(row) < 7 or int(row[5]) < min_solo_count:
                    continue
                file.write(f"{row[2].strip()}\n")
            except ValueError:
                continue

    logger.log(f"New CSV file created at: {new_path}")


# sortCSVfileBasedOnColNum(r"G:\h\ai\comfy\custom_nodes\comfyui-stupid-extention\lora.csv")
# newCSVwithTriggerWordAndCoreTagsOnly(r"G:\h\ai\comfy\custom_nodes\comfyui-stupid-extention\lora.csv")
# getThesoloCounts(r"G:\h\ai\comfy\custom_nodes\comfyui-stupid-extention\lora.csv")
newCSVwithTriggerWordAndCoreTagsOnlyWithMinSoloCount(
    r"G:\h\ai\comfy\custom_nodes\comfyui-stupid-extention\lora.csv", 10
)
