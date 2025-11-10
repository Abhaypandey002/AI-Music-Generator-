import { useCallback, useState } from "react";
import { GeneratePayload, GenerationJobResult, pollJob, postGenerate } from "./api";
import { Controls } from "./components/Controls";
import { Player } from "./components/Player";

export default function App() {
  const [job, setJob] = useState<GenerationJobResult | null>(null);
  const [isSubmitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const pollLoop = useCallback((jobId: string) => {
    let attempt = 0;

    const tick = async () => {
      try {
        const response = await pollJob(jobId);
        setJob(response);
        if (response.status === "done" || response.status === "error") {
          setSubmitting(false);
          return;
        }
      } catch (err) {
        console.error(err);
      }
      attempt += 1;
      const timeout = Math.min(3000, 400 * Math.pow(1.5, attempt));
      window.setTimeout(tick, timeout);
    };

    tick();
  }, []);

  const handleSubmit = useCallback(
    async (payload: GeneratePayload) => {
      setSubmitting(true);
      setError(null);
      setJob(null);
      try {
        const response = await postGenerate(payload);
        const jobStub: GenerationJobResult = {
          job_id: response.job_id,
          status: "queued",
          result: null,
          error: null,
        };
        setJob(jobStub);
        pollLoop(response.job_id);
      } catch (err) {
        console.error(err);
        setSubmitting(false);
        setError(err instanceof Error ? err.message : "Request failed");
      }
    },
    [pollLoop]
  );

  return (
    <div className="app-container">
      <h1>SurSutra — Hindi AI Music Generator</h1>
      <p>Generate Hindi-flavoured instrumentals with deterministic seeds and downloadable stems.</p>

      {error && (
        <div className="card" role="alert">
          <strong>Request failed:</strong> {error}
        </div>
      )}

      <Controls busy={isSubmitting} onSubmit={handleSubmit} />
      <Player job={job} />
    </div>
  );
}

