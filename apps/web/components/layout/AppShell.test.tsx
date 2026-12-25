import { act, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it } from "vitest";

import { createDemoApi, page } from "@/test/api";
import { degraded, healthy, overview, patients, sessions } from "@/test/fixtures";
import { currentAddress, visit } from "@/test/navigation";

import { AppShell } from "./AppShell";

const [ses008, ses007, ses006] = sessions;

beforeEach(() => visit("/overview"));

function openShell(path = "/overview") {
  visit(path);
  render(
    <AppShell>
      <h1>Page</h1>
    </AppShell>,
  );
}

const banner = () => within(screen.getByRole("banner"));
const patientSelect = () => screen.getByRole("combobox", { name: "Patient" });
const sessionSelect = () => screen.getByRole("combobox", { name: "Session" });

async function choose(select: HTMLElement, option: RegExp) {
  const user = userEvent.setup();
  await user.click(select);
  await user.click(await screen.findByRole("option", { name: option }));
}

describe("header", () => {
  it("shows every required field for the newest session", async () => {
    createDemoApi();
    openShell();
    expect(await banner().findByText("SIMULATED")).toBeVisible();
    expect(banner().getByText("Smart Inhaler Monitoring Dashboard")).toBeVisible();
    expect(await banner().findByText("Online")).toBeVisible();
    await waitFor(() => expect(patientSelect()).toHaveTextContent("PAT-001"));
    await waitFor(() => expect(sessionSelect()).toHaveTextContent("SES-008"));
    expect(screen.getByText("Last synced").parentElement).toHaveTextContent(/09:31:05/);
  });

  it("says No data where nothing exists", async () => {
    createDemoApi([]);
    openShell();
    expect(await banner().findByText("NO DATA")).toBeVisible();
    await waitFor(() => expect(patientSelect()).toHaveTextContent("No data"));
    expect(sessionSelect()).toHaveTextContent("No data");
    expect(screen.getByText("Last synced").parentElement).toHaveTextContent("No data");
    expect(patientSelect()).toBeDisabled();
    expect(sessionSelect()).toBeDisabled();
  });

  it("does not call a mixed session real", async () => {
    const api = createDemoApi();
    api.on("/dashboard/overview?session_id=SES-008", overview(ses008, { data_mode: "MIXED" }));
    openShell();
    expect(await banner().findByText("MIXED – includes simulated data")).toBeVisible();
    expect(banner().queryByText("REAL")).not.toBeInTheDocument();
  });

  it("claims no data mode before the answer has arrived", async () => {
    const release = createDemoApi().hold("/dashboard/overview?session_id=SES-008");
    openShell();
    await waitFor(() => expect(sessionSelect()).toHaveTextContent("SES-008"));
    expect(banner().queryByText(/SIMULATED|REAL|NO DATA/)).not.toBeInTheDocument();
    release();
    expect(await banner().findByText("SIMULATED")).toBeVisible();
  });
});

describe("session selection", () => {
  it("puts the newest session into the address, so that a reload shows the same one", async () => {
    createDemoApi();
    openShell();
    await waitFor(() =>
      expect(currentAddress()).toBe("/overview?patient=PAT-001&session=SES-008"),
    );
  });

  it("opens the session named in the address without asking for the newest", async () => {
    const api = createDemoApi();
    openShell("/airflow?session=SES-007");
    await waitFor(() => expect(patientSelect()).toHaveTextContent("PAT-002"));
    expect(sessionSelect()).toHaveTextContent("SES-007");
    expect(api.requests).not.toContain("GET /sessions?page_size=1");
  });

  it("corrects an address that names the wrong patient for the session", async () => {
    createDemoApi();
    openShell("/overview?patient=PAT-002&session=SES-008");
    await waitFor(() =>
      expect(currentAddress()).toBe("/overview?patient=PAT-001&session=SES-008"),
    );
    expect(patientSelect()).toHaveTextContent("PAT-001");
  });

  it("offers only the sessions of the selected patient", async () => {
    createDemoApi();
    openShell();
    await waitFor(() => expect(sessionSelect()).toBeEnabled());
    await userEvent.click(sessionSelect());
    const options = await screen.findAllByRole("option");
    expect(options.map((option) => option.textContent)).toEqual([
      expect.stringContaining(ses008.session_id),
      expect.stringContaining(ses006.session_id),
    ]);
  });

  it("switches to another session of the same patient", async () => {
    createDemoApi();
    openShell("/environment");
    await waitFor(() => expect(sessionSelect()).toBeEnabled());
    await choose(sessionSelect(), /SES-006/);
    expect(currentAddress()).toBe("/environment?patient=PAT-001&session=SES-006");
    expect(sessionSelect()).toHaveTextContent("SES-006");
    expect(patientSelect()).toHaveTextContent("PAT-001");
  });

  it("opens the newest session of a newly selected patient", async () => {
    createDemoApi();
    openShell();
    await waitFor(() => expect(patientSelect()).toBeEnabled());
    await choose(patientSelect(), /PAT-002/);
    await waitFor(() =>
      expect(currentAddress()).toBe(`/overview?patient=PAT-002&session=${ses007.session_id}`),
    );
    expect(patientSelect()).toHaveTextContent("PAT-002");
  });

  it("looks up the newest session each time a patient is selected", async () => {
    createDemoApi();
    openShell();
    await waitFor(() => expect(patientSelect()).toBeEnabled());
    await choose(patientSelect(), /PAT-002/);
    await waitFor(() => expect(currentAddress()).toContain("SES-007"));

    createDemoApi([{ ...ses007, session_id: "SES-009" }, ...sessions]);
    act(() => visit("/overview?patient=PAT-001&session=SES-008"));
    await waitFor(() => expect(patientSelect()).toHaveTextContent("PAT-001"));
    await choose(patientSelect(), /PAT-002/);
    await waitFor(() => expect(currentAddress()).toContain("session="));
    expect(currentAddress()).toBe("/overview?patient=PAT-002&session=SES-009");
  });
});

