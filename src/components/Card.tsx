import type { ReactNode } from "react";
import { Icon } from "./Icon";

interface CardProps {
  title: string;
  icon?: string;
  trailing?: ReactNode;
  variant?: "outlined" | "elevated" | "low";
  children: ReactNode;
  className?: string;
}

export function Card({
  title,
  icon,
  trailing,
  variant = "elevated",
  children,
  className,
}: CardProps) {
  return (
    <section className={`card card-${variant} ${className ?? ""}`}>
      <header className="card-header">
        <div className="card-title">
          {icon && <Icon name={icon} size={20} />}
          <h2>{title}</h2>
        </div>
        {trailing && <div className="card-trailing">{trailing}</div>}
      </header>
      <div className="card-body">{children}</div>
    </section>
  );
}
