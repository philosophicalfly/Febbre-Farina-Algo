import Link from "next/link";

const GROUPS = [
  { title: "The game", links: [["/world-tour/", "World Tour"], ["/garage/", "Garage"], ["/how-to-play/", "How to play"], ["/download/", "Download"]] },
  { title: "Read", links: [["/blog/your-first-race/", "Your first race"], ["/blog/", "Blog"], ["/feed.xml", "RSS feed"]] },
  { title: "About", links: [["/press/", "Press kit"], ["/privacy/", "Privacy"]] },
];

export function Footer() {
  return (
    <footer className="footer">
      <div className="wrap footer-row">
        <img src="/logo.webp" alt="" width={1022} height={425} loading="lazy" />
        <nav aria-label="Footer">
          {GROUPS.map(({ title, links }) => (
            <div key={title}>
              <h2>{title}</h2>
              <ul>
                {links.map(([href, label]) => (
                  <li key={href}>{href.endsWith("/") ? <Link href={href}>{label}</Link> : <a href={href}>{label}</a>}</li>
                ))}
              </ul>
            </div>
          ))}
        </nav>
        <p className="footer-small">
          Febbre Farina is an independent hobby project with no connection to any car maker. It is built on{" "}
          <a href="https://github.com/SummerEngine/sakura-rally">Sakura Rally</a> by Summer Engine (MIT licence) and made with Godot. The globe
          uses Natural Earth map data.
        </p>
      </div>
    </footer>
  );
}
