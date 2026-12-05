// don't touch this file, it's just a helper for settings extensions
// this file is MAGIC
import z from "zod";
import { app } from "../../scripts/app.js";

export type SettingDef = {
  type: "boolean" | "text" | "number" | "url";
  default: boolean | string | number;
  label: string;
  category: string;
};

export const buildSchemaField = (def: SettingDef) => {
  if (def.type === "boolean") {
    return z.boolean().default(def.default as boolean);
  } else if (def.type === "number") {
    return z.number().default(def.default as number);
  } else if (def.type === "url") {
    return z
      .string()
      .url()
      .default(def.default as string);
  } else {
    return z.string().default(def.default as string);
  }
};

export type SchemaFieldType<T extends SettingDef> = T["type"] extends "boolean"
  ? z.ZodDefault<z.ZodBoolean>
  : T["type"] extends "number"
    ? z.ZodDefault<z.ZodNumber>
    : T["type"] extends "url"
      ? z.ZodDefault<z.ZodURL>
      : z.ZodDefault<z.ZodString>;

export const createSettingsSchema = <T extends Record<string, SettingDef>>(
  settingsDef: T,
) => {
  return z.object(
    Object.fromEntries(
      Object.entries(settingsDef).map(([key, def]) => [
        key,
        buildSchemaField(def),
      ]),
    ) as {
      [K in keyof T]: SchemaFieldType<T[K]>;
    },
  );
};

export const createSettingsExtension = <T extends Record<string, SettingDef>>(
  settingsDef: T,
  extensionShort: string,
) => {
  return Object.entries(settingsDef).map(([key, def]) => ({
    id: `${extensionShort}.${def.category}.${key}`,
    name: def.label,
    defaultValue: def.default,
    type: def.type,
  }));
};

export const createSettingsGetter = <
  T extends Record<string, SettingDef>,
  S extends z.ZodObject<any>,
>(
  settingsDef: T,
  schema: S,
  extensionShort: string,
) => {
  return (): z.infer<S> => {
    const raw = Object.fromEntries(
      Object.keys(settingsDef).map((key) => [
        key,
        app.extensionManager.setting.get(`${extensionShort}.v1.${key}`),
      ]),
    );
    return schema.parse(raw);
  };
};
