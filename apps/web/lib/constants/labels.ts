import type { DeviceState, Metric, SourceType, ValidationStatus } from "@/lib/api/types";

export const METRIC_LABELS: Record<Metric, string> = {
  TEMPERATURE: "Temperature",
  HUMIDITY: "Humidity",
  PM25: "PM2.5",
  PM10: "PM10",
  NO2: "NO₂",
  SO2: "SO₂",
  CO: "CO",
  AQI: "AQI",
};

export const SOURCE_TYPE_LABELS: Record<SourceType, string> = {
  DEMO: "Demo provider",
  ESP32: "ESP32 device",
  ML_MODEL: "ML model",
  CV: "Computer vision",
  AIRFLOW: "Airflow sensor",
};

export const VALIDATION_LABELS: Record<ValidationStatus, string> = {
  UNVALIDATED: "Unvalidated",
  VALIDATED: "Validated",
  SUSPECT: "Suspect",
};

export const DEVICE_STATE_LABELS: Record<DeviceState, string> = {
  ONLINE: "Online",
  OFFLINE: "Offline",
  UNKNOWN: "Unknown",
};
