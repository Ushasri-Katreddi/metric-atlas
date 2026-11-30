# Engineering rules

- State material assumptions, trade-offs, and verification steps before significant changes. Ask when an ambiguity changes the scope or acceptance criteria.
- Use the simplest implementation that meets the active PBI. Keep diffs scoped, follow existing conventions, and remove unused code introduced by your change.
- Work within this workspace using original code and synthetic data. Keep secrets, customer records, and local configuration out of Git and logs.
- Use zero-cost local tooling. Treat Azure as a reference architecture. Obtain approval before destructive operations or pushing to a remote.
- Keep business logic independent of deployment providers. Introduce integrations and abstractions when an assigned requirement needs them.
- Explain command purposes and file responsibilities in the engineering journal. Record actual results and blockers. Keep the master feature tracker current.
- Review staged changes, use Conventional Commits, and verify relevant tests, lint, and formatting before handoff.

The scope and verification rules adapt the Karpathy-inspired guidance maintained by Multica.
