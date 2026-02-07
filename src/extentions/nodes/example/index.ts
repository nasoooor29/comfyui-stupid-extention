import { CONSTS } from "consts";
import { MyNodeType } from "types";

export const exampleNode: MyNodeType = {
  id: `${CONSTS.PREFIX} example node`,
  nodeDef: {
    name: `${CONSTS.PREFIX} Example Node`,
    description: `${CONSTS.PREFIX} This is an example node.`,
    category: `${CONSTS.PREFIX} Examples`,
    display_name: `${CONSTS.PREFIX} Example Node`,
    python_module: "comfyui-stupid-extention",
    output_node: false,
  },
};
