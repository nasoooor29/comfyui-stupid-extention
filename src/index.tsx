/// <reference path="../types/global.d.ts" />
import { ComfyApp, ComfyNodeDef } from "@comfyorg/comfyui-frontend-types";
import { app } from "../../scripts/app.js";
import { LGraphNode } from "@comfyorg/litegraph";
// get the type defs of all the methods in ComfyApp
interface MyCustomNode {
  name: string;
  // description: string;
  // inputs: Record<string, any>;
  // outputs: Record<string, any>;
  beforeRegisterNodeDef?: (
    nodeType: typeof LGraphNode,
    nodeData: ComfyNodeDef,
    app: ComfyApp
  ) => Promise<void> | void;
  onNodeCreated?: (node: LGraphNode, app: ComfyApp) => void;
  loadedGraphNode?: (node: LGraphNode, app: ComfyApp) => Promise<void> | void;
}
const comfyNodes: Record<string, ComfyNodeDef> = {
  fuck: {
    name: "fuck",
    description: "A node that does nothing",
    category: "Custom",
    display_name: "Fuck Node",
    output_node: false,
    python_module: "custom_nodes.comfyui-stupid-extention",
    input: {
      required: {
        fuck: ["STRING", {}],
      },
    },
  },
};

const myNodes: MyCustomNode[] = [
  {
    name: "SimpleTextProcessor",
    beforeRegisterNodeDef: async (nodeType, nodeData, app) => {
      // Custom logic to modify the node definition
      nodeData.name = "SimpleTextProcessor";
      nodeData.description = "A simple text processing node";

      const onNodeCreated = nodeType.prototype.onNodeCreated;
      nodeType.prototype.onNodeCreated = function () {
        if (onNodeCreated) {
          onNodeCreated.call(this);
        }

        // Add custom styling
        this.color = "#4a90e2";
        this.bgcolor = "#2c3e50";
        const btnCB = () => {
          this.addWidget("text", "New Field", "New Field", (value: string) => {
            // Handle the new field value
            console.log("New field value:", value);
          });
          this.removeWidgetByName("Add Field");
          this.addWidget("button", "Add Field", "", btnCB);

          console.log("Adding new field!");
          app.extensionManager.toast.add({
            severity: "success",
            summary: "Added Field",
            detail: "Field added successfully!",
            life: 2000,
          });
        };
        this.addWidget("button", "Add Field", "", btnCB);
      };
    },
    onNodeCreated: (node, app) => {
      console.log("SimpleTextProcessor node created");
    },
    loadedGraphNode: (node, app) => {
      console.log("SimpleTextProcessor node loaded from graph");
    },
  },
];

app.registerExtension({
  name: "comfyui-stupid-extension",

  async setup() {
    // Display a simple info toast
    app.extensionManager.toast.add({
      severity: "info",
      summary: "Information",
      detail: "Extension loaded with custom node behavior!",
      life: 3000,
    });

    console.log("comfyui-stupid-extension loaded");
  },

  async beforeRegisterNodeDef(nodeType, nodeData, app) {
    // Called before any node is registered
    for (const customNode of myNodes) {
      if (nodeData.name === customNode.name) {
        console.log("beforeRegisterNodeDef called for node:", nodeData);
        if (customNode.beforeRegisterNodeDef) {
          await customNode.beforeRegisterNodeDef(nodeType, nodeData, app);
        }
        return; // Stop processing further
      }
    }
  },

  async nodeCreated(node) {
    // Called when a node is created
    for (const customNode of myNodes) {
      if (node.type === customNode.name) {
        if (customNode.onNodeCreated) {
          customNode.onNodeCreated(node, app);
        }
      }
    }
  },

  loadedGraphNode(node, app) {
    // Called when a node is loaded from a saved graph
    for (const customNode of myNodes) {
      if (node.type === customNode.name) {
        if (customNode.loadedGraphNode) {
          customNode.loadedGraphNode(node, app);
        }
        return; // Stop processing further
      }
    }
  },
  addCustomNodeDefs(defs, app) {
    // Add custom node definitions
    for (const [name, def] of Object.entries(comfyNodes)) {
      defs[name] = def;
    }
  },
});
