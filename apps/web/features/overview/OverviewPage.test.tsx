import { act, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it } from "vitest";

import { SessionProvider } from "@/features/session/SessionProvider";
import { createDemoApi } from "@/test/api";
import { onlineDevice, overview, sessionDetail, sessions } from "@/test/fixtures";
import { currentAddress, usePathname, visit } from "@/test/navigation";

import { OverviewPage } from "./OverviewPage";

beforeEach(() => visit("/overview"));

/** As in the application, the page disappears when the address leads to another one. */
function OverviewRoute() {
  return usePathname() === "/overview" ? <OverviewPage /> : null;
}

function openOverview() {
  render(
    <SessionProvider>
      <OverviewRoute />
    </SessionProvider>,
  );
}

const fact = (name: string) => screen.getByText(name, { selector: "dt" }).nextElementSibling;

it("summarises each module with its own provenance and a link that keeps the session", async () => {
  createDemoApi();
  openOverview();
  const risk = await screen.findByRole("article", { name: "Patient Risk" });
  expect(within(risk).getByText("Low risk")).toBeVisible();
  expect(within(risk).getByText("SIMULATED")).toBeVisible();
  expect(within(risk).getByText("SRC-DEMO-RISK")).toBeVisible();
  await waitFor(() =>
    expect(within(risk).getByRole("link")).toHaveAttribute(
      "href",
      "/patient-risk?patient=PAT-001&session=SES-008",
    ),
  );
  expect(screen.getAllByRole("article")).toHaveLength(4);
});

it("does not present unevaluated alerts as zero alerts", async () => {
  createDemoApi();
  openOverview();
  await screen.findByRole("article", { name: "Patient Risk" });
  for (const name of ["Active alerts", "Buzzer"]) {
    expect(fact(name)).toHaveTextContent("Not evaluated");
    // The first rules arrive with the environment module (IMPLEMENTATION_ROADMAP.md, C-05)
    expect(fact(name)).toHaveTextContent("start with milestone M5");
  }
});

it("shows alerts and buzzer once the API evaluates them", async () => {
  createDemoApi().on(
    "/dashboard/overview?session_id=SES-008",
    overview(sessions[0], { active_alerts: 2, buzzer_on: true }),
  );
  openOverview();
  await screen.findByRole("article", { name: "Patient Risk" });
  expect(fact("Active alerts")).toHaveTextContent("2");
  expect(fact("Buzzer")).toHaveTextContent("On");
});

it("shows the state of the device that belongs to this session", async () => {
  const detail = sessionDetail(sessions[0]);
  detail.modules.environment.source!.source_id = "SRC-DEMO-ENV-OFFLINE";
  createDemoApi()
    .on("/sessions/SES-008", detail)
    .on("/devices/status", {
      items: [
        onlineDevice,
        { ...onlineDevice, source_id: "SRC-DEMO-ENV-OFFLINE", state: "OFFLINE" },
      ],
    });
  openOverview();
  await screen.findByRole("article", { name: "Environment" });
  await waitFor(() => expect(fact("Environment device")).toHaveTextContent("Offline"));
  expect(fact("Environment device")).toHaveTextContent(/09:30:00/);
  expect(screen.getByRole("article", { name: "Environment" })).toHaveTextContent(/device offline/i);
});

describe("environment device", () => {
  const card = () => screen.getByRole("article", { name: "Environment" });
  const device = () => fact("Environment device");

  it("does not hold back the other results while its state is loading", async () => {
    const release = createDemoApi().hold("/devices/status");
    openOverview();
    expect(await screen.findByRole("article", { name: "Patient Risk" })).toBeVisible();
    expect(screen.queryByRole("article", { name: "Environment" })).not.toBeInTheDocument();
    expect(device()).toHaveTextContent("Loading");
    release();
    await waitFor(() => expect(device()).toHaveTextContent("Online"));
    expect(card()).toBeVisible();
  });

  it("is not called online after a failed reload", async () => {
    const api = createDemoApi();
    openOverview();
    await waitFor(() => expect(device()).toHaveTextContent("Online"));

    const envelope = {
      error: { code: "INTERNAL_ERROR", message: "Something went wrong.", request_id: "req-9" },
    };
    api.on("/devices/status", envelope, 500);
    await userEvent.click(screen.getByRole("button", { name: "Refresh" }));
    await waitFor(() => expect(device()).toHaveTextContent(/Unknown.*Last seen.*09:30:00/));
    expect(card()).toHaveTextContent(/device state unknown/i);
    const alert = screen.getByRole("alert");
    expect(alert).toHaveTextContent(/device state could not be loaded.*went wrong.*req-9/);

    api.on("/devices/status", { items: [onlineDevice] });
    await userEvent.click(within(alert).getByRole("button", { name: "Try again" }));
    await waitFor(() => expect(device()).toHaveTextContent("Online"));
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });

  it("is not called online during an outage, which the banner of the shell explains", async () => {
    const api = createDemoApi();
    openOverview();
    await waitFor(() => expect(device()).toHaveTextContent("Online"));
    api.isDown = true;
    // Coming back to the browser tab checks the connection.
    act(() => void document.dispatchEvent(new Event("visibilitychange")));
    await waitFor(() => expect(device()).toHaveTextContent("Unknown"));
    expect(card()).toHaveTextContent(/device state unknown/i);
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });
});

