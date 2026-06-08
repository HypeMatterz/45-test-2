import SectionHeading from "../components/SectionHeading.jsx";

const DATA = [
  { n: "1,991", t: "U.S. adults", d: "Final analytic sample recruited through PureSpectrum and surveyed in Qualtrics." },
  { n: "11,946", t: "Observations", d: "Six respondent-by-clip observations per participant after quality-control filtering." },
  { n: "10", t: "Voice conditions", d: "Five artificiality levels crossed with male and female voices." },
  { n: "6", t: "Topics", d: "AI Companion, Data Breaches, Maduro, Tariffs, Jordan vs LeBron, and Taylor Swift." },
];

export default function Data() {
  return (
    <section className="section container" id="data">
      <SectionHeading
        center
        eyebrow="Data"
        title="6 x (5 x 2) mixed-design survey"
        sub="Each respondent heard six AI-voiced clips. Voice artificiality and gender were randomly assigned for each clip, while topic order was randomized."
      />
      <div className="story-card data-card">
        <div className="stat-grid">
          {DATA.map((m) => (
            <div className="stat-tile" key={m.t}>
              <div className="method-num">{m.n}</div>
              <div className="card-title" style={{ fontSize: "1.02rem" }}>{m.t}</div>
              <p className="card-text" style={{ marginTop: 6 }}>{m.d}</p>
            </div>
          ))}
        </div>
        <div className="outcome-band">
          <div>
            <span className="eyebrow">Measured after each clip</span>
            <h3>Two ordered outcomes</h3>
          </div>
          <div className="outcome-measure">
            <strong>Agreement</strong>
            <span>Five-point Likert-style scale</span>
          </div>
          <div className="outcome-measure">
            <strong>Trust</strong>
            <span>Seven-point Likert-style scale</span>
          </div>
        </div>
      </div>
    </section>
  );
}
