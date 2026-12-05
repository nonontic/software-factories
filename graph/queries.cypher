// Useful queries over the software-factory graph. Load graph/schema.cypher then graph/model.cypher first.
// Each query is separated by a semicolon and runs standalone.

// Q1. Every component with its group and out/in degree, busiest first.
MATCH (c:Component)-[:MEMBER_OF]->(g:Group)
RETURN c.id AS id, c.name AS component, g.name AS grp,
       COUNT { (c)-[r]->(:Component) } AS outDegree,
       COUNT { (c)<-[r]-(:Component) } AS inDegree
ORDER BY outDegree + inDegree DESC, id;

// Q2. Components with no verification path: no directed route (up to 6 hops) reaches a Verification & Assurance component.
MATCH (c:Component)
WHERE NOT c:VerificationAssurance
  AND NOT EXISTS { MATCH (c)-[*1..6]->(v:VerificationAssurance) }
RETURN c.id AS id, c.name AS component
ORDER BY id;

// Q3. Shortest directed path from Intent Intake to Deployment & Operations.
MATCH p = shortestPath((a:Component {id: 'C-INTAKE'})-[*..12]->(b:Component {id: 'C-DEPLOY'}))
RETURN [n IN nodes(p) | n.name] AS stages, [r IN relationships(p) | type(r)] AS edgeTypes, length(p) AS hops;

// Q4. Blast radius of the Kill Switch: everything reachable within 4 hops, in either direction.
MATCH (k:Component {id: 'C-KILL'})-[*1..4]-(x:Component)
WHERE x <> k
RETURN DISTINCT x.id AS id, x.name AS affected
ORDER BY id;

// Q5. Groups ranked by fan-in: edges that arrive at the group's components from other groups.
MATCH (a:Component)-[r]->(b:Component)-[:MEMBER_OF]->(g:Group)
WHERE type(r) <> 'MEMBER_OF' AND NOT (a)-[:MEMBER_OF]->(g)
RETURN g.name AS grp, COUNT(r) AS crossGroupFanIn
ORDER BY crossGroupFanIn DESC, grp;

// Q6. Relationship-type histogram between components.
MATCH (:Component)-[r]->(:Component)
RETURN type(r) AS relationship, COUNT(*) AS edges
ORDER BY edges DESC, relationship;

// Q7. Cross-group dependency matrix (source group to target group, with edge counts).
MATCH (a:Component)-[r]->(b:Component), (a)-[:MEMBER_OF]->(ga:Group), (b)-[:MEMBER_OF]->(gb:Group)
WHERE ga <> gb
RETURN ga.name AS fromGroup, gb.name AS toGroup, COUNT(r) AS edges
ORDER BY edges DESC, fromGroup, toGroup;

// Q8. Components nothing else points at (entry points) and components that point at nothing (sinks).
MATCH (c:Component)
WITH c, COUNT { (c)<-[]-(:Component) } AS inD, COUNT { (c)-[]->(:Component) } AS outD
WHERE inD = 0 OR outD = 0
RETURN c.id AS id, c.name AS component,
       CASE WHEN inD = 0 AND outD = 0 THEN 'isolated' WHEN inD = 0 THEN 'entry' ELSE 'sink' END AS kind
ORDER BY kind, id;

// Q9. Which components run on which execution substrate (transitively via RUNS_ON / RUNS_IN).
MATCH (c:Component)-[:RUNS_ON|RUNS_IN*1..2]->(s:ExecutionSubstrate)
RETURN s.name AS substrate, COLLECT(DISTINCT c.name) AS hosted
ORDER BY substrate;

// Q10. Dependency cycles through the feedback loop: components that can reach themselves within 8 hops.
MATCH p = (c:Component)-[*2..8]->(c)
RETURN DISTINCT c.id AS id, c.name AS component, length(p) AS cycleLength
ORDER BY cycleLength, id
LIMIT 25;
