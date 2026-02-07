import {
  SIDEBAR
} from "./chunk-STND4HIK.js";
import "./chunk-GPMYYK4P.js";
import "./chunk-FUJYB625.js";
import "./chunk-OHEB4LAT.js";
import "./chunk-5WRI5ZAA.js";

// src/index.tsx
import { app } from "../../scripts/app.js";
console.log("Hello from the Stupid Extension!");
SIDEBAR.forEach((ext) => {
  app.extensionManager.registerSidebarTab(ext);
});
//# sourceMappingURL=index.js.map
