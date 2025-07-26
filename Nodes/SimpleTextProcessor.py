class SimpleTextProcessor:
    """
    A simple text processing node that can manipulate text in various ways
    """
    
    NAME = "SimpleTextProcessor"
    CATEGORY = "stupid/text"
    FUNCTION = "process_text"
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("processed_text",)
    
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "text": ("STRING", {
                    "multiline": True,
                    "default": "Hello, ComfyUI!"
                }),
                "operation": (["uppercase", "lowercase", "reverse", "count_words"], {
                    "default": "uppercase"
                }),
            },
            "optional": {
                "prefix": ("STRING", {
                    "default": "",
                    "multiline": False
                }),
                "suffix": ("STRING", {
                    "default": "",
                    "multiline": False
                }),
            }
        }
    
    def process_text(self, text, operation, prefix="", suffix=""):
        """Process the input text based on the selected operation"""
        
        # Apply the selected operation
        if operation == "uppercase":
            processed = text.upper()
        elif operation == "lowercase":
            processed = text.lower()
        elif operation == "reverse":
            processed = text[::-1]
        elif operation == "count_words":
            word_count = len(text.split())
            processed = f"Word count: {word_count}"
        else:
            processed = text
        
        # Add prefix and suffix if provided
        result = f"{prefix}{processed}{suffix}"
        
        return (result,)
