import os
from ..utils.node_registry import ComfyNode
from ..utils.constants import CATEGORIES


@ComfyNode(names=["Read Text File"], category=CATEGORIES.TEXT)
class ReadTextFile:
    """
    A node that reads text content from a file
    """

    FUNCTION = "read_file"
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("text_content",)

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "file_path": ("STRING", {"default": "", "multiline": False}),
            },
            "optional": {
                "encoding": (
                    ["utf-8", "ascii", "latin-1", "cp1252"],
                    {"default": "utf-8"},
                ),
                "strip_whitespace": ("BOOLEAN", {"default": True}),
                "fallback_text": (
                    "STRING",
                    {
                        "default": "File not found or could not be read",
                        "multiline": True,
                    },
                ),
            },
        }

    def read_file(
        self,
        file_path,
        encoding="utf-8",
        strip_whitespace=True,
        fallback_text="File not found or could not be read",
    ):
        """Read text content from the specified file"""

        try:
            # Check if file path is empty
            if not file_path or not file_path.strip():
                return (fallback_text,)

            # Check if file exists
            if not os.path.exists(file_path):
                return (fallback_text,)

            # Check if it's actually a file (not a directory)
            if not os.path.isfile(file_path):
                return (f"Error: {file_path} is not a file",)

            # Read the file content
            with open(file_path, "r", encoding=encoding) as file:
                content = file.read()

            # Strip whitespace if requested
            if strip_whitespace:
                content = content.strip()

            return (content,)

        except UnicodeDecodeError as e:
            return (
                f"Error: Could not decode file with {encoding} encoding. Try a different encoding.",
            )
        except PermissionError:
            return (f"Error: Permission denied when trying to read {file_path}",)
        except Exception as e:
            return (f"Error reading file: {str(e)}",)
