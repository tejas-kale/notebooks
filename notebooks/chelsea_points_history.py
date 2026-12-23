import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import io
    import urllib.request

    import marimo as mo
    import matplotlib.pyplot as plt
    import matplotlib.ticker as mticker
    import pandas as pd

    return io, mo, mticker, pd, plt, urllib


@app.cell(hide_code=True)
def _(io, pd, urllib):
    SEASONS = [
        ("2020-21", "2021"),
        ("2021-22", "2122"),
        ("2022-23", "2223"),
        ("2023-24", "2324"),
        ("2024-25", "2425"),
        ("2025-26", "2526"),
        ("2026-27", "2627"),
    ]


    def fetch_chelsea_season(season_label: str, code: str) -> pd.DataFrame:
        url = f"https://www.football-data.co.uk/mmz4281/{code}/E0.csv"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = pd.read_csv(io.BytesIO(resp.read()))

        mask = (raw["HomeTeam"] == "Chelsea") | (raw["AwayTeam"] == "Chelsea")
        df = raw.loc[mask, ["Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG", "FTR"]].copy()
        df["date"] = pd.to_datetime(df["Date"], dayfirst=True)
        df = df.sort_values("date").reset_index(drop=True)

        is_home = df["HomeTeam"] == "Chelsea"
        df["season"] = season_label
        df["matchday"] = df.index + 1
        df["venue"] = is_home.map({True: "H", False: "A"})
        df["opponent"] = df["AwayTeam"].where(is_home, df["HomeTeam"])
        df["goals_for"] = df["FTHG"].where(is_home, df["FTAG"]).astype(int)
        df["goals_against"] = df["FTAG"].where(is_home, df["FTHG"]).astype(int)

        df["points"] = 0
        df.loc[df["goals_for"] > df["goals_against"], "points"] = 3
        df.loc[df["goals_for"] == df["goals_against"], "points"] = 1
        df["result"] = df["points"].map({3: "W", 1: "D", 0: "L"})
        df["cum_points"] = df["points"].cumsum()

        return df[
            [
                "season",
                "matchday",
                "date",
                "venue",
                "opponent",
                "goals_for",
                "goals_against",
                "result",
                "points",
                "cum_points",
            ]
        ]


    chelsea_df = pd.concat(
        [fetch_chelsea_season(label, code) for label, code in SEASONS],
        ignore_index=True,
    )
    return SEASONS, chelsea_df


@app.cell(hide_code=True)
def _(chelsea_df, mo, pd):
    from itertools import groupby

    # Chronological Chelsea FC managerial spells (start date, short label, full name)
    MANAGER_SPELLS = [
        ("2019-07-04", "Lampard", "Frank Lampard"),
        ("2021-01-26", "Tuchel", "Thomas Tuchel"),
        ("2022-09-08", "Potter", "Graham Potter"),
        ("2023-04-06", "Lampard (int.)", "Frank Lampard (interim)"),
        ("2023-07-01", "Pochettino", "Mauricio Pochettino"),
        ("2024-07-01", "Maresca", "Enzo Maresca"),
        ("2026-01-08", "Rosenior", "Liam Rosenior"),
        ("2026-07-01", "Xabi Alonso", "Xabi Alonso"),
    ]

    spells_df = pd.DataFrame(
        MANAGER_SPELLS, columns=["spell_start", "manager_short", "manager"]
    )
    spells_df["spell_start"] = pd.to_datetime(spells_df["spell_start"])
    spells_df = spells_df.sort_values("spell_start").reset_index(drop=True)

    matches_df = pd.merge_asof(
        chelsea_df.sort_values("date"),
        spells_df,
        left_on="date",
        right_on="spell_start",
        direction="backward",
    ).sort_values(["season", "matchday"]).reset_index(drop=True)

    # Detect in-season managerial changes (first matchday under a new spell)
    matches_df["prev_spell"] = matches_df.groupby("season")["spell_start"].shift(1)
    manager_changes_df = matches_df.loc[
        matches_df["prev_spell"].notna()
        & (matches_df["spell_start"] != matches_df["prev_spell"]),
        ["season", "matchday", "date", "manager_short", "manager", "cum_points"],
    ].reset_index(drop=True)

    season_summary = (
        matches_df.groupby("season", sort=False)
        .agg(
            matches=("matchday", "max"),
            points=("cum_points", "max"),
            wins=("result", lambda s: int((s == "W").sum())),
            draws=("result", lambda s: int((s == "D").sum())),
            losses=("result", lambda s: int((s == "L").sum())),
            managers=("manager_short", lambda s: " -> ".join(k for k, _ in groupby(s))),
        )
        .reset_index()
    )
    season_summary["pts_per_game"] = (
        season_summary["points"] / season_summary["matches"]
    ).round(2)

    mo.vstack(
        [
            mo.md(
                f"## Chelsea FC Premier League results (2020-21 to 2026-27)\n\n"
                f"*Last updated: {pd.Timestamp.now(tz='UTC').strftime('%d %b %Y, %H:%M UTC')}*"
            ),
            mo.ui.table(season_summary, selection=None),
        ]
    )
    return manager_changes_df, matches_df, season_summary


