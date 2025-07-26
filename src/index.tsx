/// <reference path="../types/global.d.ts" />
import { ComfyApp, ComfyNodeDef } from "@comfyorg/comfyui-frontend-types";
import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";
import { LGraphNode } from "@comfyorg/litegraph";
// import { renderSidebar, SideBar } from "components/sidebar.js";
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
type WildcardConfig = {
  wildcard: string;
  mode: "Fixed" | "increment" | "decrement" | "random";
  position: "prefix" | "suffix";
};

type WidgetOptions = {
  wildcards: string[];
  onChange?: (config: WildcardConfig) => void;
};

export function createSingleWildcardWidget({
  wildcards,
  onChange,
}: WidgetOptions): HTMLDivElement {
  const container = document.createElement("div");
  container.style.display = "flex";
  container.style.gap = "6px";
  container.style.padding = "4px";

  const state: WildcardConfig = {
    wildcard: wildcards[0] || "",
    mode: "Fixed",
    position: "suffix",
  };

  const emitChange = () => {
    onChange?.({ ...state });
  };

  // Mode Selector
  const modeSelect = document.createElement("select");
  const modes: WildcardConfig["mode"][] = [
    "Fixed",
    "increment",
    "decrement",
    "random",
  ];
  for (const mode of modes) {
    const opt = document.createElement("option");
    opt.value = mode;
    opt.textContent = mode.charAt(0).toUpperCase() + mode.slice(1);
    modeSelect.appendChild(opt);
  }
  modeSelect.onchange = (e: Event) => {
    const value = (e.target as HTMLSelectElement)
      .value as WildcardConfig["mode"];
    state.mode = value;
    emitChange();
  };

  // Wildcard Selector
  const wildcardSelect = document.createElement("select");
  wildcardSelect.style.width = "100%";
  for (const wildcard of wildcards) {
    const opt = document.createElement("option");
    opt.value = wildcard;
    opt.textContent = wildcard;
    wildcardSelect.appendChild(opt);
  }
  wildcardSelect.onchange = (e: Event) => {
    const value = (e.target as HTMLSelectElement).value;
    state.wildcard = value;
    emitChange();
  };

  // Position Selector
  const positionSelect = document.createElement("select");
  const positions: WildcardConfig["position"][] = ["prefix", "suffix"];
  for (const pos of positions) {
    const opt = document.createElement("option");
    opt.value = pos;
    opt.textContent = pos.charAt(0).toUpperCase() + pos.slice(1);
    positionSelect.appendChild(opt);
  }
  positionSelect.onchange = (e: Event) => {
    const value = (e.target as HTMLSelectElement)
      .value as WildcardConfig["position"];
    state.position = value;
    emitChange();
  };

  container.appendChild(modeSelect);
  container.appendChild(wildcardSelect);
  container.appendChild(positionSelect);

  return container;
}
// app.extensionManager.registerSidebarTab({
//   id: "reactSidebar",
//   icon: "mdi mdi-react",
//   title: "React Tab",
//   type: "custom",
//   render: (el) => {
//     const container = document.createElement("div");
//     container.id = "react-sidebar-container";
//     el.appendChild(container);

//     renderSidebar(container);
//   },
// });
const myNodes: MyCustomNode[] = [
  {
    name: "SimpleTextProcessor",
    beforeRegisterNodeDef: async (nodeType, nodeData, app) => {
      // Custom logic to modify the node definition
      nodeData.name = "SimpleTextProcessor";
      nodeData.description = "A simple text processing node";

      const onNodeCreated = nodeType.prototype.onNodeCreated;
      nodeType.prototype.onNodeCreated = async function () {
        if (onNodeCreated) {
          onNodeCreated.call(this);
        }

        // // ts ignore
        // // @ts-ignore
        // this.addDOMWidget(
        //   "text",
        //   "Input Field",
        //   "Input Field",
        //   (value: string) => {
        //     // Handle the input field value
        //     console.log("Input field value:", value);
        //   }
        // );
        // Add custom styling

        this.color = "#4a90e2";
        this.bgcolor = "#2c3e50";
        const btnCB = async () => {
          const response = await api.fetchApi(`/stupid/v2`);
          const responseText = await response.text();
        };
        this.addWidget("button", "Add Field", "", btnCB);
      };
    },
    onNodeCreated: (node, app) => {
      console.log("stupid node", node);
      console.log("SimpleTextProcessor node created");
    },
    loadedGraphNode: async (node, app) => {
      window.stupidNode = node; // For debugging purposes
      const response = await api.fetchApi(`/stupid/get_paths3`);
      const responseText: { paths: string[] } = await response.json();
      console.log("Response from /stupid/v2:", responseText);
      responseText["paths"].forEach((path) => {
        // @ts-ignore
        node.addDOMWidget(
          path,
          "Path Widget",
          createSingleWildcardWidget({
            wildcards: responseText.paths,
            onChange: (newWildcards) => {
              // Handle the change event
              console.log("New wildcards:", newWildcards);
            },
          })
        );
      });
      console.log("stupid node loaded from graph", node);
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
