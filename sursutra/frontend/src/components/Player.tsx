import { useMemo } from "react";
import { GenerationJobResult } from "../api";

type PlayerProps = {
  job: GenerationJobResult | null;
};

export function Player({ job }: PlayerProps) {
  const result = job?.result ?? null;

  const statusChip = useMemo(() => {
    if (!job) return null;
    const label = job.status === "done" ? "Ready" : job.status;
    return <span className="status-chip">Status: {label}</span>;
  }, [job]);

  if (!job) {
    return null;
  }

  return (
    <div className="card">
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h2 style={{ margin: 0 }}>Generation result</h2>
        {statusChip}
      </div>

      {job.status === "error" && <p role="alert">{job.error ?? "An error occurred."}</p>}

      {result && job.status === "done" && (
        <div className="result-grid">
          <div>
            <strong>Seed:</strong> {result.seed} &bull; <strong>LUFS:</strong> {result.lufs.toFixed(1)}
          </div>
          <audio className="audio-player" controls src={result.mix_mp3_url}></audio>
          <div>
            <a href={result.mix_wav_url} download>
              Download WAV
            </a>
            {" · "}
            <a href={result.mix_mp3_url} download>
              Download MP3
            </a>
          </div>
          <div>
            <h3>Stems</h3>
            <ul>
              {Object.entries(result.stems).map(([stem, url]) => (
                <li key={stem}>
                  <a href={url} download>
                    {stem}
                  </a>
                </li>
              ))}
            </ul>
          </div>
        </div>
      )}
    </div>
  );
}

