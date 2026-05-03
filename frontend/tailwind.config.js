/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./src/**/*.{js,jsx,ts,tsx}"],
  theme: {
    extend: {
      colors: {
        "logistics-blue": "#1e293b", // Professional Dark Navy
        "customs-green": "#10b981", // Success Accents
      },
    },
  },
  plugins: [],
};
