import { defineConfig } from "@playwright/test";

// Tests the finished site in out/, as a host serves it. Run `pnpm build` first.
export default defineConfig({
  testDir: "tests",
  fullyParallel: true,
  workers: 4,
  reporter: "list",
  use: { baseURL: "http://localhost:4173", channel: "chromium", launchOptions: { args: ["--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist"] } },
  webServer: { command: "node scripts/serve.mjs", url: "http://localhost:4173", reuseExistingServer: true },
});
