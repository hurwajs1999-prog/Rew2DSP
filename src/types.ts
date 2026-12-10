export type Lang = "en" | "cs";
export type Theme = "dark" | "light";

export type Order = "freq_q_gain" | "freq_gain_q";
export type NavMode = "mouse" | "keyboard";
export type TabMode = "filters" | "rows";
export type ClearMethod = "ctrla" | "dblclick" | "none";

export interface Filter {
  band: number;
  freq: string;
  gain: string;
  q: string;
  enabled: boolean;
}

export interface ChannelProfile {
  name: string;
  file_path: string;
  filters: Filter[];
  tags: string[];
}

export interface Point {
  x: number;
  y: number;
}

export interface Settings {
  lang: Lang;
  theme: Theme;
  max_filters: number;
  use_comma: boolean;
  order: Order;
  delay_ms: number;
  countdown_sec: number;
  nav_mode: NavMode;
  tab_mode: TabMode;
  clear_mode: ClearMethod;
  enter_after: boolean;
  lock_axis: boolean;
  auto_channel_switch: boolean;
  channel_limit: number;
  write_order: number[];
}

export interface WindowState {
  x: number;
  y: number;
  width: number;
  height: number;
  maximized: boolean;
  last_view: number;
  scale?: number;
}

export interface Config {
  schema_version?: number | null;
  active_profile_idx: number;
  profiles: ChannelProfile[];
  calibration_points: Point[];
  calibration_scheme: string;
  channel_points: Point[];
  settings: Settings;
  window?: WindowState | null;
}

export interface Stats {
  count: number;
  min_freq: number;
  max_freq: number;
  min_gain: number;
  max_gain: number;
}

export interface CurvePoint {
  freq: number;
  gain: number;
}

export interface StateDto {
  config: Config;
  active_filters: Filter[];
  stats: Stats;
  curve: CurvePoint[];
  calibration_valid: boolean;
  automation_running: boolean;
  config_path: string;
  warning?: string | null;
  version: string;
}

export interface AssignedFile {
  file: string;
  channel: string;
}

export interface SkippedFile {
  file: string;
  reason: string;
}

export interface ImportSummary {
  loaded: number;
  assigned: AssignedFile[];
  skipped: SkippedFile[];
  state: StateDto;
}

export type StatusKind = "info" | "ok" | "warn" | "err" | "accent";

export type AutomationEvent =
  | {
      type: "countdown";
      channel_index: number;
      name: string;
      seconds_left: number;
      auto_switch: boolean;
    }
  | {
      type: "status";
      key: string;
      params: Record<string, string | number>;
      kind: StatusKind;
    }
  | { type: "progress"; value: number }
  | {
      type: "calibration_step";
      index: number;
      total: number;
      seconds_left: number;
    }
  | { type: "calibration_point"; index: number; point: Point }
  | { type: "calibration_finished"; points: Point[] }
  | {
      type: "channel_calibration_step";
      index: number;
      total: number;
      seconds_left: number;
    }
  | { type: "channel_calibration_point"; index: number; point: Point }
  | { type: "channel_calibration_finished"; points: Point[] }
  | {
      type: "finished";
      key: string;
      params: Record<string, string | number>;
    }
  | {
      type: "failed";
      key: string;
      params: Record<string, string | number>;
    }
  | { type: "cancelled"; reason: string };

export type DialogState =
  | {
      kind: "channel";
      index: number | null;
      name: string;
      tags: string;
    }
  | { kind: "delete"; index: number; name: string }
  | { kind: "order" }
  | { kind: "wizard"; profiles: ChannelProfile[] }
  | { kind: "overflow"; profiles: ChannelProfile[]; max: number };
