"""Football Player Performance Analyzer - Streamlit app."""
import html

import pandas as pd
import streamlit as st

from src import charts
from src.data import load_data, season_sort_key
from src.scoring import (FULL_RELIABILITY_MINUTES, GENERAL_AXES, METRIC_LABELS, MIN_MINUTES,
                         POSITION_NAMES, WEIGHTS, grade, score_breakdown)

st.set_page_config(page_title="Football Performance Analyzer", page_icon="⚽", layout="wide")

CSS = """
<style>
@keyframes fadeUp {from {opacity:0; transform:translateY(10px)} to {opacity:1; transform:none}}
.block-container {padding-top: 2rem; max-width: 1280px;}
h1, h2, h3 {letter-spacing: -0.02em;}
.hero {animation: fadeUp .5s ease both; padding: 22px 26px; border-radius: 18px; margin-bottom: 18px;
  background: radial-gradient(1200px 300px at 0% 0%, rgba(0,224,138,.16), transparent 60%), #131A26;
  border: 1px solid #243044;}
.hero h1 {margin:0; font-size: 2rem;}
.hero p {margin:.3rem 0 0; color:#8A96AB;}
.card {height:100%; min-height:104px; animation: fadeUp .5s ease both; background:#131A26; border:1px solid #243044; border-radius:16px;
  padding:16px 18px; transition: transform .2s ease, border-color .2s ease;}
.card:hover {transform: translateY(-3px); border-color:#00E08A;}
.kpi-label {font-size:.72rem; text-transform:uppercase; letter-spacing:.09em; color:#8A96AB;}
.kpi-value {font-size:1.55rem; font-weight:700; line-height:1.2;}
.kpi-sub {font-size:.8rem; color:#8A96AB;}
.profile {animation: fadeUp .5s ease both; display:flex; gap:22px; align-items:center; flex-wrap:wrap;
  background: linear-gradient(135deg,#131A26,#0F1623); border:1px solid #243044; border-radius:20px; padding:22px 26px; margin-bottom:16px;}
.ring {width:112px; height:112px; border-radius:50%; display:grid; place-items:center; flex:none;}
.ring > div {width:88px; height:88px; border-radius:50%; background:#0B0F17; display:grid; place-items:center;
  font-size:1.9rem; font-weight:800;}
.badge {display:inline-block; padding:2px 10px; border-radius:999px; font-size:.75rem; font-weight:600;
  background:rgba(0,224,138,.14); color:#00E08A; margin-right:6px; border:1px solid rgba(0,224,138,.35);}
.badge.alt {background:rgba(77,163,255,.12); color:#4DA3FF; border-color:rgba(77,163,255,.35);}
.pname {font-size:1.8rem; font-weight:800; margin:0 0 4px;}
.muted {color:#8A96AB;}
.formula {background:#0F1623; border:1px solid #243044; border-left:4px solid #00E08A; border-radius:10px;
  padding:14px 18px; font-family: ui-monospace, Menlo, monospace; font-size:.92rem; line-height:1.7;}
.note {font-size:.8rem; color:#8A96AB;}
@media (max-width: 700px){ .hero h1{font-size:1.5rem} .pname{font-size:1.4rem} }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ---------- helpers ----------
def kpi(label, value, sub=""):
    return (f'<div class="card"><div class="kpi-label">{html.escape(label)}</div>'
            f'<div class="kpi-value">{value}</div><div class="kpi-sub">{html.escape(sub)}</div></div>')


def kpi_row(items):
    cols = st.columns(len(items))
    for c, it in zip(cols, items):
        c.markdown(kpi(*it), unsafe_allow_html=True)


def hero(title, sub):
    st.markdown(f'<div class="hero"><h1>{html.escape(title)}</h1><p>{html.escape(sub)}</p></div>',
                unsafe_allow_html=True)


def fmt_score(v):
    return "–" if pd.isna(v) else f"{v:.1f}"


def profile_card(r):
    s = r["score"]
    deg = 0 if pd.isna(s) else s * 3.6
    st.markdown(f"""
    <div class="profile">
      <div class="ring" style="background:conic-gradient(#00E08A {deg}deg,#243044 0)"><div>{fmt_score(s)}</div></div>
      <div>
        <div class="pname">{html.escape(r['player'])}</div>
        <span class="badge">{POSITION_NAMES[r['position']]}</span>
        <span class="badge alt">{html.escape(r['club'])}</span>
        <span class="badge alt">{html.escape(r['league'])}</span>
        <div class="muted" style="margin-top:8px">{html.escape(r['nation'])} · age {int(r['age'])} · {r['season']} ·
        <b style="color:#E8EDF5">{grade(s)}</b>{'' if pd.isna(r['rank_pos']) else f" · #{int(r['rank_pos'])} {POSITION_NAMES[r['position']].lower()}s this season"}</div>
      </div>
    </div>""", unsafe_allow_html=True)


def season_rows(df, player):
    return df[df["player"] == player].sort_values("season", key=lambda s: s.map(season_sort_key))


# ---------- data + sidebar ----------
df = load_data()
seasons = sorted(df["season"].unique(), key=season_sort_key, reverse=True)

st.sidebar.markdown("## ⚽ Performance Analyzer")
page = st.sidebar.radio("Navigate", ["Dashboard", "Player Profile", "Compare Players", "Position Analysis",
                                     "Season Trends", "Top Players", "Methodology"], label_visibility="collapsed")
season = st.sidebar.selectbox("Season", seasons)
st.sidebar.markdown("---")
leagues = st.sidebar.multiselect("League filter", sorted(df["league"].unique()),
                                 help="Filters tables and rankings. Scores are always computed against all players.")
st.sidebar.caption("⚠️ Bundled data is **simulated sample data** (see Methodology → Data).")
view = df[df["league"].isin(leagues)] if leagues else df
cur = view[view["season"] == season]
all_players = sorted(view["player"].unique())


# ---------- pages ----------
def page_dashboard():
    hero("Football Player Performance Analyzer",
         f"Season {season} · {cur['player'].nunique()} scored players · position-adjusted performance scores")
    scored = cur.dropna(subset=["score"])
    if scored.empty:
        st.info("No players match the current filters.")
        return
    best = scored.loc[scored["score"].idxmax()]
    gs, as_ = cur.loc[cur["goals"].idxmax()], cur.loc[cur["assists"].idxmax()]
    kpi_row([("Top rated", html.escape(best["player"]), f"{best['score']:.1f} · {best['position']}"),
             ("Top scorer", html.escape(gs["player"]), f"{int(gs['goals'])} goals"),
             ("Top assister", html.escape(as_["player"]), f"{int(as_['assists'])} assists"),
             ("Total goals", f"{int(cur['goals'].sum())}", f"{int(cur['assists'].sum())} assists")])
    st.write("")
    c1, c2 = st.columns([1.1, 1])
    with c1:
        top = scored.nlargest(10, "score")
        top = top.assign(label=top["player"] + " (" + top["position"] + ")")
        st.plotly_chart(charts.hbar(top, "score", "label", "Top 10 by performance score", ".1f"),
                        width="stretch")
    with c2:
        fw = cur[cur["position"] != "GK"]
        st.plotly_chart(charts.scatter(fw, "xg", "goals", list(fw.nlargest(4, "goals")["player"]),
                                       "Expected goals (xG)", "Goals"), width="stretch")
        st.caption("Above the diagonal of xG = goals means finishing better than chance quality predicts.")
    st.subheader("Explore all players")
    show = cur[["player", "position", "club", "league", "appearances", "minutes", "goals", "assists",
                "xg", "xa", "pass_acc", "score"]].sort_values("score", ascending=False)
    st.dataframe(show, hide_index=True, width="stretch", column_config={
        "score": st.column_config.ProgressColumn("Score", min_value=0, max_value=100, format="%.1f"),
        "pass_acc": st.column_config.NumberColumn("Pass %", format="%.1f")})


def page_profile():
    hero("Player Profile", "Search a player, then explore season stats, percentiles and score breakdown.")
    if not all_players:
        st.info("No players match the current filters.")
        return
    player = st.selectbox("Search player", all_players, index=None, placeholder="Type a name…")
    if not player:
        st.caption("Start typing to search — e.g. “Salah”, “Rodri”, “Alisson”.")
        return
    hist = season_rows(df, player)
    ps = st.selectbox("Season", list(hist["season"])[::-1], key="prof_season")
    r = hist[hist["season"] == ps].iloc[0]
    profile_card(r)
    gk = r["position"] == "GK"
    if gk:
        kpi_row([("Appearances", int(r["appearances"]), f"{int(r['minutes']):,} min"),
                 ("Clean sheets", int(r["clean_sheets"]), f"{r['cs_rate']:.0%} of apps"),
                 ("Saves", int(r["saves"]), f"{r['saves_p90']:.2f} per 90"),
                 ("Save %", f"{r['save_pct']:.1f}", "shots on target faced"),
                 ("Pass acc.", f"{r['pass_acc']:.1f}%", "")])
    else:
        kpi_row([("Appearances", int(r["appearances"]), f"{int(r['minutes']):,} min"),
                 ("Goals", int(r["goals"]), f"xG {r['xg']:.1f} ({r['g_minus_xg']:+.1f})"),
                 ("Assists", int(r["assists"]), f"xA {r['xa']:.1f}"),
                 ("Pass acc.", f"{r['pass_acc']:.1f}%", f"{int(r['key_passes'])} key passes"),
                 ("Def. actions", int(r["tackles"] + r["interceptions"]),
                  f"{int(r['tackles'])} tkl · {int(r['interceptions'])} int")])
    if pd.isna(r["score"]):
        st.warning(f"Fewer than {MIN_MINUTES} minutes played — this season is not scored.")
        return
    st.write("")
    a, b = st.columns(2)
    axes = list(WEIGHTS[r["position"]])
    with a:
        st.markdown("##### Percentile radar vs. same-position peers")
        st.plotly_chart(charts.radar(pd.DataFrame([r]).assign(label=f"{player} {ps}"), axes), width="stretch")
    with b:
        st.markdown("##### Score breakdown")
        st.plotly_chart(charts.waterfall(score_breakdown(r), r["score"]), width="stretch")
    st.markdown("##### Career by season")
    cols = ["season", "club", "age", "appearances", "minutes", "goals", "assists", "xg", "xa", "pass_acc",
            "tackles", "interceptions", "clean_sheets", "score"]
    st.dataframe(hist[cols].iloc[::-1], hide_index=True, width="stretch", column_config={
        "score": st.column_config.ProgressColumn("Score", min_value=0, max_value=100, format="%.1f")})


def page_compare():
    hero("Compare Players", "Pick 2–4 players for a side-by-side comparison in the selected season.")
    default = [p for p in ["Erling Haaland", "Harry Kane", "Mohamed Salah"] if p in all_players]
    picks = st.multiselect("Players", all_players, default=default, max_selections=4)
    if len(picks) < 2:
        st.info("Select at least two players.")
        return
    rows = cur[cur["player"].isin(picks)].copy()
    missing = set(picks) - set(rows["player"])
    if missing:
        st.warning(f"No {season} data for: {', '.join(sorted(missing))}")
    if len(rows) < 2:
        return
    rows["label"] = rows["player"]
    rows = rows.set_index("player").loc[[p for p in picks if p in set(rows["player"])]].reset_index()
    cols = st.columns(len(rows))
    for c, (_, r) in zip(cols, rows.iterrows()):
        c.markdown(kpi(r["player"], fmt_score(r["score"]),
                       f"{POSITION_NAMES[r['position']]} · {r['club']} · {grade(r['score'])}"),
                   unsafe_allow_html=True)
    st.write("")
    same = rows["position"].nunique() == 1
    axes = list(WEIGHTS[rows["position"].iloc[0]]) if same else GENERAL_AXES
    t1, t2, t3 = st.tabs(["Radar", "Bars", "Stat table"])
    with t1:
        st.plotly_chart(charts.radar(rows, axes), width="stretch")
        st.caption("Axes are percentile ranks vs. players in each player's own position"
                   + ("." if same else " — mixed positions, so a general axis set is used."))
    with t2:
        c1, c2 = st.columns(2)
        c1.plotly_chart(charts.grouped_bars(rows, {"goals": "Goals", "assists": "Assists", "xg": "xG", "xa": "xA"}),
                        width="stretch")
        c2.plotly_chart(charts.grouped_bars(rows, {"tackles_p90": "Tackles/90", "interceptions_p90": "Int/90",
                                                   "dribbles_p90": "Dribbles/90", "key_passes_p90": "Key passes/90"}),
                        width="stretch")
    with t3:
        spec = [("Performance score", "score"), ("Appearances", "appearances"), ("Minutes", "minutes"),
                ("Goals", "goals"), ("Assists", "assists"), ("xG", "xg"), ("xA", "xa"),
                ("Goals − xG", "g_minus_xg"), ("Pass accuracy %", "pass_acc"), ("Key passes", "key_passes"),
                ("Dribbles", "dribbles"), ("Tackles", "tackles"), ("Interceptions", "interceptions"),
                ("Clean sheets", "clean_sheets")]
        tbl = rows.set_index("player")[[c for _, c in spec]].T
        tbl.index = [n for n, _ in spec]
        tbl = tbl.astype(float)
        st.dataframe(tbl.style.highlight_max(axis=1, color="#0E5F43").format("{:.1f}"), width="stretch")
        st.caption("Green = best value in the row.")
    st.markdown("##### Score across seasons")
    st.plotly_chart(charts.trend(view[view["player"].isin(picks)].dropna(subset=["score"]), "score", ""),
                    width="stretch")


def page_position():
    hero("Position-Based Analysis", "How does a player rank against others in the same position?")
    c1, c2 = st.columns([1, 2])
    pos = c1.selectbox("Position", list(POSITION_NAMES), format_func=POSITION_NAMES.get)
    peers = cur[(cur["position"] == pos)].dropna(subset=["score"])
    if peers.empty:
        st.info("No players for this selection.")
        return
    focus = c2.multiselect("Highlight players", sorted(peers["player"]), default=list(peers.nlargest(1, "score")["player"]),
                           max_selections=4)
    a, b = st.columns(2)
    with a:
        top = peers.nlargest(10, "score")
        st.plotly_chart(charts.hbar(top, "score", "player", f"Top {POSITION_NAMES[pos].lower()}s · {season}", ".1f"),
                        width="stretch")
    with b:
        st.markdown("##### Score distribution (Matplotlib)")
        hl = {p: float(peers.loc[peers["player"] == p, "score"].iloc[0]) for p in focus}
        st.pyplot(charts.mpl_distribution(peers["score"], hl), width="stretch")
    metrics = list(WEIGHTS[pos])
    mx, my = st.columns(2)
    xm = mx.selectbox("X axis", metrics, format_func=METRIC_LABELS.get, index=0)
    ym = my.selectbox("Y axis", metrics, format_func=METRIC_LABELS.get, index=min(1, len(metrics) - 1))
    st.plotly_chart(charts.scatter(peers, xm, ym, focus, METRIC_LABELS[xm], METRIC_LABELS[ym]), width="stretch")
    st.markdown("##### Position leaderboard")
    st.dataframe(peers.sort_values("score", ascending=False)[["rank_pos", "player", "club", "minutes", "score"]
                                                             + metrics].rename(columns=METRIC_LABELS | {"rank_pos": "Rank"}),
                 hide_index=True, width="stretch")


def page_trends():
    hero("Season Analysis", "Track form, output and ratings across seasons.")
    default = [p for p in ["Kevin De Bruyne", "Martin Odegaard"] if p in all_players]
    picks = st.multiselect("Players", all_players, default=default, max_selections=5)
    if not picks:
        st.info("Select at least one player.")
        return
    d = view[view["player"].isin(picks)]
    opts = {"Performance score": "score", "Goals": "goals", "Assists": "assists", "xG": "xg", "xA": "xa",
            "Goals + assists": "g_plus_a", "Goals − xG": "g_minus_xg", "Pass accuracy %": "pass_acc",
            "Minutes": "minutes", "Tackles / 90": "tackles_p90", "Dribbles / 90": "dribbles_p90",
            "Key passes / 90": "key_passes_p90"}
    chosen = st.multiselect("Metrics", list(opts), default=["Performance score", "Goals + assists"])
    cols = st.columns(2)
    for i, name in enumerate(chosen):
        cols[i % 2].plotly_chart(charts.trend(d, opts[name], name), width="stretch")
    if len(picks) == 1:
        st.markdown("##### Season-over-season change")
        h = season_rows(d, picks[0]).set_index("season")[["score", "goals", "assists", "minutes"]]
        st.dataframe(h.diff().dropna().style.format("{:+.1f}"), width="stretch")


def page_top():
    hero("Top Players", f"Leaderboards for {season}" + (f" · {', '.join(leagues)}" if leagues else ""))
    pos = st.pills("Position", ["All"] + list(POSITION_NAMES), default="All",
                   format_func=lambda p: "All" if p == "All" else POSITION_NAMES[p])
    d = cur if pos in (None, "All") else cur[cur["position"] == pos]
    n = st.slider("Show top", 5, 20, 10)
    boards = {"Performance score": ("score", ".1f"), "Goals": ("goals", ".0f"), "Assists": ("assists", ".0f"),
              "xG": ("xg", ".1f"), "xA": ("xa", ".1f"), "Pass accuracy %": ("pass_acc", ".1f"),
              "Key passes / 90": ("key_passes_p90", ".2f"), "Dribbles / 90": ("dribbles_p90", ".2f"),
              "Tackles / 90": ("tackles_p90", ".2f"), "Interceptions / 90": ("interceptions_p90", ".2f"),
              "Clean sheets": ("clean_sheets", ".0f")}
    tabs = st.tabs(list(boards))
    for tab, (name, (col, f)) in zip(tabs, boards.items()):
        with tab:
            q = d[d["minutes"] >= MIN_MINUTES].dropna(subset=[col]).nlargest(n, col)
            if q.empty:
                st.info("No data.")
                continue
            q = q.assign(label=q["player"] + " · " + q["club"])
            st.plotly_chart(charts.hbar(q, col, "label", f"{name} — top {len(q)}", f), width="stretch")


def page_method():
    hero("Methodology", "Project objective, data, and the performance-score formula.")
    st.markdown("### 🎯 Project objective")
    st.markdown("""
