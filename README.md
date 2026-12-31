# ChuckStick

![ChuckStick, a homebrew HF whip antenna](docs/images/banner.png)

ChuckStick is a hamstick-style HF whip antenna you can build at home. It uses a low-cost drill chuck adapter for the 3/8"-24 mount thread and a small brass collet chuck to hold the whip. One stick covers one band, from 10 m to 80 m.

**[Web guide with print and PDF](https://ruchirguitar.github.io/ChuckStick/)** · [Build guide](docs/build-guide.md) · [Parts list](docs/parts-list.md) · [Band table](docs/band-table.md) · [Tuning](docs/tuning.md) · [Mounting and ground](docs/mounting.md) · [Mounting on a car](docs/mounting.md#mounting-on-a-car) · [Troubleshooting](docs/troubleshooting.md) · [How it works](docs/how-it-works.md) · [Safety](docs/safety.md)

> **Built and tested on 10, 15, 20 and 40 m,** with some trial and error in the tuning. The other bands are calculated only. Turn counts are starting points, so expect to trim, and measure your own chuck and adapter. Use it on a balcony, in the field or on a parked vehicle. Do not drive with it. Read [Safety](docs/safety.md) first.

## Watch the build

[<img src="docs/site/build-reel.jpg" width="270" alt="Watch the 42 second build video">](https://ruchirguitar.github.io/ChuckStick/#video)

Click the picture to watch the 42 second video on the web page.

## What goes where

![Labelled view of the antenna](docs/images/overview.png)

- **Mount end:** the hex shank of a drill chuck adapter is glued into the pipe. Its other end is the 3/8"-24 thread.
- **Coil:** enamelled wire, close-wound, at a height that keeps it clear of the whip.
- **Whip end:** the collet chuck grips a 3 mm spring steel whip. Loosen it and the whip slides into the pipe for tuning.
- **Cover:** black heat shrink over the whole pipe, fitted last, after tuning.

![The finished stick](docs/images/finished.png)

## Inside the two ends

![Cutaway of the mount end](docs/images/base-cutaway.png)

![Cutaway of the whip end](docs/images/top-cutaway.png)

## Plan your own

The [planner](https://ruchirguitar.github.io/ChuckStick/#planner) works out the coil for your pipe, wire and band, then draws a blueprint and a 3D view. It also works offline: download this repository and open `docs/index.html` in a browser. The 3D view needs an internet connection.

**Print / save PDF guide** in the planner prints the whole guide with your own sizes, turn counts and blueprint in it, or saves it as a PDF.

![Blueprint for 20 m](docs/blueprints/20m.png)

There is a [blueprint for every band](docs/band-table.md#blueprints).

## Project status

| Item | Status |
|---|---|
| Whip fits through the chuck | Confirmed on the real part with a 3 mm rod |
| 10, 15, 20 and 40 m | Built and tested. Tuning took some trial and error |
| 12, 17, 30 and 80 m | Calculated only |
| Coil numbers | Calculated [starting points](docs/how-it-works.md#how-far-to-trust-the-numbers). Final turn counts from the built sticks are not recorded here yet |
| Adapter and chuck sizes | Estimates. Measure yours |
| Strength and weatherproofing | No figures yet |
| Power handling | No figures yet |

If you build one, please open an issue with your band, turn count and measured frequency.

## What is in this repository

| Folder | Contents |
|---|---|
| [docs](docs) | Guides, pictures and blueprints |
| [docs/planner](docs/planner) | The planner and its calculations, used by the main page |
| [scripts](scripts) | Tools that make the web page, band table, blueprints and wiki, and check the maths |
| [wiki](wiki) | The same guides as wiki pages |

## Support

If ChuckStick is useful to you, you can [buy me a coffee ☕](https://buymeacoffee.com/ruchir.vu22pr). It supports my work on this and other ham radio projects.

## Licence and names

Code is under the [MIT licence](LICENSE). Guides and pictures are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [credits](CREDITS.md).

ChuckStick is not affiliated with or endorsed by the makers of Hamstick antennas, or by any seller or brand named here.
