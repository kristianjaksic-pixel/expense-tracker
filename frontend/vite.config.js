import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Vite gives us a fast dev server and a single-page-app build.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
  },
});
