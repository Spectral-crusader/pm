import { defineConfig, devices } from "@playwright/test";

// E2E runs against the full stack: the backend serving the built export.
// Start the app first (scripts/start.sh); override the port with SERVED_URL if needed.
export default defineConfig({
  testDir: "./tests",
  timeout: 60_000,
  // The MVP has a single shared user/board, so tests must not run concurrently.
  workers: 1,
  expect: {
    timeout: 10_000,
  },
  use: {
    baseURL: process.env.SERVED_URL ?? "http://localhost:8000",
    trace: "retain-on-failure",
  },
  projects: [
    {
      name: "chromium",
      use: { ...devices["Desktop Chrome"] },
    },
  ],
});
