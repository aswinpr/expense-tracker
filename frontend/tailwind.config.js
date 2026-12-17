/** @type {import('tailwindcss').Config} */
export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "system-ui", "-apple-system", "BlinkMacSystemFont", "Segoe UI", "Roboto", "sans-serif"],
      },
      colors: {
        sidebar: {
          DEFAULT: "#0B0D0E",
          surface: "#111315",
          hover: "#1A1D21",
          border: "#1F2429",
        },
        emeraldAccent: {
          DEFAULT: "#16A34A",
          bright: "#22C55E",
        },
      },
    },
  },
  plugins: [],
};
