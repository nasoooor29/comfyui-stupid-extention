/// <reference path="../types/global.d.ts" />
import { app } from "../../scripts/app.js";
app.registerExtension({
    name: "comfyui-stupid-extension",
    async setup() {
        // Display a simple info toast
        app.extensionManager.toast.add({
            severity: "info",
            summary: "Information",
            detail: "fuck hell yea",
            life: 3000,
        });
        console.log("comfyui-stupid-extension loaded");
        // Your extension logic here with full TypeScript support
        // The app object will have proper typing from @comfyorg/comfyui-frontend-types
    },
});