@app.cell(hide_code=True)
def _(SEASONS, manager_changes_df, matches_df, mticker, pd, plt):
    def plot_season_facets(df: pd.DataFrame, changes: pd.DataFrame):
        season_order = [label for label, _ in SEASONS]
        current_season = season_order[-1]
        current_sub = df[df["season"] == current_season]
        current_md = int(current_sub["matchday"].max())
        current_pts = int(current_sub["cum_points"].max())
        y_max = max(85, int(df["cum_points"].max()) + 10)

        fig, axes = plt.subplots(
            2, 4, figsize=(15.5, 7.8), sharex=True, sharey=True, constrained_layout=True
        )
        axes_flat = axes.flatten()

        for idx, season in enumerate(season_order):
            ax = axes_flat[idx]
            sub = df[df["season"] == season]
            sub_changes = changes[changes["season"] == season].reset_index(drop=True)

            # Subtle 2 pts/game pace reference line
            ax.plot(
                [1, 38],
                [2, 76],
                color="#cccccc",
                linestyle=":",
                linewidth=1.0,
                zorder=1,
            )

            # Cumulative points line
            ax.plot(
                sub["matchday"],
                sub["cum_points"],
                color="#034694",
                linewidth=2.2,
                zorder=3,
            )
            last_row = sub.iloc[-1]
            ax.scatter(
                [last_row["matchday"]],
                [last_row["cum_points"]],
                color="#034694",
                s=28,
                zorder=4,
            )
            if season != current_season:
                ax.annotate(
                    f"{int(last_row['cum_points'])}",
                    xy=(last_row["matchday"], last_row["cum_points"]),
                    xytext=(4, 0),
                    textcoords="offset points",
                    va="center",
                    fontsize=8.5,
                    fontweight="bold",
                    color="#034694",
                )

            # Mark points at the current matchday for every season
            md_rows = sub[sub["matchday"] == current_md]
            if not md_rows.empty:
                pts_at_md = int(md_rows.iloc[0]["cum_points"])
                ax.vlines(
                    current_md,
                    0,
                    pts_at_md,
                    color="#d97706",
                    linestyle=":",
                    linewidth=1.2,
                    alpha=0.85,
                    zorder=2,
                )
                ax.scatter(
                    [current_md],
                    [pts_at_md],
                    color="#d97706",
                    edgecolor="white",
                    linewidth=1.0,
                    s=46,
                    zorder=6,
                )
                if season == current_season:
                    label_txt = f"{pts_at_md} pts"
                    xy_off = (6, 0)
                    va_align = "center"
                else:
                    diff = pts_at_md - current_pts
                    diff_str = f"+{diff}" if diff > 0 else f"{diff}"
                    label_txt = f"{pts_at_md} pts ({diff_str})"
                    xy_off = (5, -13)
                    va_align = "top"
                ax.annotate(
                    label_txt,
                    xy=(current_md, pts_at_md),
                    xytext=xy_off,
                    textcoords="offset points",
                    ha="left",
                    va=va_align,
                    fontsize=7.8,
                    fontweight="bold",
                    color="#b45309",
                    bbox=dict(
                        boxstyle="round,pad=0.16",
                        facecolor="white",
                        edgecolor="none",
                        alpha=0.88,
                    ),
                    zorder=6,
                )

            # Starting manager label in top-left corner
            start_mgr = sub.iloc[0]["manager_short"]
            ax.text(
                0.03,
                0.95,
                f"Start: {start_mgr}",
                transform=ax.transAxes,
                fontsize=8,
                color="#444444",
                va="top",
            )

            # Mark in-season managerial changes without crossing neighbouring lines
            mds = [int(m) for m in sub_changes["matchday"]]
            for c_idx, crow in sub_changes.iterrows():
                md = mds[c_idx]
                ax.axvline(
                    md,
                    color="#c0392b",
                    linestyle="--",
                    linewidth=1.2,
                    alpha=0.85,
                    zorder=2,
                )
                has_close_right = (c_idx + 1 < len(mds)) and (mds[c_idx + 1] - md <= 4)
                has_close_left = (c_idx > 0) and (md - mds[c_idx - 1] <= 4)

                if has_close_right or (md >= 31 and not has_close_left):
                    ha, x_offset = "right", -0.7
                elif has_close_left:
                    ha, x_offset = "left", 0.7
                elif md >= 28:
                    ha, x_offset = "right", -0.7
                else:
                    ha, x_offset = "left", 0.7

                if has_close_left:
                    y_frac = 0.67
                elif c_idx == 2:
                    y_frac = 0.84
                else:
                    y_frac = 0.82

                ax.text(
                    md + x_offset,
                    y_max * y_frac,
                    f"MD {md}:\n{crow['manager_short']}" if (md >= 29 and ha == "left") else f"MD {md}: {crow['manager_short']}",
                    fontsize=7.3,
                    color="#a93226",
                    ha=ha,
                    va="top",
                    bbox=dict(
                        boxstyle="round,pad=0.18",
                        facecolor="white",
                        edgecolor="none",
                        alpha=0.88,
                    ),
                    zorder=5,
                )

            status = f"{int(last_row['matchday'])} games" if last_row["matchday"] < 38 else f"{int(last_row['cum_points'])} pts"
            ax.set_title(f"{season} ({status})", fontsize=10.5, fontweight="bold", pad=6)
            ax.set_xlim(0.5, 41.5)
            ax.set_ylim(0, y_max)
            ax.xaxis.set_major_locator(mticker.MultipleLocator(10))
            ax.yaxis.set_major_locator(mticker.MultipleLocator(20))
            ax.grid(True, linestyle="-", alpha=0.2)
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)

        # Use the 8th panel for legend and notes
        legend_ax = axes_flat[7]
        legend_ax.axis("off")
        legend_handles = [
            plt.Line2D([0], [0], color="#034694", lw=2.2, label="Chelsea cumulative points"),
            plt.Line2D(
                [0],
                [0],
                color="#d97706",
                lw=1.2,
                ls=":",
                marker="o",
                markersize=6,
                markeredgecolor="white",
                label=f"Points at MD {current_md} (vs {current_pts} now)",
            ),
            plt.Line2D([0], [0], color="#c0392b", lw=1.2, ls="--", label="Manager change (first PL match)"),
            plt.Line2D([0], [0], color="#cccccc", lw=1.0, ls=":", label="2.0 pts/game reference pace"),
        ]
        legend_ax.legend(
            handles=legend_handles,
            loc="center left",
            frameon=False,
            fontsize=9,
        )
        legend_ax.text(
            0.04,
            0.16,
            "Data: football-data.co.uk\n2026-27 season in progress",
            transform=legend_ax.transAxes,
            fontsize=8.5,
            color="#666666",
            va="bottom",
        )

        fig.suptitle(
            f"Chelsea FC cumulative Premier League points by season (MD {current_md} comparison & manager changes)",
            fontsize=13,
            fontweight="bold",
        )
        fig.supxlabel("Matchday", fontsize=10.5)
        fig.supylabel("Cumulative points", fontsize=10.5)
        return fig


    facet_fig = plot_season_facets(matches_df, manager_changes_df)
    facet_fig