describe("demo scenarios", () => {
  const activation = "POST /demo/scenarios/high_risk/activate";

  it("marks the scenario of the open session", async () => {
    createDemoApi();
    openOverview();
    const current = await screen.findByText("All values normal");
    await waitFor(() => expect(current.closest("li")).toHaveTextContent("Open now"));
    expect(screen.getByText("High risk score").closest("li")).not.toHaveTextContent("Open now");
  });

  it("loads a scenario and opens the session it created", async () => {
    const created = { ...sessions[1], session_id: "SES-009" };
    const api = createDemoApi([created, ...sessions]);
    api.on("/sessions?page_size=1", { items: [sessions[0]], page: 1, page_size: 1, total: 3 });
    api.on(activation, { session_id: "SES-009", patient_id: "PAT-002" }, 201);
    openOverview();
    await userEvent.click(await screen.findByRole("button", { name: "Load High risk score" }));
    await waitFor(() =>
      expect(currentAddress()).toBe("/overview?patient=PAT-002&session=SES-009"),
    );
    expect(await screen.findByRole("status")).toHaveTextContent("Session SES-009 is open");
  });

  it("cannot be started twice while it is loading", async () => {
    const api = createDemoApi();
    api.on(activation, { session_id: "SES-007", patient_id: "PAT-002" }, 201);
    const release = api.hold("/demo/scenarios/high_risk/activate", "POST");
    openOverview();
    const user = userEvent.setup();
    const button = await screen.findByRole("button", { name: "Load High risk score" });
    await user.click(button);
    await user.click(button);
    expect(screen.getByRole("button", { name: "Load All values normal" })).toBeDisabled();
    release();
    await waitFor(() => expect(currentAddress()).toContain("SES-007"));
    expect(api.requests.filter((request) => request === activation)).toHaveLength(1);
  });

  describe("when the user does something else while it loads", () => {
    async function startLoading() {
      const api = createDemoApi();
      api.on(activation, { session_id: "SES-007", patient_id: "PAT-002" }, 201);
      const release = api.hold("/demo/scenarios/high_risk/activate", "POST");
      openOverview();
      await waitFor(() => expect(currentAddress()).toContain("SES-008"));
      await userEvent.click(await screen.findByRole("button", { name: "Load High risk score" }));
      return { api, release };
    }

    it("keeps the session that was opened meanwhile and says what was created", async () => {
      const { release } = await startLoading();
      act(() => visit("/overview?patient=PAT-001&session=SES-006"));
      release();
      await waitFor(() =>
        expect(screen.getByRole("status")).toHaveTextContent(/SES-007 was created.*not opened/),
      );
      expect(currentAddress()).toBe("/overview?patient=PAT-001&session=SES-006");
    });

    it("stays on the page that was opened meanwhile", async () => {
      const { api, release } = await startLoading();
      act(() => visit("/airflow?patient=PAT-001&session=SES-008"));
      const reloads = () => api.requests.filter((request) => request.startsWith("GET /patients"));
      expect(reloads()).toHaveLength(1);
      release();
      await waitFor(() => expect(reloads()).toHaveLength(2));
      expect(currentAddress()).toBe("/airflow?patient=PAT-001&session=SES-008");
    });
  });

  it("opens the new session although the newest one was found only after the click", async () => {
    const api = createDemoApi();
    api.on(activation, { session_id: "SES-007", patient_id: "PAT-002" }, 201);
    const releaseNewest = api.hold("/sessions?page_size=1");
    const releaseActivation = api.hold("/demo/scenarios/high_risk/activate", "POST");
    openOverview();
    await userEvent.click(await screen.findByRole("button", { name: "Load High risk score" }));
    releaseNewest();
    await waitFor(() => expect(currentAddress()).toContain("SES-008"));
    releaseActivation();
    await waitFor(() =>
      expect(currentAddress()).toBe("/overview?patient=PAT-002&session=SES-007"),
    );
  });

  it("explains a failure and stays usable", async () => {
    createDemoApi();
    openOverview();
    await userEvent.click(await screen.findByRole("button", { name: "Load High risk score" }));
    expect(await screen.findByRole("alert")).toHaveTextContent(/High risk score.*not loaded/);
    expect(screen.getByRole("button", { name: "Load High risk score" })).toBeEnabled();
  });

  it("reveals an outage at once instead of waiting for the next health check", async () => {
    const api = createDemoApi();
    openOverview();
    await waitFor(() => expect(fact("Environment device")).toHaveTextContent("Online"));
    api.isDown = true;
    await userEvent.click(await screen.findByRole("button", { name: "Load High risk score" }));
    await waitFor(() => expect(fact("Environment device")).toHaveTextContent("Unknown"));
  });

  it("offers another attempt when the list could not be loaded", async () => {
    const api = createDemoApi();
    const scenarios = "/demo/scenarios";
    api.on(scenarios, { error: { code: "INTERNAL_ERROR", message: "Something went wrong." } }, 500);
    openOverview();
    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent(/Something went wrong/);
    api.on(scenarios, [{ key: "normal", title: "All values normal", description: "Low risk." }]);
    await userEvent.click(within(alert).getByRole("button", { name: "Try again" }));
    expect(await screen.findByRole("button", { name: "Load All values normal" })).toBeEnabled();
  });

  it("is absent when the API does not run in demo mode", async () => {
    createDemoApi().on("/demo/scenarios", { error: { code: "NOT_FOUND" } }, 404);
    openOverview();
    await screen.findByRole("article", { name: "Patient Risk" });
    expect(screen.queryByText("Demo scenarios")).not.toBeInTheDocument();
  });

  it("offers a way out of an empty database", async () => {
    createDemoApi([]);
    openOverview();
    expect(await screen.findByText("No sessions yet")).toBeVisible();
    expect(await screen.findByRole("button", { name: "Load All values normal" })).toBeEnabled();
  });
});
