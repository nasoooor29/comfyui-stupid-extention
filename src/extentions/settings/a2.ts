import z, { number } from "zod";
import { app } from "../../scripts/app.js";
import { CONSTS } from "types/consts";

const SETTINGS_DEF = {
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
} as const;

const buildSchemaField = (
  def: (typeof SETTINGS_DEF)[keyof typeof SETTINGS_DEF],
) => {
  if (def.type === "boolean") {
    return z.boolean().default(def.default as boolean);
  } else if (def.type === "number") {
    return z.number().default(def.default as number);
  } else if (def.type === "url") {
    return z.url().default(def.default as string);
  } else {
    return z.string().default(def.default as string);
  }
};

type SchemaFieldType<
  T extends (typeof SETTINGS_DEF)[keyof typeof SETTINGS_DEF],
> = T["type"] extends "boolean"
  ? z.ZodDefault<z.ZodBoolean>
  : T["type"] extends "number"
    ? z.ZodDefault<z.ZodNumber>
    : T["type"] extends "url"
      ? z.ZodDefault<z.ZodString>
      : z.ZodDefault<z.ZodString>;

export const settingsSchema = z.object(
  Object.fromEntries(
    Object.entries(SETTINGS_DEF).map(([key, def]) => [
      key,
      buildSchemaField(def),
    ]),
  ) as {
    [K in keyof typeof SETTINGS_DEF]: SchemaFieldType<(typeof SETTINGS_DEF)[K]>;
  },
);

export type Settings = z.infer<typeof settingsSchema>;

app.registerExtension({
  name: CONSTS.MAIN_EXTENSION_ID,
  settings: Object.entries(SETTINGS_DEF).map(([key, def]) => ({
    id: `${CONSTS.MAIN_EXTENSION_SHORT}.v1.${key}`,
    name: def.label,
    defaultValue: def.default,
    type: def.type,
  })),
});

export const getSettings = (): Settings => {
  const raw = Object.fromEntries(
    Object.keys(SETTINGS_DEF).map((key) => [
      key,
      app.extensionManager.setting.get(
        `${CONSTS.MAIN_EXTENSION_SHORT}.v1.${key}`,
      ),
    ]),
  );

  return settingsSchema.parse(raw);
};

const s = getSettings();
s.stringSetting;
