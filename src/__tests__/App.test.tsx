import { beforeEach, describe, expect, it, vi } from "vitest";
import { act, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import App from "../App";
import type { ChannelProfile, Filter, StateDto } from "../types";

const mocks = vi.hoisted(() => {
  const windowMock = {
    onCloseRequested: vi.fn(async () => () => undefined),
    scaleFactor: vi.fn(async () => 1),
    outerPosition: vi.fn(async () => ({ x: 0, y: 0 })),
    innerSize: vi.fn(async () => ({ width: 1180, height: 860 })),
    isMaximized: vi.fn(async () => false),
    destroy: vi.fn(async () => undefined),
    setSize: vi.fn(async () => undefined),
    setPosition: vi.fn(async () => undefined),
    maximize: vi.fn(async () => undefined),
  };
  return {
    invoke: vi.fn(),
    listen: vi.fn(),
    open: vi.fn(),
    reveal: vi.fn(),
    windowMock,
    dragCallback: null as ((event: { payload: unknown }) => void) | null,
    automationCallback: null as ((event: { payload: unknown }) => void) | null,
  };
});

vi.mock("@tauri-apps/api/core", () => ({ invoke: mocks.invoke }));
vi.mock("@tauri-apps/api/event", () => ({ listen: mocks.listen }));
vi.mock("@tauri-apps/api/webview", () => ({
  getCurrentWebview: () => ({
    onDragDropEvent: async (callback: (event: { payload: unknown }) => void) => {
      mocks.dragCallback = callback;
      return () => undefined;
    },
  }),
}));
vi.mock("@tauri-apps/api/window", () => ({
  getCurrentWindow: () => mocks.windowMock,
}));
vi.mock("@tauri-apps/api/dpi", () => ({
  LogicalSize: class {
    constructor(
      public width: number,
      public height: number,
    ) {}
  },
  LogicalPosition: class {
    constructor(
      public x: number,
      public y: number,
    ) {}
  },
}));
vi.mock("@tauri-apps/plugin-dialog", () => ({ open: mocks.open }));
vi.mock("@tauri-apps/plugin-opener", () => ({
  revealItemInDir: mocks.reveal,
}));

function filters(count: number): Filter[] {
  return Array.from({ length: count }, (_, index) => ({
    band: index + 1,
    freq: String(100 + index * 100),
    gain: "0",
    q: "1",
    enabled: true,
  }));
}

function profile(name: string, count: number): ChannelProfile {
  return {
    name,
    file_path: count ? `C:/${name}.txt` : "",
    filters: filters(count),
    tags: [],
  };
}

function makeState(patch: Partial<StateDto> = {}, settingsPatch: Partial<StateDto["config"]["settings"]> = {}): StateDto {
  const profiles = [
    profile("Front Left", 10),
    profile("Front Right", 10),
    profile("Rear Left", 0),
    profile("Rear Right", 0),
    profile("Center", 0),
    profile("Subwoofer", 1),
  ];
  const base: StateDto = {
    config: {
      active_profile_idx: 0,
      profiles,
      calibration_points: [
        { x: 10, y: 10 },
        { x: 20, y: 10 },
        { x: 30, y: 10 },
        { x: 40, y: 10 },
      ],
      calibration_scheme: "first_last_max",
      channel_points: [],
      settings: {
        lang: "cs",
        theme: "dark",
        max_filters: 10,
        use_comma: false,
        order: "freq_q_gain",
        delay_ms: 100,
        countdown_sec: 3,
        nav_mode: "mouse",
        tab_mode: "filters",
        clear_mode: "ctrla",
        enter_after: true,
        lock_axis: true,
        auto_channel_switch: false,
        channel_limit: 0,
        write_order: [0, 1, 2, 3, 4, 5],
        ...settingsPatch,
      },
    },
    active_filters: profiles[0].filters,
    stats: { count: 10, min_freq: 100, max_freq: 1000, min_gain: 0, max_gain: 0 },
    curve: [
      { freq: 20, gain: 0 },
      { freq: 20000, gain: 0 },
    ],
    calibration_valid: true,
    automation_running: false,
    config_path: "C:/config.json",
    version: "2.0.0",
  };
  return {
    ...base,
    ...patch,
    config: {
      ...base.config,
      ...(patch.config ?? {}),
      settings: {
        ...base.config.settings,
        ...(patch.config?.settings ?? {}),
        ...settingsPatch,
      },
    },
  };
}

function installInvoke(state: StateDto) {
  let current = state;
  mocks.invoke.mockImplementation(async (command: string, args?: Record<string, unknown>) => {
    switch (command) {
      case "get_state":
        return current;
      case "update_settings": {
        const settings = (args?.settings ?? current.config.settings) as StateDto["config"]["settings"];
        current = { ...current, config: { ...current.config, settings } };
        return current;
      }
      case "select_channel": {
        const index = Number(args?.index ?? 0);
        current = {
          ...current,
          config: { ...current.config, active_profile_idx: index },
          active_filters: current.config.profiles[index]?.filters ?? [],
        };
        return current;
      }
      case "start_write":
      case "start_calibration":
      case "start_channel_calibration":
        current = { ...current, automation_running: true };
        return current;
      case "cancel_automation":
        current = { ...current, automation_running: false };
        return current;
      case "bulk_import":
        return { loaded: (args?.paths as string[] | undefined)?.length ?? 0, assigned: [], skipped: [], state: current };
      case "get_log_path":
        return null;
      default:
        return current;
    }
  });
  return () => current;
}

async function renderApp(state: StateDto = makeState()) {
  installInvoke(state);
  render(<App />);
  await screen.findByText("Import a analýza");
}

async function openWriteView() {
  await userEvent.click(screen.getByRole("button", { name: "Export do DSP" }));
}

describe("App UI", () => {
  beforeEach(() => {
    mocks.invoke.mockReset();
    mocks.listen.mockReset();
    mocks.open.mockReset();
    mocks.reveal.mockReset();
    mocks.dragCallback = null;
    mocks.listen.mockImplementation(async (_event: string, callback: (event: { payload: unknown }) => void) => {
      mocks.automationCallback = callback;
      return () => undefined;
    });
    mocks.open.mockResolvedValue(null);
    mocks.reveal.mockResolvedValue(undefined);
  });

  it("renders profiles and the channel order dialog", async () => {
    await renderApp();
    expect(screen.getByRole("button", { name: /Front Left/ })).toBeInTheDocument();
    expect(screen.getByLabelText("Kanály:")).toHaveValue(3);

    await userEvent.click(screen.getByRole("button", { name: "Pořadí zápisu" }));
    const dialog = screen.getByRole("dialog", { name: "Pořadí zápisu kanálů" });
    expect(within(dialog).getByText("Front Left")).toBeInTheDocument();
    expect(within(dialog).getAllByText("Bez filtrů").length).toBeGreaterThan(0);
  });

  it("moves a profile in the write order", async () => {
    await renderApp();
    await userEvent.click(screen.getByRole("button", { name: "Pořadí zápisu" }));
    await userEvent.click(screen.getAllByLabelText("Posunout později")[0]);
    await waitFor(() => {
      expect(mocks.invoke).toHaveBeenCalledWith(
        "update_settings",
        expect.objectContaining({
          settings: expect.objectContaining({ write_order: [1, 0, 2, 3, 4, 5] }),
        }),
      );
    });
  });

  it("changes the channel limit", async () => {
    await renderApp();
    fireEvent.change(screen.getByLabelText("Kanály:"), { target: { value: "2" } });
    await waitFor(() => {
      expect(mocks.invoke).toHaveBeenCalledWith(
        "update_settings",
        expect.objectContaining({
          settings: expect.objectContaining({ channel_limit: 2 }),
        }),
      );
    });
  });

  it("shows the overflow warning and continues with the wizard", async () => {
    await renderApp(makeState({}, { max_filters: 2 }));
    await openWriteView();
    await userEvent.click(screen.getByRole("button", { name: "Asistent: všechny kanály" }));
    const dialog = screen.getByRole("dialog", { name: "Varování ohledně počtu filtrů" });
    expect(within(dialog).getByText(/Front Left/)).toBeInTheDocument();
    await userEvent.click(within(dialog).getByRole("button", { name: "Pokračovat" }));
    await waitFor(() => {
      expect(mocks.invoke).toHaveBeenCalledWith("start_write", { scope: "all" });
    });
  });

  it("lists only the limited/ordered channels in the wizard", async () => {
    await renderApp(
      makeState(
        { config: { ...makeState().config, channel_points: [{ x: 1, y: 1 }, { x: 2, y: 2 }] } },
        { auto_channel_switch: true, channel_limit: 2 },
      ),
    );
    await openWriteView();
    await userEvent.click(screen.getByRole("button", { name: "Asistent: všechny kanály" }));
    const dialog = screen.getByRole("dialog", { name: "Asistent zápisu všech kanálů" });
    expect(within(dialog).getByText(/Front Left/)).toBeInTheDocument();
    expect(within(dialog).getByText(/Front Right/)).toBeInTheDocument();
    expect(within(dialog).queryByText(/Subwoofer/)).not.toBeInTheDocument();
    await userEvent.click(within(dialog).getByRole("button", { name: "Zapsat vše" }));
    await waitFor(() => {
      expect(mocks.invoke).toHaveBeenCalledWith("start_write", { scope: "all" });
    });
  });

  it("starts channel switching calibration", async () => {
    await renderApp();
    await openWriteView();
    await userEvent.click(screen.getByRole("button", { name: "Zkalibrovat přepínání kanálů (3)" }));
    await waitFor(() => {
      expect(mocks.invoke).toHaveBeenCalledWith("start_channel_calibration", { count: 3 });
    });
  });

  it("stops a running automation", async () => {
    await renderApp(makeState({ automation_running: true }));
    await openWriteView();
    await userEvent.click(screen.getByRole("button", { name: "Zastavit automatizaci" }));
    await waitFor(() => {
      expect(mocks.invoke).toHaveBeenCalledWith("cancel_automation");
    });
  });

  it("loads a single file through the browse dialog", async () => {
    await renderApp();
    mocks.open.mockResolvedValue("C:/picked.txt");
    await userEvent.click(screen.getByRole("button", { name: "Procházet…" }));
    await waitFor(() => {
      expect(mocks.invoke).toHaveBeenCalledWith("load_rew_file", { path: "C:/picked.txt" });
    });
  });

  it("imports multiple files and shows the summary", async () => {
    await renderApp();
    mocks.open.mockResolvedValue(["C:/a.txt", "C:/b.txt"]);
    mocks.invoke.mockImplementation(async (command: string) => {
      if (command === "bulk_import") {
        return {
          loaded: 2,
          assigned: [{ file: "a.txt", channel: "Front Left" }],
          skipped: [{ file: "b.txt", reason: "no_filters" }],
          state: makeState(),
        };
      }
      return makeState();
    });
    await userEvent.click(screen.getByRole("button", { name: "Hromadný import…" }));
    await waitFor(() => {
      expect(mocks.invoke).toHaveBeenCalledWith("bulk_import", {
        paths: ["C:/a.txt", "C:/b.txt"],
      });
    });
    const snackbar = await screen.findByRole("status");
    expect(snackbar).toHaveTextContent("Načteno 2 souborů");
    expect(snackbar).toHaveTextContent("a.txt");
  });

  it("handles a drag-and-drop drop event", async () => {
    await renderApp();
    await waitFor(() => expect(mocks.dragCallback).not.toBeNull());
    mocks.dragCallback?.({ payload: { type: "drop", paths: ["C:/drag.txt"] } });
    await waitFor(() => {
      expect(mocks.invoke).toHaveBeenCalledWith("load_rew_file", { path: "C:/drag.txt" });
    });
  });

  it("switches language and persists the setting", async () => {
    await renderApp();
    fireEvent.change(screen.getByLabelText("Jazyk rozhraní"), { target: { value: "en" } });
    await waitFor(() => {
      expect(mocks.invoke).toHaveBeenCalledWith(
        "update_settings",
        expect.objectContaining({ settings: expect.objectContaining({ lang: "en" }) }),
      );
    });
  });

  it("adds, edits and deletes a channel", async () => {
    await renderApp();

    await userEvent.click(screen.getByRole("button", { name: "Přidat nový kanál / profil" }));
    let dialog = screen.getByRole("dialog", { name: "Kanál" });
    await userEvent.type(within(dialog).getByLabelText("Název kanálu"), "Tweeter");
    await userEvent.type(
      within(dialog).getByLabelText("Zkratky / aliasy pro hromadný import"),
      "TWT",
    );
    await userEvent.click(within(dialog).getByRole("button", { name: "Uložit" }));
    await waitFor(() => {
      expect(mocks.invoke).toHaveBeenCalledWith("add_channel", {
        name: "Tweeter",
        tags: "TWT",
      });
    });

    await userEvent.click(screen.getByRole("button", { name: "Upravit název / zkratky kanálu" }));
    dialog = screen.getByRole("dialog", { name: "Kanál" });
    await userEvent.click(within(dialog).getByRole("button", { name: "Uložit" }));
    await waitFor(() => {
      expect(mocks.invoke).toHaveBeenCalledWith(
        "update_channel",
        expect.objectContaining({ index: 0 }),
      );
    });

    await userEvent.click(screen.getByRole("button", { name: "Smazat aktuálně vybraný kanál" }));
    dialog = screen.getByRole("dialog", { name: "Smazat kanál" });
    await userEvent.click(within(dialog).getByRole("button", { name: "Smazat" }));
    await waitFor(() => {
      expect(mocks.invoke).toHaveBeenCalledWith("delete_channel", { index: 0 });
    });
  });

  it("switches channels from the channel bar", async () => {
    await renderApp();
    await userEvent.click(screen.getByRole("button", { name: /Front Right/ }));
    await waitFor(() => {
      expect(mocks.invoke).toHaveBeenCalledWith("select_channel", { index: 1 });
    });
  });

  it("starts grid calibration", async () => {
    await renderApp();
    await openWriteView();
    await userEvent.click(screen.getByRole("button", { name: "Spustit kalibraci myši (4 body)" }));
    await waitFor(() => {
      expect(mocks.invoke).toHaveBeenCalledWith("start_calibration");
    });
  });

  it("changes DSP write settings", async () => {
    await renderApp();
    await openWriteView();
    fireEvent.change(screen.getByLabelText("Max. počet filtrů (1–31):"), {
      target: { value: "12" },
    });
    await waitFor(() => {
      expect(mocks.invoke).toHaveBeenCalledWith(
        "update_settings",
        expect.objectContaining({ settings: expect.objectContaining({ max_filters: 12 }) }),
      );
    });

    fireEvent.change(screen.getByLabelText("Prodleva / pauza (ms):"), {
      target: { value: "150" },
    });
    await waitFor(() => {
      expect(mocks.invoke).toHaveBeenCalledWith(
        "update_settings",
        expect.objectContaining({ settings: expect.objectContaining({ delay_ms: 150 }) }),
      );
    });

    fireEvent.change(screen.getByLabelText("Prodleva před zápisem kanálu (s):"), {
      target: { value: "5" },
    });
    await waitFor(() => {
      expect(mocks.invoke).toHaveBeenCalledWith(
        "update_settings",
        expect.objectContaining({ settings: expect.objectContaining({ countdown_sec: 5 }) }),
      );
    });

    await userEvent.click(screen.getByRole("button", { name: "Klávesnice (TAB)" }));
    await waitFor(() => {
      expect(mocks.invoke).toHaveBeenCalledWith(
        "update_settings",
        expect.objectContaining({ settings: expect.objectContaining({ nav_mode: "keyboard" }) }),
      );
    });
  });

  it("starts the active-profile write", async () => {
    await renderApp();
    await openWriteView();
    await userEvent.click(screen.getByRole("button", { name: "Zapsat aktivní profil" }));
    await waitFor(() => {
      expect(mocks.invoke).toHaveBeenCalledWith("start_write", { scope: "active" });
    });
  });

  it("shows automation/calibration events and failures", async () => {
    await renderApp();
    await waitFor(() => expect(mocks.automationCallback).not.toBeNull());

    act(() => {
      mocks.automationCallback?.({
        payload: { type: "calibration_step", index: 0, total: 4, seconds_left: 3 },
      });
    });
    expect(await screen.findByText(/Krok 1\/4/)).toBeInTheDocument();

    act(() => {
      mocks.automationCallback?.({
        payload: {
          type: "failed",
          key: "status.calibration_failed",
          params: { error: "calibration failed" },
        },
      });
    });
    expect(await screen.findByText(/calibration failed/)).toBeInTheDocument();

    act(() => {
      mocks.automationCallback?.({
        payload: { type: "failed", key: "status.failed", params: { error: "write failed" } },
      });
    });
    expect(await screen.findByText(/write failed/)).toBeInTheDocument();

    act(() => {
      mocks.automationCallback?.({ payload: { type: "cancelled", reason: "failsafe" } });
    });
    expect(await screen.findByText(/Failsafe/)).toBeInTheDocument();
  });

  it("shows an error snackbar when a file cannot be loaded", async () => {
    await renderApp();
    mocks.open.mockResolvedValue("C:/broken.txt");
    mocks.invoke.mockImplementation(async (command: string) => {
      if (command === "get_state") return makeState();
      if (command === "load_rew_file") throw new Error("read failed");
      return makeState();
    });
    await userEvent.click(screen.getByRole("button", { name: "Procházet…" }));
    expect(await screen.findByText("read failed")).toBeInTheDocument();
  });
});
