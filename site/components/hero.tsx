"use client";

import dynamic from "next/dynamic";

const HeroRoad = dynamic(() => import("./three/hero-road"), { ssr: false });

/** The 3D road over its own still picture, which is what the page paints first. */
export function HeroPicture() {
  return (
    <div className="hero-picture">
      <picture>
        <source media="(orientation: portrait)" srcSet="/media/hero-tall.webp" />
        <img src="/media/hero.webp" alt="" fetchPriority="high" />
      </picture>
      <HeroRoad />
    </div>
  );
}
