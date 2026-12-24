# Words we use

One meaning each, in chat, code and docs. Add a word when we settle it.

| Word | Means | Not |
|---|---|---|
| **gas** | What the air carries and the solver works out: `c`, one value per cell. Plain-talk word | "fluid" |
| **concentration (`c`)** | The precise word for the gas value in a cell: amount per unit area. Also called a tracer or passive scalar: carried by the air, never changing how the air moves | |
| **fluid / air** | What carries the gas. It has the wind `u`, which we are given and never solve for (that would be Navier–Stokes) | "gas" |
| **cell** | One square of the 64 × 64 grid, holding one gas value | |
| **batch (`B`)** | How many separate gas maps are worked out at once, one per leak; `c` has shape `(B, H, W)` and `c[b]` is one whole map | |
| **border** | The line between two neighbouring cells inside the grid. Gas crosses it but is never lost there | "wall", "edge" |
| **edge** | The end of the grid, where cells meet the outside. Gas that crosses it is lost | "border" |
| **clean air** | The zero gas assumed outside the grid, beyond every edge (the zero padding) | |
| **flux** | Gas crossing one border or edge per unit time; `+` means right or down | |
| **mixing** | Diffusion, the `D∇²c` term: gas spreading from more to less | |
| **wind term** | Advection, the `−u·∇c` term: gas carried by the wind | |
| **leak** | The source, the `S` term: where gas enters, at `(x, y)` with strength `q` | |
| **sensor reading** | The gas value at the spot where the sensor is, plus noise; sometimes missing (`None`) | |
| **sensors (`Sensors`)** | The only way any method learns about the world: `gas(x, y)` from a gas sensor that can be sent anywhere on the site, and `mast_wind()` from a wind sensor at one fixed spot. `SimSensors` is the simulated version | "platform" |
| **mast** | The one fixed spot where wind is measured | |
| **scenario** | One pretend world drawn from one seed: leak position, strength and wind. The `Scenario` record is the hidden truth | |
| **hidden truth** | The answer (where the leak is and how strong). Handed only to the simulated sensors and the scorer, never to a method | |
| **guessed spot** | One of the 576 places the leak might be. Exists only in the computer | "stop" |
| **stop** | A place on the real site where the sensor takes a reading | "guessed spot" |
| **gas map** | The gas everywhere on the site for one leak and one wind, `(64, 64)` | |
| **link** | A saved fact joining two records, such as `estimate:1 uses reading:3` | |
| **ontology** | The rulebook: which kinds of record exist and which links are allowed (`ontology.py`) | "knowledge graph" |
| **knowledge graph** | The actual records and links that follow the ontology (in `data/aether.db`) | "ontology" |
| **trust** | How believable a guess is after the readings so far; all trust adds up to 1. The precise word is posterior probability | |
| **90% range** | Where the finder says the leak is, with 90% confidence. Honest if it holds the truth about 90% of the time | |
| **Aether agent** | The planned way to use AETHER in plain English. It calls tools and quotes their results; it never works out a number itself. Inside the code and plan: the LLM layer | "operator interface", "LLM operator" in anything outsiders read |
