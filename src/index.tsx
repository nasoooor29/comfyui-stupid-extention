/// <reference path="../types/global.d.ts" />
import * as EXTS from "./extentions/index.js";
import { app } from "../../scripts/app.js";
import "./extentions/interceptors"; // Import all interceptors to register them
import "./extentions/settings/index.js";
console.log("Hello from the Stupid Extension!");

EXTS.SIDEBAR.forEach((ext) => {
  app.extensionManager.registerSidebarTab(ext);
});

EXTS.NODES.forEach((node) => {
  app.registerNodeDef(node.id, node.nodeDef);
});
