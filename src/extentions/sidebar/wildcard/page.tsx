import React from "react";
import { Button, Flex, Spin, TreeDataNode, Tree, Modal, Input } from "antd";
import { useMutation, useQuery } from "@tanstack/react-query";
import { orpc } from "router";

import { app } from "../../scripts/app.js";

function Page() {
  const [selectedKey, setSelectedKey] = React.useState("");
  const [fileContent, setFileContent] = React.useState("");
  const [showModla, setShowModal] = React.useState(false);

  const wildcards = useQuery(orpc.wildCards.get.queryOptions());
  const treeData = convertPathsToTreeData(wildcards.data || []);
  const getFile = useMutation(
    orpc.wildCards.getByName.mutationOptions({
      onSuccess(data) {
        setFileContent(data.content);
        setShowModal(true);
        app.extensionManager.toast.add({
          severity: "success",
          summary: "Success",
          detail: `Successfully got file content for ${selectedKey}...`,
          life: 3000,
        });
      },
      onError(error, variables, onMutateResult, context) {
        app.extensionManager.toast.add({
          severity: "error",
          summary: "Error",
          detail: `Failed to get file content for ${variables.params.name}`,
          life: 3000,
        });
      },
    }),
  );

  return (
    <div>
      <div className="flex items-center justify-between mb-4">
        <h1 className="text-2xl font-bold mb-4">Wildcard Manager</h1>
        <Button color="primary" onClick={() => wildcards.refetch()}>
          Refresh
        </Button>
      </div>
      {wildcards.isLoading ? (
        <Spin />
      ) : (
        <Tree.DirectoryTree
          // tw to max h 40%
          className="max-h-[30vh] overflow-auto"
          treeData={treeData}
          onSelect={(k, i) => {
            const kk = i.node.key as string;
            if (kk === selectedKey) {
              return;
            }
            if (!i.node.isLeaf) {
              return;
            }
            setSelectedKey(kk);
            getFile.mutate({ params: { name: kk } });
          }}
        />
      )}
      <Modal
        title={`Content of ${selectedKey}`}
        closable={{ "aria-label": "Custom Close Button" }}
        open={showModla}
        onOk={() => setShowModal(false)}
        onCancel={() => setShowModal(false)}
      >
        <div className="max-h-[40vh] overflow-auto min-w-[60vw]">
          <Input.TextArea
            className="min-w-[100%] min-h-[100%]"
            value={fileContent}
            onChange={(e) => setFileContent(e.target.value)}
          />
        </div>
      </Modal>

      {fileContent && (
        <div>
          <h2 className="text-xl font-semibold mb-2">File Content</h2>
          <pre className="whitespace-pre-wrap">{fileContent}</pre>
        </div>
      )}
    </div>
  );
}

function convertPathsToTreeData(paths: string[]): TreeDataNode[] {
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

export default Page;
