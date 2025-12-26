

class SampleNode:
    NAME = "Sample Node"
    def __init__(self):
        pass
    
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "loras": ("STRING", {"forceInput": True}),
                # "keyword_on_lora": ("STRING", {"default": "chara", "multiline": False}),
                # "default_value": ("STRING", {"default": "random/Comfyui", "multiline": False}),
            },
        }
 
    RETURN_TYPES = ("STRING", )
    RETURN_NAMES = ("path", )
 
    FUNCTION = "run"
 
    #OUTPUT_NODE = False
 
    CATEGORY = f"MyCustomNodes/{NAME}"
 
    def run(self, loras):
        pass
