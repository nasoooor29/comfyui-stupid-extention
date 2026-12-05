import { NODE_CLASS_MAPPINGS } from "types/nodes.gen.js";
import { app } from "../../scripts/app.js";
const NODE = NODE_CLASS_MAPPINGS.loraToPathPp;
console.log(NODE_CLASS_MAPPINGS);
console.log("[stupid] Registering interceptor for node:", NODE.id);
app.registerExtension({
  name: NODE.id,
  async beforeRegisterNodeDef(nodeType, nodeData, app) {
    if (nodeData.display_name !== NODE.displayName) return;
    // You can modify the node definition here before it's registered
    console.log(`Registering node:`, nodeData);
  },
  async nodeCreated(node, app) {
    if (node.constructor.title !== NODE.displayName) return;
    console.log(`Node created: ${node.constructor.title}`);
  },
});
