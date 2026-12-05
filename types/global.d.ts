// Global type declarations for ComfyUI
declare module "*/app.js" {
  import { ComfyApp } from "@comfyorg/comfyui-frontend-types";
  export const app: ComfyApp;
}

declare module "../../scripts/app.js" {
  import { ComfyApp } from "@comfyorg/comfyui-frontend-types";
  export const app: ComfyApp;
}

// Component modules
declare module "./components/sidebar.js" {
  import { ComponentType } from "react";
  export const SideBar: ComponentType;
}

declare module "./components/*" {
  const component: any;
  export default component;
}
