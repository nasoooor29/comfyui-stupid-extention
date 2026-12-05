import React from "react";
import { Button, Input, Modal, Typography } from "antd";
import { SaveOutlined } from "@ant-design/icons";
import { useMutation } from "@tanstack/react-query";
import { orpc } from "router";
import { app } from "../../scripts/app.js";

const { TextArea } = Input;
const { Text } = Typography;

interface EditModalProps {
  isOpen: boolean;
  fileName: string;
  selectedKey: string;
  content: string;
  hasChanges: boolean;
  onClose: () => void;
  onChange: (e: React.ChangeEvent<HTMLTextAreaElement>) => void;
  onSaveSuccess: (content: string) => void;
}

export function EditModal({
  isOpen,
  fileName,
  selectedKey,
  content,
  hasChanges,
  onClose,
  onChange,
  onSaveSuccess,
}: EditModalProps) {
  const updateFile = useMutation(
    orpc.wildCards.updateByName.mutationOptions({
      onSuccess(data) {
        onSaveSuccess(data.content);
        app.extensionManager.toast.add({
          severity: "success",
          summary: "Saved",
          detail: `Successfully saved ${selectedKey}`,
          life: 3000,
        });
      },
      onError(error, variables) {
        app.extensionManager.toast.add({
          severity: "error",
          summary: "Error",
          detail: `Failed to save ${variables.params.name}`,
          life: 3000,
        });
      },
    }),
  );

  const handleSave = () => {
    if (selectedKey && hasChanges) {
      updateFile.mutate({
        params: { name: selectedKey },
        body: { content },
      });
    }
  };
  return (
    <Modal
      title={
        <div className="flex items-center justify-between pr-8">
          <span>Edit: {fileName}</span>
          {hasChanges && (
            <Text type="warning" className="text-sm font-normal">
              Unsaved changes
            </Text>
          )}
        </div>
      }
      open={isOpen}
      onCancel={onClose}
      width="80vw"
      style={{ top: 20 }}
      footer={[
        <Button key="cancel" onClick={onClose}>
          Cancel
        </Button>,
        <Button
          key="save"
          type="primary"
          icon={<SaveOutlined />}
          onClick={handleSave}
          disabled={!hasChanges}
          loading={updateFile.isPending}
        >
          Save
        </Button>,
      ]}
    >
      <div style={{ height: "70vh" }} className="flex flex-col">
        <TextArea
          value={content}
          onChange={onChange}
          style={{ height: "100%", minHeight: "100%" }}
          className="resize-none font-mono text-sm flex-1"
          placeholder="Enter wildcard content..."
          autoSize={false}
        />
      </div>
    </Modal>
  );
}
