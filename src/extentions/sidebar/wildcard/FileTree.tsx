import React from "react";
import { Button, Spin, Tree, Typography } from "antd";
import { ReloadOutlined } from "@ant-design/icons";
import { useMutation, useQuery } from "@tanstack/react-query";
import { orpc } from "router";
import { convertPathsToTreeData } from "./utils.js";

const { Title, Text } = Typography;

interface FileTreeProps {
  selectedKey: string;
  onSelect: (key: string, isLeaf: boolean) => void;
}

export function FileTree({ selectedKey, onSelect }: FileTreeProps) {
  const wildcards = useQuery(orpc.wildCards.get.queryOptions());
  const openFolder = useMutation(orpc.wildCards.openFolder.mutationOptions());
  const treeData = convertPathsToTreeData(wildcards.data || []);

  return (
    <>
      {/* Header */}
      <div className="flex-shrink-0 mb-3 items-center gap-4">
        <Title level={4} className="!mb-2">
          Wildcard Manager
        </Title>
        <Button
          size="small"
          icon={<ReloadOutlined />}
          onClick={() => wildcards.refetch()}
          className="flex-1"
        >
          Refresh List
        </Button>

        <Button
          size="small"
          icon={<ReloadOutlined />}
          onClick={() => openFolder.mutate({})}
          className="flex-1 mt-2"
        >
          Open Wildcard Folder
        </Button>
      </div>

      {/* Tree View - Limited to 35% height */}
      <div className="flex-shrink-0 mb-3" style={{ maxHeight: "35vh" }}>
        <Text strong className="text-xs opacity-70 block mb-1">
          Select a file:
        </Text>
        {wildcards.isLoading ? (
          <div className="flex justify-center items-center py-8">
            <Spin />
          </div>
        ) : (
          <div
            className="border border-gray-700 rounded overflow-auto"
            style={{ maxHeight: "30vh" }}
          >
            <Tree.DirectoryTree
              treeData={treeData}
              selectedKeys={[selectedKey]}
              onSelect={(keys, info) => {
                const key = info.node.key as string;
                onSelect(key, !!info.node.isLeaf);
              }}
              className="bg-transparent"
            />
          </div>
        )}
      </div>
    </>
  );
}
