import React, { useState, useRef } from "react";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { OrbitControls, Stars } from "@react-three/drei";
import { RotateCcw, Play, Pause } from "lucide-react";
function Box({ p, s, c, glow = false }) {
  return (
    <mesh position={p}>
      <boxGeometry args={s} />
      <meshStandardMaterial
        color={c}
        metalness={0.47}
        roughness={0.42}
        emissive={glow ? c : "#000"}
      />
    </mesh>
  );
}
function Wing({ sign, fold, inspect }) {
  const ref = useRef();
  useFrame(() => {
    ref.current.rotation.y +=
      ((fold ? 1.31 : 0) - ref.current.rotation.y) * 0.06;
  });
  return (
    <group scale={[sign, 1, 1]} onClick={() => inspect("Solar array")}>
      <Box p={[0.94, 0, 0]} s={[0.64, 0.1, 0.12]} c="#bbb" />
      <group position={[1.2, 0, 0]} ref={ref}>
        {[0, 1, 2].map((i) => (
          <group key={i} position={[0.52 + i * 1.07, 0, 0]}>
            <Box s={[1.04, 1.64, 0.07]} c="#c8cdd6" />
            {Array.from({ length: 24 }, (_, j) => (
              <Box
                key={j}
                p={[
                  ((j % 4) - 1.5) * 0.243,
                  (Math.floor(j / 4) - 2.5) * 0.256,
                  0.044,
                ]}
                s={[0.228, 0.241, 0.022]}
                c={j % 3 ? "#204885" : "#285293"}
              />
            ))}
            <Box p={[0, 0, -0.04]} s={[0.97, 1.55, 0.025]} c="#152f58" />
          </group>
        ))}
      </group>
    </group>
  );
}
function Craft({ s, run, inspect }) {
  const aspect = useThree((state) => state.size.width / state.size.height);
  const ref = useRef();
  useFrame(({ clock }) => {
    if (run)
      ref.current.rotation.y = 0.37 + 0.28 * Math.sin(clock.elapsedTime * 0.42);
  });
  return (
    <group
      ref={ref}
      scale={Math.min(0.88, aspect * 0.51)}
      rotation={[0.31, 0.4, 0.24]}
      position={[0, 0.02, 0]}
    >
      {[-1, 1].map((sign) => (
        <Wing
          key={sign}
          sign={sign}
          fold={s.mode === "SAFE_MODE"}
          inspect={inspect}
        />
      ))}
      <group onClick={() => inspect("Flight computer")}>
        <Box s={[1.55, 1.63, 1.42]} c="#e3a239" />
        {[-0.8, 0.8].map((y) => (
          <Box key={y} p={[0, y, 0]} s={[1.64, 0.12, 1.5]} c="#e5e6e8" />
        ))}
        {[-0.68, 0.68].map((x) => (
          <Box key={x} p={[x, 0, 0.73]} s={[0.08, 1.56, 0.08]} c="#fff" />
        ))}
        <Box p={[0, 0, 0.76]} s={[1.08, 1.23, 0.13]} c="#adb7c3" />
        <Box
          p={[0, -0.46, 0.85]}
          s={[0.69, 0.066, 0.04]}
          c={
            s.mode === "NORMAL"
              ? "#39efa8"
              : s.mode === "SAFE_MODE"
                ? "#ff3434"
                : "#ff9b21"
          }
          glow
        />
      </group>
      <group
        position={[0, 0.08, 0.86]}
        onClick={() => inspect("Optical payload")}
        rotation={[Math.PI / 2, 0, 0]}
      >
        {["#222837", "#bababa", "#101923", "#1b3951"].map((c, i) => (
          <mesh key={i} position={[0, i * 0.12, 0]}>
            <cylinderGeometry
              args={[0.45 - i * 0.052, 0.45 - i * 0.052, 0.15, 40]}
            />
            <meshStandardMaterial color={c} />
          </mesh>
        ))}
      </group>
      <group
        position={[0, 0.98, 0]}
        rotation={[0.36, 0, -0.42]}
        onClick={() => inspect("Communications dish")}
      >
        <Box s={[0.12, 0.68, 0.12]} c="#eee" />
        <mesh position={[0, 0.3, 0]}>
          <sphereGeometry args={[0.72, 36, 18, 0, Math.PI * 2, 2.12, 1.02]} />
          <meshStandardMaterial side={2} color="#f9f9ff" />
        </mesh>
        <Box p={[0, 0.51, 0]} s={[0.034, 0.8, 0.034]} c="#aaa" />
        <Box p={[0, 0.92, 0]} s={[0.12, 0.13, 0.12]} c="#ffa829" />
      </group>
    </group>
  );
}
export default function Orbit({ s }) {
  const [run, toggle] = useState(
      !window.matchMedia("(prefers-reduced-motion: reduce)").matches,
    ),
    [part, inspect] = useState("Drag to rotate · Scroll to zoom"),
    [key, reset] = useState(0);
  return (
    <div className="space">
      <Canvas
        key={key}
        camera={{ position: [0, 0, 10], fov: 33 }}
        dpr={[1, 1.5]}
      >
        <ambientLight intensity={1.3} />
        <directionalLight position={[-4, 7, 4]} intensity={3.6} />
        <directionalLight position={[4, 2, -2]} intensity={3} color="#76bbff" />
        <Stars radius={65} depth={20} count={850} factor={1.25} fade={true} />
        <Craft {...{ s, run, inspect }} />
        <OrbitControls enablePan={false} minDistance={5} maxDistance={18} />
      </Canvas>
      <div className="tools">
        <button title="Reset camera" onClick={() => reset(key + 1)}>
          <RotateCcw />
        </button>
        <button title="Toggle motion" onClick={() => toggle(!run)}>
          {run ? <Pause /> : <Play />}
        </button>
      </div>
      <small className="hint">{part}</small>
    </div>
  );
}
