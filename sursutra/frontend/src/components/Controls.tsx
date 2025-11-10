import { FormEvent, useState } from "react";
import { GeneratePayload, StylePreset } from "../api";

type ControlsProps = {
  busy: boolean;
  onSubmit: (payload: GeneratePayload) => void;
};

const STYLES: { label: string; value: StylePreset }[] = [
  { label: "Hip-Hop", value: "hiphop" },
  { label: "Lofi/Slow", value: "lofi" },
  { label: "Romantic Ballad", value: "ballad" },
  { label: "Festival Upbeat", value: "festival" },
];

const DEFAULTS: Record<StylePreset, { bpm: number; key: string }> = {
  hiphop: { bpm: 88, key: "A minor" },
  lofi: { bpm: 70, key: "D maj7" },
  ballad: { bpm: 72, key: "G major" },
  festival: { bpm: 108, key: "C major" },
};

export function Controls({ busy, onSubmit }: ControlsProps) {
  const [style, setStyle] = useState<StylePreset>("hiphop");
  const [mood, setMood] = useState("moody");
  const [bpm, setBpm] = useState(DEFAULTS["hiphop"].bpm);
  const [key, setKey] = useState(DEFAULTS["hiphop"].key);
  const [duration, setDuration] = useState(60);
  const [seed, setSeed] = useState(1337);
  const [useIndian, setUseIndian] = useState(true);
  const [enableDrums, setEnableDrums] = useState(false);

  function handleStyleChange(next: StylePreset) {
    setStyle(next);
    setBpm(DEFAULTS[next].bpm);
    setKey(DEFAULTS[next].key);
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    onSubmit({
      style,
      mood,
      bpm,
      key,
      duration_sec: duration,
      seed,
      use_indian_instruments: useIndian,
      enable_drums_sfx: enableDrums,
    });
  }

  return (
    <form className="card" onSubmit={handleSubmit}>
      <div className="controls-grid">
        <div>
          <label htmlFor="style">Style preset</label>
          <select
            id="style"
            value={style}
            onChange={(event) => handleStyleChange(event.target.value as StylePreset)}
          >
            {STYLES.map((preset) => (
              <option key={preset.value} value={preset.value}>
                {preset.label}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label htmlFor="mood">Mood</label>
          <input id="mood" value={mood} onChange={(event) => setMood(event.target.value)} />
        </div>

        <div>
          <label htmlFor="bpm">BPM</label>
          <input
            id="bpm"
            type="number"
            min={40}
            max={200}
            value={bpm}
            onChange={(event) => setBpm(Number(event.target.value))}
          />
        </div>

        <div>
          <label htmlFor="key">Key</label>
          <input id="key" value={key} onChange={(event) => setKey(event.target.value)} />
        </div>

        <div>
          <label htmlFor="duration">Duration (sec)</label>
          <input
            id="duration"
            type="number"
            min={10}
            max={180}
            value={duration}
            onChange={(event) => setDuration(Number(event.target.value))}
          />
        </div>

        <div>
          <label htmlFor="seed">Seed</label>
          <input
            id="seed"
            type="number"
            min={0}
            value={seed}
            onChange={(event) => setSeed(Number(event.target.value))}
          />
        </div>
      </div>

      <div className="toggle-group" style={{ marginTop: "1.5rem" }}>
        <label>
          <input
            type="checkbox"
            checked={useIndian}
            onChange={(event) => setUseIndian(event.target.checked)}
          />
          Indian instruments
        </label>

        <label>
          <input
            type="checkbox"
            checked={enableDrums}
            onChange={(event) => setEnableDrums(event.target.checked)}
          />
          Drums / SFX layer
        </label>
      </div>

      <button className="primary" type="submit" disabled={busy} style={{ marginTop: "1.5rem" }}>
        {busy ? "Generating..." : "Generate"}
      </button>
    </form>
  );
}

