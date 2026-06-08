import SectionHeading from "../components/SectionHeading.jsx";

const ANALYSIS = [
  { n: "Observed means", t: "Describe the raw pattern", d: "Group means provide an initial view of trust across artificiality levels, voice gender, and perceived AI detection." },
  { n: "Ordinal models", t: "Estimate adjusted associations", d: "Mixed-effects ordinal logistic regressions include treatment conditions, demographic controls, and respondent-level random intercepts." },
  { n: "CatBoost + SHAP", t: "Capture nonlinear importance", d: "Gradient-boosted trees model nonlinearities and interactions; SHAP values show predictor importance and direction." },
];

export default function Method() {
  return (
    <section className="section container" id="method">
      <SectionHeading
        center
        eyebrow="Method"
        title="Three complementary analyses"
        sub="Models respected the ordered outcome scales and the repeated observations from each respondent. CatBoost performance was evaluated with respondent-grouped cross-validation."
      />
      <div className="story-card method-card">
        <div className="method-flow">
        {ANALYSIS.map((m, i) => (
          <div className="method-step" key={i}>
            <div className="method-num" style={{ fontSize: "1.15rem" }}>{m.n}</div>
            <div className="card-title" style={{ fontSize: "1.02rem", marginTop: 6 }}>{m.t}</div>
            <p className="card-text" style={{ marginTop: 6 }}>{m.d}</p>
          </div>
        ))}
        </div>
      </div>
    </section>
  );
}
