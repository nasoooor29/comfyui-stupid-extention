import { createORPCClient } from "@orpc/client";
import { JsonifiedClient } from "@orpc/openapi-client";
import { OpenAPILink } from "@orpc/openapi-client/fetch";
import type { ContractRouterClient } from "@orpc/contract";
import { os } from "@orpc/server";
import { z } from "zod";
import { createTanstackQueryUtils } from "@orpc/tanstack-query";

const router = {
  example: os
    .route({
      method: "GET",
      path: "/stupid/example",
    })
    .output(z.object({ message: z.string() })),
};

const link = new OpenAPILink(router, {
  url: "http://127.0.0.1:8188",
});

export const client: JsonifiedClient<ContractRouterClient<typeof router>> =
  createORPCClient(link);

export const orpc = createTanstackQueryUtils(client);