Give analysts, fans and scouts a **single, transparent place to evaluate and compare football players**
using the contributions that actually win matches — scoring, creating, progressing the ball, defending and
shot-stopping — and to do it **fairly across positions, seasons and playing time**.

Concretely, the app answers: *Who is performing best this season? How does Player A compare with Player B?
Is a striker finishing above or below his chances (goals vs. xG)? How is a player trending year-on-year?
How does a defender rank among defenders rather than against attackers?*
""")
    st.markdown("### 📐 Performance score formula")
    st.markdown(f"""
<div class="formula">
pct<sub>m</sub> &nbsp;= percentile rank (0–100) of metric <i>m</i> among players of the <b>same position</b> in the <b>same season</b><br>
raw &nbsp;&nbsp;&nbsp;= Σ<sub>m</sub> w<sub>pos,m</sub> × pct<sub>m</sub> &nbsp;&nbsp;(Σ w = 1 for each position)<br>
r &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;= min(1, minutes / {FULL_RELIABILITY_MINUTES:,})<br>
<b>score = r × raw + (1 − r) × 50</b> &nbsp;&nbsp;(0–100; 50 = average)
</div>
""", unsafe_allow_html=True)
    st.markdown(f"""
- **Rate stats** (goals, xG, assists, xA, key passes, dribbles, tackles, interceptions, saves) are converted to **per-90** so
  playing time doesn't inflate them; clean sheets use clean sheets ÷ appearances.
