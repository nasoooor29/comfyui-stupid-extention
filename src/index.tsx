/// <reference path="../types/global.d.ts" />
import * as EXTS from "./extentions/index.js";
import { app } from "../../scripts/app.js";
import { client } from "router/index.js";
import "./extentions/interceptors"; // Import all interceptors to register them

console.log("Hello from the Stupid Extension!");

const msg = await client.example();
console.log("Message from example route stupid:", msg);
console.log(msg);
EXTS.SIDEBAR.forEach((ext) => {
  app.extensionManager.registerSidebarTab(ext);
});

EXTS.NODES.forEach((node) => {
  app.registerNodeDef(node.id, node.nodeDef);
});
