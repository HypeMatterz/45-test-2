export default function Nav() {
  return (
    <nav className="nav">
      <div className="container nav-inner">
        <a className="brand" href="#top">
          <span className="brand-mark">D</span>
          Vox Machinae
        </a>
        <div className="nav-links">
          <a href="#question">Question</a>
          <a href="#data">Data</a>
          <a href="#method">Method</a>
          <a href="#results">Result</a>
          <a href="#takeaway">Takeaway</a>
        </div>
      </div>
    </nav>
  );
}
