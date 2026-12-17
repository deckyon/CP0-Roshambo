# Roshambo for Cardputer Zero

Best-of-five rock paper scissors against the computer, made for the
M5Stack Cardputer Zero.

## Play

- R = rock, P = paper, S = scissors, Q = quit
- Single keypress throws, no Enter needed
- First to win 3 rounds takes the match
- Persistent all-time stats in the user data directory
- Run with `--no-emoji` if the terminal font lacks the hand icons

## Run from source

```bash
python3 roshambo.py
```

## Build the store package

```bash
# From a checkout of CardputerZero/AppBuilder:
scripts/pack-deb.sh /path/to/roshambo-store --output-dir /path/to/roshambo-store/build
```

## Publish

```bash
./czdev login
./czdev publish --deb build/roshambo_1.0.0-1_all.deb
```

Run `czdev publish` from this project directory so it finds
`app-builder.json` and the store listing.
