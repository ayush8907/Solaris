import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  Clock3,
  Menu,
  BatteryMedium,
  Thermometer,
  Cpu,
  RadioTower,
  Layers,
  LayoutDashboard,
  Sun,
  ChartSpline,
  Satellite,
  Radio,
  Settings,
  History,
  Play,
  RefreshCw,
  ArrowUpRight,
  Activity,
  ShieldCheck,
  Wind,
  Zap,
  Atom,
  Globe,
  Magnet,
} from "lucide-react";
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
} from "recharts";
import Classifier from "./Classifier";
import Monitor from "./Monitor";
import Orbit from "./Orbit";
import { fmt, agreement } from "./format";
import "@fontsource-variable/manrope";
import "@fontsource/ibm-plex-mono/400.css";
import "./style.css";
const pages = [
  "Mission Control",
  "Solar Intelligence",
  "Space Weather",
  "Satellite Control",
  "Mission History",
  "Simulation",
  "Settings",
  "Image Classifier",
];
const icons = [
  LayoutDashboard,
  Sun,
  ChartSpline,
  Satellite,
  History,
  Play,
  Settings,
  Cpu,
];
const names = [
  "Planetary Kp",
  "X-ray flux",
  "Proton flux",
  "Solar wind",
  "Density",
  "Magnetic Bz",
];
const utc = (t) => t?.replace("T", " ").slice(0, 19) ?? "Unknown";
async function api(path, payload, method = "POST") {
  const r = await fetch(
    "/api/" + path,
    payload === undefined
      ? {}
      : payload instanceof FormData
        ? { method, body: payload }
        : {
            method,
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
          },
  );
  if (!r.ok)
    throw Error((await r.json()).detail?.toString() || "Request failed");
  return r.json();
}
function Images({ a, upload, fail }) {
  const [files, F] = useState({}),
    [pred, P] = useState({});
  const r = upload && Object.keys(pred).length ? pred : a.results;
  async function run() {
    const keys = Object.keys(files),
      form = new FormData();
    keys.forEach((k) => form.append(keys.length === 2 ? k : "file", files[k]));
    try {
      P(
        await api(
          "predict/" + (keys.length === 2 ? "combined" : keys[0]),
          form,
        ),
      );
    } catch (e) {
      fail(e.message);
    }
  }
  return (
    <section>
      <header>
        <Sun /> HMI imagery <small>NASA / SDO</small>
      </header>
      <div className="pair">
        {Object.keys(a.models).map((k) => {
          const row = a.data[k],
            p = r[k];
          return (
            <div key={k}>
              <div className="disk">
                {files[k] ? (
                  <Preview file={files[k]} />
                ) : row ? (
                  <img src={"/cache/" + row.value} />
                ) : (
                  <span>Unavailable</span>
                )}
                {p?.preview && (
                  <img src={"data:image/png;base64," + p.preview} />
                )}
              </div>
              <strong className="capitalize">{k}</strong>
              <p>
                {files[k]
                  ? "Local upload"
                  : row
                    ? row.status + " · fetched " + utc(row.fetched).slice(11)
                    : "No observation"}
              </p>
              {upload && (
                <>
                  <input
                    type="file"
                    accept="image/png,image/jpeg"
                    onChange={(ev) => {
                      const file = ev.target.files[0];
                      if (file) {
                        F({ ...files, [k]: file });
                        P({});
                      }
                    }}
                  />
                  <p>{a.models[k]}</p>
                </>
              )}
              <small>
                {p?.label
                  ? p.label + " · " + fmt(p.score) + " · " + p.ms + " ms"
                  : upload
                    ? p?.status || "CNN unavailable"
                    : "Full disk · observation only"}
              </small>
            </div>
          );
        })}
      </div>
      {upload && (
        <div className="bar">
          <button
            className="primary"
            disabled={!Object.keys(files).length}
            onClick={run}
          >
            Run inference
          </button>
          {agreement(r)} · RGB 256 × 256 preview after upload
        </div>
      )}
    </section>
  );
}
function Preview({ file }) {
  const [src, set] = useState();
  useEffect(() => {
    let u = URL.createObjectURL(file);
    set(u);
    return () => URL.revokeObjectURL(u);
  }, [file]);
  return <img src={src} />;
}
function Risk({ r }) {
  const color =
    {
      LOW: "#64edbf",
      MODERATE: "#ffd277",
      HIGH: "#ffa261",
      SEVERE: "#ff8167",
      CRITICAL: "#ff687f",
    }[r.level] || "#c9d6ef";
  return (
    <section className="risk" style={{ "--signal": color }}>
      <header>
        <ShieldCheck />
        Risk assessment<small>Experimental</small>
      </header>
      <div
        className="gauge"
        aria-label={r.level + " " + (r.score ?? "unknown")}
      >
        <svg viewBox="0 0 240 148" aria-hidden="true">
          {Array.from({ length: 61 }, (_, i) => (
            <line
              key={i}
              x1="120"
              x2="120"
              y1="5"
              y2={i % 6 === 0 ? "24" : "19"}
              strokeWidth="3"
              strokeLinecap="round"
              stroke={
                i < Math.round((r.score || 0) * 0.61)
                  ? color
                  : "rgba(189,211,255,.22)"
              }
              transform={"rotate(" + (i * 3.6 - 108) + " 120 112)"}
            />
          ))}
        </svg>
        <div>
          <strong>{r.score ?? "—"}</strong>
          <small>/ 100</small>
        </div>
        <em>
          {r.level === "DATA_UNAVAILABLE"
            ? "No data"
            : r.level.toLowerCase() + " risk"}
        </em>
      </div>
      <div className="hazards">
        {Object.entries(r.hazards).map(([k, v], i) => (
          <div
            className="meter"
            key={k}
            style={{ "--tint": ["#ff9959", "#b69aff", "#6dc5ff"][i] }}
          >
            {k}
            <div>
              <i style={{ width: (v || 0) + "%" }} />
            </div>
            <strong>{v ?? "—"}</strong>
          </div>
        ))}
      </div>
      <p>{r.reason.replace(" Missing wind inputs excluded.", "")}</p>
    </section>
  );
}
function Spark({ points, id }) {
  const values = points.slice(-48).map((row) => row.value),
    min = Math.min(...values),
    max = Math.max(...values);
  if (values.length < 2) return null;
  const path = values
    .map(
      (v, i) =>
        (i ? "L" : "M") +
        (i * 150) / (values.length - 1) +
        "," +
        (max === min ? 19 : 32 - (28 * (v - min)) / (max - min)),
    )
    .join(" ");
  return (
    <svg
      className="spark"
      aria-hidden="true"
      viewBox="0 0 150 42"
      preserveAspectRatio="none"
    >
      <defs>
        <linearGradient id={"spark" + id} x1="0" y1="0" x2="0" y2="1">
          <stop stopColor="currentColor" stopOpacity=".28" />
          <stop offset="100%" stopColor="currentColor" stopOpacity="0" />
        </linearGradient>
      </defs>
      <path d={path + " L150 42 L0 42 Z"} fill={"url(#spark" + id + ")"} />
      <path
        d={path}
        stroke="currentColor"
        strokeLinejoin="round"
        strokeWidth="1.65"
        fill="none"
        vectorEffect="non-scaling-stroke"
      />
    </svg>
  );
}
function Metrics({ a, navigate, page }) {
  const [history, H] = useState({});
  useEffect(() => {
    let active = true;
    H({});
    if (a.sim.name) return;
    const update = () =>
      api("weather/history")
        .then((r) => {
          if (active) H(r);
        })
        .catch(() => {
          if (active) H({});
        });
    update();
    let t = setInterval(update, 60000);
    return () => {
      active = false;
      clearInterval(t);
    };
  }, [a.context]);
  return (
    <div className="readings">
      <div className="strip">
        <h2>{a.sim.name ? "Scenario readings" : "Space weather"}</h2>
        {!a.sim.name && (
          <small>
            NOAA SWPC &nbsp; {a.data.Scales?.value} ·{" "}
            {a.data.Scales?.status || "Unavailable"}
          </small>
        )}
        {page !== 2 && (
          <button onClick={() => navigate(2)}>
            View analytics <ArrowUpRight />
          </button>
        )}
      </div>
      <div className="metrics">
        {Object.entries(a.units).map(([k, u], i) => {
          const Icon = [Globe, Zap, Atom, Wind, Activity, Magnet][i],
            row = a.data[k];
          return (
            <section
              key={k}
              style={{
                "--tint": [
                  "#7ec1ff",
                  "#ffa56c",
                  "#c3a0ff",
                  "#61e2db",
                  "#ffa3be",
                  "#92aeff",
                ][i],
              }}
            >
              <div>
                <Icon />
                {names[i]}
              </div>
              <h2>
                {fmt(row?.value)} <small>{u}</small>
              </h2>
              {!a.sim.name && <Spark id={i} points={history[k] || []} />}
              <a
                href={row?.source?.startsWith("https") ? row.source : undefined}
                target="_blank"
                rel="noreferrer"
                title={utc(row?.observed)}
              >
                <span className={row?.status === "Live" ? "lit" : ""} />
                {row?.status ?? "Unavailable"}{" "}
                {row && utc(row.observed).slice(11, 16) + " UTC"}
              </a>
            </section>
          );
        })}
      </div>
    </div>
  );
}
function Log({ a, full }) {
  const [query, Q] = useState(""),
    [events, E] = useState([]);
  useEffect(() => {
    if (full)
      api("events")
        .then(E)
        .catch(() => E([]));
  }, [full, a.events[0]?.id, a.context]);
  const visible = (full ? events : a.events.slice(0, 4)).filter((v) =>
    JSON.stringify(v).toLowerCase().includes(query.toLowerCase()),
  );
  return (
    <section className="timeline">
      <header>
        <History /> Mission events{" "}
        {full && (
          <>
            <input
              placeholder="Filter events"
              value={query}
              onChange={(ev) => Q(ev.target.value)}
            />
            {["csv", "json"].map((t) => (
              <a
                key={t}
                href={"/api/events/export?format=" + t}
                download={"events." + t}
              >
                {t.toUpperCase()} ↓
              </a>
            ))}
          </>
        )}
      </header>
      {visible.map((v) => (
        <div className="event" key={v.id}>
          <small>{utc(v.timestamp)}</small>
          <em className={v.severity}>{v.severity}</em>
          <div>
            {v.scenario} {v.description}
            {full && (
              <p>
                {v.execution} ·{" "}
                {Object.entries(v.evidence || {})
                  .map(([key, val]) => key + " " + fmt(val))
                  .join("  ·  ")}
              </p>
            )}
          </div>
          <small>
            {v.previous} → {v.current}
          </small>
        </div>
      ))}
      {!visible.length && (
        <p className="pad">
          {query ? "No matching events" : "No events recorded"}
        </p>
      )}
    </section>
  );
}
function Charts({ a }) {
  const [data, D] = useState({});
  useEffect(() => {
    let active = true;
    function refresh() {
      Promise.all([api("weather/history"), api("risk/history")])
        .then(([w, r]) => {
          if (!active) return;
          r.reverse();
          const series = (k) =>
            r.map((o) => ({
              time: o.timestamp,
              value: k === "Risk" ? o.risk.score : o.values[k],
            }));
          D(
            Object.fromEntries(
              [...Object.keys(a.units), "Risk"].map((k) => [
                k,
                w[k] || series(k),
              ]),
            ),
          );
        })
        .catch(() => D({}));
    }
    refresh();
    const id = setInterval(refresh, 6000);
    return () => {
      active = false;
      clearInterval(id);
    };
  }, [a.context]);
  return (
    <div className="two">
      {Object.entries(data).map(([k, rows]) => (
        <section key={k}>
          <header>
            {k} · {a.units[k] || "/100"}
            <small>
              {k === "Risk"
                ? "Experimental"
                : a.sim.name
                  ? "Simulation"
                  : "NOAA"}{" "}
              · UTC
            </small>
          </header>
          {rows.length ? (
            <ResponsiveContainer width="100%" height={204}>
              <LineChart data={rows} margin={{ top: 18, right: 30, left: 12 }}>
                <XAxis
                  stroke="#afbdd6"
                  dataKey="time"
                  tickFormatter={(t) => t.slice(11, 16)}
                  minTickGap={36}
                />
                <YAxis
                  stroke="#afbdd6"
                  domain={["auto", "auto"]}
                  width={77}
                  tickFormatter={fmt}
                />
                <Tooltip
                  contentStyle={{
                    background: "#101b31",
                    border: "1px solid #526281",
                    borderRadius: 14,
                  }}
                />
                <Line
                  dataKey="value"
                  stroke="#82baff"
                  strokeWidth={2}
                  dot={rows.length < 12}
                  isAnimationActive={false}
                />
              </LineChart>
            </ResponsiveContainer>
          ) : (
            <p className="pad">No samples yet</p>
          )}
        </section>
      ))}
    </div>
  );
}
function Config({ a, send }) {
  const [v, V] = useState(a.settings);
  return (
    <>
      <section>
        <header>
          Mission configuration <small>Local database</small>
        </header>
        <div className="pad">
          {Object.entries(v).map(([k, x]) => (
            <label key={k}>
              {
                {
                  thresholds: "Risk thresholds · comma separated",
                  weather: "NOAA interval (s)",
                  solar: "NASA interval (s)",
                  speed: "Replay speed",
                  sensitivity: "Satellite sensitivity",
                }[k]
              }
              <input
                value={String(x)}
                onChange={(ev) => V({ ...v, [k]: ev.target.value })}
              />
            </label>
          ))}
          <button
            className="primary"
            onClick={() =>
              send(
                "settings",
                {
                  ...v,
                  thresholds: String(v.thresholds).split(",").map(Number),
                },
                "PUT",
              )
            }
          >
            Save settings
          </button>{" "}
          <button
            onClick={() =>
              V({
                thresholds: [20, 40, 60, 80],
                weather: 60,
                solar: 300,
                sensitivity: 1,
                speed: 1,
              })
            }
          >
            Load defaults
          </button>
        </div>
      </section>
      <section>
        <header>
          Source health <small>Last success · UTC</small>
        </header>
        <div className="pad">
          {Object.entries(a.health).map(([k, v]) => (
            <label key={k}>
              {k} · {v.error || "Connected"}{" "}
              {a.regions?.[k] ? " · Region CNN ready" : a.models[k]}
              <span>{utc(v.success)}</span>
            </label>
          ))}
        </div>
      </section>
    </>
  );
}
const routes = [
  "",
  "solar",
  "weather",
  "satellite",
  "history",
  "simulation",
  "settings",
  "classify",
];
function App() {
  useEffect(() => {
    const close = (e) => {
      if (e.key === "Escape") setOpen(false);
    };
    window.addEventListener("keydown", close);
    return () => window.removeEventListener("keydown", close);
  }, []);

  const [open, setOpen] = useState(false);
  function navigate(i) {
    go(i);
    setOpen(false);
    history.replaceState(
      null,
      "",
      location.pathname + (routes[i] ? "#" + routes[i] : ""),
    );
    fail("");
    window.scrollTo(0, 0);
  }

  const [a, A] = useState(null),
    [page, go] = useState(Math.max(0, routes.indexOf(location.hash.slice(1)))),
    [err, fail] = useState(""),
    [online, O] = useState(false),
    [name, N] = useState("Quiet Sun");
  useEffect(() => {
    let socket, timer;
    function connect() {
      socket = new WebSocket(
        (location.protocol === "https:" ? "wss://" : "ws://") +
          location.host +
          "/ws/mission",
      );
      socket.onmessage = (m) => {
        A(JSON.parse(m.data).payload);
        O(true);
      };
      socket.onclose = () => {
        O(false);
        timer = setTimeout(connect, 2000);
      };
    }
    connect();
    return () => {
      clearTimeout(timer);
      socket.close();
    };
  }, []);
  async function send(path, b = {}, method) {
    try {
      fail("");
      await api(path, b, method);
      A(await api("system/status"));
      if (path === "settings") fail("Settings saved");
    } catch (e) {
      fail(e.message);
    }
  }
  if (!a)
    return (
      <div className="pad">
        Connecting to mission services… Retrying automatically.
      </div>
    );
  const { state: s, sim, risk: r } = a;
  const craft = (
    <section className="craft">
      <header>
        <Satellite />
        FS-01 <small>Simulated satellite</small>
        <em className={s.mode}>{s.mode.replaceAll("_", " ")}</em>
        {page !== 3 && (
          <button title="Satellite controls" onClick={() => navigate(3)}>
            <ArrowUpRight />
          </button>
        )}
      </header>
      <Orbit s={s} />
      <div className="stats">
        {Object.entries({
          Battery: s.charge + "%",
          Temperature: s.temp + " °C",
          Power: s.power + " W",
          Payload: s.payload,
          ...(page
            ? { Link: s.link, Panels: s.panels, Monitoring: s.monitor }
            : {}),
        }).map(([k, v], i) => (
          <div key={k}>
            {React.createElement(
              [BatteryMedium, Thermometer, Zap, Cpu, Radio, Layers, Activity][
                i
              ],
            )}
            <small>{k}</small>
            <strong>{v}</strong>
          </div>
        ))}
      </div>
    </section>
  );
  return (
    <>
      {open && (
        <button
          className="veil"
          aria-label="Close navigation"
          onClick={() => setOpen(false)}
        />
      )}
      <aside className={open ? "opened" : ""}>
        <h1>
          <span className="eclipse" />
          FlareSight<b>AI</b>
        </h1>
        <nav>
          {[0, 7, 1, 2, 3, 4, 5, 6].map((i) => {
            const p = pages[i];
            const Icon = icons[i];
            return (
              <React.Fragment key={p}>
                {[0, 4, 6].includes(i) && (
                  <small>
                    {i === 0 ? "Workspace" : i === 4 ? "Operations" : "System"}
                  </small>
                )}
                <button
                  aria-current={page === i ? "page" : undefined}
                  className={page === i ? "active" : ""}
                  onClick={() => navigate(i)}
                >
                  <Icon />
                  {p}
                </button>
              </React.Fragment>
            );
          })}
        </nav>
        <footer>
          <RadioTower />
          <strong>{online ? "Connected" : "Reconnecting"}</strong>
          <p>Mission server</p>
        </footer>
      </aside>
      <main className={"view-" + page}>
        <div className="top">
          <button
            className="mobile"
            aria-label="Navigation"
            onClick={() => setOpen(!open)}
          >
            <Menu />
          </button>
          <h1>{pages[page]}</h1>
          <em className={!sim.name && online ? "observing" : ""}>
            {!online
              ? "Offline"
              : sim.name
                ? (sim.name.startsWith("Historical") ? "Replay" : "Synthetic") +
                  (sim.paused ? " · Paused" : "")
                : "Observation mode"}
          </em>
          <small>
            <Clock3 />
            {utc(a.utc).slice(11)} UTC
          </small>
          {!sim.name && (
            <button
              title="Refresh sources"
              disabled={a.busy.length > 0}
              onClick={() => {
                send("weather/refresh");
                send("solar/refresh");
              }}
            >
              <RefreshCw className={a.busy.length ? "animate-spin" : ""} />
            </button>
          )}
        </div>
        {!online && <article>Disconnected · showing last snapshot</article>}
        {err && <article onClick={() => fail("")}>{err} ×</article>}
        {sim.name && (
          <article>
            {sim.name.startsWith("Historical")
              ? "Recorded inputs"
              : "Synthetic scenario"}{" "}
            · {sim.name} · Frame {sim.index}{" "}
            {sim.name === "Model disagreement"
              ? " · Simulated disagreement (Alpha vs Beta)"
              : ""}{" "}
            <button onClick={() => send("simulation/reset")}>
              Return to observations
            </button>
          </article>
        )}
        {page === 5 && (
          <section>
            <header>
              <Play /> Scenario playback{" "}
              <small>Isolated from observations</small>
            </header>
            <div className="bar">
              <select
                aria-label="Scenario"
                value={name}
                onChange={(ev) => N(ev.target.value)}
              >
                {a.scenarios.map((n) => (
                  <option key={n}>{n}</option>
                ))}
              </select>
              <button
                className="primary"
                onClick={() => send("simulation/start", { name })}
              >
                Start
              </button>
              <button
                disabled={!sim.name}
                onClick={() =>
                  send("simulation/" + (sim.paused ? "resume" : "pause"))
                }
              >
                {sim.paused ? "Resume" : "Pause"}
              </button>
              <button onClick={() => send("simulation/reset")}>Reset</button>
              <select
                aria-label="Playback speed"
                value={a.settings.speed}
                onChange={(ev) =>
                  send(
                    "settings",
                    { ...a.settings, speed: +ev.target.value },
                    "PUT",
                  )
                }
              >
                {[0.5, 1, 2, 4].map((n) => (
                  <option key={n} value={n}>
                    {n}×
                  </option>
                ))}
              </select>
            </div>
          </section>
        )}
        {[2, 5].includes(page) && <Metrics {...{ a, navigate, page }} />}
        {[0, 3, 5].includes(page) && (
          <div className="gridbox">
            {craft}
            <Risk r={r} />
          </div>
        )}
        {page === 0 && <Metrics {...{ a, navigate, page }} />}
        {page === 0 && (
          <div className="two overview">
            <Images a={a} />
            <section>
              <header>
                <Radio /> NOAA bulletins{" "}
                <small>{a.data.Alerts?.status || "Unavailable"} · UTC</small>
              </header>
              <div className="bulletins">
                {a.data.Alerts?.value?.map((o) => (
                  <details key={o.time + o.text.slice(0, 32)}>
                    <summary>
                      <span>
                        {o.text
                          .split("\n")
                          .slice(3)
                          .find((line) => line.trim())
                          ?.trim() || o.text.split("\n")[0]}
                      </span>
                      <small>{utc(o.time)}</small>
                    </summary>
                    <pre>{o.text}</pre>
                  </details>
                )) || <p>Bulletins unavailable</p>}
              </div>
            </section>
          </div>
        )}
        {page === 7 && <Classifier {...{ a, api, Preview }} />}
        {page === 1 && (
          <>
            <Monitor a={a} api={api} Risk={Risk} Preview={Preview} />
            <Images a={a} />
            {Object.values(a.models).some((v) => v.startsWith("Ready")) && (
              <Images a={a} upload fail={fail} />
            )}
          </>
        )}
        {page === 2 && <Charts a={a} />}
        {page === 3 && (
          <section>
            <header>
              Virtual commands · {s.auto ? "Automatic" : "Manual override"}
            </header>
            <div className="bar">
              <button
                className="primary"
                onClick={() =>
                  send("satellite/auto-mode", { enabled: !s.auto })
                }
              >
                {s.auto ? "Disable" : "Enable"} auto
              </button>
              {["NORMAL", "CAUTION", "PROTECTION", "SAFE_MODE", "RECOVERY"].map(
                (command) => (
                  <button
                    key={command}
                    onClick={() => send("satellite/command", { command })}
                  >
                    {command}
                  </button>
                ),
              )}
              <button onClick={() => send("satellite/reset")}>Reset</button>
            </div>
          </section>
        )}
        {[0, 3, 4, 5].includes(page) && <Log a={a} full={page === 4} />}
        {page === 6 && (
          <div className="two settings">
            <Config a={a} send={send} />
          </div>
        )}
        <p>
          Research simulation only · All telemetry is synthetic. Experimental
          scores are not flare probabilities.
        </p>
      </main>
    </>
  );
}
createRoot(document.getElementById("root")).render(<App />);
