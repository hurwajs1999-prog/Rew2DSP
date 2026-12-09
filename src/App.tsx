import {
  useCallback,
  useEffect,
  useMemo,
  useRef,
  useState,
  type CSSProperties,
} from "react";
import { invoke } from "@tauri-apps/api/core";
import { listen } from "@tauri-apps/api/event";
import { open } from "@tauri-apps/plugin-dialog";
import { revealItemInDir } from "@tauri-apps/plugin-opener";
import { getCurrentWebview } from "@tauri-apps/api/webview";
import { getCurrentWindow } from "@tauri-apps/api/window";
import { LogicalPosition, LogicalSize } from "@tauri-apps/api/dpi";import { Button, IconButton } from "./components/Button";
import { Card } from "./components/Card";
import { Chart } from "./components/Chart";
import { Icon } from "./components/Icon";
import { Modal } from "./components/Modal";
import { t } from "./i18n";
import type {
  AutomationEvent,
  ChannelProfile,
  DialogState,
  ImportSummary,
  Lang,
  Point,
  Settings,
  StateDto,
  StatusKind,
} from "./types";
import logo from "./assets/Rew2DSP_logo.svg";
import "./App.css";

const clamp = (value: number, min: number, max: number) =>
  Math.min(max, Math.max(min, value));

const basename = (path: string) => path.split(/[\\/]/).pop() ?? path;

const signed = (value: number) => `${value >= 0 ? "+" : ""}${value.toFixed(1)}`;

const reasonKey = (reason: string) => {
  if (reason === "no_channel") return "file.no_channel";
  if (reason === "read_error") return "file.read_error";
  return "file.no_filters";
};

const badgeKind = (key: string): string => {
  if (key.includes("done") || key.includes("calibrated") || key.includes("import_ok")) return "ok";
  if (key.includes("switch") || key.includes("calibrating")) return "warn";
  if (key.includes("writing") || key.includes("error") || key.includes("interrupted")) return "err";
  return "info";
};

interface StatusState {
  key: string;
  params?: Record<string, string | number>;
  kind: StatusKind;
}

