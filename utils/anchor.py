from dataclasses import dataclass, field
import hashlib
import json
from pathlib import Path
from functools import lru_cache
from PIL import Image, PngImagePlugin


def load_json(info: dict, key: str):
    value = info.get(key)
    if not value:
        return None
    if isinstance(value, str):
        return json.loads(value)
    return value


from collections.abc import Mapping, Sequence

HASH_CACHE_FILENAME = ".comfyanchor_hash_cache.json"


def _hash_cache_path(base_dir: Path) -> Path:
    return Path(base_dir) / HASH_CACHE_FILENAME


def _load_hash_cache(base_dir: Path) -> dict[str, dict[str, object]]:
    cache_path = _hash_cache_path(base_dir)
    if not cache_path.is_file():
        return {}

    try:
        with open(cache_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError):
        return {}

    if not isinstance(data, dict):
        return {}

    cache: dict[str, dict[str, object]] = {}
    for key, value in data.items():
        if isinstance(key, str) and isinstance(value, dict):
            cache[key] = value

    return cache


def _save_hash_cache(base_dir: Path, cache: dict[str, dict[str, object]]) -> None:
    cache_path = _hash_cache_path(base_dir)
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = cache_path.with_suffix(cache_path.suffix + ".tmp")

    with open(temp_path, "w", encoding="utf-8") as f:
        json.dump(cache, f, indent=2, sort_keys=True)

    temp_path.replace(cache_path)


def _read_cached_hash(
    file_path: Path, cache: dict[str, dict[str, object]]
) -> str | None:
    try:
        stat = file_path.stat()
    except OSError:
        return None

    cached = cache.get(str(file_path.resolve()))
    if not cached:
        return None

    if cached.get("size") != stat.st_size or cached.get("mtime_ns") != stat.st_mtime_ns:
        return None

    file_hash = cached.get("hash")
    return file_hash if isinstance(file_hash, str) else None


def _store_cached_hash(
    file_path: Path, file_hash: str, cache: dict[str, dict[str, object]]
) -> None:
    try:
        stat = file_path.stat()
    except OSError:
        return

    cache[str(file_path.resolve())] = {
        "hash": file_hash,
        "size": stat.st_size,
        "mtime_ns": stat.st_mtime_ns,
    }


def extract_node_info(node: dict, node_id=None) -> dict:
    return {
        "nodeId": node_id,
        "nodeType": node.get("type") or node.get("class_type"),
        "nodeTitle": (
            node.get("title")
            or node.get("_meta", {}).get("title")
            or node.get("properties", {}).get("Node name for S&R")
        ),
        "nodeWidgetValues": extract_widget_values(node),
    }


def extract_widget_values(node: dict) -> dict:
    widgets = {}

    # ComfyUI workflow format
    if isinstance(node.get("widgets_values"), list):
        widget_defs = node.get("widgets", [])

        for i, value in enumerate(node["widgets_values"]):
            name = None

            if i < len(widget_defs) and isinstance(widget_defs[i], dict):
                name = widget_defs[i].get("name")

            widgets[name or f"widget_{i}"] = value

    # ComfyUI API prompt format
    if isinstance(node.get("inputs"), dict):
        for key, value in node["inputs"].items():
            # skip links like ["12", 0]
            if isinstance(value, list) and len(value) == 2:
                continue

            widgets[key] = value

    return widgets


