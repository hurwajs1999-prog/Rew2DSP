import type { CSSProperties } from "react";

// Material Symbols are bundled as SVG files. Rendering them through a CSS mask
// lets us tint them with the current text color and avoids a runtime icon font.
const modules = import.meta.glob("../assets/icons/*.svg", {
  eager: true,
  query: "?url",
  import: "default",
}) as Record<string, string>;

const ICONS: Record<string, string> = {};
for (const [path, url] of Object.entries(modules)) {
  const name = path.split("/").pop()?.replace(/\.svg$/, "");
  if (name) ICONS[name] = url;
}

interface IconProps {
  name: string;
  size?: number;
  className?: string;
  style?: CSSProperties;
}

export function Icon({ name, size = 20, className, style }: IconProps) {
  const url = ICONS[name];
  if (!url) {
    return <span className={className} style={{ width: size, height: size, ...style }} />;
  }
  return (
    <span
      aria-hidden="true"
      className={`icon ${className ?? ""}`}
      style={{
        width: size,
        height: size,
        WebkitMaskImage: `url("${url}")`,
        maskImage: `url("${url}")`,
        ...style,
      }}
    />
  );
}
