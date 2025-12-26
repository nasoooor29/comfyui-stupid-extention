from sympy import im


class ImgDataPuller:
    NAME = "Img Data Puller"

    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "img": ("IMAGE", {"forceInput": True}),
                # "loras": ("STRING", {"forceInput": True}),
                # "keyword_on_lora": ("STRING", {"default": "chara", "multiline": False}),
                # "default_value": ("STRING", {"default": "random/Comfyui", "multiline": False}),
            },
            # "hidden": {"prompt": "PROMPT", "extra_pnginfo": "EXTRA_PNGINFO"},
        }

    RETURN_TYPES = (
        "ANY",
        "ANY",
        "ANY",
        "ANY",
        "ANY",
        "ANY",
        "ANY",
        "ANY",
        "ANY",
    )
    RETURN_NAMES = (
        "val 1",
        "val 2",
        "val 3",
        "val 4",
        "val 5",
        "val 6",
        "val 7",
        "val 8",
        "val 9",
    )

    FUNCTION = "run"

    # OUTPUT_NODE = False

    CATEGORY = f"MyCustomNodes/{NAME}"

    def run(
        self,
        img,
        # prompt=None,
        # extra_pnginfo=None,
    ):
        print("ImgDataPuller node executed")
        print("Image:", img)
        # print("Prompt:", prompt)
        # print("Extra PNG Info:", extra_pnginfo)
        return (
            img,
            img,
            img,
            img,
            img,
            img,
            img,
            img,
            img,
        )
