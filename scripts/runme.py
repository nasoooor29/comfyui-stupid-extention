import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.logger import logger

logger.log(
    "======================================[START]======================================"
)
logger.log(loras)
logger.log("--------------------------------")
logger.log(keyword_on_lora)
logger.log("--------------------------------")
logger.log(default_value)
logger.log("--------------------------------")
logger.log(
    "======================================[END]======================================"
)
