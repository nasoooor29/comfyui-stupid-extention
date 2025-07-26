import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";
const comfyNodes = {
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
export function createSingleWildcardWidget({ wildcards, onChange, onDelete, }) {
    const container = document.createElement("div");
    container.style.display = "flex";
    container.style.gap = "6px";
    // container.style.padding = "4px";
    const state = {
        wildcard: wildcards[0] || "",
        mode: "Fixed",
        position: "suffix",
    };
    const emitChange = () => {
        onChange?.({ ...state });
    };
    // Mode Selector
    const modeSelect = document.createElement("select");
    const modes = [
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
    modeSelect.onchange = (e) => {
        const value = e.target
            .value;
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
    wildcardSelect.onchange = (e) => {
        const value = e.target.value;
        state.wildcard = value;
        emitChange();
    };
    // Position Selector
    const positionSelect = document.createElement("select");
    const positions = ["prefix", "suffix"];
    for (const pos of positions) {
        const opt = document.createElement("option");
        opt.value = pos;
        opt.textContent = pos.charAt(0).toUpperCase() + pos.slice(1);
        positionSelect.appendChild(opt);
    }
    positionSelect.onchange = (e) => {
        const value = e.target
            .value;
        state.position = value;
        emitChange();
    };
    // Delete Button
    const deleteButton = document.createElement("button");
    deleteButton.textContent = "×";
    deleteButton.style.backgroundColor = "#dc3545";
    deleteButton.style.color = "white";
    deleteButton.style.border = "none";
    deleteButton.style.borderRadius = "3px";
    deleteButton.style.cursor = "pointer";
    deleteButton.style.padding = "4px 8px";
    deleteButton.style.fontSize = "14px";
    deleteButton.style.fontWeight = "bold";
    deleteButton.title = "Delete wildcard";
    deleteButton.onclick = () => {
        onDelete?.();
    };
    container.appendChild(modeSelect);
    container.appendChild(wildcardSelect);
    container.appendChild(positionSelect);
    container.appendChild(deleteButton);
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
const myNodes = [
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
                // Add custom styling
                this.color = "#4a90e2";
                this.bgcolor = "#2c3e50";
                // Store wildcard widgets for management
                // @ts-ignore
                this.wildcardWidgets = [];
                // @ts-ignore
                this.availablePaths = [];
                // Fetch available paths
                try {
                    const response = await api.fetchApi(`/stupid/get_paths3`);
                    const responseData = await response.json();
                    // @ts-ignore
                    this.availablePaths = responseData.paths || [];
                }
                catch (error) {
                    console.error("Failed to fetch paths:", error);
                    // @ts-ignore
                    this.availablePaths = [];
                }
                const addWildcardWidget = () => {
                    const widgetId = `wildcard_${Date.now()}_${Math.random()
                        .toString(36)
                        .substr(2, 9)}`;
                    const wildcardWidget = createSingleWildcardWidget({
                        // @ts-ignore
                        wildcards: this.availablePaths,
                        onChange: (config) => {
                            console.log("Wildcard config changed:", config);
                        },
                        onDelete: () => {
                            // Find and remove the widget from the node
                            // @ts-ignore
                            const widgetToRemove = this.wildcardWidgets.find((w) => w.id === widgetId);
                            if (widgetToRemove && widgetToRemove.widget) {
                                this.removeWidget(widgetToRemove.widget);
                                // Also remove from our tracking array
                                // @ts-ignore
                                this.wildcardWidgets = this.wildcardWidgets.filter((w) => w.id !== widgetId);
                                // this.setDirtyCanvas(true, true);
                            }
                        },
                    });
                    // @ts-ignore
                    const widget = this.addDOMWidget(widgetId, "Wildcard", wildcardWidget);
                    // @ts-ignore
                    this.wildcardWidgets.push({ id: widgetId, widget });
                    // this.setDirtyCanvas(true, true);
                };
                // Add Wildcard button
                this.addWidget("button", "Add Wildcard", "", addWildcardWidget);
            };
        },
        onNodeCreated: (node, app) => {
            console.log("stupid node", node);
            console.log("SimpleTextProcessor node created");
        },
        loadedGraphNode: async (node, app) => {
            // @ts-ignore
            window.stupidNode = node; // For debugging purposes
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
