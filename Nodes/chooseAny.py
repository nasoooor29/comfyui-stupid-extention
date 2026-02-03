import torch
from ..logger import logger


class AnyType(str):
    """A special type that can be connected to any other types. Credit to pythongosssss"""

    def __ne__(self, __value: object) -> bool:
        return False


any_type = AnyType("*")


class ChooseAny:
    NAME = "Choose Any"

    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(s):
        return {
            # "required": {
            #     "loras": ("STRING", {"forceInput": True}),
            #     # "keyword_on_lora": ("STRING", {"default": "chara", "multiline": False}),
            #     # "default_value": ("STRING", {"default": "random/Comfyui", "multiline": False}),
            # },
            "optional": {
                "val_1": (any_type,),
                "val_2": (any_type,),
                "val_3": (any_type,),
                "val_4": (any_type,),
                "val_5": (any_type,),
                "val_6": (any_type,),
                "val_7": (any_type,),
                "val_8": (any_type,),
                "val_9": (any_type,),
            },
        }

    RETURN_TYPES = (any_type,)
    RETURN_NAMES = ("The Non None",)

    FUNCTION = "run"

    # OUTPUT_NODE = False

    CATEGORY = f"MyCustomNodes/{NAME}"

    def pre_process_tensor_values(self, vals):
        # if any value is tensor, check it if sum 0 then convert to None
        for i in range(len(vals)):
            v = vals[i]
            if isinstance(v, torch.Tensor):
                if torch.sum(v) == 0:
                    vals[i] = None
        return vals

    def run(
        self,
        val_1=None,
        val_2=None,
        val_3=None,
        val_4=None,
        val_5=None,
        val_6=None,
        val_7=None,
        val_8=None,
        val_9=None,
    ):
        vals = [val_1, val_2, val_3, val_4, val_5, val_6, val_7, val_8, val_9]
        vals = self.pre_process_tensor_values(vals)
        logger.log(
            "ChooseAny input values:", [v is not None for v in vals]
        )  # the value with not none shows as true
        # if all none raise error
        if all(v is None for v in vals):
            raise ValueError("At least one value must be provided")
        # if more than one not none raise error
        if sum(v is not None for v in vals) > 1:
            raise ValueError("Only one value can be provided")
        for v in vals:
            if v is not None:
                return (v,)
