import path from "node:path";
import type { NextConfig } from "next";

const config: NextConfig = {
  output: "export",
  // one folder per page: both hosts then serve every address without rewrite rules
  trailingSlash: true,
  images: { unoptimized: true },
  turbopack: { root: path.join(__dirname) },
};

export default config;
