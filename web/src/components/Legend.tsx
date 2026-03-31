export function Legend() {
  return (
    <section className="legend card">
      <div className="legend-item">
        <span className="swatch building" />
        Structure footprint
      </div>
      <div className="legend-item">
        <span className="swatch band zone-red" />
        0-10 ft ignition zone
      </div>
      <div className="legend-item">
        <span className="swatch band zone-mid" />
        10-50 ft transition zones
      </div>
      <div className="legend-item">
        <span className="swatch band zone-green" />
        Beyond 50 ft
      </div>
      <div className="legend-item">
        <span className="swatch plant" />
        Plant icon
      </div>
    </section>
  );
}
