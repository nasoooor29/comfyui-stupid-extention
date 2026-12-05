import { CONSTS } from "types/consts.js";
import { MyNodeType } from "types/types.js";
import { app } from "../../scripts/app.js";

const ID = `${CONSTS.PREFIX} example node`;
export const exampleNode: MyNodeType = {
  id: ID,
  nodeDef: {
    name: `${CONSTS.PREFIX} Example Node`,
    description: `${CONSTS.PREFIX} This is an example node.`,
    category: `${CONSTS.PREFIX} Examples`,
    display_name: `${CONSTS.PREFIX} Example Node`,
    python_module: "comfyui-stupid-extention",
    output_node: false,
    api_node: false,
  },
};

app.registerExtension({
  name: ID,
  async beforeRegisterNodeDef(nodeType, nodeData, app) {
    if (nodeType.title !== ID) return;
    // You can modify the node definition here before it's registered
    console.log(`[stupid] Registering node: ${nodeType.title}`);

    // modify the onExecute Behavior of the node
    const onExecuted = nodeType.prototype.onExecute;
    nodeType.prototype.onExecute = function (message) {
      onExecuted?.apply(this, arguments);
      console.log(
        `[stupid] Node ${nodeType.title} executed with message:`,
        message,
      );
    };
  },
  async nodeCreated(node, app) {},
});
