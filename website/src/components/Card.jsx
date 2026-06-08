// Container card. variant: "" (default faint) | "active" | "solid" | "plain"
// Optional `icon` (node) renders in a rounded icon chip above the title.
export default function Card({ variant = "", icon, title, children, className = "" }) {
  const v = variant ? ` card-${variant}` : "";
  return (
    <div className={`card${v} ${className}`}>
      {icon && <div className="card-icon">{icon}</div>}
      {title && <div className="card-title">{title}</div>}
      {children && <div className="card-text">{children}</div>}
    </div>
  );
}