def search_dict_with_node_info(obj, query: str):
    results = []
    query_lower = query.lower()

    def nearest_node(path_stack):
        for item in reversed(path_stack):
            if isinstance(item, tuple) and item[0] == "node":
                return item[1]
        return None

    def walk(current, path, stack):
        node_info = None

        if isinstance(current, Mapping):
            # Detect node-like objects
            if "class_type" in current or "type" in current:
                node_info = extract_node_info(
                    current,  # type: ignore
                    node_id=current.get("id")
                    or current.get("node_id")
                    or current.get("nodeId"),
                )
                stack = stack + [("node", node_info)]

            for key, value in current.items():
                key_str = str(key)

                if query_lower in key_str.lower():
                    results.append(
                        {
                            "searchQuery": query,
                            "matched": key_str,
                            "path": ".".join(map(str, path + [key])),
                            "isKeyOrValue": "key",
                            "value": value,
                            "node": nearest_node(stack),
                        }
                    )

                walk(value, path + [key], stack)

        elif isinstance(current, Sequence) and not isinstance(current, (str, bytes)):
            for idx, item in enumerate(current):
                walk(item, path + [idx], stack)

        else:
            value_str = str(current)

            if query_lower in value_str.lower():
                results.append(
                    {
                        "searchQuery": query,
                        "matched": value_str,
                        "path": ".".join(map(str, path)),
                        "isKeyOrValue": "value",
                        "value": current,
                        "node": nearest_node(stack),
                    }
                )

    walk(obj, [], [])
    return results


def sort_params(params: list[str]) -> list[str]:
    order = {
        "Steps": 0,
        "Sampler": 1,
        "Schedule Type": 2,
        "CFG Scale": 3,
        "Seed": 4,
        "Size": 5,
        "Model Hash": 6,
        "Model": 7,
        "VAE Hash": 8,
        "VAE": 9,
        "Denoising Strength": 10,
        "Clip Skip": 11,
    }

    def key(item: str) -> tuple[int, str]:
        name = item.split(":", 1)[0].strip()
        return (order.get(name, 999), name)

    return sorted(params, key=key)


@lru_cache(maxsize=None)
def get_path_with_hash(base_dir: Path, model_name: str):
    """Find model file in base_dir and return tuple of (path, hash)."""
    base_dir = Path(base_dir)
    model_path = Path(model_name)
    hash_cache = _load_hash_cache(base_dir)

    direct_path = base_dir / model_path
    if direct_path.is_file():
        file_hash = _read_cached_hash(direct_path, hash_cache)
        if file_hash is None:
            print(f"Hash not cached for {direct_path}, calculating...")
            with open(direct_path, "rb") as f:
                file_hash = hashlib.sha256(f.read()).hexdigest()
            _store_cached_hash(direct_path, file_hash, hash_cache)
            _save_hash_cache(base_dir, hash_cache)
        return direct_path.absolute(), file_hash

    # Search for the model file recursively
    search_name = model_path.name if model_path.name else model_name
    relative_parts = model_path.parts

    for candidate_path in base_dir.rglob(search_name):
        if not candidate_path.is_file():
            continue

        if len(relative_parts) > 1:
            try:
                candidate_parts = candidate_path.relative_to(base_dir).parts
            except ValueError:
                continue

            if len(candidate_parts) < len(relative_parts):
                continue

            if tuple(candidate_parts[-len(relative_parts) :]) != relative_parts:
                continue

        file_hash = _read_cached_hash(candidate_path, hash_cache)
        if file_hash is None:
            print(f"Hash not cached for {candidate_path}, calculating...")
            with open(candidate_path, "rb") as f:
                file_hash = hashlib.sha256(f.read()).hexdigest()
            _store_cached_hash(candidate_path, file_hash, hash_cache)
            _save_hash_cache(base_dir, hash_cache)
        return candidate_path.absolute(), file_hash

    return None, None


# ==========[EXTRACTOR MODULE]==========
import re

LORA_TAG_RE = re.compile(r"<lora:([^:>]+)(?::[^>]*)?>", re.IGNORECASE)


def find_checkpoint_params(p, anchors):
    params: list[str] = []
    tensors = search_dict_with_node_info(p.workflow, anchors.checkpoint)
    # only things less than 255 chars
    possible_checkpoints = [
        i.get("value")
        for i in tensors
        if isinstance(i.get("value"), str) and len(i.get("value")) < 255
    ]
    paths_and_hashes = [
        get_path_with_hash(p.comfy_base_dir / "checkpoints", checkpoint)
        for checkpoint in possible_checkpoints
    ]
    paths_and_hashes = [
        (path, hash_) for path, hash_ in paths_and_hashes if path is not None
    ]
    if not paths_and_hashes:
        raise ValueError("No model checkpoints found in workflow")
    if len(paths_and_hashes) > 1:
        raise ValueError("Multiple model checkpoints found in workflow")

    model, model_hash = paths_and_hashes[0]
    params.append(f"Model: {model.name}")
    params.append(f"Model hash: {model_hash}")

    return params


