# graph/

The factory model as a Neo4j property graph.

| File | Content |
|---|---|
| `schema.cypher` | Uniqueness constraints on `Component.id`, `Group.id`, `Level.id` (Neo4j 5 syntax). Generated. |
| `model.cypher` | Idempotent `MERGE` statements for levels, groups, components, membership and typed relationships. Generated. |
| `model.graphml` | The same graph as GraphML, for Gephi, yEd or NetworkX. Generated. |
| `queries.cypher` | Ten example queries (Q1-Q10), hand-written. |

## Graph shape

- Nodes: `:Level` (5), `:Group` (9), `:Component` (39), 53 in total. Each component also carries its group's label, for example `:VerificationAssurance`.
- Relationships: 95 in total: 4 `NEXT_LEVEL`, 39 `MEMBER_OF`, 52 typed edges between components (FEEDS, INVOKES, RUNS_ON, UPDATES, and so on).

## Load

Against a running Neo4j 5 (verified on Community edition):

    cat graph/schema.cypher graph/model.cypher | cypher-shell -u neo4j -p <password>

Loading is idempotent: running it again changes nothing. Expected counts: 53 nodes, 95 relationships.

## Component nature

Each `:Component` has a `nature` property (`service`, `module`, `artifact`, `policy` or `role`; see `model/README.md`). Count components by nature:

    MATCH (c:Component)
    RETURN c.nature AS nature, count(*) AS components, collect(c.id) AS ids
    ORDER BY components DESC;

List only the services, which is the deployable footprint of the reference architecture:

    MATCH (c:Component {nature: 'service'}) RETURN c.id, c.name ORDER BY c.id;

## Queries

Run one at a time in Browser or `cypher-shell`; each statement is standalone and ends with `;`. All ten execute on Neo4j 5.

| Query | Question |
|---|---|
| Q1 | Components with group and in/out degree |
| Q2 | Components with no path to a verification component |
| Q3 | Shortest path from Intent Intake to Deployment & Operations |
| Q4 | Blast radius of the Kill Switch |
| Q5 | Groups ranked by cross-group fan-in |
| Q6 | Relationship-type histogram |
| Q7 | Cross-group dependency matrix |
| Q8 | Entry points and sinks |
| Q9 | Components per execution substrate |
| Q10 | Feedback cycles |

## Regenerate

    python3 scripts/gen_cypher.py          # rewrite
    python3 scripts/gen_cypher.py --check  # fail if out of sync (used by verify.sh)

Never edit generated files by hand; change `model/components.json` and regenerate.
