/// <reference path="../types/global.d.ts" />
import * as EXTS from "./extentions/index.js";
import { app } from "../../scripts/app.js";
console.log("Hello from the Stupid Extension!");
EXTS.SIDEBAR.forEach((ext) => {
    app.extensionManager.registerSidebarTab(ext);
});