describe("lists behind the selection", () => {
  const envelope = { error: { code: "INTERNAL_ERROR", message: "Something went wrong." } };

  it("are named when they could not be loaded, with a way to try again", async () => {
    const api = createDemoApi().on("/patients?page_size=200", envelope, 500);
    openShell();
    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent(/The list of patients could not be loaded.*Something went wrong/);
    expect(patientSelect()).toBeDisabled();

    api.on("/patients?page_size=200", page(patients));
    await userEvent.click(within(alert).getByRole("button", { name: "Try again" }));
    await waitFor(() => expect(patientSelect()).toBeEnabled());
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });

  it("are named together when both are missing", async () => {
    createDemoApi()
      .on("/patients?page_size=200", envelope, 500)
      .on("/sessions?patient_id=PAT-001&page_size=200", envelope, 500);
    openShell();
    expect(await screen.findByText(/The lists of patients and sessions could not/)).toBeVisible();
  });

  it("are not blamed when the address names an unknown patient", async () => {
    createDemoApi();
    openShell("/overview?patient=PAT-999");
    await waitFor(() => expect(sessionSelect()).toHaveTextContent("Unavailable"));
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });
});

describe("navigation", () => {
  it("lists the six pages, marks the current one and keeps the session", async () => {
    createDemoApi();
    openShell("/airflow?patient=PAT-001&session=SES-006");
    const links = within(screen.getByRole("navigation", { name: "Main" })).getAllByRole("link");
    expect(links.map((link) => link.textContent)).toEqual([
      "Overview",
      "Patient Risk",
      "Environment",
      "Airflow",
      "Technique",
      "Alerts & Notifications",
    ]);
    expect(links[3]).toHaveAttribute("aria-current", "page");
    expect(links.filter((link) => link.hasAttribute("aria-current"))).toHaveLength(1);
    expect(links[1]).toHaveAttribute("href", "/patient-risk?patient=PAT-001&session=SES-006");
  });

  it("offers the same pages in a drawer, which closes with Escape", async () => {
    createDemoApi();
    openShell();
    const user = userEvent.setup();
    const button = screen.getByRole("button", { name: "Open navigation" });
    await user.click(button);
    const drawer = await screen.findByRole("dialog", { name: "Navigation" });
    expect(within(drawer).getAllByRole("link")).toHaveLength(6);
    await user.keyboard("{Escape}");
    await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());
    expect(button).toHaveFocus();
  });

  it("lets keyboard users skip to the content", () => {
    createDemoApi();
    openShell();
    expect(screen.getByRole("link", { name: "Skip to content" })).toHaveAttribute(
      "href",
      "#content",
    );
    expect(screen.getByRole("main")).toHaveAttribute("id", "content");
  });
});

describe("outages", () => {
  it("keeps the last data, shows its time and recovers", async () => {
    const api = createDemoApi();
    openShell();
    expect(await banner().findByText("SIMULATED")).toBeVisible();
    await waitFor(() => expect(sessionSelect()).toBeEnabled());

    api.isDown = true;
    await choose(sessionSelect(), /SES-006/);
    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent(/API cannot be reached/);
    expect(banner().getByText("Offline")).toBeVisible();

    api.isDown = false;
    await userEvent.click(within(alert).getByRole("button", { name: "Try again" }));
    await waitFor(() => expect(screen.queryByRole("alert")).not.toBeInTheDocument());
    expect(await banner().findByText("Online")).toBeVisible();
    await waitFor(() => expect(sessionSelect()).toHaveTextContent("SES-006"));
    expect(await banner().findByText("SIMULATED")).toBeVisible();
  });

  it("notices a database outage at the first failed request, without waiting for the timer", async () => {
    const api = createDemoApi();
    openShell();
    await waitFor(() => expect(sessionSelect()).toBeEnabled());
    const envelope = { error: { code: "SERVICE_UNAVAILABLE", message: "No database." } };
    api.on("/system/health", degraded, 503);
    api.on("/dashboard/overview?session_id=SES-006", envelope, 503);
    await choose(sessionSelect(), /SES-006/);
    expect(await screen.findByRole("alert")).toHaveTextContent(/database is not available/);
  });

  it("claims nothing about patient, mode or time when it never reached the API", async () => {
    createDemoApi().isDown = true;
    openShell();
    await screen.findByRole("alert");
    expect(patientSelect()).toHaveTextContent("Unavailable");
    expect(sessionSelect()).toHaveTextContent("Unavailable");
    expect(banner().getByText("Data mode unknown")).toBeVisible();
    expect(screen.getByText("Last synced").parentElement).toHaveTextContent("Unavailable");
  });

  it("tells a database outage apart from an API outage", async () => {
    const api = createDemoApi();
    api.on("/system/health", degraded, 503);
    openShell();
    expect(await screen.findByRole("alert")).toHaveTextContent(/database is not available/);
    expect(banner().getByText("Online")).toBeVisible();

    api.on("/system/health", healthy);
    await userEvent.click(screen.getByRole("button", { name: "Try again" }));
    await waitFor(() => expect(screen.queryByRole("alert")).not.toBeInTheDocument());
  });
});

it("states on every page that this is a prototype", () => {
  createDemoApi();
  openShell();
  expect(screen.getByRole("contentinfo")).toHaveTextContent(/not a medical device/i);
});
