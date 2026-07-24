import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        base: "#0B0F14",       // page background - near-black slate
        surface: "#121924",    // card background
        raised: "#1A2331",     // hovered / active surface
        border: "#232E3D",
        ink: "#E7ECF3",        // primary text
        mute: "#7C8BA1",       // secondary text
        signal: {
          amber: "#F0A83B",   // pipeline "in progress"
          green: "#3ECF8E",   // sent / approved / positive
          red: "#F2635C",     // dropped / negative / error
          blue: "#5BA3F0",    // informational
        },
      },
      fontFamily: {
        display: ["var(--font-display)", "sans-serif"],
        body: ["var(--font-body)", "sans-serif"],
        mono: ["var(--font-mono)", "monospace"],
      },
      boxShadow: {
        node: "0 0 0 1px #232E3D, 0 8px 24px -12px rgba(0,0,0,0.6)",
      },
    },
  },
  plugins: [],
};

export default config;
