import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./index.html", "./src/**/*.{vue,js,ts,jsx,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        base: {
          DEFAULT: "#1C1D28",
          surface: "#242536",
          elevated: "#2E2F42",
          hover: "#3A3B50",
        },
        accent: {
          DEFAULT: "#C9A96E",
          light: "#D4BA8A",
          muted: "#8B7A4E",
        },
        text: {
          primary: "#F0F0F5",
          secondary: "#A0A0AB",
          tertiary: "#6E6E7A",
        },
        success: "#34C759",
        error: "#FF453A",
        warning: "#FFD60A",
        info: "#64D2FF",
      },
      fontFamily: {
        display: ["Playfair Display", "serif"],
        body: ["DM Sans", "sans-serif"],
        mono: ["JetBrains Mono", "monospace"],
      },
      fontSize: {
        display: ["48px", { lineHeight: "1.1", fontWeight: "300" }],
        h1: ["32px", { lineHeight: "1.2", fontWeight: "300" }],
        h2: ["24px", { lineHeight: "1.3", fontWeight: "400" }],
        h3: ["18px", { lineHeight: "1.4", fontWeight: "500" }],
        body: ["14px", { lineHeight: "1.6", fontWeight: "400" }],
        caption: ["12px", { lineHeight: "1.5", fontWeight: "400" }],
        overline: [
          "11px",
          { lineHeight: "1.5", fontWeight: "500", letterSpacing: "0.1em" },
        ],
      },
      borderRadius: {
        sharp: "2px",
        card: "4px",
        modal: "8px",
      },
      borderWidth: {
        subtle: "1px",
      },
      animation: {
        "fade-in": "fadeIn 250ms cubic-bezier(0.25, 0.1, 0.25, 1)",
        "fade-in-up": "fadeInUp 250ms cubic-bezier(0, 0, 0.2, 1)",
        "slide-in-right": "slideInRight 400ms cubic-bezier(0, 0, 0.2, 1)",
        "pulse-accent": "pulseAccent 2s ease-in-out infinite",
      },
      keyframes: {
        fadeIn: {
          "0%": { opacity: "0" },
          "100%": { opacity: "1" },
        },
        fadeInUp: {
          "0%": { opacity: "0", transform: "translateY(8px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        slideInRight: {
          "0%": { opacity: "0", transform: "translateX(100%)" },
          "100%": { opacity: "1", transform: "translateX(0)" },
        },
        pulseAccent: {
          "0%, 100%": { boxShadow: "0 0 0 0 rgba(201, 169, 110, 0)" },
          "50%": { boxShadow: "0 0 8px 2px rgba(201, 169, 110, 0.15)" },
        },
      },
      transitionTimingFunction: {
        default: "cubic-bezier(0.25, 0.1, 0.25, 1)",
        decelerate: "cubic-bezier(0, 0, 0.2, 1)",
        accelerate: "cubic-bezier(0.4, 0, 1, 1)",
      },
    },
  },
  plugins: [require("tailwindcss-animate")],
};

export default config;
