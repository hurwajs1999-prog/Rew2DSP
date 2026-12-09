import { describe, expect, it } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { Chart } from "../Chart";

describe("Chart", () => {
  it("shows the empty state without a curve", () => {
    render(<Chart points={[]} filters={[]} emptyText="Load a REW file" />);
    expect(screen.getByText("Load a REW file")).toBeInTheDocument();
  });

  it("shows a tooltip when hovering a band marker", () => {
    const { container } = render(
      <Chart
        points={[
          { freq: 20, gain: 0 },
          { freq: 20000, gain: 0 },
        ]}
        filters={[{ band: 1, freq: "100", gain: "0", q: "1", enabled: true }]}
        emptyText="empty"
      />,
    );
    const svg = container.querySelector("svg");
    expect(svg).not.toBeNull();
    Object.defineProperty(svg as Element, "getBoundingClientRect", {
      value: () => ({
        x: 0,
        y: 0,
        left: 0,
        top: 0,
        right: 1000,
        bottom: 380,
        width: 1000,
        height: 380,
        toJSON: () => undefined,
      }),
    });

    const t =
      (Math.log10(100) - Math.log10(20)) /
      (Math.log10(20000) - Math.log10(20));
    const x = 58 + t * (976 - 58);
    const y = 20 + ((12 - 0) / (12 - -18)) * (334 - 20);
    fireEvent.mouseMove(svg as Element, { clientX: x, clientY: y });
    expect(screen.getByText(/#1\s+100 Hz\s+0 dB\s+Q 1/)).toBeInTheDocument();
  });
});
