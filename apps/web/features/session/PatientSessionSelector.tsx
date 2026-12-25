"use client";

import { cn } from "cn";
import { useId } from "react";

import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import type { SessionSummary } from "@/lib/api/types";
import { formatDateTime } from "@/lib/format";

import { useSession } from "./SessionProvider";

interface PickerProps {
  label: string;
  /** Selected ID. Shown even before the options have arrived. */
  value: string | null;
  /** Text next to the selected ID. */
  detail?: string;
  options: { id: string; detail: string }[] | undefined;
  isEmpty: boolean;
  isLoading: boolean;
  onChange: (id: string) => void;
}

function Picker({ label, value, detail, options, isEmpty, isLoading, onChange }: PickerProps) {
  const id = useId();
  let placeholder = `Choose ${label.toLowerCase()}`;
  if (isEmpty) placeholder = "No data";
  else if (isLoading) placeholder = "Loading…";
  else if (!options) placeholder = "Unavailable";
  return (
    <div className="grid min-w-0 gap-1 md:flex md:items-center md:gap-2">
      <label htmlFor={id} className="text-sm font-semibold">
        {label}
      </label>
      <Select value={value ?? ""} onValueChange={onChange} disabled={!options?.length}>
        <SelectTrigger id={id} className="w-full md:max-w-72">
          <SelectValue placeholder={placeholder}>
            <Choice id={value ?? ""} detail={detail} detailClassName="max-md:hidden" />
          </SelectValue>
        </SelectTrigger>
        <SelectContent>
          {options?.map((option) => (
            <SelectItem key={option.id} value={option.id}>
              <Choice id={option.id} detail={option.detail} />
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </div>
  );
}

interface ChoiceProps {
  id: string;
  detail?: string;
  detailClassName?: string;
}

function Choice({ id, detail, detailClassName }: ChoiceProps) {
  return (
    <>
      <span translate="no" className="font-semibold tabular-nums">
        {id}
      </span>
      {detail && <span className={cn("text-muted-foreground", detailClassName)}> {detail}</span>}
    </>
  );
}

function describe(session: SessionSummary): string {
  const scenario = session.scenario_key?.replaceAll("_", " ");
  return scenario
    ? `${formatDateTime(session.started_at)}, ${scenario}`
    : formatDateTime(session.started_at);
}

export function PatientSessionSelector() {
  const {
    patientId,
    sessionId,
    hasNoSessions,
    patients,
    sessions,
    overview,
    openPatient,
    openSession,
  } = useSession();
  const patientItems = patients.data?.items;
  const sessionItems = sessions.data?.items;
  const patient = patientItems?.find((item) => item.patient_id === patientId);
  const session = sessionItems?.find((item) => item.session_id === sessionId);

  return (
    <div className="grid min-w-0 grid-cols-2 gap-3 md:flex md:gap-5">
      <Picker
        label="Patient"
        value={patientId}
        detail={patient?.display_name}
        options={patientItems?.map((item) => ({ id: item.patient_id, detail: item.display_name }))}
        isEmpty={patientItems?.length === 0}
        isLoading={patients.isLoading || overview.isLoading}
        onChange={openPatient}
      />
      <Picker
        label="Session"
        value={sessionId}
        detail={session && formatDateTime(session.started_at)}
        options={sessionItems?.map((item) => ({ id: item.session_id, detail: describe(item) }))}
        isEmpty={hasNoSessions}
        isLoading={overview.isLoading || sessions.isLoading}
        onChange={(id) => openSession(patientId, id)}
      />
    </div>
  );
}
