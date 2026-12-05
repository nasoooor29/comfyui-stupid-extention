# ComfyUI Stupid Extension - Nodes Documentation

## Overview
This extension provides a collection of custom nodes for ComfyUI, including LoRA path processing, text manipulation, image selection, and character management utilities.

---

## Nodes

### 1. **LorasToPath**
- **Name:** `Lora To Path`
- **Category:** `MyCustomNodes/LorasToPath`
- **Description:** Extracts LoRA file paths and names based on keywords, returning a default value if no match is found.

**Inputs:**
- `loras` (STRING, required): Input LoRA data
- `keyword_on_lora` (STRING, default: "chara"): Keyword to search for in LoRA names
- `default_value` (STRING, default: "random/Comfyui"): Default path if no match found

**Outputs:**
- `path` (STRING): The extracted LoRA path or default value

**Function:** Searches through LoRA entries for a keyword match (case-insensitive) and returns the matching LoRA name, or falls back to default.

---

### 2. **DataGetter**
- **Name:** `DataGetter`
- **Description:** Extracts data from ComfyUI graph nodes, including sampler parameters, prompts, and checkpoints.

**Features:**
- Retrieves sampler parameters (seed, steps, CFG, sampler type, scheduler)
- Extracts prompt text from various node types (ShowText, String Literal, CLIPTextEncode)
- Gets checkpoint data from CheckpointLoaderSimple nodes
- Parses LoRA stacks from widget values

**Supported Node Types:**
- Samplers: KSampler //Inspire
- Prompts: ShowText|pysssss, String Literal, CLIPTextEncode
- Checkpoints: CheckpointLoaderSimple

---

### 3. **PromptToHash**
- **Name:** `Prompt To Hash`
- **Category:** `MyCustomNodes`
- **Description:** Converts prompt text to SHA256 hash.

**Inputs:**
- `prompt` (STRING, required, forceInput): The text to hash
- `defaultPath` (STRING, default: "random/Comfyui"): Fallback value on error

**Outputs:**
- `hash` (STRING): SHA256 hash of the prompt

**Function:** Generates a SHA256 hash from the input prompt text for unique identification.

---

### 4. **LoraToPathPP** (Post-Processing)
- **Name:** `LoraToPathPP`
- **Description:** Advanced LoRA path processor using CSV database lookup with binary search optimization.

**Features:**
- Loads character data from `lora_sorted.csv`
- Performs binary search for efficient character lookup
- Parses CSV rows into structured data

**CSV Data Format:**
- Character name
- Copyright
- Trigger word
- Core tags
- Count
- Solo count
- URL

**Optimization:** Uses binary search on sorted CSV for fast character lookups.

---

### 5. **SimpleTextProcessor**
- **Name:** `SimpleTextProcessor`
- **Category:** `stupid/text`
- **Description:** A versatile text processing node supporting multiple text operations.

**Inputs:**
- `text` (STRING, multiline, default: "Hello, ComfyUI!"): The text to process
- `operation` (Choice: uppercase | lowercase | reverse | count_words, default: uppercase): Operation to perform
- `prefix` (STRING, optional, default: ""): Text to prepend
- `suffix` (STRING, optional, default: ""): Text to append

**Outputs:**
- `processed_text` (STRING): The processed result

**Operations:**
- **uppercase:** Converts text to uppercase
- **lowercase:** Converts text to lowercase
- **reverse:** Reverses the text
- **count_words:** Returns word count

---

### 6. **WildcardThing**
- **Name:** `Wildcard Thing`
- **Category:** `MyCustomNodes/WildcardThing`
- **Description:** Crawls the wildcard directory and provides access to wildcard files via REST API.

**Inputs:**
- `loras` (STRING, required, forceInput): Pass-through input

**Outputs:**
- `path` (STRING): The input path

**Features:**
- Scans `{user_directory}/wildcards/` recursively
- Strips file extensions from paths
- Normalizes path separators to forward slashes
- Exposes REST endpoint `/stupid/get_paths3` for path retrieval
- Returns all available wildcard paths as JSON

---

### 7. **CutByMask**
- **Name:** `Cut By Mask`
- **Category:** Image Processing
- **Description:** Cuts images to the bounding box defined by a mask, with optional resizing.

**Features:**
- Extracts bounding box from mask
- Supports force resizing to specific dimensions
- Handles mask mapping for batch operations
- Tensor conversion utilities for image/mask data

