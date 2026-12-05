import { SettingDef } from "./helpers";

export const SETTINGS_DEF = {
  booleanSetting: {
    type: "boolean",
    default: true,
    label: "General Settings",
    category: "General",
  },
  stringSetting: {
    type: "text",
    default: "default",
    label: "String Setting",
    category: "General",
  },
  numberSetting: {
    type: "number",
    default: 0,
    label: "Number Setting",
    category: "General",
  },
  urlSetting: {
    type: "url",
    default: "http://example.com",
    label: "URL Setting",
    category: "General",
  },
  dirsToGetLastOutputsFrom: {
    type: "text",
    default: "ill/chara,adetailer,upscaled,ill/hashes,random",
    label: "Directories to Get Last Outputs From",
    category: "Latest Outputs",
  },
  numberOfLatestImagesToShow: {
    type: "number",
    default: 5,
    label: "Number of Latest Images to Show",
    category: "Latest Outputs",
  },
} satisfies Record<string, SettingDef>;
