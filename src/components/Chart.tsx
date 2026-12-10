import { useMemo, useState, type MouseEvent } from "react";
import type { CurvePoint, Filter } from "../types";
import { Icon } from "./Icon";

const W = 1000;
const H = 380;
const LEFT = 58;
const TOP = 20;
const RIGHT = W - 24;
const BOTTOM = H - 46;
const DB_MIN = -18;
const DB_MAX = 12;
const F_MIN = 20;
const F_MAX = 20000;
const GRID_DB = [12, 6, 0, -6, -12, -18];
const GRID_HZ = [20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000];

function freqToX(freq: number): number {
  const clamped = Math.max(F_MIN, Math.min(F_MAX, freq));
  const t = (Math.log10(clamped) - Math.log10(F_MIN)) / (Math.log10(F_MAX) - Math.log10(F_MIN));
  return LEFT + t * (RIGHT - LEFT);
}

function dbToY(db: number): number {
  const clamped = Math.max(DB_MIN, Math.min(DB_MAX, db));
  return TOP + ((DB_MAX - clamped) / (DB_MAX - DB_MIN)) * (BOTTOM - TOP);
}

function fmtHz(hz: number): string {
  return hz >= 1000 ? `${Math.round(hz / 1000)}k` : String(hz);
}

interface ChartProps {
  points: CurvePoint[];
  filters: Filter[];
  emptyText: string;
}

