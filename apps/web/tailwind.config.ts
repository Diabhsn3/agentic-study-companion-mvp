import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Space Grotesk", "ui-sans-serif", "system-ui"],
      },
      colors: {
        ink: "#1a1b1e",
        cream: "#f6f4ef",
        accent: "#3b5bdb",
        lime: "#c6f6d5",
      },
    },
  },
  plugins: [],
};

export default config;
