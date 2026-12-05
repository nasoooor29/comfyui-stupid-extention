from ..utils.node_registry import ComfyNode
from ..utils.constants import CATEGORIES
from ..utils.graph import DanbooruPromptCleaner


@ComfyNode(names=["Prompt cleaner"], category=CATEGORIES.UTILS)
class AddMetadataNode:
    def __init__(self):
        self.prompt_cleaner = DanbooruPromptCleaner()
        pass

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True}),
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("cleaned_prompt",)

    FUNCTION = "run"

    # OUTPUT_NODE = False

    def run(self, prompt: str):
        cleaned_prompt = self.prompt_cleaner.clean(prompt)
        return (cleaned_prompt,)
