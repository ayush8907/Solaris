import React, { useState, useEffect } from "react";
import {
  Sun,
  Magnet,
  ScanLine,
  ShieldCheck,
  Download,
  ImagePlus,
  History,
} from "lucide-react";
const kinds = ["continuum", "magnetogram"];
const pct = (n) => (100 * n).toFixed(1) + "%";
export default function Classifier({ a, api, Preview }) {
  const [files, F] = useState({}),
    [result, R] = useState(null),
    [busy, B] = useState(false),
    [error, E] = useState(""),
    [examples, X] = useState([]),
    [sample, S] = useState(null),
    [records, H] = useState([]);
  const ready = kinds.every((k) => a.regions?.[k]);
  useEffect(() => {
    fetch("/regions/index.json")
      .then((r) => r.json())
      .then(X)
      .catch(() => X([]));
  }, []);
  useEffect(() => {
    api("regions/history")
      .then(H)
      .catch(() => H([]));
  }, [result]);
  function select(k, f) {
    F({ ...files, [k]: f });
    R(null);
    E("");
    S(null);
  }
  async function choose(id) {
    if (!id) {
      F({});
      S(null);
      R(null);
      E("");
      return;
    }
    B(true);
    E("");
    R(null);
    F({});
    S(null);
    try {
      const item = examples.find((x) => x.id === id),
        pair = {};
      for (const k of kinds) {
        const name = id + "_" + k + ".png",
          res = await fetch("/regions/" + name);
        if (!res.ok) throw Error("Example image unavailable.");
        pair[k] = new File([await res.blob()], name, { type: "image/png" });
      }
      F(pair);
      S(item);
    } catch (e) {
      E(e.message);
    } finally {
      B(false);
    }
  }
  async function run() {
    B(true);
    E("");
    R(null);
    try {
      const data = new FormData();
      kinds.forEach((k) => data.append(k, files[k]));
      R(await api("regions/classify", data));
    } catch (e) {
      E(e.message);
    } finally {
      B(false);
    }
  }
  return (
    <>
      <section className="classifier">
        <header>
          <ScanLine />
          Active region classification{" "}
          <small>{ready ? "Two local CNNs ready" : "Models unavailable"}</small>
        </header>
        <div className="pad">
          <p>
            Choose two HMI close-ups of the same sunspot group. Use the visible
            surface on the left and its grayscale magnetic field on the right.
            No date or time required.
          </p>
          <div className="samplebar">
            <select
              aria-label="Archived region"
              value={sample?.id || ""}
              disabled={busy}
              onChange={(ev) => choose(ev.target.value)}
            >
              <option value="">Upload your own pair</option>
              {examples.map((x) => (
                <option key={x.id} value={x.id}>
                  NOAA {x.region} · {x.date}
                </option>
              ))}
            </select>
            {sample ? (
              <a target="_blank" rel="noreferrer" href={sample.report}>
                NOAA region report ↗
              </a>
            ) : (
              <small>Or select a real archived pair from SolarMonitor</small>
            )}
          </div>
          <div className="two">
            {kinds.map((k, i) => {
              const item = result?.[k],
                Icon = i ? Magnet : Sun;
              return (
                <div key={k} className="regionSlot">
                  <strong>
                    <Icon />
                    {i ? "Magnetogram CNN" : "Continuum CNN"}
                  </strong>
                  <label className="regionDrop">
                    {files[k] ? (
                      <Preview file={files[k]} />
                    ) : (
                      <>
                        <ImagePlus />
                        Choose {k} image
                      </>
                    )}
                    <input
                      disabled={busy}
                      aria-label={k + " image"}
                      type="file"
                      accept="image/png,image/jpeg"
                      onChange={(ev) => {
                        let f = ev.target.files[0];
                        if (f) select(k, f);
                        ev.target.value = "";
                      }}
                    />
                  </label>
                  <div className="fileinfo">
                    <small>
                      {files[k]?.name || "PNG or JPEG · Up to 8 MB"}
                    </small>
                    {sample && (
                      <a
                        href={"/regions/" + files[k].name}
                        download
                        title={"Save " + k}
                      >
                        <Download />
                      </a>
                    )}
                  </div>
                  {item && (
                    <div className="prediction">
                      <img
                        src={"data:image/png;base64," + item.preview}
                        alt={"Processed " + k + " input"}
                      />
                      <div>
                        <strong>
                          {item.label} · {pct(item.score)}
                        </strong>
                        <p>
                          Alpha {pct(item.scores.Alpha)} &nbsp; Beta{" "}
                          {pct(item.scores.Beta)}
                        </p>
                        <small>
                          {item.ms} ms · {item.version}
                        </small>
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
          <div className="samplebar">
            <button
              className="primary"
              disabled={
                busy || !ready || !files.continuum || !files.magnetogram
              }
              onClick={run}
            >
              <ScanLine />
              {busy ? "Processing…" : "Classify both images"}
            </button>
            <button disabled={busy} onClick={() => choose("")}>
              Clear
            </button>
            <small>
              Images stay on this computer. Only scores and metadata enter the
              log.
            </small>
          </div>
          {error && <article role="alert">{error}</article>}
          {result && (
            <div role="status" className="advisory">
              <strong>
                <ShieldCheck />
                {result.action}
              </strong>
              {result.reason}
              {sample && (
                <p>
                  NOAA reference label · {sample.label}. The models use only
                  pixels.
                </p>
              )}
            </div>
          )}
          <p>
            Experimental, uncalibrated scores. On 81 independent 2025 regions,
            continuum accuracy was 59%, magnetogram accuracy was 60%, and 65
            pairs had insufficient evidence. Always choosing Beta scored 68%.
            Scores describe Alpha or Beta, not flare probability. Other magnetic
            classes and full-disk images are outside training. This advisory
            never changes the satellite mode.
          </p>
          <details>
            <summary>Input requirements and decision rules</summary>
            <div className="pad">
              Use SolarMonitor HMI active-region plots or similarly centered,
              tightly framed crops. Avoid ordinary Sun photos and ultraviolet
              images. You must verify the two views correspond to one region.
              Each model must reach 70%. Two Alpha results suggest normal
              monitoring. Two Beta results trigger a protection advisory.
              Disagreement triggers caution. Lower scores require more evidence.
              Data courtesy of SolarMonitor, SDO/HMI and NOAA.
            </div>
          </details>
        </div>
      </section>
      <section>
        <header>
          <History />
          Analysis history <small>UTC</small>
        </header>
        {records.length ? (
          records.map((v) => (
            <div className="record" key={v.id}>
              <small>{v.created.slice(0, 19).replace("T", " ")}</small>
              {kinds.map((k) => (
                <span key={k}>
                  {k} · {v[k].label} {pct(v[k].score)}
                </span>
              ))}
              <strong>{v.action}</strong>
            </div>
          ))
        ) : (
          <p className="pad">No image pairs classified yet.</p>
        )}
      </section>
    </>
  );
}
