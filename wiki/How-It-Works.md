# How it works

A quarter-wave whip for 20 m is about 5 m tall. ChuckStick is about 2.25 m, so it is too short for the band. A short whip acts like a capacitor, and the coil cancels that out so the antenna resonates.

## Why the parts are where they are

- **The coil sits part-way up.** This gives more radiation than a coil at the base, but it needs more turns.
- **The coil stays below the whip's lowest point.** A metal rod inside the coil would change its value as you tune.
- **The spirals are open.** They connect the coil to each end and flex with the pipe. They add very little inductance.
- **The brass tube guides the whip.** It gives the chuck something to grip, like the motor shaft it was made for.
- **The lug sits on the thread side of the collar.** The mount presses it against bare metal, so the current does not depend on glue.

![The path the current takes](../docs/images/current-path.png)

## How the numbers are worked out

The [planner](https://ruchirguitar.github.io/ChuckStick/#planner) treats the pipe and whip as short sections of transmission line. It finds the coil value that makes the whole antenna resonate, then uses Wheeler's formula to turn that into a number of turns. The code is in `docs/planner/solver.js`.

## How far to trust the numbers

A separate script, `scripts/check_model.py`, checks the results in two ways:

1. **Coil value:** Wheeler's formula is within 0.6% of Nagaoka's more exact method on every band.
2. **Coil as a line:** the planner treats the coil as a single lump. A second model spreads it along its length. The two agree on frequency within 1.5%, with 80 m the furthest apart.

Both methods share the same ideal ground and ignore some real effects:

- the metal whip and tube inside the upper spiral
- the mount, vehicle and nearby objects
- the pipe, varnish and heat shrink

So agreement between them does not prove the antenna is right. Expect to trim. Turn counts may be out by 15% or more.

To run the checks yourself:

```bash
node scripts/band_table.js | python3 scripts/check_model.py
```

## What to expect

A loaded whip is a compromise. It is narrow-band and much less efficient than a full-size antenna, above all on 40 m and 80 m. A good ground makes the largest difference.
