import SectionHeading from "../components/SectionHeading.jsx";
import figure1 from "../../figures/figure1.png";
import figure2 from "../../figures/figure2.png";
import figure3 from "../../figures/figure3.png";
import figure4 from "../../figures/figure4.png";

const RESULTS = [
  {
    label: "Finding 1",
    title: "Agreement and trust follow different cues",
    body: "In the adjusted ordinal models, agreement varied most across statement topics, while voice gender had the largest coefficient for trust.",
    points: [
      "AI Companion had the lowest agreement coefficient (-0.886), while Data Breaches had the highest (0.627).",
      "For trust, voice gender had the largest coefficient (0.840), ahead of artificiality (-0.577) and every topic coefficient.",
      "H1 was supported, while H2 was refuted because voice gender, not artificiality, was the strongest predictor of trust.",
    ],
    img: figure1,
    alt: "Mixed-effects ordinal logistic regression coefficients for agreement and trust",
    figcap: "Mixed-effects ordinal logistic regression coefficients for agreement and trust. Lines show 95% confidence intervals.",
  },
  {
    label: "Finding 1 · Model check",
    title: "The trust model also ranks voice gender first",
    body: "The CatBoost model reached the same broad conclusion as the ordinal regression: voice gender carried the most weight for predicted trust.",
    points: [
      "Voice gender had the highest mean absolute SHAP value (0.236).",
      "Artificiality's mean absolute SHAP value was 0.089.",
      "Male voices clustered on the positive side of the SHAP axis, while female voices clustered on the negative side.",
    ],
    img: figure2,
    alt: "SHAP values for the CatBoost model predicting trust",
    figcap: "SHAP values for the CatBoost trust model. Red indicates high feature values and blue indicates low feature values.",
    reverse: true,
  },
  {
    label: "Finding 2",
    title: "Female voices are asymmetrically penalized as artificiality rises",
    body: "Male and female voices received nearly equal mean trust at the most human-like level. The gap appeared once voices became less human-like.",
    points: [
      "At level 1, mean trust was 5.20 for male voices and 5.16 for female voices.",
      "At level 2, female-voice trust fell to 4.54 while male-voice trust rose slightly to 5.25.",
      "When perceived as AI-generated, mean trust fell about 0.19 points for male voices and about 0.59 points for female voices.",
    ],
    img: figure3,
    alt: "Mean trust by artificiality, voice gender, and perceived AI detection",
    figcap: "Mean trust by voice gender across artificiality levels and perceived AI detection. Error bars show standard errors of the mean.",
  },
  {
    label: "Finding 2 · Adjusted gap",
    title: "The modeled trust gap appears after level 1",
    body: "The adjusted male-female trust gap was small and statistically uncertain at the most human-like level, then widened and remained positive.",
    points: [
      "At level 1, the predicted male-female trust gap was 0.08 points.",
      "At levels 2 through 5, the predicted gap stayed between about 0.57 and 0.66 points.",
      "The gap varied by topic, with especially large differences for Data Breaches and Maduro.",
    ],
    img: figure4,
    alt: "Predicted male-female trust gap by artificiality and topic",
    figcap: "Model-predicted male-female trust differences by artificiality level. Error bars show 95% confidence intervals.",
    reverse: true,
  },
];

export default function Findings() {
  return (
    <>
      <section className="section container result-intro" id="results">
        <SectionHeading
          center
          eyebrow="Result"
          title="Two findings, shown across four figures"
          sub="The paper reports one finding about the different drivers of agreement and trust, and a second about the asymmetric trust penalty faced by female voices."
        />
      </section>

      {RESULTS.map((result) => (
        <section className="section container result-section" key={result.title}>
          <div className={`result-layout${result.reverse ? " reverse" : ""}`}>
            <div className="result-content">
              <span className="eyebrow">{result.label}</span>
              <h2 className="section-title">{result.title}</h2>
              <p>{result.body}</p>
              <ul>
                {result.points.map((point) => <li key={point}>{point}</li>)}
              </ul>
            </div>
            <figure className="result-figure story-card">
              <img src={result.img} alt={result.alt} />
              <figcaption>{result.figcap}</figcaption>
            </figure>
          </div>
        </section>
      ))}
    </>
  );
}
