# Omni Router — Rules & Definitions

## Definitions
- **Neural**: any tool, skill, agent, solver, renderer, or data source that can fire.
- **Registry**: single source of truth; each neural declares capabilities, input/output types, cost, success rate, last-fired, fallback, gate.
- **Transient firing**: only top-k scored neurals wake per task; activation decays after; dormant neurals load no context.
- **Relay**: typed handoff output→input between neurals, checked by gate before next fires.
- **Score**: capability match × success × recency / cost.
- **Prune**: neural unfired or failing repeatedly is parked/archived, not carried.

## Rules
1. No declaration in registry = cannot fire.
2. Status means fired end-to-end; candidate/watch never counts as capability.
3. Cheapest reliable neural first; power (Gurobi, deck.gl) only when task demands.
4. Every relay gated; failure reroutes to declared fallback, never silently.
5. Every firing logged: task, chain, success, cost, time. Scores update from log.
6. One catalog across repos; drift fails CI.
7. Numbers only from validated report refs; synthetic labelled synthetic.
8. Public action under owner's name, secrets, and approval cards stay owner-gated.
9. Redundant neurals merge to one; duplicate skills are a defect.
10. Router proposes chain before executing; owner can override any relay.