def _extract_lora_candidates(data: object) -> list[str]:
    candidates: list[str] = []

    def walk(value: object):
        if isinstance(value, str):
            for match in LORA_TAG_RE.finditer(value):
                lora_name = match.group(1).strip().strip('"').strip("'")
                if lora_name:
                    candidates.append(lora_name)
            return

        if isinstance(value, dict):
            for nested in value.values():
                walk(nested)
            return

        if isinstance(value, (list, tuple)):
            for nested in value:
                walk(nested)

    walk(data)
    return candidates


def _count_lora_tags(data: object) -> int:
    count = 0

    def walk(value: object):
        nonlocal count

        if isinstance(value, str):
            count += len(LORA_TAG_RE.findall(value))
            return

        if isinstance(value, dict):
            for nested in value.values():
                walk(nested)
            return

        if isinstance(value, (list, tuple)):
            for nested in value:
                walk(nested)

    walk(data)
    return count


def find_lora_params(p, anchors):
    params: list[str] = []

    if anchors.lora_positive_only:
        prompt_candidates = _extract_lora_candidates(p.positive_prompt)
        workflow_candidates = []
    else:
        prompt_candidates = _extract_lora_candidates(p.prompt)
        workflow_candidates = [
            i.get("value")
            for i in search_dict_with_node_info(p.workflow, anchors.lora)
            if isinstance(i.get("value"), str) and len(i.get("value")) < 255
        ]

    candidates: list[str] = []
    for candidate in prompt_candidates + workflow_candidates:
        candidate = str(candidate).strip()
        if candidate and candidate not in candidates:
            candidates.append(candidate)

    paths_and_hashes = [
        get_path_with_hash(p.comfy_base_dir / "loras", candidate)
        for candidate in candidates
    ]
    paths_and_hashes = [
        (path, hash_) for path, hash_ in paths_and_hashes if path is not None
    ]

    if not paths_and_hashes:
        return params

    lora_root = p.comfy_base_dir / "loras"
    formatted_hashes: list[str] = []
    for path, model_hash in paths_and_hashes:
        try:
            display_name = path.relative_to(lora_root)
        except ValueError:
            display_name = path.name
        formatted_hashes.append(f"{display_name}: {model_hash}")

    params.append(f'Lora hashes: "{", ".join(formatted_hashes)}"')

    return params


def find_sampler_things(p, anchors):
    params: list[str] = []
    safetensors = search_dict_with_node_info(dict(p.workflow), anchors.sampler)
    node_ids = set()
    for item in safetensors:
        node = item.get("node")
        if node and node.get("nodeId") is not None:
            node_ids.add(node["nodeId"])

    # if multiple node ids raise
    if len(node_ids) > 1:
        raise ValueError("Multiple node IDs found for the specified sampler")

    if not node_ids:
        raise ValueError("No node ID found for the specified sampler")

    sampler_node = node_ids.pop()

    sampler_prompt_node = p.prompt.get(str(sampler_node))
    if not sampler_prompt_node:
        raise ValueError("No prompt found for the specified sampler node ID")
    for k, v in dict(sampler_prompt_node).get("inputs", {}).items():
        if (
            not isinstance(v, str)
            and not isinstance(v, int)
            and not isinstance(v, float)
            and not isinstance(v, bool)
        ):
            continue
        k = str(k).replace("_", " ").title()
        name_map = {
            "sampler": "Sampler",
            "steps": "Steps",
            "cfg": "CFG scale",
        }
        for map_key, map_value in name_map.items():
            if map_key in k.lower():
                k = map_value
                break
        params.append(f"{k}: {v}")

    return params


