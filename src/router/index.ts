import { createORPCClient } from "@orpc/client";
import { JsonifiedClient } from "@orpc/openapi-client";
import { OpenAPILink } from "@orpc/openapi-client/fetch";
import type { ContractRouterClient } from "@orpc/contract";
import { os } from "@orpc/server";
import { z } from "zod";
import { createTanstackQueryUtils } from "@orpc/tanstack-query";
import { getSettings } from "extentions/settings";

const base = os.errors({
  NotFound: {
    data: z.object({ error: z.string() }),
  },
});

const router = {
  example: os
    .route({
      method: "GET",
      path: "/stupid/example",
    })
    .output(z.object({ message: z.string() })),
  latest: {
    get: os
      .route({
        method: "GET",
        path: "/stupid/latest",
        inputStructure: "detailed",
      })
      .input(
        z.object({
          query: z.object({
            paths: z.string(),
            amount: z.number(),
          }),
        }),
      )
      .output(
        z.object({
          latest_files: z.record(z.string(), z.string().array()),
        }),
      ),
  },
  wildCards: {
    get: os
      .route({
        method: "GET",
        path: "/stupid/wildcards",
      })
      .output(z.string().array()),
    getByName: base
      .route({
        method: "GET",
        path: "/stupid/wildcards/{name}",
        inputStructure: "detailed",
      })
      .input(
        z.object({
          params: z.object({
            name: z.string(),
          }),
        }),
      )
      .output(
        z.object({
          content: z.string(),
        }),
      ),
    updateByName: base
      .route({
        method: "PUT",
        path: "/stupid/wildcards/{name}",
        inputStructure: "detailed",
      })
      .input(
        z.object({
          params: z.object({
            name: z.string(),
          }),
          body: z.object({
            content: z.string(),
          }),
        }),
      )
      .output(
        z.object({
          message: z.string(),
          content: z.string(),
        }),
      ),
  },
};

const link = new OpenAPILink(router, {
  url: "http://127.0.0.1:8188",
});

export const client: JsonifiedClient<ContractRouterClient<typeof router>> =
  createORPCClient(link);

export const orpc = createTanstackQueryUtils(client);
