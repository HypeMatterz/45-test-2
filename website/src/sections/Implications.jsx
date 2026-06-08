import Card from "../components/Card.jsx";
import SectionHeading from "../components/SectionHeading.jsx";

const IMPL = [
  { t: "Disclosure may not stop acceptance", d: "The paper argues that labeling an AI-generated voice may reduce trust in the speaker while a well-crafted message could still remain compelling. Trust in a source and agreement with its message were shaped by different factors." },
  { t: "Disclosure may penalize female voices more", d: "Potential AI-disclosure mandates may fall hardest on female voices because voices perceived as AI-generated received a disproportionately larger trust penalty when they were female." },
  { t: "Market incentives could favor male voices", d: "Lower-fidelity, lower-priced male voices may be more cost effective if comparable female voices are more distrusted for sounding artificial. Over time, that incentive could entrench a gendered hierarchy in AI-generated media.", active: true },
];

const LIMITS = [
  "There was no human-voice baseline; the study compares AI voices with other AI voices.",
  "Each condition used one voice character or hybrid character, so character-specific traits may contribute to estimated effects.",
  "The level 5 female voice came from TikTok Voice while the other voices came from ElevenLabs, creating a potential confound.",
  "The six topics do not represent every journalistic domain.",
  "Pre-existing attitudes toward the topics were not measured before treatment.",
];

export default function Implications() {
  return (
    <section className="section container" id="takeaway">
      <div className="story-card takeaway-panel">
        <SectionHeading
          center
          eyebrow="Takeaway"
          title="What the paper says these findings imply"
          sub="The Discussion treats these as practical concerns and possible consequences, not as outcomes directly tested by the experiment."
        />
        <div className="takeaway-grid">
          {IMPL.map((c, i) => (
            <Card key={i} variant={c.active ? "active" : ""} title={c.t}>{c.d}</Card>
          ))}
        </div>
        <div className="scope-note">
          <ul className="scope-list">
            {LIMITS.map((limit) => <li key={limit}>{limit}</li>)}
          </ul>
        </div>
      </div>
    </section>
  );
}