from collections.abc import Mapping, Sequence


def is_wildcard_prompt(value: str) -> bool:
    # ComfyUI wildcard / dynamic prompt style
    return "__" in value or "{" in value or "}" in value or "|" in value


def score_prompt(
    value: str,
    text_anchors: list[str],
    node_title_anchors: list[str] | None = None,
    node_type_anchors: list[str] | None = None,
    node_title: str | None = None,
    node_type: str | None = None,
    lora_count: int = 0,
    lora_count_threshold: int = 5,
) -> int:
    value_lower = value.lower()
    node_title_lower = node_title.lower() if node_title else ""
    node_type_lower = node_type.lower() if node_type else ""
    node_title_anchors = node_title_anchors or []
    node_type_anchors = node_type_anchors or []

    score = 0

    for anchor in text_anchors:
        anchor_lower = anchor.lower()
        if anchor_lower in value_lower:
            score += 10

    for anchor in node_title_anchors:
        anchor_lower = anchor.lower()
        if node_title_lower and anchor_lower in node_title_lower:
            score += 5

    for anchor in node_type_anchors:
        anchor_lower = anchor.lower()
        if node_type_lower and anchor_lower in node_type_lower:
            score += 5

    # More anchors = higher priority
    # Wildcard prompts are still allowed, but lower priority
    if is_wildcard_prompt(value):
        score -= 5

    # Nodes that are packed with too many Loras should sink to the bottom.
    if lora_count > lora_count_threshold:
        score -= 1000 + (lora_count - lora_count_threshold) * 100

    # Avoid tiny garbage strings
    if len(value.strip()) < 3:
        score -= 100

    return score


def find_prompt_text(
    data: object,
    text_anchors: list[str],
    node_title_anchors: list[str] | None = None,
    node_type_anchors: list[str] | None = None,
    lora_count_threshold: int = 5,
) -> str:
    candidates: list[tuple[int, int, str, dict | None]] = []

    def nearest_node(path_stack: list[object]):
        for item in reversed(path_stack):
            if isinstance(item, tuple) and item[0] == "node":
                return item[1]
        return None

    def walk(value: object, stack: list[object]):
        if isinstance(value, str):
            text = value.strip()
            if not text:
                return

            node = nearest_node(stack)
            node_title = None if not node else node.get("nodeTitle")
            node_type = None if not node else node.get("nodeType")
            lora_count = 0 if not node else int(node.get("loraCount") or 0)
            score = score_prompt(
                text,
                text_anchors,
                node_title_anchors=node_title_anchors,
                node_type_anchors=node_type_anchors,
                node_title=node_title,
                node_type=node_type,
                lora_count=lora_count,
                lora_count_threshold=lora_count_threshold,
            )
            if score > 0:
                anchor_hits = sum(
                    1
                    for anchor in text_anchors
                    + (node_title_anchors or [])
                    + (node_type_anchors or [])
                    if anchor.lower() in text.lower()
                    or (node_title and anchor.lower() in node_title.lower())
                    or (node_type and anchor.lower() in node_type.lower())
                )
                candidates.append((score, anchor_hits, text, node))
            return

        if isinstance(value, Mapping):
            node_info = None
            if "class_type" in value or "type" in value:
                lora_count = 0
                if isinstance(value.get("inputs"), Mapping):
                    lora_count = _count_lora_tags(value.get("inputs"))
                elif isinstance(value.get("widgets_values"), list):
                    lora_count = _count_lora_tags(value.get("widgets_values"))
                node_info = {
                    "nodeId": value.get("id")
                    or value.get("node_id")
                    or value.get("nodeId"),
                    "nodeType": value.get("type") or value.get("class_type"),
                    "nodeTitle": (
                        value.get("title")
                        or value.get("_meta", {}).get("title")
                        or value.get("properties", {}).get("Node name for S&R")
                    ),
                    "loraCount": lora_count,
                }
                stack = stack + [("node", node_info)]

            for v in value.values():
                walk(v, stack)
            return

        if isinstance(value, Sequence) and not isinstance(value, str | bytes):
            for v in value:
                walk(v, stack)

    walk(data, [])

    if not candidates:
        raise ValueError(f"No prompt found with anchors: {text_anchors}")

    candidates.sort(key=lambda x: (x[0], x[1], len(x[2])), reverse=True)
    # duplicate candidates with same text and node id should be de-duplicated, keeping the one with the highest score
    seen = set()
    unique_candidates = []
    for candidate in candidates:
        text = candidate[2]
        node_id = None if not candidate[3] else candidate[3].get("nodeId")
        key = (text, node_id)
        if key not in seen:
            seen.add(key)
            unique_candidates.append(candidate)

    for score, anchor_hits, text, node in unique_candidates:
        node_id = None if not node else node.get("nodeId")
        node_title = None if not node else node.get("nodeTitle")
        node_type = None if not node else node.get("nodeType")
        lora_count = None if not node else node.get("loraCount")
        text_one_line = text.replace("\n", " ")
        print(
            "\tCandidate: "
            f"len={len(text_one_line)}, "
            f"score={score}, "
            f"hits={anchor_hits}, "
            f"nodeId={node_id}, "
            f"nodeTitle={node_title}, "
            f"nodeType={node_type}, "
            f"loraCount={lora_count}, "
        )
    print(f"Total candidates found: {len(unique_candidates)}")
    return unique_candidates[0][2]


