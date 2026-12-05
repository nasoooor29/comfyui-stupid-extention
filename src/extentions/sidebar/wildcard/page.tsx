import React from "react";
import { Divider } from "antd";
import { useMutation } from "@tanstack/react-query";
import { orpc } from "router";
import { FileTree } from "./FileTree.js";
import { FileViewer } from "./FileViewer.js";
import { EditModal } from "./EditModal.js";
import { app } from "../../scripts/app.js";

function Page() {
  const [selectedKey, setSelectedKey] = React.useState("");
  const [fileContent, setFileContent] = React.useState("");
  const [isEditModalOpen, setIsEditModalOpen] = React.useState(false);
  const [editingContent, setEditingContent] = React.useState("");
  const [hasChanges, setHasChanges] = React.useState(false);

  const getFile = useMutation(
    orpc.wildCards.getByName.mutationOptions({
      onSuccess(data) {
        setFileContent(data.content);
        setHasChanges(false);
      },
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

  const handleContentChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setEditingContent(e.target.value);
    setHasChanges(true);
  };

  const handleOpenEditModal = () => {
    setEditingContent(fileContent);
    setHasChanges(false);
    setIsEditModalOpen(true);
  };

  const handleCloseEditModal = () => {
    if (hasChanges) {
      const confirmDiscard = window.confirm(
        "You have unsaved changes. Do you want to discard them?",
      );
      if (!confirmDiscard) return;
    }
    setIsEditModalOpen(false);
    setHasChanges(false);
  };

  const handleSelectFile = (key: string, isLeaf: boolean) => {
    if (!isLeaf || key === selectedKey) return;

    setSelectedKey(key);
    getFile.mutate({ params: { name: key } });
  };

  const handleSaveSuccess = (content: string) => {
    setFileContent(content);
    setHasChanges(false);
    setIsEditModalOpen(false);
  };

  return (
    <div className="flex flex-col h-full">
      <FileTree selectedKey={selectedKey} onSelect={handleSelectFile} />

      <Divider className="!my-2" />

      <FileViewer
        selectedKey={selectedKey}
        fileContent={fileContent}
        onEdit={handleOpenEditModal}
      />

      <EditModal
        isOpen={isEditModalOpen}
        fileName={selectedKey.split("/").pop() || ""}
        selectedKey={selectedKey}
        content={editingContent}
        hasChanges={hasChanges}
        onClose={handleCloseEditModal}
        onChange={handleContentChange}
        onSaveSuccess={handleSaveSuccess}
      />
    </div>
  );
}

export default Page;