@app.cell(hide_code=True)
def _(SEASONS, matches_df, mticker, pd, plt, season_summary):
    def plot_seasons_overlay(df: pd.DataFrame, summary: pd.DataFrame):
        season_order = [label for label, _ in SEASONS]
        current_season = season_order[-1]
        managers_by_season = dict(zip(summary["season"], summary["managers"]))

        palette = {
            "2020-21": "#5c6fa8",
            "2021-22": "#2ca02c",
            "2022-23": "#d62728",
            "2023-24": "#e67e22",
            "2024-25": "#8e44ad",
            "2025-26": "#16a085",
            "2026-27": "#034694",
        }

        fig, ax = plt.subplots(figsize=(12.2, 6.8), constrained_layout=True)

        # Subtle 2 pts/game pace reference, labelled inline
        ax.plot(
            [1, 38],
            [2, 76],
            color="#cccccc",
            linestyle=":",
            linewidth=1.1,
            zorder=1,
        )
        ax.text(
            37.6,
            77.5,
            "2.0 pts/game pace",
            fontsize=8,
            color="#888888",
            ha="right",
            va="bottom",
        )

        for season in season_order:
            sub = df[df["season"] == season]
            is_current = season == current_season
            color = palette[season]
            ax.plot(
                sub["matchday"],
                sub["cum_points"],
                color=color,
                linewidth=3.0 if is_current else 1.9,
                alpha=1.0 if is_current else 0.85,
                marker="o" if is_current else None,
                markersize=4 if is_current else 0,
                zorder=5 if is_current else 3,
            )

        # Inline annotations placed directly near each season line inside the chart
        annotations = {
            "2021-22": (23, 18.5, 54, "center", False),
            "2024-25": (17, 11.5, 42, "center", False),
            "2020-21": (32, 26.0, 67, "center", False),
            "2023-24": (13, 11.5, 6.5, "center", False),
            "2026-27": (16, 18.5, 14.5, "left", False),
            "2025-26": (36, 37.8, 35.5, "right", False),
            "2022-23": (29, 29.0, 24.5, "center", False),
        }

        for season, (anchor_md, tx, ty, ha, wrap_mgr) in annotations.items():
            sub = df[df["season"] == season]
            pts_final = int(sub["cum_points"].iloc[-1])
            anchor_y = float(sub.loc[sub["matchday"] == anchor_md, "cum_points"].iloc[0])
            mgrs = managers_by_season[season].replace(" (int.)", "")
            color = palette[season]
            is_current = season == current_season

            if wrap_mgr and mgrs.count("->") >= 2:
                parts = mgrs.split(" -> ")
                mgr_line = " -> ".join(parts[:2]) + " ->\n" + " -> ".join(parts[2:])
                label = f"{season}: {pts_final} pts\n{mgr_line}"
            else:
                label = f"{season}: {pts_final} pts\n{mgrs}"

            ax.scatter(
                [anchor_md],
                [anchor_y],
                color=color,
                edgecolor="white",
                linewidth=0.9,
                s=36 if is_current else 28,
                zorder=6,
            )
            ax.annotate(
                label,
                xy=(anchor_md, anchor_y),
                xytext=(tx, ty),
                ha=ha,
                va="center",
                fontsize=8.6 if is_current else 8.2,
                fontweight="bold" if is_current else "normal",
                color=color,
                bbox=dict(
                    boxstyle="round,pad=0.25",
                    facecolor="white",
                    edgecolor=color,
                    linewidth=0.9 if is_current else 0.6,
                    alpha=0.94,
                ),
                arrowprops=dict(
                    arrowstyle="-",
                    color=color,
                    linewidth=1.0,
                    alpha=0.75,
                    shrinkA=2,
                    shrinkB=3,
                ),
                zorder=7,
            )

        ax.set_title(
            "Chelsea FC cumulative Premier League points: last 7 seasons overlayed",
            fontsize=13,
            fontweight="bold",
            pad=10,
            loc="left",
        )
        ax.set_xlabel("Matchday", fontsize=10.5)
        ax.set_ylabel("Cumulative points", fontsize=10.5)
        ax.set_xlim(1, 38.8)
        ax.set_ylim(0, max(84, int(df["cum_points"].max()) + 8))
        ax.xaxis.set_major_locator(mticker.MultipleLocator(5))
        ax.yaxis.set_major_locator(mticker.MultipleLocator(10))
        ax.grid(True, linestyle="-", alpha=0.22)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        return fig


    overlay_fig = plot_seasons_overlay(matches_df, season_summary)
    overlay_fig


if __name__ == "__main__":
    app.run()
