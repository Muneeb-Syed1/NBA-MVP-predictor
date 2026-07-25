"""Refresh processed NBA data from Basketball Reference.

The updater is intentionally conservative: it requests one page at a time,
waits between requests, and only replaces seasons in the requested range.
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import pandas as pd


DATA_DIR = Path("data/processed")
DEFAULT_START = 2022
DEFAULT_END = 2026


def read_table(url: str, table: int = 0, attempts: int = 3) -> pd.DataFrame:
    for attempt in range(1, attempts + 1):
        try:
            tables = pd.read_html(url)
            frame = tables[table]
            time.sleep(1.25)
            return frame
        except Exception:
            if attempt == attempts:
                raise
            time.sleep(5 * attempt)
    raise RuntimeError("Unreachable")


def flatten_columns(frame: pd.DataFrame) -> pd.DataFrame:
    frame = frame.copy()
    if isinstance(frame.columns, pd.MultiIndex):
        frame.columns = [str(column[-1]) for column in frame.columns]
    return frame


def clean_numeric(frame: pd.DataFrame, excluded: set[str]) -> pd.DataFrame:
    frame = frame.copy()
    for column in frame.columns:
        if column not in excluded:
            frame[column] = pd.to_numeric(frame[column].replace("—", 0), errors="coerce")
    return frame


def fetch_season(
    year: int,
    team_names: dict[str, str],
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    awards_url = f"https://www.basketball-reference.com/awards/awards_{year}.html"
    players_url = f"https://www.basketball-reference.com/leagues/NBA_{year}_per_game.html"
    season_url = f"https://www.basketball-reference.com/leagues/NBA_{year}.html"

    votes = flatten_columns(read_table(awards_url))
    votes = votes[votes["Rank"].astype(str) != "Rank"].copy()
    votes["Year"] = year

    players = flatten_columns(read_table(players_url))
    players = players[players["Rk"].astype(str) != "Rk"].copy()
    players = players.rename(columns={"Team": "Tm"})
    players["_aggregate"] = players["Tm"].astype(str).str.match(r"\d+TM").astype(int)
    players = (
        players.sort_values(["Player", "_aggregate"], ascending=[True, False])
        .drop_duplicates("Player", keep="first")
        .drop(columns=["Rk", "Awards", "_aggregate"], errors="ignore")
    )
    players["Year"] = year

    # Award pages preserve a real team abbreviation for traded vote-getters.
    vote_teams = votes.set_index("Player")["Tm"].to_dict()
    players["Tm"] = players.apply(
        lambda row: vote_teams.get(row["Player"], row["Tm"])
        if str(row["Tm"]).endswith("TM")
        else row["Tm"],
        axis=1,
    )

    season_tables = pd.read_html(season_url)
    standings_parts = []
    for conference_table in season_tables[:2]:
        conference = conference_table.copy()
        team_column = conference.columns[0]
        conference = conference.rename(columns={team_column: "Team"})
        conference["Team"] = conference["Team"].astype(str).str.replace("*", "", regex=False).str.strip()
        standings_parts.append(conference)
    standings = pd.concat(standings_parts, ignore_index=True)
    standings["Year"] = year
    time.sleep(1.25)

    votes = clean_numeric(votes, {"Player", "Tm"})
    players = clean_numeric(players, {"Player", "Pos", "Tm"})
    standings = clean_numeric(standings, {"Team"})

    vote_columns = ["Player", "Year", "Pts Won", "Pts Max", "Share"]
    players = players.merge(votes[vote_columns], on=["Player", "Year"], how="left")
    players[["Pts Won", "Pts Max", "Share"]] = players[["Pts Won", "Pts Max", "Share"]].fillna(0)
    players["Team"] = players["Tm"].map(team_names)
    players = players.merge(standings, on=["Team", "Year"], how="left")

    final_columns = [
        "Player", "Pos", "Age", "Tm", "G", "GS", "MP", "FG", "FGA", "FG%",
        "3P", "3PA", "3P%", "2P", "2PA", "2P%", "eFG%", "FT", "FTA", "FT%",
        "ORB", "DRB", "TRB", "AST", "STL", "BLK", "TOV", "PF", "PTS", "Year",
        "Pts Won", "Pts Max", "Share", "Team", "W", "L", "W/L%", "GB", "PS/G",
        "PA/G", "SRS",
    ]
    return votes, players.drop(columns=["Team", "W", "L", "W/L%", "GB", "PS/G", "PA/G", "SRS"]), standings, players[final_columns]


def replace_seasons(path: Path, fresh: pd.DataFrame, start: int, end: int) -> None:
    existing = pd.read_csv(path)
    existing = existing.drop(columns=[column for column in existing.columns if column.startswith("Unnamed")])
    existing = existing[~existing["Year"].between(start, end)]
    combined = pd.concat([existing, fresh], ignore_index=True, sort=False).sort_values(["Year"])
    combined.to_csv(path, index=False)


def main() -> None:
    parser = argparse.ArgumentParser(description="Refresh Basketball Reference data.")
    parser.add_argument("--start-season", type=int, default=DEFAULT_START)
    parser.add_argument("--end-season", type=int, default=DEFAULT_END)
    args = parser.parse_args()

    abbreviations = pd.read_csv(DATA_DIR / "team_abbreviations.csv")
    team_names = dict(zip(abbreviations["Abbreviation"], abbreviations["Name"]))

    all_votes = []
    all_players = []
    all_standings = []
    all_merged = []
    for year in range(args.start_season, args.end_season + 1):
        print(f"Fetching {year} season...")
        votes, players, standings, merged = fetch_season(year, team_names)
        all_votes.append(votes)
        all_players.append(players)
        all_standings.append(standings)
        all_merged.append(merged)

    replace_seasons(DATA_DIR / "mvp_votes.csv", pd.concat(all_votes, ignore_index=True), args.start_season, args.end_season)
    replace_seasons(DATA_DIR / "player_stats.csv", pd.concat(all_players, ignore_index=True), args.start_season, args.end_season)
    replace_seasons(DATA_DIR / "team_standings.csv", pd.concat(all_standings, ignore_index=True), args.start_season, args.end_season)
    replace_seasons(
        DATA_DIR / "player_mvp_stats.csv",
        pd.concat(all_merged, ignore_index=True),
        args.start_season,
        args.end_season,
    )
    print(f"Updated processed data through {args.end_season}.")


if __name__ == "__main__":
    main()
