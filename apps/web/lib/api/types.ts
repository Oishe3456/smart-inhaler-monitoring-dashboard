/** Short names for the generated contract types. Never write these shapes by hand. */
import type { components } from "@/types/api";

type Schemas = components["schemas"];

export type AggregateMode = Schemas["AggregateMode"];
export type AirflowRating = Schemas["AirflowRating"];
export type DeviceState = Schemas["DeviceState"];
export type Metric = Schemas["Metric"];
export type RiskLevel = Schemas["RiskLevel"];
export type SourceType = Schemas["SourceType"];
export type TechniqueOutcome = Schemas["TechniqueOutcome"];
export type ValidationStatus = Schemas["ValidationStatus"];

export type DeviceList = Schemas["DeviceList"];
export type DeviceStatus = Schemas["DeviceOut"];
export type Health = Schemas["Health"];
export type ModuleProvenance = Schemas["ModuleProvenance"];
export type Overview = Schemas["Overview"];
export type PatientSummary = Schemas["PatientSummary"];
export type Scenario = Schemas["ScenarioOut"];
export type ScenarioActivated = Schemas["ScenarioActivated"];
export type SessionDetail = Schemas["SessionDetail"];
export type SessionSummary = Schemas["SessionSummary"];

/** The four modules that carry data records. */
export type ModuleKey = keyof Schemas["SessionModules"];
