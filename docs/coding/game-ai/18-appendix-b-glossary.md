# Appendix B: Glossary


**A\***: a best-first graph search that orders nodes by cost so far plus a heuristic estimate of cost remaining; optimal with an admissible heuristic.

**Admissible heuristic**: an estimate that never exceeds the true remaining cost.

**Agent**: an entity that perceives, decides and acts.

**Awareness meter**: a value that accumulates evidence of a target and drives states such as unaware, suspicious and alerted.

**Behavior tree**: a hierarchy of nodes (selectors, sequences, decorators, conditions and actions) ticked from the root, whose nodes return success, failure or running.

**Blackboard**: a shared key-value store used by a behavior tree or a group of agents.

**Behavioural cloning**: learning a policy by supervised learning on recorded demonstrations.

**BSP (binary space partitioning)**: recursively splitting space in two; used here to generate dungeons.

**Cellular automaton**: a grid whose cells update by rules based on their neighbours; used here to generate caves.

**Consideration**: in utility AI, one input mapped through a response curve to a score.

**Corridor**: the sequence of navmesh polygons from start to goal.

**Dijkstra's algorithm**: a search that expands nodes in order of cost from the start; A\* with a zero heuristic.

**Director**: a system that shapes pacing and difficulty for the player, such as *Left 4 Dead*'s AI Director.

**Distribution shift**: the mismatch between situations in training data and situations met in use.

**DDA (dynamic difficulty adjustment)**: changing challenge during play based on the player's performance.

**Epsilon-greedy**: an exploration rule that takes a random action with probability epsilon.

**Finite state machine**: a model with a set of states, one active at a time, and transitions between them.

**Flow field**: a grid in which each cell points toward the goal, computed once for many agents.

**Flocking**: group motion from separation, alignment and cohesion.

**Funnel algorithm**: computes the shortest path through a corridor of portals.

**GOAP (goal-oriented action planning)**: planning by searching through world states using actions with preconditions, effects and costs.

**HTN (hierarchical task network)**: planning by decomposing tasks with methods into primitive actions.

**Hysteresis**: using different thresholds to enter and leave a state, to prevent oscillation.

**Inertia**: in utility AI, a bonus for the current action that keeps decisions stable.

**Influence map**: a grid of values describing control of space by each side.

**Line of sight**: whether an unobstructed straight line exists between two points.

**MCTS (Monte Carlo tree search)**: a search that builds a tree guided by results of random playouts.

**Navmesh (navigation mesh)**: walkable space described as connected convex polygons.

**Octile distance**: the exact cost of eight-direction movement with diagonals costing √2 and no obstacles.

**Off-mesh link**: a navmesh connection for special movement such as jumps or ladders.

**PCG (procedural content generation)**: creating game content with algorithms.

**Perception**: the systems that decide what an agent can know.

**Portal**: the edge shared by two neighbouring navmesh polygons.

**Q-learning**: a reinforcement learning algorithm that learns action values from experience.

**Response curve**: a function mapping a normalised input to a score.

**Seed**: the starting value of a random number generator; the same seed reproduces the same results.

**Steering behaviour**: a rule that returns an acceleration toward a desired velocity.

**String pulling**: removing unnecessary waypoints from a path using line of sight.

**Time slicing**: spreading computation over several frames.

**UCT**: the upper confidence bound selection rule used in MCTS.

**Utility AI**: choosing actions by scoring each option from considerations.

**Velocity obstacle**: the set of velocities that would lead to a collision within a time horizon.

**WFC (wave function collapse)**: generating content by collapsing cells to tiles under adjacency constraints, with propagation.
