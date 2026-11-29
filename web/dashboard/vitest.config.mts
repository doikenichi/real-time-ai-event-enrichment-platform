import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

export default defineConfig({
  resolve: { tsconfigPaths: true }, // understands the "@/..." imports
  plugins: [react()],
  test: {
    environment: "jsdom", // a fake browser, so components can render
    globals: true, // lets Testing Library clean up the page between tests
  },
});
