import { SidebarTabExtension } from "@comfyorg/comfyui-frontend-types";
import { CONSTS } from "../../consts.js";
import React from "react";
import ReactDOM from "react-dom/client";
import Page from "./page";

export const wildcardExtension: SidebarTabExtension = {
  id: `${CONSTS.PREFIX} wildcard manager`,
  title: `${CONSTS.PREFIX} Wildcard Manager`,
  icon: "pi pi-pen-to-square",
  render: (c) => {
    const container = document.createElement("div");
    container.id = "wildcard-extension-container";
    c.appendChild(container);

    ReactDOM.createRoot(container).render(
      <React.StrictMode>
        <Page />
      </React.StrictMode>,
    );
  },
  type: "custom",
};
