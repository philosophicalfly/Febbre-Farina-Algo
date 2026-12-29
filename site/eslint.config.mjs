import next from "eslint-config-next/core-web-vitals";
import typescript from "eslint-config-next/typescript";

const config = [
  ...next,
  ...typescript,
  { ignores: ["out/**", ".next/**", "next-env.d.ts"] },
  // Pictures are already sized and compressed by scripts/, and a static export has no image server.
  { rules: { "@next/next/no-img-element": "off" } },
  // three.js objects are changed in place, every frame; that is how it is meant to be used.
  { files: ["components/three/**"], rules: { "react-hooks/immutability": "off" } },
];

export default config;
