# Purpose

## Why this repository exists

"Software factory" and "dark factory" are used loosely, and claims of autonomy are rarely backed by evidence. This repository makes the idea precise and checkable. It offers:

1. A position paper that defines the term and a five-level maturity scale.
2. A canonical component model (9 groups, 39 components, 52 typed relationships) that the paper, figures, ontology and graph all derive from.
3. An evidence-based assessment of one real estate against that model: operational autonomy Level 2, the minimum over mandatory stages, reported separately from a component maturity profile (mean 2.93). Three blind raters produced it with a published rubric.
4. A small, runnable reference implementation (`minifactory`) showing where gates and human approvals sit at each level.

The principle running through all of it: a claim about a factory should be backed by a model you can query, a figure generated from that model, and a test you can run.

## Audience

- Engineering leaders and platform teams deciding how far to push agentic automation, and what to build first.
- Practitioners building agent pipelines who want a shared vocabulary and a checklist of components.
- Researchers and ontology engineers interested in a BFO-aligned model of software production.
- Anyone assessing an organization's maturity and wanting a method that rejects documentation-only claims.

## Questions it answers

- What are the components of a software factory, and how do they depend on each other?
- What distinguishes Assisted, Delegated, Supervised, Exception-Based and Dark operation, and what evidence proves each?
- Where does a given estate really sit, and which blockers stop it reaching the next level?
- Which human approvals must disappear, and which safety components must exist first, to move up a level?
- How can a factory model be kept consistent across prose, diagrams, ontology and a graph database?

## Non-goals

- It is not a product, framework or production factory. `minifactory` is a teaching sandbox, not a security boundary.
- It does not rank vendors or tools, and it names no surveyed projects.
- It does not prescribe one architecture; components are roles, and one repository may hold several.
- It is not a complete BFO distribution; tier 1 is a faithful subset sufficient for the upper tiers.
- It does not claim L4 or L5 is desirable everywhere; the levels describe where humans sit, not a mandatory ladder.
