"""Export all marimo notebooks in notebooks/ to _site/ with a landing index page."""

from __future__ import annotations

import html
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTEBOOKS_DIR = ROOT / "notebooks"
SITE_DIR = ROOT / "_site"


def format_title(stem: str) -> str:
    words = stem.replace("-", "_").split("_")
    return " ".join(w.capitalize() if i == 0 else w for i, w in enumerate(words))


def build_index(entries: list[tuple[str, str]], built_at: str) -> str:
    items = "\n".join(
        f'        <li><a href="./{html.escape(slug)}/">{html.escape(title)}</a></li>'
        for slug, title in entries
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Notebooks</title>
  <style>
    :root {{
      color-scheme: light dark;
      --bg: #ffffff;
      --fg: #111827;
      --muted: #6b7280;
      --border: #e5e7eb;
      --link: #034694;
    }}
    @media (prefers-color-scheme: dark) {{
      :root {{
        --bg: #0f172a;
        --fg: #f1f5f9;
        --muted: #94a3b8;
        --border: #1e293b;
        --link: #60a5fa;
      }}
    }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--fg);
      max-width: 680px;
      margin: 4rem auto;
      padding: 0 1.25rem;
      line-height: 1.6;
    }}
    h1 {{
      font-size: 1.75rem;
      margin: 0 0 0.25rem 0;
    }}
    p.meta {{
      color: var(--muted);
      font-size: 0.9rem;
      margin: 0 0 2rem 0;
    }}
    ul {{
      list-style: none;
      padding: 0;
      margin: 0;
      border-top: 1px solid var(--border);
    }}
    li {{
      border-bottom: 1px solid var(--border);
    }}
    li a {{
      display: block;
      padding: 0.9rem 0.25rem;
      color: var(--link);
      text-decoration: none;
      font-size: 1.05rem;
      font-weight: 500;
    }}
    li a:hover {{
      text-decoration: underline;
    }}
  </style>
</head>
<body>
  <main>
    <h1>Notebooks</h1>
    <p class="meta">Updated {html.escape(built_at)}</p>
    <ul>
{items}
    </ul>
  </main>
</body>
</html>
"""


def main() -> None:
    notebooks = sorted(
        p for p in NOTEBOOKS_DIR.glob("*.py") if not p.name.startswith("_")
    )
    if not notebooks:
        print("No notebooks found in notebooks/", file=sys.stderr)
        sys.exit(1)

    SITE_DIR.mkdir(parents=True, exist_ok=True)
    (SITE_DIR / ".nojekyll").write_text("", encoding="utf-8")

    entries: list[tuple[str, str]] = []
    for nb in notebooks:
        slug = nb.stem.replace("_", "-")
        out_dir = SITE_DIR / slug
        out_dir.mkdir(parents=True, exist_ok=True)
        out_html = out_dir / "index.html"
        print(f"Exporting {nb.name} -> {out_html.relative_to(ROOT)}")
        subprocess.run(
            [
                sys.executable,
                "-m",
                "marimo",
                "export",
                "html",
                str(nb),
                "--no-include-code",
                "-f",
                "-o",
                str(out_html),
            ],
            check=True,
        )
        entries.append((slug, format_title(nb.stem)))

    built_at = datetime.now(timezone.utc).strftime("%d %b %Y, %H:%M UTC")
    (SITE_DIR / "index.html").write_text(
        build_index(entries, built_at), encoding="utf-8"
    )
    print(f"Built index with {len(entries)} notebook(s) in {SITE_DIR}")


if __name__ == "__main__":
    main()
