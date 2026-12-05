"""
Custom logger for the Stupid Extension
"""


class Logger:
    """Logger with [stupid EXT] prefix and colored output"""

    PREFIX = "[stupid EXT]"

    # ANSI color codes
    RED = "\033[91m"
    YELLOW = "\033[93m"
    CYAN = "\033[96m"
    RESET = "\033[0m"

    @staticmethod
    def log(*args, **kwargs):
        """Print with the stupid EXT prefix"""
        print(f"{Logger.PREFIX}", *args, **kwargs)

    @staticmethod
    def info(*args, **kwargs):
        """Alias for log"""
        Logger.log(*args, **kwargs)

    @staticmethod
    def error(*args, **kwargs):
        """Print error with the stupid EXT prefix in red"""
        print(f"{Logger.RED}{Logger.PREFIX} ERROR:{Logger.RESET}", *args, **kwargs)

    @staticmethod
    def warning(*args, **kwargs):
        """Print warning with the stupid EXT prefix in yellow"""
        print(f"{Logger.YELLOW}{Logger.PREFIX} WARNING:{Logger.RESET}", *args, **kwargs)

    @staticmethod
    def debug(*args, **kwargs):
        """Print debug with the stupid EXT prefix in cyan"""
        print(f"{Logger.CYAN}{Logger.PREFIX} DEBUG:{Logger.RESET}", *args, **kwargs)


# Convenience instance
logger = Logger()
