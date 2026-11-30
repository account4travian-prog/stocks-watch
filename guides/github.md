# GitHub

**Status in this program: IN USE — as this repository's host.** GitHub
feeds no market data and runs no part of the live system; it is where the
program's code, documents, and evidence are versioned and published (the
repo you are reading).

## What it does here

- Version control and public release for the whole program: site, desk,
  PIT replay, governing documents, and research.
- The release boundary is deliberate: what is published is the code, the
  governing documents, the ledgers, and the audit/replay evidence. What is
  **never** published: credentials or tokens of any kind, licensed raw
  data (see `guides/databento.md`), private account details, and local
  machine paths or identifiers. The data-rights register
  (`docs/DATA-RIGHTS-REGISTER.md`) governs data; this boundary governs
  everything else.

## Cost and access

- Free for public repositories. A stranger's steps: create a GitHub
  account → create a repository → push over HTTPS (with a personal access
  token or GitHub CLI authentication) or SSH (with a key pair added in
  account settings). No approval or payment is involved for a public repo
  of this size.
- To run this program you do not need GitHub at all — clone or download
  the repo and work locally; the live dashboard and desks run elsewhere
  (see `guides/cloudflare-workers.md` and the README's architecture).

## Quirks worth knowing

- A public repo publishes everything in its history, including files
  deleted in later commits. Sanitize **before** the first push, not after:
  scan for tokens, account/zone identifiers, email addresses, and local
  paths across the full tree you intend to stage.
- Large binary evidence (sealed replay books/archives) strains ordinary
  git hosting; this program's replay evidence is carried by its reports,
  manifests, and hashes, which are small, checkable, and sufficient to
  verify a local rebuild.

## Licensing / redistribution

The repository's own code and documents are MIT-licensed (see `LICENSE`
at the repo root). That license does not extend to third-party data the
program consumed under other terms — per-source rulings are in
`docs/DATA-RIGHTS-REGISTER.md` and the individual guides.
