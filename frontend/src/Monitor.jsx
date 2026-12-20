import React, { useState, useRef } from "react";
import { Sun, Radio, Upload } from "lucide-react";
import { fmt } from "./format";
const utc = (t) =>
  t ? t.replace("T", " ").slice(0, 19) + " UTC" : "Unavailable";
export default function Monitor({ a, api, Preview, Risk }) {
  const [file, F] = useState(null),
    [at, T] = useState(""),
    [result, R] = useState(null),
    [error, E] = useState(""),
    [busy, B] = useState(false);
  const seq = useRef(0);
  const m = a.monitor;
  if (!m)
    return <article>Return to observations to access NOAA monitoring.</article>;
  const { image, last } = m,
    x = a.data["X-ray"];
  async function check(blob, date = "") {
    const id = ++seq.current;
    F(blob);
    T(date);
    E("");
    R(null);
    B(true);
    try {
      const data = new FormData();
      data.append("file", blob);
      const res = await api("solar/match?at=" + encodeURIComponent(date), data);
      if (seq.current === id) R(res);
    } catch (err) {
      if (seq.current === id) E(err.message);
    } finally {
      if (seq.current === id) B(false);
    }
  }
  return (
    <>
      <div className="two">
        <section>
          <header>
            <Sun />
            GOES · SUVI 131 Å{" "}
            <small>
              {image?.fresh
                ? "Near real time"
                : image
                  ? "Older or cached image"
                  : "Awaiting feed"}
            </small>
          </header>
          {image ? (
            <div className="pad">
              <img
                style={{
                  height: "clamp(280px,32vw,440px)",
                  width: "100%",
                  objectFit: "contain",
                  background: "black",
                  borderRadius: 16,
                }}
                src={image.path}
                alt="NOAA extreme ultraviolet Sun"
              />
              <div className="flex justify-between items-center mt-3">
                <small>Frame end · {utc(image.time)}</small>
                <a href={image.path} download={image.name}>
                  Save original PNG ↓
                </a>
              </div>
            </div>
          ) : (
            <div className="pad">No SUVI image available.</div>
          )}
        </section>
        <div className="grid gap-4">
          <Risk r={a.risk} />
          <section>
            <header>
              <Radio />
              NOAA · GOES observations
            </header>
            <div className="pad">
              <div>
                X-ray flux · {fmt(x?.value)} W/m² · {x?.status || "Unavailable"}
              </div>
              <small>{utc(x?.observed)}</small>
              <div className="mt-3">
                Latest reported flare · {last?.grade || "Unavailable"}{" "}
                {last?.end ? " · Ended" : ""}
              </div>
              <small>Peak {utc(last?.peak)}</small>
              <br />
              <a href={m.catalog} target="_blank" rel="noreferrer">
                NOAA flare catalog ↗ · checked {utc(m.checked.events)}
              </a>
              {Object.keys(m.errors).length > 0 && (
                <article>
                  Refresh failed for {Object.keys(m.errors).join(", ")}.
                  Retrying automatically.
                </article>
              )}
            </div>
          </section>
        </div>
      </div>
      <section>
        <header>
          <Upload />
          Image analysis <small>Recorded conditions at capture</small>
        </header>
        <div className="pad">
          Upload a PNG or JPEG to check NOAA readings at capture time.
          FlareSight recognizes original SUVI frames from this session. Other
          images need a UTC timestamp.
          <div className="bar upload">
            <input
              aria-label="Solar observation"
              type="file"
              accept="image/png,image/jpeg"
              onChange={(ev) => {
                let f = ev.target.files[0];
                if (f) check(f);
                ev.target.value = "";
              }}
            />
            {file && (
              <button
                onClick={() => {
                  seq.current++;
                  B(false);
                  F(null);
                  R(null);
                  E("");
                }}
              >
                Clear
              </button>
            )}
            {busy && "Checking NOAA records…"}
          </div>
          {error && <article>{error}</article>}
          {file && !error && (
            <div className="two">
              <div>
                <div className="disk" style={{ maxWidth: 360 }}>
                  <Preview file={file} />
                </div>
                <small>{file.name}</small>
                {result && !result.verified && (
                  <>
                    <label>
                      Capture time UTC
                      <input
                        type="datetime-local"
                        step="1"
                        value={at}
                        onChange={(ev) => {
                          T(ev.target.value);
                          R({ requires_time: true });
                        }}
                      />
                    </label>
                    <button
                      className="primary"
                      disabled={!at}
                      onClick={() => check(file, at)}
                    >
                      Check recorded conditions
                    </button>
                  </>
                )}
              </div>
              {result?.risk ? (
                <div>
                  <strong>
                    {result.verified
                      ? "Exact NOAA frame match"
                      : "User-supplied time"}{" "}
                    · {utc(result.time)}
                  </strong>
                  <p>
                    Weather-based estimate. Image pixels do not determine this
                    score.
                  </p>
                  <Risk r={result.risk} />
                  <div className="mt-3">
                    {result.event
                      ? "NOAA flare during capture · " + result.event.grade
                      : "No overlapping flare found in the loaded seven-day catalog."}
                  </div>
                  {Object.entries(result.data).map(([k, v]) => (
                    <label key={k}>
                      {k} · {fmt(v.value)} {a.units[k]}
                      <small>{utc(v.observed)}</small>
                    </label>
                  ))}
                </div>
              ) : result?.requires_time ? (
                <article>
                  Capture time unknown. Enter the image’s original UTC time to
                  match observations. Coverage depends on the local NOAA record.
                </article>
              ) : null}
            </div>
          )}
        </div>
      </section>
    </>
  );
}
