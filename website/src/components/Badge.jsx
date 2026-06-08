// Number badge. variant: "dark" | "light"
export default function Badge({ children, variant = "dark" }) {
  return <span className={`badge badge-${variant}`}>{children}</span>;
}
