# Using SPIEL in Cartport

[The framework](https://github.com/inertia186/spiel) owns the compiler,
Spieler, Monkey Lives and the original demo projects. Cartport owns the
Feynjong and Oscillarium packers, their source assets and game checks.

Cartport uses [SPIEL commit `7e3a762`](https://github.com/inertia186/spiel/commit/7e3a762c6a29cc9328006387a948090ddce89ee3).
The package still reports 0.1.0. Reinstall when the pin changes, even
if the version number stays the same.

## Install

From the Cartport root, use Python 3.10 or newer and Git.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --force-reinstall -r requirements.txt
spiel --version
python -B scripts/check-spiel.py -v
```

For local framework development, install the neighboring checkout instead
with `python -m pip install -e ../spiel`. Reinstall the pinned dependency
with `python -m pip install --force-reinstall -r requirements.txt` to return.
Activate the environment in each new shell for the Python scripts.

## Check the games

```sh
make check-cart CART=spieler
make check-cart CART=spieler-station
make check-cart CART=spieler-lamp
make spieler-lives
make pack-feynjong CART=feynjong
make pack-oscillarium CART=oscillarium
python -B scripts/check-feynjong.py
python -B scripts/check-oscillarium.py
```

Set `PICO8_BIN` to your executable for native checks. The three check-cart
commands only need the installed package. The pack targets refresh marked
tables in editable carts. Use `python -B scripts/feynjong_deals.py --check`
and `python -B scripts/oscillarium_exhibits.py --check` to check without writing.

## Update the showcase

The Vite site renders [source snapshots](../../src/spiel) alongside
published HTML and PNG cartridges. Building the website needs neither
SPIEL nor PICO-8. To update, change the [commit pin](../../requirements.txt),
reinstall, and run these commands in a temporary directory.

```sh
spiel example ride ride-copy
spiel example station station-copy
spiel example lamp lamp-copy
```

Copy the story files (excluding `*.lives.spiel`) into `src/spiel/`.
The Ride uses `riverbank.spiel`, `kitchen.spiel` and `bridge.spiel`. Include
each file in the demo's `scripts` list in [App.jsx](../../src/App.jsx).
Update the documentation links and the tutorial's short commit ID in the
Makefile. Run the integration checks and refresh all affected demos with
`make export-html export-png CART=...` commands if the compiled carts change.
`scripts/check-spiel.py` compares the displayed stories to the installed
package. Make edits upstream so players see the code that built the demos.

[The Last Boat](https://github.com/inertia186/spiel/blob/7e3a762c6a29cc9328006387a948090ddce89ee3/docs/getting-started.md)
is the `lamp` tutorial. Run `make export-html export-png CART=spieler-lamp`
to add the [Cartport cover](../../pico8/spieler/lamp.label) and revision line
to the exported copy. The original build stays unchanged for Monkey Lives.

## Trace a playthrough

The `rail_wave` life invites the dragon aboard without visiting the
kitchen. Use a fresh output directory for each recording. At tick 584
the inspector shows which conditions let the dragon board.

```sh
spiel test --demo ride --life rail_wave --trace --output pico8/spieler/build/rail
spiel inspect pico8/spieler/build/rail/ride-rail_wave-1.json --trace --at 584
```

[Backstage](https://github.com/inertia186/spiel/blob/7e3a762c6a29cc9328006387a948090ddce89ee3/docs/testing/inspect.md) ·
[Language](https://github.com/inertia186/spiel/blob/7e3a762c6a29cc9328006387a948090ddce89ee3/docs/language/SPIEL.md) ·
[Monkey Lives](https://github.com/inertia186/spiel/blob/7e3a762c6a29cc9328006387a948090ddce89ee3/docs/engines/SPIELER.md#monkey-lives)
