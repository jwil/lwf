import { FormEvent, useState } from "react";

type Props = {
  onSubmit: (address: string) => void;
  isLoading: boolean;
};

export function AddressForm({ onSubmit, isLoading }: Props) {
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
      <label htmlFor="address-input">Property address</label>
      <input
        id="address-input"
        value={value}
        onChange={(event) => setValue(event.target.value)}
        placeholder="123 Example St, Ashland, OR 97520"
      />
      <button type="submit" disabled={isLoading}>
        {isLoading ? "Generating..." : "Generate site plan"}
      </button>
    </form>
  );
}
