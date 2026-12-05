type ReadOutput = [any, any];

async function extractPngMetadata(imageUrl: string): Promise<any> {
  // Fetch PNG from URL
  const response = await fetch(imageUrl);
  if (!response.ok) {
    throw new Error(`Failed to fetch image: ${response.statusText}`);
  }
  const arrayBuffer = await response.arrayBuffer();
  const view = new Uint8Array(arrayBuffer);

  // Helper function to read 32-bit big-endian integer
  const readUInt32BE = (offset: number) => {
    return (
      (view[offset] << 24) |
      (view[offset + 1] << 16) |
      (view[offset + 2] << 8) |
      view[offset + 3]
    );
  };

  // Helper function to convert Uint8Array to string
  const toString = (arr: Uint8Array, encoding: string = "utf-8") => {
    return new TextDecoder(encoding).decode(arr);
  };

  // PNG structure: signature (8 bytes) + chunks
  // Each chunk: length (4 bytes) + type (4 bytes) + data + CRC (4 bytes)
  let offset = 8; // Skip PNG signature

  while (offset < view.length) {
    // Read chunk length
    const length = readUInt32BE(offset);
    offset += 4;

    // Read chunk type
    const chunkType = toString(view.slice(offset, offset + 4), "ascii");
    offset += 4;

    // Read chunk data
    const chunkData = view.slice(offset, offset + length);
    offset += length;

    // Skip CRC
    offset += 4;

    // Look for tEXt chunks which contain metadata
    if (chunkType === "tEXt") {
      const text = toString(chunkData);
      const nullIndex = text.indexOf("\x00");

      if (nullIndex !== -1) {
        const keyword = text.slice(0, nullIndex);
        const value = text.slice(nullIndex + 1);

        // Parse JSON metadata if it looks like JSON
        if (
          (keyword === "prompt" || keyword === "workflow") &&
          value.startsWith("{")
        ) {
          try {
            return { [keyword]: JSON.parse(value) };
          } catch (e) {
            return { [keyword]: value };
          }
        }
      }
    }
  }

  return {};
}
export async function read(imageUrl: string): Promise<ReadOutput> {
  // Fetch image and extract all metadata from it
  const imageMetadata = await extractPngMetadata(imageUrl);

  // Get prompt data from image
  let promptData = imageMetadata.prompt || {};

  // Extract workflow for node position data
  let workflowData = imageMetadata.workflow;
  if (typeof workflowData === "string") {
    workflowData = JSON.parse(workflowData);
  }

  const workflowNodes: any = {};
  if (workflowData && workflowData.nodes) {
    for (const node of workflowData.nodes) {
      workflowNodes[node.id] = node;
    }
  }

  console.log(`Loaded prompt with ${Object.keys(promptData).length} nodes`);

  return [promptData, workflowNodes];
}

export async function process(promptData: any, workflowNodes: any) {
  const nodesData: Record<string, Record<string, any>> = {};

  for (const [nodeId, nodeInfo] of Object.entries(promptData)) {
    const info = nodeInfo as any;
    // Extract node name
    const nodeName = info._meta?.title || info.class_type || "Unknown";

    const nodeObj: Record<string, any> = {};

    // Add inputs as properties
    const inputs = info.inputs || {};
    for (const [inputName, inputValue] of Object.entries(inputs)) {
      nodeObj[inputName] = inputValue;
    }

    // Add prompt-level properties
    nodeObj.$nodePromptProps = {
      id: nodeId,
      class_type: info.class_type,
      title: nodeName,
    };

    nodeObj.$nodePrompt = info;

    // Add workflow-level properties if available
    const workflowNode = workflowNodes[parseInt(nodeId)];
    if (workflowNode) {
      nodeObj.$nodeWorkflowProps = {
        type: workflowNode.type,
        pos: workflowNode.pos,
        size: workflowNode.size,
        title: workflowNode.title,
      };
      nodeObj.$nodeWorkflow = workflowNode;
    }

    nodesData[nodeName] = nodeObj;
  }

  return nodesData;
}

async function main(): Promise<void> {
  try {
    console.log("Starting script...");

    // Read data from image only
    const [promptData, workflowNodes] = await read(
      "http://127.0.0.1:8188/api/view?type=input&filename=Comfyui_00014_+%281%29.png&subfolder=&rand=0.379086768666303"
    );

    // Process data
    const nodesData = await process(promptData, workflowNodes);

    // Display processed nodes
    for (const nodeName of Object.keys(nodesData)) {
      console.log(`\nProcessed node: ${nodeName}`);
      const node = nodesData[nodeName];
      if (!node) continue;

      for (const [key, value] of Object.entries(node)) {
        // Skip metadata and special properties
        if (key.startsWith("$")) continue;

        // Skip array inputs (node connections like [nodeId, slot])
        if (Array.isArray(value)) continue;

        // Skip null/undefined/empty values
        if (value === null || value === undefined) continue;
        const strValue = String(value).trim();
        if (strValue.length === 0) continue;

        // Display the input with its string length
        const length = strValue.length;
        console.log(
          `  ${key} (${length}): ${value.toString().split("\n").join(" ")}`
        ); // Show only first line
      }
    }

    // Save results
  } catch (error) {
    console.error("Error:", error);
  }
}