@dataclass
class Anchors:
    positive: list[str]
    negative: list[str]
    sampler: str
    node_title: list[str] = field(default_factory=list)
    node_type: list[str] = field(default_factory=list)
    checkpoint: str = ".safetensors"
    lora: str = ".safetensors"
    lora_count_threshold: int = 5
    lora_positive_only: bool = False


@dataclass
class GetShitParams:
    prompt: dict
    workflow: dict
    img: Image.Image
    comfy_base_dir: Path
    positive_prompt: str


# ===========[MAIN MODULE]==========


@dataclass
class GetShitReturn:
    img: Image.Image
    positive_prompt: str
    negative_prompt: str
    sampler_params: list[str]
    checkpoin_params: list[str]
    lora_params: list[str]

    def to_a1111_string(self) -> str:
        # loras = {"lora_name": "lora_hash", "lora_name2": "lora_hash2"}
        params = []
        params.extend(self.sampler_params)
        params.extend(self.checkpoin_params)
        params.extend(self.lora_params)
        params.extend(
            [
                f"Size: {self.img.width}x{self.img.height}",
                "Tools: ComfyUI",
            ]
        )
        params = sort_params(params)
        print(params)

        return (
            f"{self.positive_prompt}\n"
            f"Negative prompt: {self.negative_prompt}\n"
            f"{', '.join(params)}"
        )

    def to_dict(self) -> dict:
        return {
            "positive_prompt": self.positive_prompt,
            "negative_prompt": self.negative_prompt,
            "sampler_params": self.sampler_params,
            "checkpoin_params": self.checkpoin_params,
            "lora_params": self.lora_params,
            "Parameters": self.to_a1111_string(),
        }


def get_shit(p: GetShitParams, anchors: Anchors):
    # Placeholder implementation - replace with actual logic to extract A1111-compatible parameters
    positive = find_prompt_text(
        p.workflow,
        anchors.positive,
        anchors.node_title,
        anchors.node_type,
        anchors.lora_count_threshold,
    )
    negative = find_prompt_text(
        p.workflow,
        anchors.negative,
        anchors.node_title,
        anchors.node_type,
        anchors.lora_count_threshold,
    )

    sampler_params = find_sampler_things(p, anchors)
    checkpoint_params = find_checkpoint_params(p, anchors)
    lora_params = find_lora_params(p, anchors)

    return GetShitReturn(
        img=p.img,
        positive_prompt=positive,
        negative_prompt=negative,
        sampler_params=sampler_params,
        checkpoin_params=checkpoint_params,
        lora_params=lora_params,
    )
