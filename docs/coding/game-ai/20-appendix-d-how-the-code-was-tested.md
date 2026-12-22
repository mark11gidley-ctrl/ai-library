# Appendix D: How the code was tested


Every Python listing in this book was extracted from the finished text and run on 2026-12-21 with Python 3.13.18 on Linux, using only the standard library.

The procedure was:

1. A script read the book's text and found every code block marked as Python, in order.
2. Listings whose first line is `# file: name.py` were saved under that name, so that later listings could import them, exactly as a reader following the book would. All other listings were saved as a temporary file. All files shared one working directory.
3. Each listing was run as a separate process with `PYTHONHASHSEED=0`. Every listing exited without error.
4. For every listing followed by an **Output** block, the printed output was captured and placed in the book unedited. A second pass ran everything again and compared the output with the text character for character; there were no differences.

The listings use fixed seeds wherever they use randomness, so your output should match. If you change Python versions, results that depend on floating-point formatting or on the order of random number generation could in principle differ slightly, but the conclusions drawn in the text will not.

Code blocks marked as plain text, such as the pseudocode in Chapter 1 and the behavior tree outline in Chapter 6, are illustrations, not programs, and were not run.

The listings, by chapter:

| Chapter | Listings |
| --- | --- |
| 2 | `vec.py`, `steering.py`, `arrive_vs_seek.py`, `pursue_vs_seek.py`, `wander_vs_random.py`, `avoid_obstacles_demo.py`, `crowd_separation.py` |
| 3 | `grid.py`, `astar.py`, `maps.py`, `compare_searches.py`, `smoothing.py`, `smooth_path.py` |
| 4 | `navmesh.py`, `navmesh_demo.py`, `flowfield.py`, `flow_field_demo.py`, `sliced.py`, `path_service_demo.py` |
| 5 | `fsm.py`, `guard_fsm.py`, `shopkeeper_table.py` |
| 6 | `bt.py`, `soldier_bt.py` |
| 7 | `utility.py`, `soldier_utility.py`, `inertia_demo.py` |
| 8 | `goap.py`, `goap_soldier.py`, `htn.py`, `htn_attack.py` |
| 9 | `senses.py`, `stealth_scene.py`, `hearing_demo.py` |
| 10 | `boids.py`, `flocking_demo.py`, `formation.py`, `formation_demo.py`, `squad_cover.py` |
| 11 | `influence.py`, `influence_demo.py`, `mcts.py`, `tictactoe.py`, `mcts_vs_perfect.py` |
| 12 | `pcg.py`, `noise_terrain.py`, `cave_demo.py`, `bsp_dungeon.py`, `wfc.py`, `wfc_demo.py` |
| 13 | `dda_simulation.py`, `director.py`, `director_demo.py`, `player_clusters.py` |
| 14 | `qlearn.py`, `qlearning_demo.py`, `cloning_shift.py`, `npc_dialogue.py`, `npc_wrapper_test.py` |
| 15 | `ai_tests.py`, `generator_stats.py`, `bt_debug.py`, `tree_debugger_demo.py` |
| Appendix A | `path_following_solution.py`, `regions_solution.py`, `table_check_solution.py`, `alpha_beta_solution.py` |
