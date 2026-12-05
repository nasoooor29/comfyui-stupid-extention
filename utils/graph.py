import json
import pickle
import urllib.parse
import urllib.request
from functools import lru_cache
from pathlib import Path


class DanbooruPromptCleaner:
    BASE = "https://danbooru.donmai.us"

    def __init__(self, cache_path: str = "cache/danbooru_graph.pkl"):
        self.cache_path = Path(cache_path)
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)

        self.implications: dict[str, set[str]] = {}
        self.aliases: dict[str, str] = {}

        self._load_or_build()

    def _fetch_pages(self, endpoint: str):
        page = 1

        while True:
            params = urllib.parse.urlencode(
                {
                    "limit": 1000,
                    "page": page,
                    "search[status]": "active",
                }
            )

            url = f"{self.BASE}/{endpoint}.json?{params}"

            print(f"Fetching {endpoint} page {page}...")

            req = urllib.request.Request(
                url,
                headers={"User-Agent": "danbooru-prompt-cleaner/1.0"},
            )

            with urllib.request.urlopen(req) as response:
                data = json.load(response)

            if not data:
                break

            yield from data

            if len(data) < 1000:
                break

            page += 1

    def _build(self):
        print("Downloading Danbooru implications...")

        for item in self._fetch_pages("tag_implications"):
            antecedent = item["antecedent_name"]
            consequent = item["consequent_name"]

            self.implications.setdefault(
                antecedent,
                set(),
            ).add(consequent)

        print("Downloading Danbooru aliases...")

        for item in self._fetch_pages("tag_aliases"):
            self.aliases[item["antecedent_name"]] = item["consequent_name"]

        with self.cache_path.open("wb") as f:
            pickle.dump(
                {
                    "implications": self.implications,
                    "aliases": self.aliases,
                },
                f,
            )

        print(f"Saved cache to {self.cache_path}")

    def _load_or_build(self):
        if not self.cache_path.exists():
            self._build()
            return

        print("Loading cached Danbooru graph...")

        with self.cache_path.open("rb") as f:
            data = pickle.load(f)

        self.implications = data["implications"]
        self.aliases = data["aliases"]

    @staticmethod
    def _normalize(tag: str) -> str:
        return tag.strip().lower().replace(" ", "_")

    @staticmethod
    def _display(tag: str) -> str:
        return tag.replace("_", " ")

    def _resolve_alias(self, tag: str) -> str:
        seen = set()

        while tag in self.aliases and tag not in seen:
            seen.add(tag)
            tag = self.aliases[tag]

        return tag

    @lru_cache(maxsize=None)
    def _transitive_implications(self, tag: str) -> frozenset[str]:
        result = set()
        stack = list(self.implications.get(tag, ()))

        while stack:
            current = stack.pop()

            if current in result:
                continue

            result.add(current)
            stack.extend(self.implications.get(current, ()))

        return frozenset(result)

    def clean(self, prompt: str) -> str:
        tags = [self._normalize(tag) for tag in prompt.split(",") if tag.strip()]

        tags = [self._resolve_alias(tag) for tag in tags]

        tags = list(dict.fromkeys(tags))

        present = set(tags)
        remove = set()

        for tag in tags:
            remove.update(self._transitive_implications(tag) & present)

        cleaned = [tag for tag in tags if tag not in remove]

        return ", ".join(self._display(tag) for tag in cleaned)
