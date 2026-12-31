# Tuning

Tune the antenna **on the mount and ground you will really use**. Moving it changes the frequency.

![Tuning flowchart](../docs/images/tuning-flow.png)

## Measure

1. Calibrate the NanoVNA at the antenna end of the coax, over a range about 20% either side of your band.
2. Set the whip to its starting length from the [band table](Band-Table.md).
3. Stand clear of the antenna and note the frequency of the SWR dip.

## Correct it

The extra turns should make the first dip **too low**. That is what you want, because removing wire is easier than adding it.

| Band | Remove one turn | Lengthen the whip by 1 cm |
|---|---|---|
| 10 m | up about 1016 kHz | down about 106 kHz |
| 12 m | up about 757 kHz | down about 86 kHz |
| 15 m | up about 497 kHz | down about 68 kHz |
| 17 m | up about 321 kHz | down about 54 kHz |
| 20 m | up about 160 kHz | down about 40 kHz |
| 30 m | up about 60 kHz | down about 26 kHz |
| 40 m | up about 21 kHz | down about 17 kHz |
| 80 m (20 AWG) | up about 3.9 kHz | down about 8 kHz |

These steps are calculated and are only a guide.

1. **Large errors:** unwind turns from the bottom of the coil. Take off fewer than you think, then measure again.
2. **On 10 to 17 m** one turn makes a big change. Remove one at a time, or spread the last turns apart slightly.
3. **Small errors:** slide the whip. Raise it to go lower in frequency, or lower it to go higher.
4. Tighten the chuck and measure once more. Mark the whip at the chuck so you can find the setting again.

Always keep at least 40 mm of whip inside the pipe, so the brass tube supports it.

## If the dip is right but the SWR is high

A short whip has a low feed resistance, so it may not reach 1:1 by itself.

- Improve the ground first. See [Mounting and ground](Mounting-and-Ground.md).
- Then try matching at the feed point, such as a small shunt coil or capacitor from the feed point to ground.
- A tuner at the radio protects the radio, but does not make the antenna more efficient.
- A **low SWR over a very wide range** is not good news. It often means loss in the ground or a poor joint.
