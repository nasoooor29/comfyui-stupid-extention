import { SettingDef } from "./helpers";

export const SETTINGS_DEF = {
  booleanSetting: {
    type: "boolean",
    default: true,
    label: "General Settings",
  },
  stringSetting: {
    type: "text",
    default: "default",
    label: "String Setting",
  },
  numberSetting: {
    type: "number",
    default: 0,
    label: "Number Setting",
  },
  urlSetting: {
    type: "url",
    default: "http://example.com",
    label: "URL Setting",
  },
} satisfies Record<string, SettingDef>;
