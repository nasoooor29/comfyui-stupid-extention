/// <reference path="../types/global.d.ts" />
import { app } from "../../scripts/app.js";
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
        // Add custom behavior to specific node types
        if (nodeData.name === "SimpleTextProcessor") {
            // Customize the node before it's registered
            const onNodeCreated = nodeType.prototype.onNodeCreated;
            nodeType.prototype.onNodeCreated = function () {
                if (onNodeCreated) {
                    onNodeCreated.call(this);
                }
                // Add custom styling
                this.color = "#4a90e2";
                this.bgcolor = "#2c3e50";
                // Add a custom button widget
                const button = this.addWidget("button", "Process Text", "process", () => {
                    console.log("Processing text with custom logic!");
                    app.extensionManager.toast.add({
                        severity: "success",
                        summary: "Text Processed",
                        detail: "Custom processing completed!",
                        life: 2000,
                    });
                });
                button.serialize = false; // Don't save this widget
            };
        }
    },
    async nodeCreated(node) {
        // Called when any node is created
        if (node.comfyClass === "SimpleTextProcessor") {
            // Add a right-click context menu item
            const getExtraMenuOptions = node.getExtraMenuOptions;
            node.getExtraMenuOptions = function (canvas, options) {
                const originalOptions = getExtraMenuOptions
                    ? getExtraMenuOptions.call(this, canvas, options)
                    : options;
                originalOptions.push({
                    content: "🚀 Custom Action",
                    callback: () => {
                        alert("Custom action triggered!");
                    },
                });
                return originalOptions;
            };
        }
    },
    loadedGraphNode(node, app) {
        // Called when a node is loaded from a saved graph
        if (node.type === "SimpleTextProcessor") {
            console.log("SimpleTextProcessor node loaded from graph");
        }
    },
});
