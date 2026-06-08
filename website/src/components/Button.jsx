// Pill button. variant: "primary" | "secondary" | "ghost"
export default function Button({ variant = "primary", children, as = "button", ...props }) {
  const Tag = as;
  return (
    <Tag className={`btn btn-${variant}`} {...props}>
      {children}
    </Tag>
  );
}
