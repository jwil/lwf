import { FormEvent, useState } from "react";

type Props = {
  onSubmit: (input: string) => void;
  isLoading: boolean;
  disabled?: boolean;
};

export function AddressForm({ onSubmit, isLoading, disabled = false }: Props) {
  const [value, setValue] = useState("");

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    if (!value.trim()) {
      return;
    }
    onSubmit(value.trim());
  };

  return (
    <form className="card stack" onSubmit={handleSubmit}>
      <div className="stack compact">
        <label htmlFor="address-input">Property Address</label>
        <p className="field-help">Enter a property address or GPS coordinates.</p>
      </div>
      <input
        id="address-input"
        value={value}
        onChange={(event) => setValue(event.target.value)}
        placeholder="123 Example St, Ashland, OR 97520 or 42.1967613,-122.7198115"
      />
      <button type="submit" disabled={disabled}>
        {isLoading ? "Finding..." : "Find Property"}
      </button>
    </form>
  );
}
