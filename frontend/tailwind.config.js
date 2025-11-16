/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'dark-bg': '#0B0F19',
        'dark-surface': '#1A1F2E',
        'dark-border': '#2A2F3E',
        'dark-hover': '#252A39',
        'primary': '#3B82F6',
        'primary-hover': '#2563EB',
      },
    },
  },
  plugins: [],
}
