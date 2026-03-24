import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        "monopoly-brown": "#8B4513",
        "monopoly-light-blue": "#87CEEB",
        "monopoly-pink": "#FF69B4",
        "monopoly-orange": "#FFA500",
        "monopoly-red": "#FF0000",
        "monopoly-yellow": "#FFD700",
        "monopoly-green": "#008000",
        "monopoly-dark-blue": "#00008B",
        "monopoly-board": "#C8E6C9",
      },
    },
  },
  plugins: [],
};
export default config;
