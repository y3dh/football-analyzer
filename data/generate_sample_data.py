"""Generate data/players.csv: a *simulated* multi-season dataset.

The numbers are synthetic (seeded RNG around position baselines and per-player
skill profiles) so the project runs offline with no API key. Player names are
used only as labels. To use real data, replace data/players.csv with a file
that has the same columns (see README "Using real data").
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEASONS = ["2019/20", "2020/21", "2021/22", "2022/23", "2023/24", "2024/25"]
END_AGE_SEASON = "2024/25"

# name, club, league, nation, pos, age in 2024/25, attack, creativity, dribbling, defending, passing
# (skill multipliers: 1.0 = typical starter at that position)
P = [
    # Forwards
    ("Erling Haaland", "Manchester City", "Premier League", "Norway", "FW", 24, 1.6, .95, 1.05, .7, .95),
    ("Kylian Mbappe", "Real Madrid", "La Liga", "France", "FW", 26, 1.45, 1.0, 1.35, .7, .95),
    ("Mohamed Salah", "Liverpool", "Premier League", "Egypt", "FW", 32, 1.35, 1.3, 1.2, .8, 1.0),
    ("Harry Kane", "Bayern Munich", "Bundesliga", "England", "FW", 31, 1.45, 1.3, .8, .8, 1.05),
    ("Lautaro Martinez", "Inter", "Serie A", "Argentina", "FW", 27, 1.25, .85, 1.0, 1.0, .95),
    ("Victor Osimhen", "Galatasaray", "Super Lig", "Nigeria", "FW", 26, 1.3, .65, 1.0, .9, .85),
    ("Robert Lewandowski", "Barcelona", "La Liga", "Poland", "FW", 36, 1.35, .9, .75, .7, 1.0),
    ("Vinicius Junior", "Real Madrid", "La Liga", "Brazil", "FW", 24, 1.1, 1.15, 1.6, .8, .9),
    ("Bukayo Saka", "Arsenal", "Premier League", "England", "FW", 23, 1.0, 1.4, 1.25, 1.1, 1.0),
    ("Lamine Yamal", "Barcelona", "La Liga", "Spain", "FW", 17, .95, 1.4, 1.5, .8, .95),
    ("Rafael Leao", "AC Milan", "Serie A", "Portugal", "FW", 25, 1.0, 1.0, 1.55, .7, .9),
    ("Ollie Watkins", "Aston Villa", "Premier League", "England", "FW", 29, 1.1, .95, .95, 1.2, .9),
    ("Alexander Isak", "Newcastle", "Premier League", "Sweden", "FW", 25, 1.2, .9, 1.2, .8, 1.0),
    ("Ousmane Dembele", "PSG", "Ligue 1", "France", "FW", 27, 1.0, 1.35, 1.45, .9, .95),
    ("Son Heung-min", "Tottenham", "Premier League", "South Korea", "FW", 32, 1.15, 1.0, 1.0, .9, .95),
    ("Marcus Rashford", "Manchester United", "Premier League", "England", "FW", 27, 1.0, .9, 1.1, .7, .85),
    # Midfielders
    ("Kevin De Bruyne", "Manchester City", "Premier League", "Belgium", "MF", 33, 1.1, 1.8, 1.0, .9, 1.1),
    ("Jude Bellingham", "Real Madrid", "La Liga", "England", "MF", 21, 1.4, 1.2, 1.15, 1.1, 1.05),
    ("Rodri", "Manchester City", "Premier League", "Spain", "MF", 28, .6, 1.0, .7, 1.5, 1.2),
    ("Martin Odegaard", "Arsenal", "Premier League", "Norway", "MF", 25, 1.0, 1.65, 1.05, .9, 1.15),
    ("Jamal Musiala", "Bayern Munich", "Bundesliga", "Germany", "MF", 21, 1.1, 1.3, 1.7, .9, 1.05),
    ("Pedri", "Barcelona", "La Liga", "Spain", "MF", 22, .7, 1.35, 1.3, 1.0, 1.25),
    ("Florian Wirtz", "Bayer Leverkusen", "Bundesliga", "Germany", "MF", 21, 1.15, 1.55, 1.4, .8, 1.1),
    ("Bruno Fernandes", "Manchester United", "Premier League", "Portugal", "MF", 30, 1.2, 1.6, .85, 1.0, 1.0),
    ("Declan Rice", "Arsenal", "Premier League", "England", "MF", 25, .6, .8, .85, 1.45, 1.15),
    ("Federico Valverde", "Real Madrid", "La Liga", "Uruguay", "MF", 26, .8, .85, .95, 1.4, 1.05),
    ("Vitinha", "PSG", "Ligue 1", "Portugal", "MF", 24, .6, 1.0, 1.0, 1.2, 1.3),
    ("Nicolo Barella", "Inter", "Serie A", "Italy", "MF", 27, .7, 1.05, 1.0, 1.4, 1.1),
    ("Joshua Kimmich", "Bayern Munich", "Bundesliga", "Germany", "MF", 29, .5, 1.3, .65, 1.35, 1.3),
    ("Phil Foden", "Manchester City", "Premier League", "England", "MF", 24, 1.1, 1.3, 1.25, .9, 1.1),
    # Defenders
    ("Virgil van Dijk", "Liverpool", "Premier League", "Netherlands", "DF", 33, .9, .8, .5, 1.3, 1.1),
    ("Ruben Dias", "Manchester City", "Premier League", "Portugal", "DF", 27, .5, .6, .5, 1.3, 1.1),
    ("William Saliba", "Arsenal", "Premier League", "France", "DF", 23, .5, .6, .6, 1.3, 1.1),
    ("Antonio Rudiger", "Real Madrid", "La Liga", "Germany", "DF", 31, .8, .6, .5, 1.35, .95),
    ("Alessandro Bastoni", "Inter", "Serie A", "Italy", "DF", 25, .7, 1.0, .8, 1.15, 1.25),
    ("Trent Alexander-Arnold", "Liverpool", "Premier League", "England", "DF", 26, .9, 2.3, .9, .75, 1.1),
    ("Achraf Hakimi", "PSG", "Ligue 1", "Morocco", "DF", 26, 1.4, 1.6, 1.6, 1.0, .9),
    ("Alphonso Davies", "Bayern Munich", "Bundesliga", "Canada", "DF", 24, .7, 1.1, 1.8, 1.05, .9),
    ("Theo Hernandez", "AC Milan", "Serie A", "France", "DF", 27, 1.2, 1.2, 1.5, .95, .9),
    ("Josko Gvardiol", "Manchester City", "Premier League", "Croatia", "DF", 23, .9, .7, .8, 1.25, 1.1),
    ("Pau Cubarsi", "Barcelona", "La Liga", "Spain", "DF", 17, .4, .6, .5, 1.2, 1.25),
    ("Gabriel Magalhaes", "Arsenal", "Premier League", "Brazil", "DF", 27, 1.1, .5, .4, 1.3, 1.0),
    # Goalkeepers
    ("Alisson", "Liverpool", "Premier League", "Brazil", "GK", 32, .0, .0, .0, 1.25, 1.1),
    ("Thibaut Courtois", "Real Madrid", "La Liga", "Belgium", "GK", 32, .0, .0, .0, 1.2, .95),
    ("Ederson", "Manchester City", "Premier League", "Brazil", "GK", 31, .0, .0, .0, 1.0, 1.35),
    ("Marc-Andre ter Stegen", "Barcelona", "La Liga", "Germany", "GK", 32, .0, .0, .0, 1.05, 1.3),
    ("Gianluigi Donnarumma", "PSG", "Ligue 1", "Italy", "GK", 25, .0, .0, .0, 1.1, 1.0),
    ("Manuel Neuer", "Bayern Munich", "Bundesliga", "Germany", "GK", 38, .0, .0, .0, .95, 1.2),
    ("Yann Sommer", "Inter", "Serie A", "Switzerland", "GK", 36, .0, .0, .0, 1.15, 1.0),
    ("Emiliano Martinez", "Aston Villa", "Premier League", "Argentina", "GK", 32, .0, .0, .0, 1.15, .85),
]

BASE = {  # per-90 baselines for a typical starter
    "FW": dict(g=.38, xg=.36, a=.17, xa=.16, kp=1.3, dr=1.8, pa=77, tk=.8, ic=.35),
    "MF": dict(g=.10, xg=.10, a=.14, xa=.17, kp=1.5, dr=1.3, pa=86, tk=2.0, ic=1.2),
    "DF": dict(g=.04, xg=.04, a=.06, xa=.07, kp=.6, dr=.6, pa=87, tk=1.9, ic=1.5),
    "GK": dict(g=0, xg=0, a=0, xa=0, kp=0, dr=0, pa=70, tk=0, ic=0),
}


def curve(age: float, peak: float = 27.0, width: float = 9.0) -> float:
    return float(np.clip(1 - ((age - peak) / width) ** 2 * .35, .6, 1.05))


def main() -> None:
    rng = np.random.default_rng(42)
    rows = []
    for name, club, league, nation, pos, age_now, att, cre, dri, dfn, pas in P:
        b = BASE[pos]
        finishing = 1 + .12 * (att - 1) + rng.normal(0, .06)
        for i, season in enumerate(SEASONS):
            age = age_now - (len(SEASONS) - 1 - i)
            if age < 16:
                continue
            c = curve(age, peak=27 if pos != "GK" else 30)
            injured = rng.random() < .14
            minutes = int(rng.integers(650, 1900) if injured else rng.integers(2250, 3150))
            if pos == "GK":
                minutes = int(min(minutes, 3420) if not injured else minutes)
            n90 = minutes / 90
            apps = int(np.clip(round(minutes / rng.uniform(70, 86)), 8, 38))
            noise = lambda s=.10: rng.lognormal(0, s)
            if pos == "GK":
                save_pct = float(np.clip(b["pa"] * 0 + 68 + 9 * (dfn - 1) / .25 * .5 + rng.normal(0, 2.2), 60, 82))
                shots_faced = n90 * rng.uniform(3.2, 4.4)
                saves = int(round(shots_faced * save_pct / 100))
                cs = int(np.clip(round(apps * (.30 + .14 * (dfn - 1) + rng.normal(0, .05))), 2, apps))
                rows.append(dict(player=name, club=club, league=league, nation=nation, position=pos,
                                 season=season, age=int(age), appearances=apps, minutes=minutes,
                                 goals=0, assists=0, xg=0.0, xa=0.0,
                                 pass_acc=round(float(np.clip(b["pa"] * pas * c ** .3 + rng.normal(0, 1.5), 55, 92)), 1),
                                 key_passes=0, dribbles=0, tackles=0, interceptions=0,
                                 clean_sheets=cs, saves=saves, save_pct=round(save_pct, 1)))
                continue
            xg = b["xg"] * att * c * n90 * noise()
            xa = b["xa"] * cre * c * n90 * noise()
            goals = int(rng.poisson(xg * finishing))
            assists = int(rng.poisson(xa * rng.uniform(.9, 1.15)))
            kp = int(round(b["kp"] * cre * c * n90 * noise(.08)))
            dr = int(round(b["dr"] * dri * c * n90 * noise(.08)))
            tk = int(round(b["tk"] * dfn * n90 * noise(.08) * (1.05 - .05 * (c < .9))))
            ic = int(round(b["ic"] * dfn * n90 * noise(.1)))
            pa = float(np.clip(b["pa"] * (.6 + .4 * pas) * (1.0 if pas < 1.1 else 1.0) + rng.normal(0, 1.2), 62, 96))
            cs = 0
            if pos == "DF":
                cs = int(np.clip(round(apps * (.30 + .10 * (dfn - 1) + rng.normal(0, .06))), 1, apps))
            rows.append(dict(player=name, club=club, league=league, nation=nation, position=pos,
                             season=season, age=int(age), appearances=apps, minutes=minutes,
                             goals=goals, assists=assists, xg=round(xg, 1), xa=round(xa, 1),
                             pass_acc=round(pa, 1), key_passes=kp, dribbles=dr, tackles=tk,
                             interceptions=ic, clean_sheets=cs, saves=0, save_pct=0.0))
    df = pd.DataFrame(rows)
    out = Path(__file__).with_name("players.csv")
    df.to_csv(out, index=False)
    print(f"wrote {out} ({len(df)} rows, {df.player.nunique()} players)")


if __name__ == "__main__":
    main()