- **Percentiles, not raw values**, put metrics on one 0–100 scale and make the score robust to outliers.
- **Position-specific weights** (below) reflect each role's job. A seasons with under **{MIN_MINUTES} minutes** is not scored.
- **Minutes reliability `r`** shrinks small samples towards 50, so a 700-minute hot streak can't outrank a full season.
- **Grades:** ≥85 World Class · ≥72 Elite · ≥58 Strong · ≥45 Solid · otherwise Developing.
""")
    w = pd.DataFrame(WEIGHTS).fillna(0).rename(index=METRIC_LABELS)
    st.markdown("**Weights by position**")
    st.dataframe(w.style.format("{:.0%}", na_rep="–").background_gradient(cmap="Greens", vmin=0, vmax=.4),
                 width="stretch")
    st.markdown("### 🗂 Data")
    st.warning("The bundled `data/players.csv` is **simulated** (seeded random numbers around realistic position "
               "baselines). Player names are labels only — the statistics are **not** real match data. "
               "Swap in real data (e.g. FBref / Understat exports) with the same columns; see the README.")
    st.markdown("**Limitations:** percentiles depend on the peer group's size (only ~50 players here, so a "
                "position has just 8–16 peers); the score ignores team context and opposition strength; weights are "
                "judgement-based, not fitted to match outcomes.")


{"Dashboard": page_dashboard, "Player Profile": page_profile, "Compare Players": page_compare,
 "Position Analysis": page_position, "Season Trends": page_trends, "Top Players": page_top,
 "Methodology": page_method}[page]()
