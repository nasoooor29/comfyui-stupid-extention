import { SidebarTabExtension } from "@comfyorg/comfyui-frontend-types";
import { CONSTS } from "../../../types/consts";
import React from "react";
import ReactDOM from "react-dom/client";

import Page from "./page.js";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { ConfigProvider, theme } from "antd";

export const wildcardExtension: SidebarTabExtension = {
  id: `${CONSTS.PREFIX} wildcard manager`,
  title: `${CONSTS.PREFIX} Wildcard Manager`,
  // Sidebar tab icons can use various icon sets:
  // PrimeVue icons: pi pi-[icon-name] (e.g., pi pi-home)
  // Material Design icons: mdi mdi-[icon-name] (e.g., mdi mdi-robot)
  // Font Awesome icons: fa-[style] fa-[icon-name] (e.g., fa-solid fa-star)
  icon: "pi pi-pen-to-square",
  render: (c) => {
    const container = document.createElement("div");
    container.id = "wildcard-extension-container";
    c.appendChild(container);
    const queryClient = new QueryClient({});

    // Mount React component
    ReactDOM.createRoot(container).render(
      <React.StrictMode>
        <QueryClientProvider client={queryClient}>
          <ConfigProvider
            theme={{
              algorithm: theme.darkAlgorithm,
            }}
          >
            <div className="p-3 h-full">
              <Page />
            </div>
          </ConfigProvider>
        </QueryClientProvider>
      </React.StrictMode>,
    );
  },
  type: "custom",
};
