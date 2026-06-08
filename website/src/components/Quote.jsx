// Pull-quote with a large emerald quote mark.
export default function Quote({ children, by }) {
  return (
    <figure style={{ margin: 0 }}>
      <div className="quote-mark" aria-hidden="true">&ldquo;</div>
      <blockquote className="quote-text" style={{ margin: "8px 0 0" }}>{children}</blockquote>
      {by && <figcaption className="quote-by">&mdash; {by}</figcaption>}
    </figure>
  );
}
