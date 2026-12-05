import { TreeDataNode } from "antd";

export function convertPathsToTreeData(paths: string[]): TreeDataNode[] {
  const root: Record<string, any> = {};

  for (const path of paths) {
    const parts = path.split("/");
    let current = root;
    for (const part of parts) {
      if (!current[part]) {
        current[part] = {};
      }
      current = current[part];
    }
  }

  function buildTreeData(
    node: Record<string, any>,
    keyPrefix = "",
  ): TreeDataNode[] {
    return Object.entries(node).map(([key, value]) => {
      const newKey = keyPrefix ? `${keyPrefix}/${key}` : key;
      if (Object.keys(value).length === 0) {
        return { title: key, key: newKey, isLeaf: true };
      }
      return {
        title: key,
        key: newKey,
        children: buildTreeData(value, newKey),
      };
    });
  }

  return buildTreeData(root);
}
