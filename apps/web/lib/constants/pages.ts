import {
  Bell,
  HeartPulse,
  LayoutDashboard,
  type LucideIcon,
  ScanFace,
  Thermometer,
  Wind,
} from "lucide-react";

import type { ModuleKey } from "@/lib/api/types";

interface Page {
  title: string;
  href: string;
  icon: LucideIcon;
}

/** Every page of the dashboard, in navigation order. Module pages use the key of their module. */
export const PAGES: Record<"overview" | ModuleKey | "alerts", Page> = {
  overview: { title: "Overview", href: "/overview", icon: LayoutDashboard },
  risk: { title: "Patient Risk", href: "/patient-risk", icon: HeartPulse },
  environment: { title: "Environment", href: "/environment", icon: Thermometer },
  airflow: { title: "Airflow", href: "/airflow", icon: Wind },
  technique: { title: "Technique", href: "/technique", icon: ScanFace },
  alerts: { title: "Alerts & Notifications", href: "/alerts", icon: Bell },
};
