import React from "react";
import { Button, Spin, Typography, Space } from "antd";
import { EditOutlined, CopyOutlined } from "@ant-design/icons";
import { useMutation } from "@tanstack/react-query";
import { orpc } from "router";
import { app } from "../../scripts/app.js";

const { Text } = Typography;

interface FileViewerProps {
  selectedKey: string;
  fileContent: string;
  onEdit: () => void;
}

export function FileViewer({
  selectedKey,
  fileContent,
  onEdit,
}: FileViewerProps) {
  const getFile = useMutation(
    orpc.wildCards.getByName.mutationOptions({
      onError(error, variables) {
        app.extensionManager.toast.add({
          severity: "error",
          summary: "Error",
          detail: `Failed to get file content for ${variables.params.name}`,
          life: 3000,
        });
      },
    }),
  );

  const handleCopyPath = () => {
    const wildcardPath = `__${selectedKey}__`;
    navigator.clipboard.writeText(wildcardPath).then(() => {
      app.extensionManager.toast.add({
        severity: "success",
        summary: "Copied",
        detail: `Copied: ${wildcardPath}`,
        life: 2000,
      });
    });
  };

  const lineCount = fileContent ? fileContent.split("\n").length : 0;

  if (!selectedKey) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <Text type="secondary" className="text-center">
          Select a wildcard file from the tree above to view or edit
        </Text>
      </div>
    );
  }

  return (
    <div className="flex-1 flex flex-col overflow-hidden">
      {/* Viewer Header */}
      <div className="flex-shrink-0 mb-2">
        <div className="flex items-center justify-between mb-2">
          <div className="flex items-center gap-2 flex-1 min-w-0">
            <Text strong className="text-sm truncate" title={selectedKey}>
              {selectedKey.split("/").pop()}
            </Text>
            <Text type="secondary" className="text-xs">
              ({lineCount} lines)
            </Text>
          </div>
          <Space size="small">
            <Button
              size="small"
              icon={<CopyOutlined />}
              onClick={handleCopyPath}
              title="Copy wildcard path"
            >
              Copy
            </Button>
            <Button
              size="small"
              type="primary"
              icon={<EditOutlined />}
              onClick={onEdit}
            >
              Edit
            </Button>
          </Space>
        </div>
      </div>

      {/* Viewer */}
      <div className="flex-1 overflow-hidden">
        {getFile.isPending ? (
          <div className="flex justify-center items-center h-full">
            <Spin />
          </div>
        ) : (
          <div className="h-full overflow-auto border border-gray-700 rounded p-3">
            <pre className="whitespace-pre font-mono text-xs m-0 overflow-x-auto">
              {fileContent || "Empty file"}
            </pre>
          </div>
        )}
      </div>
    </div>
  );
}
