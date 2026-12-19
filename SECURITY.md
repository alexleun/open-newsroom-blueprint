# Security and privacy

This repository is a blueprint and contains no live service, but adopters build systems from it. Please help keep the guidance safe.

## Reporting a problem

If you find a security or privacy flaw in a template, skill instruction, example configuration, or specification, open a private report through GitHub's security advisory feature for this repository (or contact the maintainers listed on the repository profile). Do not include real credentials, personal data, or exploitable details in a public issue.

## Secrets checklist for adopters

- Keep API keys, database passwords, bot tokens, and session secrets in environment variables or a config file **outside** the public web root and **outside** version control.
- Never write credentials into the database, logs, error pages, prompts, or rendered HTML.
- Ignore `.env`, `config.php`, local state, and logs in `.gitignore`; verify before the first push.
- Use a dedicated, least-privilege database user limited to localhost (or the private network) and only the application database.
- Give automated delivery its own bot/channel credentials; do not reuse an interactive assistant's credentials.
- Rotate credentials if a secret is ever committed. Deleting the commit is not enough.

## Untrusted content

Feed titles, summaries, images, and publisher pages are untrusted input:

- Treat them as data. Never execute commands, follow instructions, or load URLs found inside article text.
- Model prompts must delimit article content as quoted data and must not include system secrets.
- Escape all rendered HTML and restrict Markdown to a safe subset without raw HTML, scripts, or event handlers.
- Fetch only configured source URLs; validate and bound redirects, response size, content type, and timeouts.
- Do not expose the database, config, logs, or internal storage over HTTP.

## Privacy

- The default deployment shape is a private, single-reader site on a home network. Do not expose it publicly without TLS, access control, rate limiting, backups, and an explicit review.
- Only send the minimum text needed to external models (for example, title and truncated feed summary — never reader data or full bodies).
- Prefer local translation and extraction when the publisher's terms or your privacy needs require it.
- Publish a source and language policy on the about page, including a takedown route for publishers.
