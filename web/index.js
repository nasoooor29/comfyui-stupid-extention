import { app } from "../../scripts/app.js";
// import { renderSidebar, SideBar } from "components/sidebar.js";
// get the type defs of all the methods in ComfyApp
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
                img: ["Image", {}],
            },
        },
    },
};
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
    },
    async beforeRegisterNodeDef(nodeType, nodeData, app) {
        if (nodeData.name === "fuck") {
            // Hijack onConnectionsChange to detect connection changes
            const onConnectionsChange = nodeType.prototype.onConnectionsChange;
            nodeType.prototype.onConnectionsChange = function (side, slot, connect, link_info, output) {
                console.log("[FUCK NODE] Connection change detected!", {
                    side,
                    slot,
                    connect,
                    link_info,
                    output,
                    nodeType: this.type,
                    nodeId: this.id,
                });
                const r = onConnectionsChange?.apply(this, arguments);
                const sideStr = side === 1 ? "Input" : "Output";
                const action = connect ? "ADDED" : "REMOVED";
                console.log(`[FUCK NODE] ${action} - ${sideStr} Slot ${slot}`);
                return r;
            };
        }
    },
    addCustomNodeDefs(defs, app) {
        // Add custom node definitions
        for (const [name, def] of Object.entries(comfyNodes)) {
            console.log("[comfyui-stupid-extension] Adding custom node:", name);
            defs[name] = def;
        }
    },
});
