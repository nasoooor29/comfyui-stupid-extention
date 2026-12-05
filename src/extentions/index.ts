import { MyNodeType } from "types/types";
import { wildcardExtension } from "./sidebar/wildcard";
import { exampleNode } from "./nodes/example";
import { latestExtension } from "./sidebar/latest";

export const SIDEBAR = [wildcardExtension, latestExtension];

export const NODES: MyNodeType[] = [exampleNode];
