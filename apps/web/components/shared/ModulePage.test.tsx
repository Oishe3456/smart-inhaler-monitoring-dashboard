import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, it } from "vitest";

import { SessionProvider } from "@/features/session/SessionProvider";
import { createDemoApi } from "@/test/api";
import { degraded, emptyModule, sessionDetail, sessions } from "@/test/fixtures";
import { currentAddress, visit } from "@/test/navigation";

import { ModulePage } from "./ModulePage";

function openModule(path = "/airflow?session=SES-008") {
  visit(path);
  render(
    <SessionProvider>
      <ModulePage module="airflow" description="Flow over time." plannedMilestone="M6" />
    </SessionProvider>,
  );
}

const fact = (name: string) => screen.getByText(name, { selector: "dt" }).nextElementSibling;

it("shows where the data of this module comes from", async () => {
  createDemoApi();
  openModule();
  const panel = await screen.findByRole("region", { name: "Data source" });
  expect(within(panel).getByText("SIMULATED")).toBeVisible();
  expect(fact("Source")).toHaveTextContent("SRC-DEMO-AIRFLOW");
  expect(fact("Type")).toHaveTextContent("Demo");
  expect(fact("Version")).toHaveTextContent("1.0.0");
  expect(fact("Validation")).toHaveTextContent("Unvalidated");
  expect(fact("Records")).toHaveTextContent("1");
  expect(fact("Last measured")).toHaveTextContent("09:30:00");
});

it("says plainly that the detailed view does not exist yet", async () => {
  createDemoApi();
  openModule();
  expect(await screen.findByText(/not built yet/i)).toBeVisible();
  expect(screen.getByText(/M6/)).toBeVisible();
});

it("explains a module without data instead of showing zeros", async () => {
  const detail = sessionDetail(sessions[0]);
  createDemoApi().on("/sessions/SES-008", {
    ...detail,
    modules: { ...detail.modules, airflow: emptyModule },
  });
  openModule();
  expect(await screen.findByText("No airflow data for this session")).toBeVisible();
  expect(screen.queryByText("Source", { selector: "dt" })).not.toBeInTheDocument();
});

it("explains an unknown session and leads back to the newest one", async () => {
  createDemoApi();
  openModule("/airflow?session=SES-999");
  expect(await screen.findByRole("heading", { name: "Airflow" })).toBeVisible();
  expect(await screen.findByText(/could not be opened/)).toBeVisible();
  await userEvent.click(screen.getByRole("button", { name: "Open the newest session" }));
  await waitFor(() =>
    expect(currentAddress()).toBe("/airflow?patient=PAT-001&session=SES-008"),
  );
});

it("explains an unknown patient and leads back to the newest session", async () => {
  const envelope = { error: { code: "PATIENT_NOT_FOUND", message: "Patient PAT-999 was not found." } };
  createDemoApi().on("/sessions?patient_id=PAT-999&page_size=1", envelope, 404);
  openModule("/airflow?patient=PAT-999");
  expect(await screen.findByRole("alert")).toHaveTextContent(
    /Patient PAT-999 was not found\. Check the ID in the address/,
  );
  await userEvent.click(screen.getByRole("button", { name: "Open the newest session" }));
  await waitFor(() =>
    expect(currentAddress()).toBe("/airflow?patient=PAT-001&session=SES-008"),
  );
});

it("announces that it is loading", async () => {
  const release = createDemoApi().hold("/sessions/SES-008");
  openModule();
  expect(screen.getByRole("status")).toHaveTextContent("Loading");
  release();
  await screen.findByRole("region", { name: "Data source" });
  expect(screen.queryByRole("status")).not.toBeInTheDocument();
});

it("limits a failure to the content and offers a retry", async () => {
  const api = createDemoApi();
  const envelope = { error: { code: "INTERNAL_ERROR", message: "Something went wrong.", request_id: "req-7" } };
  api.on("/sessions/SES-008", envelope, 500);
  openModule();
  expect(await screen.findByRole("alert")).toHaveTextContent(/Something went wrong.*req-7/);

  api.on("/sessions/SES-008", sessionDetail(sessions[0]));
  await userEvent.click(screen.getByRole("button", { name: "Try again" }));
  expect(await screen.findByRole("region", { name: "Data source" })).toBeVisible();
});

it("leaves the explanation to the outage banner while the database is down", async () => {
  const api = createDemoApi();
  const envelope = { error: { code: "SERVICE_UNAVAILABLE", message: "No database." } };
  api.on("/system/health", degraded, 503).on("/sessions/SES-008", envelope, 503);
  openModule();
  expect(await screen.findByText(/as soon as the connection is back/)).toBeVisible();
  expect(screen.queryByRole("button", { name: "Try again" })).not.toBeInTheDocument();
  expect(screen.queryByText(/No database/)).not.toBeInTheDocument();
});

it("says so when no session exists at all", async () => {
  createDemoApi([]);
  openModule("/airflow");
  expect(await screen.findByText("No sessions yet")).toBeVisible();
});

it("keeps the last data when a refresh fails, and says so", async () => {
  const api = createDemoApi();
  openModule();
  await screen.findByRole("region", { name: "Data source" });
  const envelope = { error: { code: "INTERNAL_ERROR", message: "Something went wrong.", request_id: "req-8" } };
  api.on("/sessions/SES-008", envelope, 500);
  await userEvent.click(screen.getByRole("button", { name: "Refresh" }));
  expect(await screen.findByText(/could not be refreshed/)).toHaveTextContent(/Something went wrong/);
  expect(screen.getByRole("region", { name: "Data source" })).toBeVisible();
});
