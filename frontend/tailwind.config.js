/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          50: "#eef7f0",
          100: "#d7ecdc",
          600: "#1f7a3d",
          700: "#186231",
          800: "#124a26",
        },
      },
    },
  },
  plugins: [],
};