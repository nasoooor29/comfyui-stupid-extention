// Global type declarations for ComfyUI
declare module "*/app.js" {
  import { ComfyApp } from "@comfyorg/comfyui-frontend-types";
  export const app: ComfyApp;
}

declare module "../../scripts/app.js" {
  import { ComfyApp } from "@comfyorg/comfyui-frontend-types";
  export const app: ComfyApp;
}
