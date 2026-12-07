from django.http import HttpResponse


PAGE = """\
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex,nofollow">
  <title>%(title)s</title>
  <style>
    :root {
      --fg: #1a1a1a; --bg: #f1f1f3; --accent: #74f79e;
      color-scheme: light dark; }
    @media (prefers-color-scheme: dark) {
      :root { --fg: #fff; --bg: #1a1a1a; } }
    * { box-sizing: border-box; }
    body {
      margin: 0; min-height: 100vh; display: grid; place-items: center;
      padding: 1.5rem; background: var(--bg); color: var(--fg);
      font: 1.125rem/1.5 system-ui, -apple-system, "Segoe UI", sans-serif; }
    main { width: min(26rem, 100%%); display: grid; gap: 1rem; }
    h1 {
      margin: 0 0 .5rem; font-size: clamp(2rem, 1.2rem + 2vw, 3rem);
      line-height: 1.1; letter-spacing: -.02em; }
    h1::after {
      content: ""; display: block; width: 3rem; height: .375rem;
      margin-top: .75rem; border-radius: 100rem; background: var(--accent); }
    p { margin: 0; }
    form { display: grid; gap: .75rem; }
    input, button, .button {
      font: inherit; font-size: 1rem; padding: .625rem 1.25rem;
      border: 1px solid var(--fg); border-radius: 100rem;
      background: transparent; color: var(--fg); }
    input:focus { outline: 2px solid var(--accent); outline-offset: 2px; }
    button, .button {
      justify-self: start; cursor: pointer; font-weight: 700;
      text-decoration: none; background: var(--fg); color: var(--bg); }
    button:hover, .button:hover {
      background: var(--accent); border-color: var(--accent); color: #1a1a1a; }
    .error {
      padding: .5rem 1.25rem; border-radius: 100rem;
      background: #ffd7d7; color: #c00; font-size: 1rem; }
  </style>
</head>
<body>
<main>
<h1>%(title)s</h1>
%(body)s
</main>
</body>
</html>
"""


def page_response(title, body, *, status):
    """
    Returns a minimal, self-contained HTML page. ``title`` and ``body`` are
    inserted as-is, escape them yourself.
    """
    response = HttpResponse(PAGE % {"title": title, "body": body}, status=status)
    response["Cache-Control"] = "no-store"
    response["X-Robots-Tag"] = "noindex, nofollow"
    return response
