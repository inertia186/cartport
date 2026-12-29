# Using SPIEL in Cartport

[The framework](https://github.com/inertia186/spiel) owns the compiler,
Spieler, Monkey Lives and the original demo projects. Cartport owns the
Feynjong and Oscillarium packers, their source assets and game checks.

## Install

From the Cartport root, use Python 3.10 or newer and Git.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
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

Copy the four story files (excluding `*.lives.spiel`) into `src/spiel/`.
Update versioned documentation links, run the integration checks and refresh the demos with the ordinary
`make export-html export-png CART=...` commands if the compiled carts change.
`scripts/check-spiel.py` compares the displayed stories to the installed
package. Make edits upstream so players see the code that built the demos.

[The Last Boat](https://github.com/inertia186/spiel/blob/v0.1.0/docs/getting-started.md)
is the `lamp` tutorial. Run `make export-html export-png CART=spieler-lamp`
to add the [Cartport cover](../../pico8/spieler/lamp.label) and version line
to the exported copy. The original build stays unchanged for Monkey Lives.

[Language](https://github.com/inertia186/spiel/blob/v0.1.0/docs/language/SPIEL.md) ·
[Monkey Lives](https://github.com/inertia186/spiel/blob/v0.1.0/docs/engines/SPIELER.md#monkey-lives)
