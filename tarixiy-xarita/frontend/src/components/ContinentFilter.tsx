/** Qit'alar bo'yicha filtr. */

interface Props {
  continents: string[];
  value: string | null;
  onChange: (value: string | null) => void;
}

export function ContinentFilter({ continents, value, onChange }: Props) {
  return (
    <div className="filters" role="group" aria-label="Qitʼalar boʻyicha filtr">
      <button
        type="button"
        className={`chip${value === null ? ' chip--active' : ''}`}
        onClick={() => onChange(null)}
      >
        Barcha davlatlar
      </button>
      {continents.map((continent) => (
        <button
          key={continent}
          type="button"
          className={`chip${value === continent ? ' chip--active' : ''}`}
          onClick={() => onChange(value === continent ? null : continent)}
        >
          {continent}
        </button>
      ))}
    </div>
  );
}
