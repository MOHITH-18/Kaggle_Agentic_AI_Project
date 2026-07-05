/** @type {import('tailwindcss').Config} */
export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        // Cartographic palette: deep ink-blue "night atlas" page with a
        // brass/compass-gold accent, evoking old star charts and maps.
        atlas: {
          bg: "#11141F",
          surface: "#181C2A",
          border: "#2A3044",
          accent: "#E3A857",
          accentDim: "#8A6A38",
          route: "#6E9BC9",
          text: "#EDEAE0",
          subtext: "#9BA0B4",
        },
      },
      fontFamily: {
        display: ["'Fraunces'", "serif"],
        body: ["'Inter'", "sans-serif"],
        mono: ["'JetBrains Mono'", "monospace"],
      },
      backgroundImage: {
        "grid-lines":
          "linear-gradient(rgba(155,160,180,0.06) 1px, transparent 1px), linear-gradient(90deg, rgba(155,160,180,0.06) 1px, transparent 1px)",
      },
      backgroundSize: {
        grid: "28px 28px",
      },
    },
  },
  plugins: [],
};
