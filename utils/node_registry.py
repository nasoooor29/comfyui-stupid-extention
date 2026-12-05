"""
Node registration system with decorator for ComfyUI custom nodes
"""

import os
from .constants import DISPLAY_NAME_PREFIX
from .logger import logger


class NodeRegistry:
    """Central registry for all nodes"""

    def __init__(self):
        self._nodes = {}  # {name: node_class}
        self._display_names = {}  # {name: display_name}

    def register(self, node_class, names, display_name=None, category=None):
        """
        Register a node with one or more names

        Args:
            node_class: The node class to register
            names: List of names to register the node under (first is primary)
            display_name: Optional display name (defaults to first name)
            category: Optional category override
        """
        if not names or len(names) == 0:
            raise ValueError(f"Node {node_class.__name__} must have at least one name")

        primary_name = names[0]
        # Auto-prepend prefix if display_name provided, otherwise use primary_name with prefix
        if display_name:
            display = f"{DISPLAY_NAME_PREFIX}{display_name}"
        else:
            display = f"{DISPLAY_NAME_PREFIX}{primary_name}"

        # Check for name conflicts
        for name in names:
            if name in self._nodes:
                existing_class = self._nodes[name]
                raise ValueError(
                    f"Node name '{name}' is already registered by {existing_class.__name__}. "
                    f"Cannot register {node_class.__name__} with the same name."
                )

        # Register all names
        for name in names:
            self._nodes[name] = node_class
            self._display_names[name] = display

        # Set category if provided (always set, not just if hasattr)
        if category:
            node_class.CATEGORY = category

        logger.debug(
            f"Registered node: {node_class.__name__} as {names} with display '{display}' in category '{category}'"
        )

        return node_class

    def get_mappings(self):
        """Get NODE_CLASS_MAPPINGS and NODE_DISPLAY_NAME_MAPPINGS"""
        return self._nodes.copy(), self._display_names.copy()

    def generate_ts_names(self, location):
        """Generate TypeScript type definitions for registered nodes
        Args:
            location: File path to save the generated TypeScript definitions
        Example output:
        export const NODE_CLASS_MAPPINGS = {
            "NAME": {
                id: "NAME",
                category: "CATEGORY",
                displayName: "DISPLAY_NAME",
            }
        }
        """
        with open(location, "w") as f:
            f.write("export const NODE_CLASS_MAPPINGS = {\n")
            for name, node_class in self._nodes.items():
                display_name = self._display_names.get(name, name)
                # convert "hello world", "hello_world", "hello-world", "HelloWorld", "hellowWorld" to "helloWorld"
                camel_case_name = "".join(
                    word.capitalize() if i > 0 else word.lower()
                    for i, word in enumerate(
                        name.replace("-", " ").replace("_", " ").split()
                    )
                )
                category = getattr(node_class, "CATEGORY", "Uncategorized")
                f.write(f'    "{camel_case_name}": {{\n')
                f.write(f'        id: "{name}",\n')
                f.write(f'        category: "{category}",\n')
                f.write(f'        displayName: "{display_name}",\n')
                f.write(f"    }},\n")
            f.write("};\n")

    def clear(self):
        """Clear all registrations (useful for hot reload)"""
        self._nodes.clear()
        self._display_names.clear()


# Global registry instance
_registry = NodeRegistry()


def ComfyNode(names=None, display_name=None, category=None):
    """
    Decorator to register a ComfyUI node

    Args:
        names: String or list of strings for node names. If None, uses class NAME attribute or class name
        display_name: Optional display name for the node
        category: Optional category for the node

    Usage:
        @ComfyNode(names=["Lora To Path", "lora to path"], category="MyNodes/Loras")
        class LorasToPath:
            ...

        @ComfyNode()  # Uses class.NAME or class.__name__
        class MyNode:
            NAME = "My Node"
            ...
    """

    def decorator(cls):
        # Determine names
        node_names = names
        if node_names is None:
            # Try to use NAME attribute, fall back to class name
            node_names = getattr(cls, "NAME", cls.__name__)

        # Convert single name to list
        if isinstance(node_names, str):
            node_names = [node_names]

        # Register the node
        _registry.register(cls, node_names, display_name, category)

        return cls

    return decorator


def get_registry():
    """Get the global node registry instance"""
    return _registry
