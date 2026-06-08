// Eyebrow + title + optional sub-line. Pass center to center it.
export default function SectionHeading({ eyebrow, title, sub, center = false }) {
  return (
    <div className={center ? "center" : ""} style={center ? { margin: "0 auto" } : undefined}>
      {eyebrow && <span className="eyebrow">{eyebrow}</span>}
      <h2 className="section-title">{title}</h2>
      {sub && (
        <p className="section-sub" style={center ? { marginLeft: "auto", marginRight: "auto", marginTop: 14 } : { marginTop: 14 }}>
          {sub}
        </p>
      )}
    </div>
  );
}
