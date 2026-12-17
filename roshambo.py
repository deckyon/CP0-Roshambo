#!/usr/bin/env python3
"""Roshambo (rock, paper, scissors) for the M5Stack Cardputer Zero.

Best-of-five matches: first to win 3 rounds takes the match.
Persistent stats are saved under the user data directory.

Controls (single keypress, no Enter needed):
    R = rock
    P = paper
    S = scissors
    Q = quit
"""

import argparse
import json
import os
import random
import sys
from pathlib import Path

try:
    import termios
    import tty
except ImportError:  # non-Unix fallback: line input still works
    termios = None
    tty = None

CHOICES = {
    "r": "rock",
    "p": "paper",
    "s": "scissors",
}

BEATS = {
    "rock": "scissors",
    "paper": "rock",
    "scissors": "paper",
}

WINS_TO_TAKE_MATCH = 3  # best of five decisive rounds

# Small icons shown beside each choice. If the Cardputer Zero terminal
# font renders these as boxes, run with --no-emoji to turn them off.
ICONS = {
    "rock": "\u270a",      # raised fist
    "paper": "\u270b",     # raised hand
    "scissors": "\u270c",  # victory hand
}
USE_EMOJI = True


def icon(choice: str) -> str:
    """Return the icon for a choice, or an empty string if disabled."""
    return ICONS[choice] if USE_EMOJI else ""
def score_file_path() -> Path:
    """Return the persistent score file in the user's data directory."""
    data_home = os.environ.get("XDG_DATA_HOME")
    base = Path(data_home) if data_home else Path.home() / ".local" / "share"
    return base / "roshambo" / "roshambo_scores.json"


SCORE_FILE = score_file_path()

DEFAULT_STATS = {
    "matches_played": 0,
    "matches_won": 0,
    "matches_lost": 0,
    "matches_drawn": 0,
    "rounds_won": 0,
    "rounds_lost": 0,
    "rounds_drawn": 0,
    "best_winning_margin": 0,
}


def load_stats() -> dict:
    """Load persistent stats, falling back to defaults if needed."""
    try:
        saved = json.loads(SCORE_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return dict(DEFAULT_STATS)

    stats = dict(DEFAULT_STATS)
    if isinstance(saved, dict):
        for key in DEFAULT_STATS:
            if isinstance(saved.get(key), int):
                stats[key] = saved[key]
    return stats


def save_stats(stats: dict) -> None:
    """Save persistent stats in the user data directory."""
    try:
        SCORE_FILE.parent.mkdir(parents=True, exist_ok=True)
        SCORE_FILE.write_text(
            json.dumps(stats, indent=2) + "\n", encoding="utf-8"
        )
    except OSError as error:
        print(f"Could not save scores: {error}")


def clear_screen() -> None:
    if sys.stdout.isatty():
        print("\033[2J\033[H", end="")


def read_key(prompt: str) -> str:
    """Read one keypress, no Enter needed, when running in a terminal.

    Falls back to ordinary line input when stdin is piped or termios is
    unavailable, and returns "q" on end-of-input so the game exits
    cleanly instead of crashing.
    """
    print(prompt, end="", flush=True)
    if termios is None or not sys.stdin.isatty():
        try:
            line = input()
        except EOFError:
            print()
            return "q"
        return line.strip().lower()[:1]

    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        key = sys.stdin.read(1)
    except (EOFError, OSError):
        key = "q"
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    if key in ("\x03", "\x04"):  # Ctrl-C / Ctrl-D
        key = "q"
    print(key)
    return key.lower()


def press_any_key(prompt: str = "Press any key for the next round...") -> None:
    read_key(prompt)


def show_hands(player: str, computer: str) -> None:
    """Print the player's and computer's choices side by side."""
    player_title = f"{icon(player)} YOU".strip()
    computer_title = f"{icon(computer)} COMPUTER".strip()
    print(f"{player_title:^14}    {computer_title:^14}")
    print(f"{player.upper():^14}    {computer.upper():^14}")


def show_stats(stats: dict) -> None:
    print(
        "All-time matches: "
        f"{stats['matches_won']}W-"
        f"{stats['matches_lost']}L-"
        f"{stats['matches_drawn']}D"
    )
    print(f"Best winning margin: {stats['best_winning_margin']}")


def play_match(stats: dict) -> bool:
    """Play one best-of-five match. Return False if the player quits."""
    player_score = 0
    computer_score = 0
    draws = 0
    round_number = 1

    while (
        player_score < WINS_TO_TAKE_MATCH
        and computer_score < WINS_TO_TAKE_MATCH
    ):
        clear_screen()
        print("ROSHAMBO - BEST OF FIVE")
        print(f"First to {WINS_TO_TAKE_MATCH} round wins")
        show_stats(stats)
        print()
        print(f"Round {round_number}")
        print(
            f"Match score: You {player_score}  "
            f"Computer {computer_score}  Draws {draws}"
        )
        if USE_EMOJI:
            print(
                f"R={icon('rock')} rock  "
                f"P={icon('paper')} paper  "
                f"S={icon('scissors')} scissors  Q=quit"
            )
        else:
            print("R=rock  P=paper  S=scissors  Q=quit")

        move = read_key("Your move: ")

        if move == "q":
            return False

        if move not in CHOICES:
            print("Please press R, P, S, or Q.")
            press_any_key("Press any key to continue...")
            continue

        player = CHOICES[move]
        computer = random.choice(list(CHOICES.values()))

        clear_screen()
        show_hands(player, computer)
        print()

        if player == computer:
            draws += 1
            stats["rounds_drawn"] += 1
            print("Draw! Nobody scores.")
        elif BEATS[player] == computer:
            player_score += 1
            stats["rounds_won"] += 1
            print("You win the round!")
        else:
            computer_score += 1
            stats["rounds_lost"] += 1
            print("Computer wins the round!")

        print(
            f"Match score: You {player_score}  "
            f"Computer {computer_score}  Draws {draws}"
        )
        round_number += 1

        if (
            player_score < WINS_TO_TAKE_MATCH
            and computer_score < WINS_TO_TAKE_MATCH
        ):
            press_any_key()

    stats["matches_played"] += 1
    margin = abs(player_score - computer_score)

    print()
    if player_score > computer_score:
        stats["matches_won"] += 1
        if margin > stats["best_winning_margin"]:
            stats["best_winning_margin"] = margin
            print("New best winning margin!")
        print(f"You win the match {player_score}-{computer_score}!")
    else:
        stats["matches_lost"] += 1
        print(f"Computer wins the match {computer_score}-{player_score}!")

    save_stats(stats)
    show_stats(stats)
    return True


def main() -> None:
    global USE_EMOJI

    parser = argparse.ArgumentParser(description="Roshambo for Cardputer Zero")
    parser.add_argument(
        "--no-emoji",
        action="store_true",
        help="hide the rock/paper/scissors icons",
    )
    args = parser.parse_args()
    USE_EMOJI = not args.no_emoji

    stats = load_stats()

    while True:
        finished_match = play_match(stats)
        if not finished_match:
            break

        again = read_key("Play another match? [y/N]: ")
        if again != "y":
            break

    save_stats(stats)
    print()
    print("Thanks for playing!")
    show_stats(stats)


if __name__ == "__main__":
    main()
