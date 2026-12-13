import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Puerto fijo: el backEnd solo acepta CORS y CSRF desde http://localhost:5173
// (FRONTEND_ORIGIN en backEnd/.env).
export default defineConfig({
  plugins: [react()],
  server: { port: 5173, strictPort: true },
});
