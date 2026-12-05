import csv
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.logger import logger

data = []

with open("lora.csv", "r", newline="", encoding="utf-8") as f:
    reader = csv.reader(f)
    try:
        header = next(reader)  # skip header
    except StopIteration:
        header = []

    for fields in reader:
        # Ensure exactly 7 fields: pad with empty strings or truncate extra fields
        if len(fields) < 7:
            fields = fields + [""] * (7 - len(fields))
        else:
            fields = fields[:7]

        character, copyright, trigger, core_tags, count, solo_count, url = fields

        # robust int parsing (handles empty, floats, commas, etc.)
        def to_int(s):
            if s is None:
                return 0
            s = s.strip()
            if s == "":
                return 0
            # remove common thousands separators
            s = s.replace(",", "")
            try:
                return int(float(s))
            except Exception:
                return 0

        data.append(
            {
                "character": character,
                "copyright": copyright,
                "trigger": trigger,
                "core_tags": core_tags,
                "count": to_int(count),
                "solo_count": to_int(solo_count),
                "url": url,
            }
        )

# remove items solo_count less than 10

# diagnostics
logger.log(f"Header columns: {header}")
logger.log(f"Total parsed rows (excluding header): {len(data)}")
if len(data) > 0:
    logger.log("Sample parsed row 0:")
    import json

    logger.log(json.dumps(data[0], ensure_ascii=False, indent=2))

# remove items solo_count less than 10
filtered = [item for item in data if item["solo_count"] >= 10]
logger.log(f"After solo_count>=10: {len(filtered)}")

# check if trigger contains "small breasts"
filtered2 = [
    item for item in filtered if "small breasts" in (item["core_tags"] or "").lower()
]
logger.log(f"After trigger filter ('small breasts'): {len(filtered2)}")

# sort by count
filtered2 = sorted(filtered2, key=lambda x: x["copyright"], reverse=True)


with open("fuck.txt", "w") as f:
    for item in filtered2:
        f.write(
            f"{item['character']},{item['copyright']},{item['trigger']},{item['core_tags']},{item['count']},{item['solo_count']},{item['url']}\n"
        )
