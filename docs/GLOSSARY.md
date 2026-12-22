# Words we use

One meaning each, in chat, code and docs. Add a word when we settle it.

| Word | Means | Not |
|---|---|---|
| **cell** | One square of the 64 × 64 grid, holding one gas value | |
| **batch (`B`)** | How many separate gas maps are worked out at once, one per leak; `c` has shape `(B, H, W)` and `c[b]` is one whole map | |
| **border** | The line between two neighbouring cells inside the grid. Gas crosses it but is never lost there | "wall", "edge" |
| **edge** | The end of the grid, where cells meet the outside. Gas that crosses it is lost | "border" |
| **clean air** | The zero gas assumed outside the grid, beyond every edge (the zero padding) | |
| **flux** | Gas crossing one border or edge per unit time; `+` means right or down | |
| **mixing** | Diffusion, the `D∇²c` term: gas spreading from more to less | |
| **wind term** | Advection, the `−u·∇c` term: gas carried by the wind | |
| **leak** | The source, the `S` term: where gas enters, at `(x, y)` with strength `q` | |
| **sensor reading** | The gas value in the cell where a sensor sits, plus noise (sometimes missing) | |
