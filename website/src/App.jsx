import WaveBackground from "./components/WaveBackground.jsx";
import Footer from "./components/Footer.jsx";
import Hero from "./sections/Hero.jsx";
import Question from "./sections/Question.jsx";
import Data from "./sections/Data.jsx";
import Method from "./sections/Method.jsx";
import Findings from "./sections/Findings.jsx";
import Implications from "./sections/Implications.jsx";

export default function App() {
  return (
    <>
      <WaveBackground />
      <main>
        <Hero />
        <Question />
        <Data />
        <Method />
        <Findings />
        <Implications />
      </main>
      <Footer />
    </>
  );
}
