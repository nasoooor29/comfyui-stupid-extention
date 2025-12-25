import { app } from "../../scripts/app.js";
import { read, process } from "./img.js";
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
            nodeType.prototype.onConnectionsChange = async function (side, slot, connect, link_info, output) {
                const r = onConnectionsChange?.apply(this, arguments);
                // Only care about input changes on the "img" slot
                if (side === 1 && this.inputs && this.inputs[0]?.name === "img") {
                    console.log(`[FUCK NODE] Image input ${connect ? "CONNECTED" : "DISCONNECTED"}`);
                    if (connect) {
                        // Get the connected node and all its details
                        const sourceNode = this.getInputNode(0);
                        if (sourceNode) {
                            console.log("[FUCK NODE] Source Node Details:", {
                                ...sourceNode,
                            });
                            if (!sourceNode?.imgs) {
                                console.log("no imgs");
                                return;
                            }
                            const url = sourceNode.imgs[0].currentSrc;
                            console.log("url", url);
                            // Read data from image only
                            const [promptData, workflowNodes] = await read(url);
                            const nodesData = await process(promptData, workflowNodes);
                            console.log(nodesData);
                            // Clear existing outputs
                            while (this.outputs.length > 0) {
                                this.removeOutput(0);
                            }
                            console.log("[FUCK NODE] Creating outputs from node inputs");
                            // // Iterate through the source node's inputs and create outputs
                            // Object.entries(nodesData).forEach(([key, value]) => {
                            //   // Skip fields starting with $
                            //   if (key.startsWith("$")) return;
                            //   // Skip array values (connections to other nodes)
                            //   if (Array.isArray(value)) {
                            //     console.log(`[FUCK NODE] Skipping array field: ${key}`);
                            //     return;
                            //   }
                            //   // Determine type from the value
                            //   let outputType = "STRING";
                            //   if (typeof value === "number") {
                            //     outputType = Number.isInteger(value) ? "INT" : "FLOAT";
                            //   } else if (typeof value === "boolean") {
                            //     outputType = "BOOLEAN";
                            //   }
                            //   console.log(
                            //     `[FUCK NODE] Creating output: ${key} (${outputType})`
                            //   );
                            //   this.addOutput(key, outputType);
                            // });
                            for (const nodeName of Object.keys(nodesData)) {
                                console.log(`\nProcessed node: ${nodeName}`);
                                const node = nodesData[nodeName];
                                if (!node)
                                    continue;
                                for (const [key, value] of Object.entries(node)) {
                                    // Skip metadata and special properties
                                    if (key.startsWith("$"))
                                        continue;
                                    // Skip array inputs (node connections like [nodeId, slot])
                                    if (Array.isArray(value))
                                        continue;
                                    // Skip null/undefined/empty values
                                    if (value === null || value === undefined)
                                        continue;
                                    const strValue = String(value).trim();
                                    if (strValue.length === 0)
                                        continue;
                                    // Display the input with its string length
                                    const length = strValue.length;
                                    console.log(`  ${key} (${length}): ${value
                                        .toString()
                                        .split("\n")
                                        .join(" ")}`); // Show only first line
                                    // Determine type from the value
                                    let outputType = "STRING";
                                    if (typeof value === "number") {
                                        outputType = Number.isInteger(value) ? "INT" : "FLOAT";
                                    }
                                    else if (typeof value === "boolean") {
                                        outputType = "BOOLEAN";
                                    }
                                    this.addOutput(`${key} - ${nodeName}`, outputType);
                                }
                            }
                        }
                    }
                    else {
                        // Clear outputs
                        console.log("[FUCK NODE] Clearing outputs");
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
        for (const [name, def] of Object.entries(comfyNodes)) {
            console.log("[comfyui-stupid-extension] Adding custom node:", name);
            defs[name] = def;
        }
    },
});
