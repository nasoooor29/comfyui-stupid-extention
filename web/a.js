import { app } from "../../scripts/app.js";
app.registerExtension({
  name: "comfyui-stupid-extension",
  async setup() {
    console.log("comfyui-stupid-extension loaded");
  },
});