**Utility Functions:**
- `tensor2rgb()`: Converts tensor to RGB format
- `tensor2mask()`: Extracts mask from tensor
- `tensor2rgba()`: Converts tensor to RGBA format

**Inputs:**
- Images and masks as torch tensors
- Optional resize dimensions

---

### 8. **ReadTextFile**
- **Name:** `ReadTextFile`
- **Category:** `stupid/text`
- **Description:** Reads and returns text content from files with multiple encoding options.

**Inputs:**
- `file_path` (STRING, required): Path to the file to read
- `encoding` (Choice: utf-8 | ascii | latin-1 | cp1252, default: utf-8): File encoding
- `strip_whitespace` (BOOLEAN, default: True): Whether to strip whitespace
- `fallback_text` (STRING, default: "File not found or could not be read"): Error fallback

**Outputs:**
- `text_content` (STRING): The file contents

**Features:**
- Validates file existence before reading
- Supports multiple text encodings
- Optional whitespace trimming
- Error handling with fallback text

---

### 9. **GetCharaClass** (Get Characters)
- **Name:** `Get Characters`
- **Category:** `MyCustomNodes/Get Characters`
- **Description:** Extracts character tags from wildcard files, useful for character-based LoRA selection.

**Features:**
- Scans `{user_directory}/wildcards/chara/` directory
- Filters out "danny" entries
- Extracts character tags from file contents
- Creates mapping of character names to their prompt lines
- Returns dictionary with character: prompt mapping

**Special Cases:**
- Includes "None" option with empty value
- Filters out LoRA syntax tokens (< and >)
- Returns first matching tag per file

---

### 10. **ImageSelector**
- **Name:** `image selector`
- **Category:** `image`
- **Description:** Selects specific images from a batch using index notation. Stolen from SLAPaper/ComfyUI-Image-Selector.

**Inputs:**
- `images` (IMAGE tensor): Batch of images [N, C, H, W]
- `selected_indexes` (STRING, default: "1,2,3"): Indexes to select (1-based)

**Outputs:**
- (IMAGE): Selected images tensor

**Index Format:**
- Single index: `1,3,5` (selects 1st, 3rd, 5th images)
- Range: `1:5` (selects 1st through 4th, right excluded)
- Mixed: `1,3:5,7` (combines single and range)

---

### 11. **ImageDuplicator**
- **Name:** `image duplicator`
- **Category:** `image`
- **Description:** Duplicates/repeats images in a batch.

**Features:**
- Repeats image tensors
- Works with batch operations

---

### 12. **LatentSelector**
- **Name:** `latent selector`
- **Category:** `latent`
- **Description:** Selects specific latents from a batch using index notation.

**Inputs:**
- `latents` (LATENT tensor): Batch of latents
- `selected_indexes` (STRING): Indexes to select (1-based)

**Index Format:** Same as ImageSelector

---

### 13. **LatentDuplicator**
- **Name:** `latent duplicator`
- **Category:** `latent`
- **Description:** Duplicates/repeats latents in a batch.

**Features:**
- Repeats latent tensors
- Works with batch operations

---

## File Structure

```
Nodes/
├── LorasToPath.py          # LoRA path extraction
├── DataGetter.py           # Graph data extraction
├── PromptToHash.py         # Prompt hashing
├── Lora_to_path_pp.py      # CSV-based LoRA lookup
├── SimpleTextProcessor.py  # Text operations
├── WildcardThing.py        # Wildcard management
├── CutByMask.py            # Image mask cutting
├── ReadTextFile.py         # File reading
├── getChara.py             # Character extraction
└── selectors.py            # Image/Latent selectors & duplicators
```

## Category Organization

- **MyCustomNodes/LorasToPath:** LoRA processing
- **MyCustomNodes/WildcardThing:** Wildcard handling
- **MyCustomNodes/Get Characters:** Character management
- **stupid/text:** Text operations (SimpleTextProcessor, ReadTextFile)
- **image:** Image manipulation (ImageSelector, ImageDuplicator, CutByMask)
- **latent:** Latent operations (LatentSelector, LatentDuplicator)

## Data Files

The extension uses data files located in the `data/` directory:
- `lora_sorted.csv`: Sorted LoRA character database for LoraToPathPP
- `danny_chara.txt`, `danny_filtered.txt`: Character data files
- `lora.csv`, `lora_trigger_core_tags*.csv`: LoRA metadata