export function Chart({ points, filters, emptyText }: ChartProps) {
  const [hover, setHover] = useState<number | null>(null);
  const [pointer, setPointer] = useState<{ x: number; y: number } | null>(null);

  const nodes = useMemo(
    () =>
      filters
        .map((filter, index) => {
          if (!filter.enabled) return null;
          const freq = Number.parseFloat(filter.freq);
          const gain = Number.parseFloat(filter.gain);
          if (!Number.isFinite(freq) || !Number.isFinite(gain)) return null;
          return {
            index,
            band: filter.band,
            freq,
            gain,
            x: freqToX(freq),
            y: dbToY(gain),
          };
        })
        .filter((node): node is NonNullable<typeof node> => node !== null),
    [filters],
  );

  const { linePath, fillPath } = useMemo(() => {
    if (points.length === 0) return { linePath: "", fillPath: "" };
    let line = "";
    points.forEach((point, index) => {
      const x = freqToX(point.freq);
      const y = dbToY(point.gain);
      line += `${index === 0 ? "M" : "L"}${x.toFixed(2)},${y.toFixed(2)}`;
    });
    const firstX = freqToX(points[0].freq);
    const lastX = freqToX(points[points.length - 1].freq);
    const zero = dbToY(0);
    const fill = `M${firstX.toFixed(2)},${zero.toFixed(2)}${line.slice(1)}L${lastX.toFixed(
      2,
    )},${zero.toFixed(2)}Z`;
    return { linePath: line, fillPath: fill };
  }, [points]);

  const hoveredNode = hover === null ? null : nodes.find((node) => node.index === hover) ?? null;
  const labelVisible = new Set<number>();
  {
    let lastX = Number.NEGATIVE_INFINITY;
    for (const node of nodes) {
      if (node.x - lastX >= 30) {
        labelVisible.add(node.index);
        lastX = node.x;
      }
    }
  }

  function handleMove(event: MouseEvent<SVGSVGElement>) {
    const rect = event.currentTarget.getBoundingClientRect();
    const x = ((event.clientX - rect.left) / rect.width) * W;
    const y = ((event.clientY - rect.top) / rect.height) * H;
    setPointer({ x, y });

    let found: number | null = null;
    let best = 26;
    for (const node of nodes) {
      const distance = Math.abs(node.x - x) + Math.abs(node.y - y);
      if (distance < best) {
        best = distance;
        found = node.index;
      }
    }
    if (found !== hover) setHover(found);
  }

  function handleLeave() {
    setHover(null);
    setPointer(null);
  }

  const hasCurve = points.length > 0 && filters.length > 0;
  const tooltipText = hoveredNode
    ? `#${hoveredNode.band}   ${filters[hoveredNode.index]?.freq} Hz   ${
        filters[hoveredNode.index]?.gain
      } dB   Q ${filters[hoveredNode.index]?.q}`
    : "";
  const tooltipWidth = Math.min(420, Math.max(180, tooltipText.length * 6.6 + 24));
  const tooltipX = hoveredNode
    ? Math.max(8, Math.min(W - tooltipWidth - 8, hoveredNode.x + 12))
    : 0;
  const tooltipY = hoveredNode ? Math.max(8, hoveredNode.y - 44) : 0;

  return (
    <div className="chart-wrap">
      <svg
        className="chart"
        viewBox={`0 0 ${W} ${H}`}
        role="img"
        aria-label="EQ frequency response"
        onMouseMove={handleMove}
        onMouseLeave={handleLeave}
      >
        <defs>
          <linearGradient id="eqFill" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="var(--primary)" stopOpacity="0.28" />
            <stop offset="100%" stopColor="var(--primary)" stopOpacity="0.03" />
          </linearGradient>
        </defs>

        {GRID_DB.map((db) => {
          const y = dbToY(db);
          return (
            <g key={`db-${db}`}>
              <line
                x1={LEFT}
                y1={y}
                x2={RIGHT}
                y2={y}
                stroke={db === 0 ? "var(--outline)" : "var(--chart-grid)"}
                strokeWidth={db === 0 ? 1.2 : 1}
              />
              <text x={LEFT - 10} y={y + 4} textAnchor="end" className="chart-axis">
                {db === 0 ? "0 dB" : `${db > 0 ? "+" : ""}${db} dB`}
              </text>
            </g>
          );
        })}

        {GRID_HZ.map((hz) => {
          const x = freqToX(hz);
          return (
            <g key={`hz-${hz}`}>
              <line
                x1={x}
                y1={TOP}
                x2={x}
                y2={BOTTOM}
                stroke="var(--chart-grid)"
                strokeWidth={1}
              />
              <text x={x} y={BOTTOM + 20} textAnchor="middle" className="chart-axis">
                {fmtHz(hz)}
              </text>
            </g>
          );
        })}

        {hasCurve && (
          <>
            <path d={fillPath} fill="url(#eqFill)" />
            <path
              d={linePath}
              fill="none"
              stroke="var(--primary)"
              strokeWidth={2.4}
              strokeLinejoin="round"
              strokeLinecap="round"
            />
          </>
        )}

        {hasCurve &&
          nodes.map((node) => {
            const hovered = hover === node.index;
            const radius = hovered ? 6 : 4.5;
            // Hide labels that would overlap the previous one, like the
            // Python chart widget (minimum 30 px spacing).
            const showLabel = labelVisible.has(node.index);
            return (
              <g key={`node-${node.index}`}>
                <circle
                  cx={node.x}
                  cy={node.y}
                  r={radius}
                  fill={hovered ? "var(--tertiary)" : "var(--primary)"}
                  stroke="var(--surface)"
                  strokeWidth={2}
                />
                {showLabel && (
                  <text
                    x={node.x}
                    y={node.y + (node.gain >= 0 ? -12 : 18)}
                    textAnchor="middle"
                    className="chart-node-label"
                  >
                    #{node.band}
                  </text>
                )}
              </g>
            );
          })}

        {hoveredNode && pointer && (
          <g pointerEvents="none">
            <rect
              x={tooltipX}
              y={tooltipY}
              width={tooltipWidth}
              height={30}
              rx={8}
              fill="var(--inverse-surface)"
            />
            <text
              x={tooltipX + tooltipWidth / 2}
              y={tooltipY + 19}
              textAnchor="middle"
              className="chart-tooltip-text"
            >
              {tooltipText}
            </text>
          </g>
        )}
      </svg>

      {!hasCurve && (
        <div className="chart-empty">
          <Icon name="graphic_eq" size={48} />
          <span>{emptyText}</span>
        </div>
      )}
    </div>
  );
}
