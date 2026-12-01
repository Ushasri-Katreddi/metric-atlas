# Daily feature documentation standard

Create each daily journal at `features/YYYY-MM-DD_feature.md` using the date of the recorded work. Keep `features.md` as the master PBI tracker and link every applicable daily journal. Keep delivery status, technical approval, and verification gates explicit.

## Evidence and audience

Write for a reader new to each concept. Begin with a short, accurate analogy, then explain practical use, internals, boundaries, and production implications. Base the narrative on the existing journal, affected repository files, environment examples, configuration and lockfiles, Git history and relevant diffs, command output, and tests. Inspect source before explaining behavior. Omit secret values. Preserve useful historical facts.

Distinguish observed results, later verification, recommendations, educational examples, and unverified claims. Separate file-writing order from commit order when they differ. Preserve exact commands and outputs where available. If a command or result is unavailable, record the gap. Do not treat a planned action, example, or static review as a successful execution.

## Opening sections

1. Feature metadata and PBI details.
2. Business requirements.
3. Functional requirements.
4. Non-functional requirements.
5. Community architecture.
6. Enterprise reference architecture and commercial responsibilities.
7. Highlighted current architectural position.
8. Before-and-after repository state.
9. Complete implementation workflow.
10. Linked table of contents.

## Chronological steps

Group related activities into numbered steps in the order they occurred. Explain overlap when activities were performed concurrently. Use these subsections for each step. Record when a subsection has no applicable command, code, or error.

1. **What did we do?** Describe the actual change or investigation.
2. **Explain like I am five.** Introduce the concept with a concrete analogy.
3. **Technical definition.** Define new terms on first use.
4. **What problem does this solve?** Identify the failure or friction addressed.
5. **Business requirement.** Explain why the step matters to this PBI and PortfolioIQ.
6. **Prerequisites.** List dependencies on earlier work and required access.
7. **Commands executed.** Include exact commands in language-tagged fences and a table explaining flags, arguments, and paths. Label educational and reproduction commands separately.
8. **Implementation and code explanation.** Quote relevant repository code and explain imports, types, decorators, functions, configuration fields, and return values where applicable.
9. **Files created or modified.** Explain path, responsibility, inputs, outputs, and relationships.
10. **Internal working.** Follow the data or execution path and explain relevant internals.
11. **Workflow and diagrams.** Use Mermaid to clarify meaningful boundaries and actual runtime or tooling behavior.
12. **Position in PortfolioIQ architecture.** Identify runtime, build, development, or deployment responsibilities and dependencies.
13. **Market alternatives.** Use a comparison table covering how each relevant option works, common uses, advantages, limitations, costs or licensing, and fit. The selection need not be exhaustive.
14. **Technology selection rationale.** Explain the chosen option and the current fit of alternatives. Label recommendations and avoid attributing undocumented motives.
15. **Community versus Enterprise implementation.** Map the free path and reference equivalents, including what stays shared, what migration changes, and additional costs or duties. Keep provisioning outside the journal's scope.
16. **Security considerations.** Cover risks, mitigations, credentials, and dependency provenance.
17. **Scalability and production considerations.** Cover limits, performance, operational failure modes, and measurement.
18. **Errors encountered and debugging.** Capture the error, observed cause, resolution, and preventive action. Label suspected causes.
19. **Verification and testing.** Include command, actual output, interpretation, and instructions to reproduce.
20. **Interview preparation.** Include beginner, intermediate, advanced, and PortfolioIQ scenario questions with answers.
21. **Key takeaways.** Provide short revision notes.

## Closing sections

Include an end-to-end architecture diagram, startup workflow, request or data lifecycle, dependency workflow, Community and Enterprise comparison, repository tree and file responsibilities, chronological commands, actual Git history, test evidence, debugging lessons, assistant and prompting lessons, architecture decisions, production readiness, blockers, assessment questions, end-of-day report, and next-PBI preparation. Identify genuinely inapplicable sections instead of inventing work.

Use internal links, descriptive headings, readable tables, valid Mermaid, and syntax-highlighted examples. Explain details once and link back when a later step relies on them.

## Review and handoff

Check the worktree and documentation diff, preserve source and Git history during documentation-only work, validate internal links and diagrams to the extent tools allow, and report any checks that could not run. In the handoff, list changed files, concepts, diagrams, unverified evidence, and outstanding gates. Respect the PBI's commit and approval instructions.
