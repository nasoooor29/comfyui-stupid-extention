import z from "zod";
import { app } from "../../scripts/app.js";
import { CONSTS } from "types/consts";
import { SETTINGS_DEF } from "./definitions.js";
import {
  createSettingsSchema,
  createSettingsExtension,
  createSettingsGetter,
} from "./helpers.js";

export const settingsSchema = createSettingsSchema(SETTINGS_DEF);
export type Settings = z.infer<typeof settingsSchema>;

app.registerExtension({
  name: CONSTS.MAIN_EXTENSION_ID,
  settings: createSettingsExtension(SETTINGS_DEF, CONSTS.MAIN_EXTENSION_SHORT),
});
export const getSettings = createSettingsGetter(
  SETTINGS_DEF,
  settingsSchema,
  CONSTS.MAIN_EXTENSION_SHORT,
);