function App() {
  const [state, setState] = useState<StateDto | null>(null);
  const [view, setView] = useState(0);
  const [status, setStatus] = useState<StatusState>({
    key: "status.ready_message",
    kind: "info",
  });
  const [badge, setBadge] = useState("status.ready");
  const [progress, setProgress] = useState(0);
  const [dialog, setDialog] = useState<DialogState | null>(null);
  const [snackbar, setSnackbar] = useState<string | null>(null);
  const [calibPoints, setCalibPoints] = useState<Point[]>([]);
  const [calibStep, setCalibStep] = useState<number | null>(null);
  const [calibSeconds, setCalibSeconds] = useState(0);
  const [channelPoints, setChannelPoints] = useState<Point[]>([]);
  const [channelCalib, setChannelCalib] = useState<{
    index: number;
    total: number;
    seconds: number;
  } | null>(null);
  const [dragActive, setDragActive] = useState(false);
  const [fatalError, setFatalError] = useState<string | null>(null);
  const restored = useRef(false);

  const lang: Lang = state?.config.settings.lang ?? "en";
  const theme = state?.config.settings.theme ?? "dark";
  const settings = state?.config.settings;
  const profiles = state?.config.profiles ?? [];
  const activeIndex = state?.config.active_profile_idx ?? 0;
  const activeProfile = profiles[activeIndex];
  const activeFilters = state?.active_filters ?? [];
  const busy = Boolean(
    state?.automation_running || calibStep !== null || channelCalib !== null,
  );

  const tr = useCallback(
    (key: string, params?: Record<string, string | number> | null) =>
      t(lang, key, params),
    [lang],
  );

  const applyState = useCallback((dto: StateDto) => {
    setState(dto);
    setCalibPoints(dto.config.calibration_points);
    setChannelPoints(dto.config.channel_points ?? []);
    setFatalError(null);
  }, []);

  const showError = useCallback((error: unknown) => {
    const message = error instanceof Error ? error.message : String(error);
    setStatus({ key: "status.error_message", params: { error: message }, kind: "err" });
    setSnackbar(message);
  }, []);

  const openLog = useCallback(async () => {
    try {
      const path = await invoke<string | null>("get_log_path");
      if (path) {
        await revealItemInDir(path);
      } else {
        setSnackbar(t(lang, "log.unavailable"));
      }
    } catch (error) {
      showError(error);
    }
  }, [lang, showError]);

  const refresh = useCallback(async () => {
    try {
      const dto = await invoke<StateDto>("get_state");
      applyState(dto);
    } catch (error) {
      setFatalError(String(error));
    }
  }, [applyState]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    document.documentElement.lang = lang;
  }, [theme, lang]);

  useEffect(() => {
    if (!snackbar) return;
    const timer = window.setTimeout(() => setSnackbar(null), 7000);
    return () => window.clearTimeout(timer);
  }, [snackbar]);

  useEffect(() => {
    const handler = (event: KeyboardEvent) => {
      if (event.ctrlKey && event.key === "1") {
        event.preventDefault();
        setView(0);
      }
      if (event.ctrlKey && event.key === "2") {
        event.preventDefault();
        setView(1);
      }
    };
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  }, []);

  useEffect(() => {
    let disposed = false;
    let unlisten: (() => void) | undefined;
    getCurrentWebview()
      .onDragDropEvent((event) => {
        if (event.payload.type === "enter") {
          setDragActive(true);
        } else if (event.payload.type === "leave") {
          setDragActive(false);
        } else if (event.payload.type === "drop") {
          setDragActive(false);
          const paths = event.payload.paths.filter((path) =>
            path.toLowerCase().endsWith(".txt"),
          );
          if (paths.length === 1) {
            void loadFile(paths[0]);
          } else if (paths.length > 1) {
            void bulkImport(paths);
          }
        }
      })
      .then((fn) => {
        if (disposed) fn();
        else unlisten = fn;
      })
      .catch(() => undefined);
    return () => {
      disposed = true;
      unlisten?.();
    };
    // The handlers use the current active channel; re-subscribe when it changes.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [activeIndex]);

  useEffect(() => {
    let disposed = false;
    let unlisten: (() => void) | undefined;
    getCurrentWindow()
      .onCloseRequested(async (event) => {
        event.preventDefault();
        try {
          const win = getCurrentWindow();
          const scale = await win.scaleFactor();
          const position = await win.outerPosition();
          const size = await win.innerSize();
          await invoke("save_window_state", {
            window: {
              x: Math.round(position.x / scale),
              y: Math.round(position.y / scale),
              width: Math.round(size.width / scale),
              height: Math.round(size.height / scale),
              scale,
              maximized: await win.isMaximized(),
              last_view: view,
            },
          });
        } catch {
          // Never block closing because persistence failed.
        } finally {
          await getCurrentWindow().destroy();
        }
      })
      .then((fn) => {
        if (disposed) fn();
        else unlisten = fn;
      })
      .catch(() => undefined);
    return () => {
      disposed = true;
      unlisten?.();
    };
  }, [view]);

  useEffect(() => {
    if (!state || restored.current) return;
    restored.current = true;
    const saved = state.config.window;
    if (!saved) return;
    const win = getCurrentWindow();
    void win.setSize(new LogicalSize(saved.width, saved.height)).catch(() => undefined);
    void win.setPosition(new LogicalPosition(saved.x, saved.y)).catch(() => undefined);
    if (saved.maximized) void win.maximize().catch(() => undefined);
    if (saved.last_view === 1) setView(1);
  }, [state]);

  useEffect(() => {
    let disposed = false;
    let unlisten: (() => void) | undefined;
    listen<AutomationEvent>("automation-event", (event) => {
      const payload = event.payload;
      switch (payload.type) {
        case "countdown":
          setBadge("status.switch_channel");
          setStatus({
            key: payload.auto_switch ? "status.countdown_auto" : "status.countdown",
            params: {
              name: payload.name,
              seconds: payload.seconds_left,
            },
            kind: "warn",
          });
          break;
        case "status":
          setStatus({
            key: payload.key,
            params: payload.params,
            kind: payload.kind === "accent" ? "info" : payload.kind,
          });
          if (payload.key === "status.failed" || payload.key === "status.calibration_failed") {
            setBadge("status.error");
          } else if (payload.key === "status.done_message") {
            setBadge("status.done");
          } else if (payload.key === "status.calibrated_message") {
            setBadge("status.calibrated");
          } else if (payload.key === "status.writing_message") {
            setBadge("status.writing");
          } else if (payload.key === "status.band") {
            setBadge("status.writing");
          }
          break;
        case "progress":
          setProgress(payload.value);
          break;
        case "calibration_step":
          setCalibStep(payload.index);
          setCalibSeconds(payload.seconds_left);
          setBadge("status.calibrating");
          setStatus({
            key: "status.calibration_step",
            params: { index: payload.index + 1, seconds: payload.seconds_left },
            kind: "warn",
          });
          break;
        case "calibration_point":
          setCalibStep(payload.index);
          setCalibPoints((previous) => {
            const next = [...previous];
            next[payload.index] = payload.point;
            return next;
          });
          setStatus({
            key: "status.calibration_point",
            params: {
              index: payload.index + 1,
              x: Math.round(payload.point.x),
              y: Math.round(payload.point.y),
            },
            kind: "ok",
          });
          setBadge("status.calibrating");
          break;
        case "calibration_finished":
          setCalibStep(null);
          setCalibSeconds(0);
          setBadge("status.calibrated");
          setStatus({ key: "calibration.saved", kind: "ok" });
          void refresh();
          break;
        case "channel_calibration_step":
          setChannelCalib({
            index: payload.index,
            total: payload.total,
            seconds: payload.seconds_left,
          });
          setBadge("status.calibrating");
          setStatus({
            key: "calibration.channel_step",
            params: {
              index: payload.index + 1,
              total: payload.total,
              seconds: payload.seconds_left,
            },
            kind: "warn",
          });
          break;
        case "channel_calibration_point":
          setChannelCalib((previous) => ({
            index: payload.index,
            total: previous?.total ?? payload.index + 1,
            seconds: 1,
          }));
          setChannelPoints((previous) => {
            const next = [...previous];
            next[payload.index] = payload.point;
            return next;
          });
          setStatus({
            key: "calibration.channel_point",
            params: {
              index: payload.index + 1,
              x: Math.round(payload.point.x),
              y: Math.round(payload.point.y),
            },
            kind: "ok",
          });
          setBadge("status.calibrating");
          break;
        case "channel_calibration_finished":
          setChannelCalib(null);
          setChannelPoints(payload.points);
          setBadge("status.calibrated");
          setStatus({
            key: "calibration.channel_saved",
            params: { count: payload.points.length },
            kind: "ok",
          });
          void refresh();
          break;
        case "finished":
          setCalibStep(null);
          setCalibSeconds(0);
          setChannelCalib(null);
          setProgress(100);
          setBadge("status.done");
          setStatus({ key: payload.key, params: payload.params, kind: "ok" });
          void refresh();
          break;
        case "failed":
          setCalibStep(null);
          setCalibSeconds(0);
          setChannelCalib(null);
          setBadge("status.error");
          setStatus({ key: payload.key, params: payload.params, kind: "err" });
          void refresh();
          break;
        case "cancelled":
          setCalibStep(null);
          setChannelCalib(null);
          setBadge("status.interrupted");
          setStatus({
            key:
              payload.reason === "failsafe"
                ? "status.interrupted_failsafe"
                : "status.interrupted_user",
            kind: "err",
          });
          void refresh();
          break;
      }
    })
      .then((fn) => {
        if (disposed) fn();
        else unlisten = fn;
      })
      .catch(() => undefined);
    return () => {
      disposed = true;
      unlisten?.();
    };
  }, [refresh]);

  async function updateSettings(patch: Partial<Settings>) {
    if (!state) return;
    const next = { ...state.config.settings, ...patch };
    try {
      const dto = await invoke<StateDto>("update_settings", { settings: next });
      applyState(dto);
    } catch (error) {
      showError(error);
    }
  }

  function moveWriteOrder(index: number, delta: number) {
    if (!settings) return;
    const order = [...(settings.write_order ?? [])];
    for (let profile = 0; profile < profiles.length; profile += 1) {
      if (!order.includes(profile)) order.push(profile);
    }
    const position = order.indexOf(index);
    const target = position + delta;
    if (position < 0 || target < 0 || target >= order.length) return;
    [order[position], order[target]] = [order[target], order[position]];
    void updateSettings({ write_order: order });
  }

  function setChannelLimit(value: number) {
    if (!settings) return;
    const maximum = Math.max(
      1,
      profiles.filter((profile) => profile.filters.length > 0).length,
    );
    const next = clamp(value || maximum, 1, maximum);
    void updateSettings({ channel_limit: next >= maximum ? 0 : next });
  }

  async function selectChannel(index: number) {
    try {
      const dto = await invoke<StateDto>("select_channel", { index });
      applyState(dto);
    } catch (error) {
      showError(error);
    }
  }

  async function loadFile(path: string) {
    try {
      const dto = await invoke<StateDto>("load_rew_file", { path });
      applyState(dto);
      setBadge("status.import_ok");
      setStatus({
        key: "status.loaded",
        params: { file: basename(path) },
        kind: "ok",
      });
      setSnackbar(tr("status.loaded", { file: basename(path) }));
    } catch (error) {
      showError(error);
    }
  }

  async function bulkImport(paths: string[]) {
    try {
      const summary = await invoke<ImportSummary>("bulk_import", { paths });
      applyState(summary.state);
      setBadge("status.import_ok");
      setStatus({
        key: "status.imported",
        params: { count: summary.loaded },
        kind: "ok",
      });
      const lines = [
        ...summary.assigned.map((item) =>
          tr("file.assigned", { file: item.file, channel: item.channel }),
        ),
        ...(summary.skipped.length
          ? [
              tr("file.skipped"),
              ...summary.skipped.map((item) =>
                tr(reasonKey(item.reason), { file: item.file }),
              ),
            ]
          : []),
      ];
      setSnackbar(
        [tr("file.import_loaded", { count: summary.loaded }), ...lines].join("\n"),
      );
    } catch (error) {
      showError(error);
    }
  }

  async function browse() {
    if (!activeProfile) return;
    try {
      const selected = await open({
        multiple: false,
        directory: false,
        filters: [{ name: "REW", extensions: ["txt"] }],
      });
      if (typeof selected === "string") await loadFile(selected);
    } catch (error) {
      showError(error);
    }
  }

  async function bulkBrowse() {
    try {
      const selected = await open({
        multiple: true,
        directory: false,
        filters: [{ name: "REW", extensions: ["txt"] }],
      });
      if (Array.isArray(selected) && selected.length) {
        await bulkImport(selected);
      }
    } catch (error) {
      showError(error);
    }
  }

  async function saveChannelDialog() {
    if (!dialog || dialog.kind !== "channel") return;
    try {
      const dto =
        dialog.index === null
          ? await invoke<StateDto>("add_channel", {
              name: dialog.name,
              tags: dialog.tags,
            })
          : await invoke<StateDto>("update_channel", {
              index: dialog.index,
              name: dialog.name,
              tags: dialog.tags,
            });
      applyState(dto);
      setDialog(null);
    } catch (error) {
      showError(error);
    }
  }

  async function deleteChannelDialog() {
    if (!dialog || dialog.kind !== "delete") return;
    try {
      const dto = await invoke<StateDto>("delete_channel", { index: dialog.index });
      applyState(dto);
      setDialog(null);
    } catch (error) {
      showError(error);
    }
  }

  async function startCalibration() {
    if (!state) return;
    try {
      const dto = await invoke<StateDto>("start_calibration");
      applyState(dto);
      setCalibPoints([]);
      setCalibStep(0);
      setCalibSeconds(3);
      setBadge("status.calibrating");
      setStatus({ key: "calibration.waiting", kind: "warn" });
    } catch (error) {
      showError(error);
    }
  }

  async function startChannelCalibration() {
    if (!state) return;
    const count = writeProfiles.length;
    if (!count) {
      setSnackbar(tr("run.no_filters"));
      return;
    }
    try {
      const dto = await invoke<StateDto>("start_channel_calibration", { count });
      applyState(dto);
      setChannelPoints([]);
      setChannelCalib({ index: 0, total: count, seconds: 3 });
      setBadge("status.calibrating");
      setStatus({
        key: "calibration.channel_step",
        params: { index: 1, total: count, seconds: 3 },
        kind: "warn",
      });
    } catch (error) {
      showError(error);
    }
  }

  async function startWrite(scope: "active" | "all") {
    if (!state) return;
    setDialog(null);
    try {
      const dto = await invoke<StateDto>("start_write", { scope });
      applyState(dto);
      setProgress(0);
      setBadge("status.running");
      setStatus({ key: "run.running", kind: "info" });
    } catch (error) {
      showError(error);
    }
  }

  async function cancelAutomation() {
    try {
      await invoke<StateDto>("cancel_automation");
      setBadge("status.interrupted");
      setStatus({ key: "status.interrupted_user", kind: "err" });
    } catch (error) {
      showError(error);
    }
  }

  function requestWizard() {
    if (!state) return;
    const valid = writeProfiles;
    if (!valid.length) {
      setSnackbar(tr("run.no_filters"));
      return;
    }
    if (
      settings?.nav_mode === "mouse" &&
      settings.auto_channel_switch &&
      channelPoints.length < valid.length
    ) {
      setSnackbar(tr("run.channel_calibration_needed"));
      return;
    }
    const overflow = valid.filter(
      (profile) => profile.filters.length > settings!.max_filters,
    );
    if (overflow.length) {
      setDialog({
        kind: "overflow",
        profiles: valid,
        max: settings!.max_filters,
      });
    } else {
      setDialog({ kind: "wizard", profiles: valid });
    }
  }

  function toggleTheme() {
    void updateSettings({ theme: theme === "dark" ? "light" : "dark" });
  }

  useEffect(() => {
    const handler = (event: KeyboardEvent) => {
      if (event.ctrlKey && event.key === "Enter") {
        event.preventDefault();
        if (event.shiftKey) requestWizard();
        else void startWrite("active");
      }
      if (event.ctrlKey && event.shiftKey && event.key.toLowerCase() === "c") {
        event.preventDefault();
        void startCalibration();
      }
      if (event.key === "Escape" && state?.automation_running) {
        event.preventDefault();
        void cancelAutomation();
      }
    };
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
    // The handlers close over the current state/settings.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [state, settings]);

  const statsText = useMemo(() => {
    if (!state) return "";
    if (!state.stats.count) return tr("table.stats_empty");
    return tr("table.stats", {
      count: state.stats.count,
      min: Math.round(state.stats.min_freq),
      max: Math.round(state.stats.max_freq),
      gain_min: signed(state.stats.min_gain),
      gain_max: signed(state.stats.max_gain),
    });
  }, [state, tr]);

  const writeProfiles = useMemo(() => {
    if (!state || !settings) return [];
    const order = settings.write_order?.length
      ? settings.write_order
      : profiles.map((_, index) => index);
    const seen = new Set<number>();
    const ordered: ChannelProfile[] = [];
    for (const index of order) {
      if (index < 0 || index >= profiles.length || seen.has(index)) continue;
      seen.add(index);
      if (profiles[index].filters.length) ordered.push(profiles[index]);
    }
    profiles.forEach((profile, index) => {
      if (!seen.has(index) && profile.filters.length) ordered.push(profile);
    });
    return settings.channel_limit > 0
      ? ordered.slice(0, settings.channel_limit)
      : ordered;
  }, [state, profiles, settings]);

  const runnableCount = profiles.filter((profile) => profile.filters.length > 0).length;
  const channelCalibrationValid =
    writeProfiles.length > 0 && channelPoints.length >= writeProfiles.length;

  const calibrationValid = Boolean(state?.calibration_valid);
  const calibrationDelta = useMemo(() => {
    const points = calibPoints.length === 4 ? calibPoints : state?.config.calibration_points;
    if (!points || points.length !== 4) return null;
    return {
      dx: Math.round(points[3].x - points[0].x),
      dy: Math.round(points[3].y - points[0].y),
    };
  }, [calibPoints, state]);

  if (!state) {
    return (
      <div className="boot-screen">
        <img src={logo} alt="Rew2DSP" className="boot-logo" />
        <h1>Rew2DSP</h1>
        {fatalError ? (
          <p className="boot-error">{fatalError}</p>
        ) : (
          <p>Loading…</p>
        )}
      </div>
    );
  }

  const hasActiveFilters = activeFilters.length > 0;
  const hasAnyFilters = profiles.some((profile) => profile.filters.length > 0);
  const canWrite = !busy && (settings!.nav_mode === "keyboard" || calibrationValid);
  const canWizard =
    canWrite &&
    (settings!.nav_mode !== "mouse" ||
      !settings!.auto_channel_switch ||
      channelCalibrationValid);

  const statusText = tr(status.key, status.params);
  const statusKindClass = `banner-${status.kind}`;

  const renderAnalyze = () => (
    <div className="page analyze-page">
      <Card
        title={tr("file.title")}
        icon="description"
        variant="outlined"
        trailing={
          <span className="chip">
            {tr("channel.active", { name: activeProfile?.name ?? "" })}
          </span>
        }
      >
        <div className="file-row">
          <input
            className="text-input path-input"
            readOnly
            value={activeProfile?.file_path || tr("file.no_file")}
            title={activeProfile?.file_path || ""}
          />
          <Button variant="tonal" icon="folder_open" onClick={browse} disabled={busy}>
            {tr("file.browse")}
          </Button>
          <Button variant="text" icon="upload_file" onClick={bulkBrowse} disabled={busy}>
            {tr("file.bulk")}
          </Button>
        </div>
      </Card>

      <Card
        title={tr("graph.title")}
        icon="equalizer"
        trailing={<span className="muted">{tr("graph.subtitle")}</span>}
        className="graph-card"
      >
        <Chart
          points={state.curve}
          filters={activeFilters}
          emptyText={tr("graph.empty")}
        />
      </Card>

      <Card
        title={tr("table.title")}
        icon="table_rows"
        trailing={<span className="chip">{statsText}</span>}
      >
        {activeFilters.length === 0 ? (
          <div className="empty-state">{tr("table.empty")}</div>
        ) : (
          <div className="table-wrap">
            <table className="band-table">
              <thead>
                <tr>
                  <th>{tr("table.band")}</th>
                  <th className="num">{tr("table.freq")}</th>
                  <th className="num">{tr("table.gain")}</th>
                  <th className="num">{tr("table.q")}</th>
                  <th>{tr("table.status")}</th>
                </tr>
              </thead>
              <tbody>
                {activeFilters.map((filter, index) => {
                  const gain = Number.parseFloat(filter.gain);
                  return (
                    <tr key={`${filter.band}-${index}`}>
                      <td>{filter.band}</td>
                      <td className="num mono">{filter.freq} Hz</td>
                      <td
                        className={`num mono ${
                          Number.isFinite(gain) && gain < 0 ? "gain-negative" : "gain-positive"
                        }`}
                      >
                        {Number.isFinite(gain) ? `${signed(gain)} dB` : `${filter.gain} dB`}
                      </td>
                      <td className="num mono">{filter.q}</td>
                      <td>{filter.enabled ? tr("table.active") : tr("table.disabled")}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </div>
  );

  const renderWrite = () => (
    <div className="page write-page">
      <div className="write-columns">
        <div className="write-column">
          <Card title={tr("dsp.title")} icon="tune">
            <div className="form-grid">
              <label className="field">
                <span>{tr("dsp.max_filters")}</span>
                <input
                  type="number"
                  min={1}
                  max={31}
                  value={settings!.max_filters}
                  disabled={busy}
                  onChange={(event) =>
                    void updateSettings({
                      max_filters: clamp(Number(event.target.value) || 1, 1, 31),
                    })
                  }
                />
              </label>
              <label className="field">
                <span>{tr("dsp.order")}</span>
                <select
                  value={settings!.order}
                  disabled={busy}
                  onChange={(event) =>
                    void updateSettings({
                      order: event.target.value as Settings["order"],
                    })
                  }
                >
                  <option value="freq_q_gain">{tr("dsp.order_fqg")}</option>
                  <option value="freq_gain_q">{tr("dsp.order_fgq")}</option>
                </select>
              </label>
              <label className="field">
                <span>{tr("dsp.delay")}</span>
                <input
                  type="number"
                  min={10}
                  max={500}
                  step={10}
                  value={settings!.delay_ms}
                  disabled={busy}
                  onChange={(event) =>
                    void updateSettings({
                      delay_ms: clamp(Number(event.target.value) || 10, 10, 500),
                    })
                  }
                />
              </label>
            </div>
          </Card>

          <Card
            title={tr("method.title")}
            icon="mouse"
            trailing={
              calibrationValid && calibrationDelta ? (
                <span className="chip chip-ok">
                  {tr("method.calibrated", {
                    dx: calibrationDelta.dx,
                    dy: calibrationDelta.dy,
                  })}
                </span>
              ) : (
                <span className="chip chip-warn">{tr("method.not_calibrated")}</span>
              )
            }
          >
            <div className="segmented">
              <button
                type="button"
                className={settings!.nav_mode === "mouse" ? "active" : ""}
                disabled={busy}
                onClick={() => void updateSettings({ nav_mode: "mouse" })}
              >
                <Icon name="mouse" size={18} />
                {tr("method.mouse")}
              </button>
              <button
                type="button"
                className={settings!.nav_mode === "keyboard" ? "active" : ""}
                disabled={busy}
                onClick={() => void updateSettings({ nav_mode: "keyboard" })}
              >
                <Icon name="keyboard" size={18} />
                {tr("method.keyboard")}
              </button>
            </div>

            {settings!.nav_mode === "mouse" ? (
              <>
                <label className="field">
                  <span>{tr("method.clear")}</span>
                  <select
                    value={settings!.clear_mode}
                    disabled={busy}
                    onChange={(event) =>
                      void updateSettings({
                        clear_mode: event.target.value as Settings["clear_mode"],
                      })
                    }
                  >
                    <option value="ctrla">{tr("method.clear_ctrla")}</option>
                    <option value="dblclick">{tr("method.clear_dblclick")}</option>
                    <option value="none">{tr("method.clear_none")}</option>
                  </select>
                </label>
                <p className="muted">{tr("method.mouse_hint")}</p>
              </>
            ) : (
              <>
                <label className="field">
                  <span>{tr("method.tab_behavior")}</span>
                  <select
                    value={settings!.tab_mode}
                    disabled={busy}
                    onChange={(event) =>
                      void updateSettings({
                        tab_mode: event.target.value as Settings["tab_mode"],
                      })
                    }
                  >
                    <option value="filters">{tr("method.tab_filters")}</option>
                    <option value="rows">{tr("method.tab_rows")}</option>
                  </select>
                </label>
                <p className="muted">{tr("method.tab_hint")}</p>
                <p className="muted">{tr("method.keyboard_hint")}</p>
              </>
            )}

            <label className="switch-row">
              <span>{tr("method.comma")}</span>
              <span className="switch">
                <input
                  type="checkbox"
                  checked={settings!.use_comma}
                  disabled={busy}
                  onChange={(event) =>
                    void updateSettings({ use_comma: event.target.checked })
                  }
                />
                <span className="switch-track" />
              </span>
            </label>
            <label className="switch-row">
              <span>{tr("method.enter")}</span>
              <span className="switch">
                <input
                  type="checkbox"
                  checked={settings!.enter_after}
                  disabled={busy}
                  onChange={(event) =>
                    void updateSettings({ enter_after: event.target.checked })
                  }
                />
                <span className="switch-track" />
              </span>
            </label>
            <label className="switch-row">
              <span>{tr("method.lock_axis")}</span>
              <span className="switch">
                <input
                  type="checkbox"
                  checked={settings!.lock_axis}
                  disabled={busy || settings!.nav_mode === "keyboard"}
                  onChange={(event) =>
                    void updateSettings({ lock_axis: event.target.checked })
                  }
                />
                <span className="switch-track" />
              </span>
            </label>
          </Card>
        </div>

        <div className="write-column">
          <Card title={tr("run.title")} icon="play_arrow">
            <div className="run-buttons">
              <Button
                variant="filled"
                icon="play_arrow"
                disabled={!hasActiveFilters || !canWrite}
                onClick={() => void startWrite("active")}
              >
                {tr("run.active")}
              </Button>
              <Button
                variant="tonal"
                icon="auto_awesome"
                disabled={!hasAnyFilters || !canWizard}
                onClick={requestWizard}
              >
                {tr("run.all")}
              </Button>
            </div>
            {!hasActiveFilters && <p className="muted">{tr("run.hint")}</p>}
            {busy && (
              <div className="run-running">
                <Icon name="play_arrow" size={16} />
                <span>{tr("run.running")}</span>
                <Button variant="text" icon="stop" onClick={() => void cancelAutomation()}>
                  {tr("run.stop")}
                </Button>
              </div>
            )}
            <label className="field compact">
              <span>{tr("dsp.countdown")}</span>
              <input
                type="number"
                min={3}
                max={10}
                value={settings!.countdown_sec}
                disabled={busy}
                onChange={(event) =>
                  void updateSettings({
                    countdown_sec: clamp(Number(event.target.value) || 3, 3, 10),
                  })
                }
              />
            </label>
            <p className="failsafe">
              <Icon name="warning" size={16} />
              <span>{tr("run.failsafe")}</span>
            </p>
          </Card>

          {settings!.nav_mode === "mouse" && (
            <Card title={tr("calibration.title")} icon="my_location">
              <div className="stepper">
                {[
                  tr("calibration.step1"),
                  tr("calibration.step2"),
                  tr("calibration.step3"),
                  tr("calibration.step4"),
                ].map((title, index) => {
                  const point = calibPoints[index] ?? state.config.calibration_points[index];
                  const active = calibStep === index;
                  const done = Boolean(point);
                  return (
                    <div
                      key={title}
                      className={`stepper-item ${active ? "active" : ""} ${done ? "done" : ""}`}
                    >
                      <span className="step-index">{done ? "✓" : index + 1}</span>
                      <div className="step-text">
                        <span className="step-title">
                          {index === 3
                            ? `${title} (${settings!.max_filters}.)`
                            : title}
                        </span>
                        <span className="step-value">
                          {point
                            ? `[${Math.round(point.x)}, ${Math.round(point.y)}]`
                            : active
                              ? tr("calibration.recording", { seconds: calibSeconds })
                              : tr("calibration.waiting")}
                        </span>
                      </div>
                    </div>
                  );
                })}
              </div>
              {calibStep !== null && (
                <p className="muted">
                  {tr(`calibration.step${calibStep + 1}_desc`, {
                    n: settings!.max_filters,
                  })}
                </p>
              )}
              <Button
                variant="tonal"
                icon="my_location"
                disabled={busy}
                onClick={() => void startCalibration()}
              >
                {tr("calibration.start")}
              </Button>
              <div className="channel-calibration">
                <label className="switch-row">
                  <span>{tr("calibration.auto_switch")}</span>
                  <span className="switch">
                    <input
                      type="checkbox"
                      checked={settings!.auto_channel_switch}
                      disabled={busy}
                      onChange={(event) =>
                        void updateSettings({
                          auto_channel_switch: event.target.checked,
                        })
                      }
                    />
                    <span className="switch-track" />
                  </span>
                </label>
                <p className="muted">{tr("calibration.auto_switch_hint")}</p>
                <div className="channel-calib-row">
                  <span className="muted">
                    {tr("calibration.channel_status", {
                      done: channelPoints.length,
                      total: writeProfiles.length,
                    })}
                  </span>
                  <Button
                    variant="tonal"
                    icon="my_location"
                    disabled={busy || !writeProfiles.length}
                    onClick={() => void startChannelCalibration()}
                  >
                    {tr("calibration.channel_start", {
                      count: writeProfiles.length,
                    })}
                  </Button>
                </div>
                {channelCalib && (
                  <p className="muted">
                    {tr("calibration.channel_step", {
                      index: channelCalib.index + 1,
                      total: channelCalib.total,
                      seconds: channelCalib.seconds,
                    })}
                  </p>
                )}
                {settings!.auto_channel_switch && !channelCalibrationValid && (
                  <p className="warning-text">{tr("calibration.channel_missing")}</p>
                )}
              </div>
              <p className="muted">
                {settings!.nav_mode === "mouse"
                  ? tr("calibration.step4_desc", { n: settings!.max_filters })
                  : tr("method.keyboard_hint")}
              </p>
            </Card>
          )}
        </div>
      </div>
    </div>
  );

  const renderDialogs = () => {
    if (!dialog) return null;
    if (dialog.kind === "channel") {
      return (
        <Modal
          title={tr("dialog.channel")}
          icon="edit"
          onClose={() => setDialog(null)}
          footer={
            <>
              <Button variant="text" onClick={() => setDialog(null)}>
                {tr("dialog.cancel")}
              </Button>
              <Button variant="filled" onClick={() => void saveChannelDialog()}>
                {tr("dialog.save")}
              </Button>
            </>
          }
        >
          <label className="field">
            <span>{tr("dialog.name")}</span>
            <input
              autoFocus
              value={dialog.name}
              placeholder={tr("dialog.name_placeholder")}
              onChange={(event) =>
                setDialog({ ...dialog, name: event.target.value })
              }
              onKeyDown={(event) => {
                if (event.key === "Enter") void saveChannelDialog();
              }}
            />
          </label>
          <label className="field">
            <span>{tr("dialog.tags")}</span>
            <input
              value={dialog.tags}
              placeholder={tr("dialog.tags_placeholder")}
              onChange={(event) =>
                setDialog({ ...dialog, tags: event.target.value })
              }
              onKeyDown={(event) => {
                if (event.key === "Enter") void saveChannelDialog();
              }}
            />
          </label>
          <p className="muted">{tr("dialog.channel_support")}</p>
        </Modal>
      );
    }
    if (dialog.kind === "delete") {
      return (
        <Modal
          title={tr("dialog.delete_title")}
          icon="delete"
          onClose={() => setDialog(null)}
          footer={
            <>
              <Button variant="text" onClick={() => setDialog(null)}>
                {tr("dialog.cancel")}
              </Button>
              <Button variant="filled" onClick={() => void deleteChannelDialog()}>
                {tr("dialog.delete")}
              </Button>
            </>
          }
        >
          <p>{tr("dialog.delete_message", { name: dialog.name })}</p>
        </Modal>
      );
    }
    if (dialog.kind === "order") {
      const order = settings?.write_order?.length
        ? settings.write_order
        : profiles.map((_, index) => index);
      const maximum = Math.max(runnableCount, 1);
      return (
        <Modal
          title={tr("channel.order_title")}
          icon="table_rows"
          onClose={() => setDialog(null)}
          footer={
            <Button variant="text" onClick={() => setDialog(null)}>
              {tr("common.close")}
            </Button>
          }
        >
          <p className="muted">{tr("channel.order_hint")}</p>
          <div className="order-list">
            {order.map((profileIndex, position) => {
              const profile = profiles[profileIndex];
              if (!profile) return null;
              return (
                <div className="order-row" key={profileIndex}>
                  <span className="order-number">{position + 1}</span>
                  <span className="order-name">{profile.name}</span>
                  <span className="order-meta">
                    {profile.filters.length
                      ? tr("channel.filters", { count: profile.filters.length })
                      : tr("channel.no_filters")}
                  </span>
                  <span className="order-actions">
                    <button
                      type="button"
                      className="order-button"
                      aria-label={tr("channel.order_up")}
                      disabled={busy || position === 0}
                      onClick={() => moveWriteOrder(profileIndex, -1)}
                    >
                      ↑
                    </button>
                    <button
                      type="button"
                      className="order-button"
                      aria-label={tr("channel.order_down")}
                      disabled={busy || position === order.length - 1}
                      onClick={() => moveWriteOrder(profileIndex, 1)}
                    >
                      ↓
                    </button>
                  </span>
                </div>
              );
            })}
          </div>
          <label className="field compact">
            <span>{tr("channel.limit")}</span>
            <input
              type="number"
              min={1}
              max={maximum}
              value={settings!.channel_limit || maximum}
              disabled={busy || runnableCount === 0}
              onChange={(event) => setChannelLimit(Number(event.target.value))}
            />
          </label>
          <p className="muted">{tr("channel.order_auto_hint")}</p>
        </Modal>
      );
    }
    if (dialog.kind === "wizard" || dialog.kind === "overflow") {
      const overflow =
        dialog.kind === "overflow"
          ? dialog.profiles.filter((profile) => profile.filters.length > dialog.max)
          : [];
      return (
        <Modal
          title={
            dialog.kind === "overflow"
              ? tr("run.overflow_title")
              : tr("run.wizard_title")
          }
          icon={dialog.kind === "overflow" ? "warning" : "auto_awesome"}
          onClose={() => setDialog(null)}
          footer={
            <>
              <Button variant="text" onClick={() => setDialog(null)}>
                {tr("dialog.cancel")}
              </Button>
              <Button variant="filled" onClick={() => void startWrite("all")}>
                {dialog.kind === "overflow"
                  ? tr("run.continue")
                  : tr("run.write_all")}
              </Button>
            </>
          }
        >
          {dialog.kind === "overflow" ? (
            <>
              <p>{tr("run.overflow_message", { max: dialog.max })}</p>
              <ul className="dialog-list">
                {overflow.map((profile) => (
                  <li key={profile.name}>
                    {profile.name} ({profile.filters.length})
                  </li>
                ))}
              </ul>
            </>
          ) : (
            <>
              <p>{tr("run.wizard_message", { count: dialog.profiles.length })}</p>
              <ul className="dialog-list">
                {dialog.profiles.map((profile) => (
                  <li key={profile.name}>
                    {profile.name} ({tr("channel.filters", { count: profile.filters.length })})
                  </li>
                ))}
              </ul>
            </>
          )}
        </Modal>
      );
    }
    return null;
  };

  return (
    <div
      className={`app ${dragActive ? "drag-active" : ""}`}
      onDragOver={(event) => event.preventDefault()}
      onDrop={(event) => event.preventDefault()}
    >
      <header className="app-bar">
        <img src={logo} alt="Rew2DSP" className="app-logo" />
        <div className="app-titles">
          <div className="app-title">Rew2DSP</div>
          <div className="app-subtitle">{tr("app.subtitle")}</div>
        </div>
        <div className="app-actions">
          <span className={`status-chip chip-${badgeKind(badge)}`}>{tr(badge)}</span>
          <IconButton
            icon={theme === "dark" ? "light_mode" : "dark_mode"}
            label={tr("theme.toggle")}
            onClick={toggleTheme}
            disabled={busy}
          />
          <select
            className="lang-select"
            aria-label={tr("lang.label")}
            value={lang}
            disabled={busy}
            onChange={(event) => void updateSettings({ lang: event.target.value as Lang })}
          >
            <option value="en">English</option>
            <option value="cs">Čeština</option>
          </select>
        </div>
      </header>

      <nav className="tabs">
        <button
          type="button"
          className={view === 0 ? "active" : ""}
          title={tr("tabs.import_tip")}
          onClick={() => setView(0)}
        >
          <Icon name="upload_file" size={18} />
          {tr("tabs.import")}
        </button>
        <button
          type="button"
          className={view === 1 ? "active" : ""}
          title={tr("tabs.write_tip")}
          onClick={() => setView(1)}
        >
          <Icon name="tune" size={18} />
          {tr("tabs.write")}
        </button>
      </nav>

      <div className="channel-bar">
        <span className="channel-label">{tr("channel.label")}</span>
        <div className="channel-scroll">
          {profiles.map((profile, index) => (
            <button
              type="button"
              key={`${profile.name}-${index}`}
              className={`channel-chip ${index === activeIndex ? "active" : ""}`}
              onClick={() => void selectChannel(index)}
              disabled={busy}
              title={`${profile.name}${
                profile.filters.length
                  ? `\n${tr("channel.filters", { count: profile.filters.length })}`
                  : ""
              }`}
            >
              {writeProfiles.indexOf(profile) >= 0 ? (
                <span className="channel-order">
                  {writeProfiles.indexOf(profile) + 1}
                </span>
              ) : null}
              <span>{profile.name}</span>
              {profile.filters.length > 0 && (
                <span className="channel-count">· {profile.filters.length}</span>
              )}
            </button>
          ))}
        </div>
        <label className="channel-limit" title={tr("channel.limit_hint")}>
          <span>{tr("channel.limit")}</span>
          <input
            type="number"
            min={1}
            max={Math.max(runnableCount, 1)}
            value={settings!.channel_limit || Math.max(runnableCount, 1)}
            disabled={busy || runnableCount === 0}
            onChange={(event) => setChannelLimit(Number(event.target.value))}
          />
        </label>
        <div className="channel-actions">
          <IconButton
            icon="table_rows"
            label={tr("channel.order")}
            disabled={busy}
            onClick={() => setDialog({ kind: "order" })}
          />
          <IconButton
            icon="add"
            label={tr("channel.add")}
            disabled={busy}
            onClick={() =>
              setDialog({ kind: "channel", index: null, name: "", tags: "" })
            }
          />
          <IconButton
            icon="edit"
            label={tr("channel.edit")}
            disabled={busy}
            onClick={() =>
              activeProfile &&
              setDialog({
                kind: "channel",
                index: activeIndex,
                name: activeProfile.name,
                tags: activeProfile.tags.join(", "),
              })
            }
          />
          <IconButton
            icon="delete"
            label={tr("channel.delete")}
            danger
            disabled={busy}
            onClick={() => {
              if (profiles.length <= 1) {
                setSnackbar(tr("dialog.only_channel"));
              } else if (activeProfile) {
                setDialog({
                  kind: "delete",
                  index: activeIndex,
                  name: activeProfile.name,
                });
              }
            }}
          />
        </div>
      </div>

      {state.warning && <div className="warning-banner">{state.warning}</div>}

      <main className="content">
        {view === 0 ? renderAnalyze() : renderWrite()}
      </main>

      <footer className="footer">
        <div className={`status-banner ${statusKindClass}`}>{statusText}</div>
        <div className="progress-row">
          <div className="progress-track">
            <div
              className="progress-value"
              style={{ width: `${clamp(progress, 0, 100)}%` } as CSSProperties}
            />
          </div>
          <span className="progress-label">{Math.round(progress)} %</span>
          <span className="footer-version">
            {tr("app.version", { version: state.version })}
          </span>
          <button type="button" className="footer-link" onClick={() => void openLog()}>
            {tr("log.open")}
          </button>
        </div>
      </footer>

      {dragActive && (
        <div className="drop-overlay">
          <Icon name="upload_file" size={42} />
          <span>{tr("file.drag")}</span>
        </div>
      )}

      {snackbar && (
        <div className="snackbar" role="status">
          <pre>{snackbar}</pre>
          <IconButton icon="delete" label={tr("common.close")} onClick={() => setSnackbar(null)} />
        </div>
      )}

      {renderDialogs()}
    </div>
  );
}

export default App;
