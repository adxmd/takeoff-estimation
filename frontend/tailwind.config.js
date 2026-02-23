/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#112d30",
        steel: "#304f52",
        sand: "#f1ead8",
        ember: "#bc4f42",
        foam: "#f8f7f4"
      },
      fontFamily: {
        display: ["'Space Grotesk'", "sans-serif"],
        body: ["'IBM Plex Sans'", "sans-serif"]
      },
      boxShadow: {
        card: "0 14px 45px rgba(17, 45, 48, 0.16)"
      }
    }
  },
  plugins: []
};
