import type { ButtonHTMLAttributes, ReactNode } from "react";
import { Icon } from "./Icon";

type Variant = "filled" | "tonal" | "text" | "outlined";

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
  icon?: string;
  children?: ReactNode;
}

export function Button({
  variant = "text",
  icon,
  children,
  className,
  ...rest
}: ButtonProps) {
  return (
    <button className={`btn btn-${variant} ${className ?? ""}`} {...rest}>
      {icon && <Icon name={icon} size={18} />}
      {children}
    </button>
  );
}

interface IconButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  icon: string;
  label: string;
  size?: number;
  danger?: boolean;
}

export function IconButton({
  icon,
  label,
  size = 20,
  danger,
  className,
  ...rest
}: IconButtonProps) {
  return (
    <button
      className={`icon-btn ${danger ? "icon-btn-danger" : ""} ${className ?? ""}`}
      aria-label={label}
      title={label}
      {...rest}
    >
      <Icon name={icon} size={size} />
    </button>
  );
}
