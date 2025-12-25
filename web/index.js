import { app } from "../../scripts/app.js";
import { read, process } from "./img.js";
// import { renderSidebar, SideBar } from "components/sidebar.js";
// get the type defs of all the methods in ComfyApp
console.log("[FUCK NODE] Extension script loaded!");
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
                node_filter: ["STRING", { default: "sampler,text,checkpoint" }],
                field_filter: ["STRING", { default: "" }],
            },
        },
    },
};
console.log("[FUCK NODE] ComfyNodes defined:", comfyNodes);
app.registerExtension({
    name: "comfyui-stupid-extension",
    async setup() {
        console.log("[FUCK NODE] Extension setup() called");
        // Display a simple info toast
        app.extensionManager.toast.add({
            severity: "info",
            summary: "Information",
            detail: "Extension loaded with custom node behavior!",
            life: 3000,
        });
    },
    async beforeRegisterNodeDef(nodeType, nodeData, app) {
        console.log("[FUCK NODE] beforeRegisterNodeDef called for node:", nodeData.name);
        if (nodeData.name === "fuck") {
            console.log("[FUCK NODE] Setting up fuck node!");
            // Store node data for reuse
            let lastNodesData = {};
            // Helper function to regenerate outputs based on filters
            const regenerateOutputs = (node, nodeFilter, fieldFilter) => {
                console.log("[FUCK NODE] === regenerateOutputs START ===");
                console.log("[FUCK NODE] Raw input - nodeFilter:", nodeFilter, "fieldFilter:", fieldFilter);
                // Parse comma-separated filters
                const nodeFilterTerms = (nodeFilter || "")
                    .split(",")
                    .map((t) => t.toLowerCase().trim())
                    .filter((t) => t.length > 0);
                const fieldFilterTerms = (fieldFilter || "")
                    .split(",")
                    .map((t) => t.toLowerCase().trim())
                    .filter((t) => t.length > 0);
                console.log("[FUCK NODE] Node filter terms:", nodeFilterTerms);
                console.log("[FUCK NODE] Field filter terms:", fieldFilterTerms);
                console.log("[FUCK NODE] lastNodesData keys:", Object.keys(lastNodesData));
                // Clear existing outputs
                while (node.outputs.length > 0) {
                    node.removeOutput(0);
                }
                console.log(`[FUCK NODE] Regenerating outputs with ${nodeFilterTerms.length} node filters and ${fieldFilterTerms.length} field filters`);
                // Filter and add outputs
                for (const nodeName of Object.keys(lastNodesData)) {
                    const nodeNameLower = nodeName.toLowerCase();
                    console.log(`[FUCK NODE] Processing node: ${nodeName}`);
                    // Apply node filter - match ANY of the terms (OR logic)
                    if (nodeFilterTerms.length > 0) {
                        const nodeMatches = nodeFilterTerms.some((term) => nodeNameLower.includes(term));
                        if (!nodeMatches) {
                            console.log(`[FUCK NODE] Skipping node "${nodeName}" - doesn't match any node filter term`);
                            continue;
                        }
                    }
                    const nodeData = lastNodesData[nodeName];
                    if (!nodeData) {
                        console.log(`[FUCK NODE] No data for node: ${nodeName}`);
                        continue;
                    }
                    for (const [key, value] of Object.entries(nodeData)) {
                        // Skip metadata and special properties
                        if (key.startsWith("$")) {
                            console.log(`[FUCK NODE] Skipping field "${key}" - starts with $`);
                            continue;
                        }
                        // Skip array inputs (node connections like [nodeId, slot])
                        if (Array.isArray(value)) {
                            console.log(`[FUCK NODE] Skipping field "${key}" - is array`);
                            continue;
                        }
                        // Skip null/undefined/empty values
                        if (value === null || value === undefined) {
                            console.log(`[FUCK NODE] Skipping field "${key}" - is null/undefined`);
                            continue;
                        }
                        const strValue = String(value).trim();
                        if (strValue.length === 0) {
                            console.log(`[FUCK NODE] Skipping field "${key}" - empty string`);
                            continue;
                        }
                        // Apply field filter - match ANY of the terms (OR logic)
                        if (fieldFilterTerms.length > 0) {
                            const keyLower = key.toLowerCase();
                            const fieldMatches = fieldFilterTerms.some((term) => keyLower.includes(term));
                            if (!fieldMatches) {
                                console.log(`[FUCK NODE] Skipping field "${key}" - doesn't match any field filter term`);
                                continue;
                            }
                        }
                        // Determine type from the value
                        let outputType = "STRING";
                        if (typeof value === "number") {
                            outputType = Number.isInteger(value) ? "INT" : "FLOAT";
                        }
                        else if (typeof value === "boolean") {
                            outputType = "BOOLEAN";
                        }
                        const length = strValue.length;
                        console.log(`[FUCK NODE] Adding output: ${key} - ${nodeName} (${outputType}, length: ${length})`);
                        node.addOutput(`${key} - ${nodeName}`, outputType);
                    }
                }
                console.log("[FUCK NODE] === regenerateOutputs END ===");
            };
            // Override onInputChanged to handle filter changes
            const onInputChanged = nodeType.prototype.onInputChanged;
            nodeType.prototype.onInputChanged = function (input, value) {
                console.log("[FUCK NODE] onInputChanged called - input:", input, "value:", value);
                if (input === "node_filter" || input === "field_filter") {
                    console.log("[FUCK NODE] Filter input detected!");
                    // Get widget values from the widgets array
                    const nodeFilterWidget = this.widgets?.find((w) => w.name === "node_filter");
                    const fieldFilterWidget = this.widgets?.find((w) => w.name === "field_filter");
                    const nodeFilter = nodeFilterWidget?.value || "";
                    const fieldFilter = fieldFilterWidget?.value || "";
                    console.log(`[FUCK NODE] Filter changed - node: "${nodeFilter}", field: "${fieldFilter}"`);
                    console.log("[FUCK NODE] lastNodesData available:", Object.keys(lastNodesData).length > 0);
                    regenerateOutputs(this, nodeFilter, fieldFilter);
                }
                return onInputChanged?.apply(this, arguments);
            };
            // Hijack onConnectionsChange to detect connection changes
            const onConnectionsChange = nodeType.prototype.onConnectionsChange;
            nodeType.prototype.onConnectionsChange = async function (side, slot, connect, link_info, output) {
                const r = onConnectionsChange?.apply(this, arguments);
                // Only care about input changes on the "img" slot
                if (side === 1 && this.inputs && this.inputs[0]?.name === "img") {
                    console.log(`[FUCK NODE] Image input ${connect ? "CONNECTED" : "DISCONNECTED"}`);
                    if (connect) {
                        // Get the connected node and all its details
                        const sourceNode = this.getInputNode(0);
                        console.log("[FUCK NODE] Source node retrieved:", sourceNode?.type);
                        if (sourceNode) {
                            console.log("[FUCK NODE] Source Node Details:", {
                                type: sourceNode.type,
                                hasImgs: !!sourceNode?.imgs,
                            });
                            if (!sourceNode?.imgs) {
                                console.log("[FUCK NODE] ERROR: source node has no imgs");
                                return;
                            }
                            const url = sourceNode.imgs[0].currentSrc;
                            console.log("[FUCK NODE] Image URL:", url);
                            // Read data from image only
                            console.log("[FUCK NODE] Reading PNG metadata...");
                            const [promptData, workflowNodes] = await read(url);
                            console.log("[FUCK NODE] PNG metadata read successfully");
                            console.log("[FUCK NODE] Processing data...");
                            lastNodesData = await process(promptData, workflowNodes);
                            console.log("[FUCK NODE] Data processed. Nodes found:", Object.keys(lastNodesData));
                            console.log("[FUCK NODE] Full data:", lastNodesData);
                            // Get current filter values
                            const nodeFilterWidget = this.widgets?.find((w) => w.name === "node_filter");
                            const fieldFilterWidget = this.widgets?.find((w) => w.name === "field_filter");
                            const nodeFilter = nodeFilterWidget?.value || "";
                            const fieldFilter = fieldFilterWidget?.value || "";
                            console.log("[FUCK NODE] Current filters - node:", nodeFilter, "field:", fieldFilter);
                            // Generate outputs based on filters
                            console.log("[FUCK NODE] Calling regenerateOutputs...");
                            regenerateOutputs(this, nodeFilter, fieldFilter);
                            console.log("[FUCK NODE] regenerateOutputs completed");
                        }
                    }
                    else {
                        // Clear outputs and data
                        console.log("[FUCK NODE] Clearing outputs and data");
                        lastNodesData = {};
                        while (this.outputs.length > 0) {
                            this.removeOutput(0);
                        }
                    }
                }
                return r;
            };
        }
    },
    addCustomNodeDefs(defs, app) {
        // Add custom node definitions
        console.log("[FUCK NODE] addCustomNodeDefs called!");
        for (const [name, def] of Object.entries(comfyNodes)) {
            console.log("[FUCK NODE] Adding custom node:", name);
            defs[name] = def;
        }
        console.log("[FUCK NODE] Custom nodes added to defs");
    },
});
