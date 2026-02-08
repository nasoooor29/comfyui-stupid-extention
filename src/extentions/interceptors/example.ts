import { NODE_CLASS_MAPPINGS } from "types/nodes.gen.js";
import { app } from "../../scripts/app.js";
const NODE = {
  id: "lora to path",
  category: "stupid/Loras",
  displayName: "(stupid): Lora To Path",
};
console.log(NODE_CLASS_MAPPINGS);
console.log("[stupid] Registering interceptor for node:", NODE.id);
app.registerExtension({
  name: NODE.id,
  async beforeRegisterNodeDef(nodeType, nodeData, app) {
    if (nodeData.display_name !== NODE.displayName) return;
    // You can modify the node definition here before it's registered
    console.log(`[stupid] Registering node:`, nodeData);
  },
  async nodeCreated(node, app) {
    console.log(
      "[stupid] nodeCreated called for node:",
      node.constructor.title,
    );
    if (node.constructor.title !== NODE.displayName) return;
    console.log(`[stupid] Node created: ${node.constructor.title}`);
  },
});
