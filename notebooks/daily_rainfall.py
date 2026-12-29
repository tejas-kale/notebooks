import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import contextlib
    import datetime
    import io
    import json
    import time
    import urllib.error
    import urllib.parse
    import urllib.request
    import warnings
    import zipfile
    from pathlib import Path

    import duckdb
    import marimo as mo
    import matplotlib.patches as mpatches
    import matplotlib.pyplot as plt
    import matplotlib.ticker as mticker
    import numpy as np
    import pandas as pd
    import seaborn as sns

    return (
        Path,
        contextlib,
        datetime,
        duckdb,
        io,
        json,
        mo,
        mpatches,
        mticker,
        np,
        pd,
        plt,
        sns,
        time,
        urllib,
        warnings,
        zipfile,
    )


@app.cell(hide_code=True)
def _(Path, datetime):
    ROOT_DIR = Path(__file__).resolve().parent.parent
    DATA_DIR = ROOT_DIR / "data"
    DB_PATH = DATA_DIR / "rainfall.duckdb"

    START_DATE = "1980-01-01"
    END_DATE = (datetime.date.today() - datetime.timedelta(days=5)).isoformat()

    CITIES = [
        {
            "city": "Thane",
            "country": "India",
            "latitude": 19.2183,
            "longitude": 72.9781,
            "area_km2": 147.0,
            "wup_name": None,
            "noaa_station_id": "IN012070800",
            "noaa_station_name": "BOMBAY/SANTACRUZ",
            "noaa_distance_km": 17.5,
        },
        {
            "city": "Pune",
            "country": "India",
            "latitude": 18.5204,
            "longitude": 73.8567,
            "area_km2": 700.0,
            "wup_name": "Pune (Poona)",
            "noaa_station_id": "IN012190100",
            "noaa_station_name": "POONA",
            "noaa_distance_km": 1.6,
        },
        {
            "city": "Kolhapur",
            "country": "India",
            "latitude": 16.7050,
            "longitude": 74.2433,
            "area_km2": 85.0,
            "wup_name": "Kolhapur",
            "noaa_station_id": "IN012131800",
            "noaa_station_name": "KOLHAPUR",
            "noaa_distance_km": 1.2,
        },
        {
            "city": "Berlin",
            "country": "Germany",
            "latitude": 52.5200,
            "longitude": 13.4050,
            "area_km2": 891.8,
            "wup_name": "Berlin",
            "noaa_station_id": "GME00111445",
            "noaa_station_name": "BERLIN-TEMPELHOF",
            "noaa_distance_km": 5.7,
        },
        {
            "city": "London",
            "country": "United Kingdom",
            "latitude": 51.5074,
            "longitude": -0.1278,
            "area_km2": 1572.0,
            "wup_name": "London",
            "noaa_station_id": "UKE00107650",
            "noaa_station_name": "HEATHROW",
            "noaa_distance_km": 23.3,
        },
    ]

    CITY_COLORS_ECONOMIST = {
        "Thane": "#006BA2",
        "Pune": "#DB444B",
        "Kolhapur": "#379A8B",
        "Berlin": "#9A607F",
        "London": "#EBB434",
    }

    CITY_COLORS_XKCD = {
        "Thane": "#1f77b4",
        "Pune": "#e6550d",
        "Kolhapur": "#31a354",
        "Berlin": "#756bb1",
        "London": "#d62728",
    }
    return (
        CITIES,
        CITY_COLORS_ECONOMIST,
        CITY_COLORS_XKCD,
        DATA_DIR,
        DB_PATH,
        END_DATE,
        START_DATE,
    )


@app.cell(hide_code=True)
def _(
    CITY_COLORS_ECONOMIST,
    CITY_COLORS_XKCD,
    contextlib,
    mpatches,
    plt,
    sns,
    warnings,
):
    @contextlib.contextmanager
    def chart_theme(theme_name: str):
        if theme_name == "XKCD":
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore", message=".*findfont.*")
                with plt.xkcd(scale=0.75, length=100, randomness=2):
                    rc = {
                        "figure.facecolor": "#FFFFFF",
                        "axes.facecolor": "#FFFFFF",
                        "axes.edgecolor": "#222222",
                        "axes.linewidth": 1.2,
                        "axes.grid": True,
                        "axes.grid.axis": "y",
                        "grid.color": "#DDDDDD",
                        "grid.linestyle": "--",
                        "grid.alpha": 0.7,
                        "font.family": ["Humor Sans", "Comic Sans MS", "Chalkboard SE", "DejaVu Sans"],
                        "text.color": "#222222",
                        "axes.labelcolor": "#222222",
                        "xtick.color": "#222222",
                        "ytick.color": "#222222",
                    }
                    with sns.axes_style("white", rc=rc):
                        yield CITY_COLORS_XKCD
        else:
            rc = {
                "figure.facecolor": "#D5E4EB",
                "axes.facecolor": "#D5E4EB",
                "axes.edgecolor": "#333333",
                "axes.linewidth": 1.0,
                "axes.grid": True,
                "axes.grid.axis": "y",
                "grid.color": "#FFFFFF",
                "grid.linewidth": 1.1,
                "grid.linestyle": "-",
                "grid.alpha": 0.9,
                "font.family": "sans-serif",
                "text.color": "#1A1A1A",
                "axes.labelcolor": "#333333",
                "xtick.color": "#333333",
                "ytick.color": "#333333",
                "legend.facecolor": "#D5E4EB",
                "legend.edgecolor": "none",
            }
            with sns.axes_style("whitegrid", rc=rc):
                yield CITY_COLORS_ECONOMIST


    def add_economist_header(fig, title: str, subtitle: str, theme_name: str) -> float:
        fig_h = max(fig.get_figheight(), 3.0)
        if theme_name == "Economist":
            bar_h = min(0.09 / fig_h, 0.025)
            bar_y = 1.0 - (0.14 / fig_h)
            title_y = bar_y - (0.28 / fig_h)
            sub_y = title_y - (0.22 / fig_h)
            fig.add_artist(
                mpatches.Rectangle(
                    (0.02, bar_y),
                    0.06,
                    bar_h,
                    transform=fig.transFigure,
                    facecolor="#E3120B",
                    edgecolor="none",
                    clip_on=False,
                )
            )
            fig.text(0.02, title_y, title, fontsize=13.5, fontweight="bold", color="#1A1A1A")
            fig.text(0.02, sub_y, subtitle, fontsize=9.5, color="#4A5568")
            return max(0.75, sub_y - (0.14 / fig_h))
        title_y = 1.0 - (0.28 / fig_h)
        sub_y = title_y - (0.24 / fig_h)
        fig.text(0.02, title_y, title, fontsize=13.5, fontweight="bold", color="#222222")
        fig.text(0.02, sub_y, subtitle, fontsize=9.5, color="#555555")
        return max(0.75, sub_y - (0.14 / fig_h))

    return add_economist_header, chart_theme


@app.cell(hide_code=True)
def _(DATA_DIR, datetime, duckdb, io, json, pd, time, urllib, warnings, zipfile):
    def init_db(con: duckdb.DuckDBPyConnection) -> None:
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS locations (
                city VARCHAR PRIMARY KEY,
                country VARCHAR NOT NULL,
                latitude DOUBLE NOT NULL,
                longitude DOUBLE NOT NULL,
                area_km2 DOUBLE,
                noaa_station_id VARCHAR NOT NULL,
                noaa_station_name VARCHAR NOT NULL,
                noaa_distance_km DOUBLE NOT NULL
            )
            """
        )
        con.execute("ALTER TABLE locations ADD COLUMN IF NOT EXISTS area_km2 DOUBLE")
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS daily_rainfall (
                city VARCHAR NOT NULL,
                source VARCHAR NOT NULL,
                date DATE NOT NULL,
                precipitation_mm DOUBLE,
                rain_mm DOUBLE,
                station_id VARCHAR,
                fetched_at TIMESTAMP NOT NULL,
                PRIMARY KEY (city, source, date)
            )
            """
        )
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS annual_population (
                city VARCHAR NOT NULL,
                year INTEGER NOT NULL,
                population BIGINT NOT NULL,
                source VARCHAR NOT NULL,
                fetched_at TIMESTAMP NOT NULL,
                PRIMARY KEY (city, year)
            )
            """
        )


    OPEN_METEO_MODEL = "era5_seamless"


    def fetch_open_meteo(
        city: str,
        latitude: float,
        longitude: float,
        start_date: str,
        end_date: str,
        model: str = OPEN_METEO_MODEL,
    ) -> pd.DataFrame:
        params = urllib.parse.urlencode(
            {
                "latitude": latitude,
                "longitude": longitude,
                "start_date": start_date,
                "end_date": end_date,
                "daily": "precipitation_sum,rain_sum",
                "models": model,
                "timezone": "UTC",
            }
        )
        url = f"https://archive-api.open-meteo.com/v1/archive?{params}"
        req = urllib.request.Request(url, headers={"User-Agent": "notebooks-rainfall/1.0"})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=60) as resp:
                    payload = json.loads(resp.read().decode("utf-8"))
                break
            except urllib.error.HTTPError as exc:
                if exc.code != 429 or attempt == 3:
                    raise
                retry_after = exc.headers.get("Retry-After") if exc.headers else None
                wait_s = int(retry_after) if (retry_after and retry_after.isdigit()) else 20 * (attempt + 1)
                time.sleep(wait_s)

        daily = payload["daily"]
        now = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
        df = pd.DataFrame(
            {
                "city": city,
                "source": "open_meteo",
                "date": pd.to_datetime(daily["time"]).date,
                "precipitation_mm": pd.to_numeric(daily["precipitation_sum"], errors="coerce"),
                "rain_mm": pd.to_numeric(daily["rain_sum"], errors="coerce"),
                "station_id": model,
                "fetched_at": now,
            }
        )
        cleaned = df.dropna(subset=["precipitation_mm"])
        if len(df) > 0 and (len(cleaned) / len(df)) < 0.95:
            raise ValueError(
                f"Open-Meteo model '{model}' returned only {len(cleaned)}/{len(df)} non-null days for {city}"
            )
        return cleaned


    def fetch_noaa_ghcnd(
        city: str,
        station_id: str,
        start_date: str,
        end_date: str,
    ) -> pd.DataFrame:
        url = (
            "https://www.ncei.noaa.gov/data/"
            f"global-historical-climatology-network-daily/access/{station_id}.csv"
        )
        req = urllib.request.Request(url, headers={"User-Agent": "notebooks-rainfall/1.0"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = pd.read_csv(io.BytesIO(resp.read()), low_memory=False)

        if "PRCP" not in raw.columns:
            return pd.DataFrame(
                columns=[
                    "city",
                    "source",
                    "date",
                    "precipitation_mm",
                    "rain_mm",
                    "station_id",
                    "fetched_at",
                ]
            )

        dates = pd.to_datetime(raw["DATE"], errors="coerce")
        mask = (dates >= pd.Timestamp(start_date)) & (dates <= pd.Timestamp(end_date))
        sub = raw.loc[mask].copy()
        sub["parsed_date"] = dates.loc[mask].dt.date

        if "PRCP_ATTRIBUTES" in sub.columns:
            qflag = sub["PRCP_ATTRIBUTES"].fillna("").astype(str).str.split(",").str[1].fillna("")
            sub = sub.loc[qflag.str.strip() == ""]

        prcp_mm = pd.to_numeric(sub["PRCP"], errors="coerce") / 10.0
        now = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
        df = pd.DataFrame(
            {
                "city": city,
                "source": "noaa_ghcnd",
                "date": sub["parsed_date"],
                "precipitation_mm": prcp_mm,
                "rain_mm": None,
                "station_id": station_id,
                "fetched_at": now,
            }
        )
        return df.dropna(subset=["precipitation_mm"])


    def fetch_annual_population(
        cities: list[dict],
        start_year: int,
        end_year: int,
    ) -> pd.DataFrame:
        url = "https://population.un.org/wup/assets/Download/Archive/WUP2018-Excel-files.zip"
        req = urllib.request.Request(url, headers={"User-Agent": "notebooks-rainfall/1.0"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            archive_bytes = resp.read()

        with zipfile.ZipFile(io.BytesIO(archive_bytes)) as zf:
            with zf.open("WUP2018-F22-Cities_Over_300K_Annual.xls") as f:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    wup = pd.read_excel(io.BytesIO(f.read()), sheet_name="Data", skiprows=16, engine="xlrd")

        now = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
        rows: list[dict] = []
        years = list(range(start_year, end_year + 1))

        for item in cities:
            city = item["city"]
            wup_name = item.get("wup_name")
            if wup_name:
                match = wup[
                    (wup["Country or area"] == item["country"])
                    & (wup["Urban Agglomeration"] == wup_name)
                ]
                if not match.empty:
                    rec = match.iloc[0]
                    for yr in years:
                        if yr in rec.index and pd.notna(rec[yr]):
                            rows.append(
                                {
                                    "city": city,
                                    "year": yr,
                                    "population": int(round(float(rec[yr]) * 1000.0)),
                                    "source": "un_wup_2018",
                                    "fetched_at": now,
                                }
                            )
            elif city == "Thane":
                # UN WUP folds Thane into Mumbai; use Census of India 2001 (1,262,551) & 2011 (1,841,488)
                # with compound interpolation for 2001-2011 and 2.6%/yr post-2011 projection.
                pop_2001 = 1_262_551.0
                pop_2011 = 1_841_488.0
                cagr_01_11 = (pop_2011 / pop_2001) ** (1.0 / 10.0) - 1.0
                post_2011_rate = 0.026
                for yr in years:
                    if yr <= 2011:
                        pop_est = pop_2001 * ((1.0 + cagr_01_11) ** (yr - 2001))
                    else:
                        pop_est = pop_2011 * ((1.0 + post_2011_rate) ** (yr - 2011))
                    rows.append(
                        {
                            "city": city,
                            "year": yr,
                            "population": int(round(pop_est)),
                            "source": "india_census_2001_2011_proj",
                            "fetched_at": now,
                        }
                    )

        return pd.DataFrame(rows)


    def sync_rainfall_db(
        db_path,
        cities: list[dict],
        start_date: str,
        end_date: str,
        force: bool = False,
    ) -> list[str]:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        logs: list[str] = []
        with duckdb.connect(str(db_path)) as con:
            init_db(con)
            loc_cols = [
                "city",
                "country",
                "latitude",
                "longitude",
                "area_km2",
                "noaa_station_id",
                "noaa_station_name",
                "noaa_distance_km",
            ]
            loc_df = pd.DataFrame(cities)[loc_cols]
            con.register("loc_df", loc_df)
            con.execute(
                """
                INSERT OR REPLACE INTO locations
                    (city, country, latitude, longitude, area_km2, noaa_station_id, noaa_station_name, noaa_distance_km)
                SELECT
                    city, country, latitude, longitude, area_km2, noaa_station_id, noaa_station_name, noaa_distance_km
                FROM loc_df
                """
            )

            existing_counts = dict(
                con.execute(
                    "SELECT city || '|' || source, COUNT(*) FROM daily_rainfall GROUP BY 1"
                ).fetchall()
            )
            stale_om_cities = {
                row[0]
                for row in con.execute(
                    """
                    SELECT city
                    FROM daily_rainfall
                    WHERE source = 'open_meteo'
                    GROUP BY city
                    HAVING MIN(date) > CAST(? AS DATE)
                       OR COUNT(*) FILTER (WHERE station_id IS NULL OR station_id != ?) > 0
                    """,
                    [start_date, OPEN_METEO_MODEL],
                ).fetchall()
            }

            for item in cities:
                city = item["city"]

                om_key = f"{city}|open_meteo"
                if force or existing_counts.get(om_key, 0) == 0 or city in stale_om_cities:
                    om_df = fetch_open_meteo(
                        city,
                        item["latitude"],
                        item["longitude"],
                        start_date,
                        end_date,
                        model=OPEN_METEO_MODEL,
                    )
                    con.execute(
                        "DELETE FROM daily_rainfall WHERE city = ? AND source = 'open_meteo'",
                        [city],
                    )
                    con.register("om_df", om_df)
                    con.execute("INSERT OR REPLACE INTO daily_rainfall SELECT * FROM om_df")
                    logs.append(f"{city} (open_meteo / {OPEN_METEO_MODEL}): saved {len(om_df):,} rows")

                noaa_key = f"{city}|noaa_ghcnd"
                if force or existing_counts.get(noaa_key, 0) == 0:
                    noaa_df = fetch_noaa_ghcnd(
                        city,
                        item["noaa_station_id"],
                        start_date,
                        end_date,
                    )
                    con.register("noaa_df", noaa_df)
                    con.execute("INSERT OR REPLACE INTO daily_rainfall SELECT * FROM noaa_df")
                    logs.append(
                        f"{city} (noaa_ghcnd / {item['noaa_station_id']}): saved {len(noaa_df):,} rows"
                    )

            pop_count = con.execute("SELECT COUNT(*) FROM annual_population").fetchall()[0][0]
            if force or pop_count == 0:
                start_yr = int(start_date[:4])
                end_yr = int(end_date[:4])
                pop_df = fetch_annual_population(cities, start_yr, end_yr)
                con.register("pop_df", pop_df)
                con.execute("INSERT OR REPLACE INTO annual_population SELECT * FROM pop_df")
                logs.append(f"annual_population (UN WUP 2018 + Census of India): saved {len(pop_df):,} rows")
        return logs

    return OPEN_METEO_MODEL, sync_rainfall_db


@app.cell(hide_code=True)
def _(DB_PATH, END_DATE, START_DATE, mo):
    refresh_button = mo.ui.run_button(label="Refresh data from Open-Meteo and NOAA")
    mo.vstack(
        [
            mo.md(
                f"""
                # Daily rainfall since 1980

                Daily precipitation totals (mm) for Thane, Pune, Kolhapur, Berlin, and London from {START_DATE} to {END_DATE}, combining Open-Meteo (ERA5-Seamless reanalysis) and NOAA GHCN-Daily (weather station rain gauges) in `{DB_PATH.name}`.
                """
            ),
            refresh_button,
        ]
    )
    return (refresh_button,)


@app.cell(hide_code=True)
def _(
    CITIES,
    DB_PATH,
    END_DATE,
    OPEN_METEO_MODEL,
    START_DATE,
    duckdb,
    mo,
    refresh_button,
    sync_rainfall_db,
):
    needs_initial_sync = not DB_PATH.exists()
    if not needs_initial_sync:
        with duckdb.connect(str(DB_PATH), read_only=True) as _con:
            _tables = {r[0] for r in _con.execute("SHOW TABLES").fetchall()}
            if "daily_rainfall" not in _tables or "annual_population" not in _tables:
                needs_initial_sync = True
            else:
                _rain_count = _con.execute("SELECT COUNT(*) FROM daily_rainfall").fetchall()[0][0]
                _pop_count = _con.execute("SELECT COUNT(*) FROM annual_population").fetchall()[0][0]
                _stale_om_count = _con.execute(
                    """
                    SELECT COUNT(*)
                    FROM (
                        SELECT city
                        FROM daily_rainfall
                        WHERE source = 'open_meteo'
                        GROUP BY city
                        HAVING MIN(date) > CAST(? AS DATE)
                           OR COUNT(*) FILTER (WHERE station_id IS NULL OR station_id != ?) > 0
                    )
                    """,
                    [START_DATE, OPEN_METEO_MODEL],
                ).fetchall()[0][0]
                needs_initial_sync = (_rain_count == 0) or (_pop_count == 0) or (_stale_om_count > 0)

    sync_logs = []
    if refresh_button.value or needs_initial_sync:
        sync_logs = sync_rainfall_db(
            DB_PATH,
            CITIES,
            START_DATE,
            END_DATE,
            force=bool(refresh_button.value),
        )

    with duckdb.connect(str(DB_PATH), read_only=True) as _con:
        locations_df = _con.execute("SELECT * FROM locations ORDER BY city").df()
        population_df = _con.execute(
            "SELECT city, year, population, source AS pop_source FROM annual_population ORDER BY city, year"
        ).df()
        rainfall_df = _con.execute(
            """
            SELECT
                city,
                source,
                date,
                EXTRACT(YEAR FROM date)::INTEGER AS year,
                EXTRACT(MONTH FROM date)::INTEGER AS month,
                precipitation_mm,
                rain_mm,
                station_id
            FROM daily_rainfall
            ORDER BY city, source, date
            """
        ).df()
        coverage_df = _con.execute(
            """
            SELECT
                r.city,
                r.source,
                COALESCE(r.station_id, 'ERA5-Seamless grid') AS station,
                MIN(r.date) AS first_date,
                MAX(r.date) AS last_date,
                COUNT(*) AS observed_days,
                ROUND(
                    100.0 * COUNT(*) / (DATEDIFF('day', CAST(? AS DATE), MAX(r.date)) + 1),
                    1
                ) AS coverage_pct,
                ROUND(AVG(CASE WHEN r.precipitation_mm >= 1.0 THEN 100.0 ELSE 0.0 END), 1) AS wet_days_pct,
                ROUND(MAX(r.precipitation_mm), 1) AS max_day_mm
            FROM daily_rainfall r
            GROUP BY r.city, r.source, COALESCE(r.station_id, 'ERA5-Seamless grid')
            ORDER BY r.city, r.source
            """,
            [START_DATE],
        ).df()

    status_note = (
        mo.callout(mo.md("\n".join(f"- {line}" for line in sync_logs)), kind="success")
        if sync_logs
        else mo.md(f"Loaded **{len(rainfall_df):,}** daily rows from `{DB_PATH}`.")
    )
    mo.vstack([status_note, mo.md("## Data coverage in DuckDB"), mo.ui.table(coverage_df, selection=None)])
    return locations_df, population_df, rainfall_df


@app.cell(hide_code=True)
def _(CITIES, mo):
    city_names = [c["city"] for c in CITIES]
    cities_select = mo.ui.multiselect(
        options=city_names,
        value=city_names,
        label="Cities",
    )
    source_select = mo.ui.dropdown(
        options={
            "Open-Meteo (ERA5-Seamless)": "open_meteo",
            "NOAA GHCN-Daily (stations)": "noaa_ghcnd",
            "Both (compare)": "both",
        },
        value="Open-Meteo (ERA5-Seamless)",
        label="Source",
    )
    year_range = mo.ui.range_slider(
        start=1980,
        stop=2025,
        step=1,
        value=[1980, 2025],
        label="Calendar years",
    )
    theme_select = mo.ui.dropdown(
        options=["Economist", "XKCD"],
        value="Economist",
        label="Theme",
    )
    mo.hstack([cities_select, source_select, year_range, theme_select], justify="start", gap=2)
    return cities_select, source_select, theme_select, year_range


@app.cell(hide_code=True)
def _(
    add_economist_header,
    chart_theme,
    cities_select,
    mo,
    mticker,
    plt,
    rainfall_df,
    sns,
    source_select,
    theme_select,
    year_range,
):
    selected_cities = cities_select.value or ["Thane", "Pune", "Kolhapur", "Berlin", "London"]
    y_start, y_end = year_range.value
    src = source_select.value
    theme = theme_select.value

    filtered = rainfall_df[
        rainfall_df["city"].isin(selected_cities)
        & (rainfall_df["year"] >= y_start)
        & (rainfall_df["year"] <= y_end)
    ].copy()

    annual = (
        filtered.groupby(["city", "source", "year"], as_index=False)
        .agg(total_mm=("precipitation_mm", "sum"), observed_days=("precipitation_mm", "count"))
    )
    # Hide incomplete station years (< 300 observed days) from annual totals so gaps do not look like droughts
    annual = annual[annual["observed_days"] >= 300]

    with chart_theme(theme) as _palette:
        if src == "both":
            n = len(selected_cities)
            fig_annual, axes = plt.subplots(n, 1, figsize=(10, max(2.6 * n, 4.5)), sharex=True)
            if n == 1:
                axes = [axes]
            for _ax, _city in zip(axes, selected_cities):
                sub_om = annual[(annual["city"] == _city) & (annual["source"] == "open_meteo")]
                sub_noaa = annual[(annual["city"] == _city) & (annual["source"] == "noaa_ghcnd")]
                _color = _palette.get(_city, "#333333")
                sns.lineplot(
                    data=sub_om,
                    x="year",
                    y="total_mm",
                    ax=_ax,
                    color=_color,
                    linewidth=2.2,
                    marker="o",
                    markersize=4,
                    label="Open-Meteo",
                )
                if not sub_noaa.empty:
                    sns.lineplot(
                        data=sub_noaa,
                        x="year",
                        y="total_mm",
                        ax=_ax,
                        color="#1A1A1A",
                        linewidth=1.6,
                        linestyle="--",
                        marker="s",
                        markersize=3.5,
                        label="NOAA GHCN-Daily",
                    )
                _ax.set_title(_city, loc="left", fontsize=11, fontweight="bold")
                _ax.set_ylabel("mm / year")
                _ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
                sns.despine(ax=_ax, top=True, right=True, left=(theme == "Economist"))
                _ax.legend(frameon=False, loc="upper right", fontsize=9)
            axes[-1].set_xlabel("Year")
            add_economist_header(
                fig_annual,
                "Annual rainfall totals",
                f"Open-Meteo vs NOAA GHCN-Daily, {y_start} to {y_end} (years with >= 300 observed days)",
                theme,
            )
            fig_annual.tight_layout(rect=(0, 0, 1, 0.87))
        else:
            sub_annual = annual[annual["source"] == src]
            fig_annual, ax = plt.subplots(figsize=(10, 4.9))
            sns.lineplot(
                data=sub_annual,
                x="year",
                y="total_mm",
                hue="city",
                hue_order=selected_cities,
                palette=_palette,
                ax=ax,
                linewidth=2.2,
                marker="o",
                markersize=4.5,
            )
            ax.set_xlabel("Year")
            ax.set_ylabel("Total rainfall (mm)")
            ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
            sns.despine(ax=ax, top=True, right=True, left=(theme == "Economist"))
            ax.legend(title=None, frameon=False, ncol=min(len(selected_cities), 5), loc="upper right")
            add_economist_header(
                fig_annual,
                "Annual rainfall totals",
                f"Source: {src}, {y_start} to {y_end} (years with >= 300 observed days)",
                theme,
            )
            fig_annual.tight_layout(rect=(0, 0, 1, 0.86))

    mo.vstack([mo.md("## Annual rainfall totals"), fig_annual])
    return annual, filtered, selected_cities, src, theme, y_end, y_start


@app.cell(hide_code=True)
def _(
    add_economist_header,
    annual,
    chart_theme,
    mo,
    mticker,
    np,
    pd,
    plt,
    selected_cities,
    sns,
    src,
    theme,
    y_end,
    y_start,
):
    _var_src = "open_meteo" if src == "both" else src
    _sub_var = annual[annual["source"] == _var_src].sort_values(["city", "year"])

    _var_rows: list[dict] = []
    for _city in selected_cities:
        _cdf = _sub_var[_sub_var["city"] == _city].sort_values("year")
        if _cdf.empty:
            continue
        _roll_sd = _cdf["total_mm"].rolling(window=10, min_periods=5, center=True).std(ddof=1)
        _roll_mean = _cdf["total_mm"].rolling(window=10, min_periods=5, center=True).mean()
        _roll_cv = 100.0 * _roll_sd / _roll_mean.replace(0, np.nan)
        for _yr, _sd_val, _cv_val in zip(_cdf["year"], _roll_sd, _roll_cv):
            _var_rows.append(
                {
                    "city": _city,
                    "year": int(_yr),
                    "rolling_sd_mm": _sd_val,
                    "rolling_cv_pct": _cv_val,
                }
            )
    _var_df = pd.DataFrame(_var_rows)

    with chart_theme(theme) as _palette:
        _fig_var, (_ax_sd, _ax_cv) = plt.subplots(1, 2, figsize=(11.5, 4.6), sharex=True)
        if not _var_df.empty:
            sns.lineplot(
                data=_var_df,
                x="year",
                y="rolling_sd_mm",
                hue="city",
                hue_order=selected_cities,
                palette=_palette,
                ax=_ax_sd,
                linewidth=2.2,
            )
            sns.lineplot(
                data=_var_df,
                x="year",
                y="rolling_cv_pct",
                hue="city",
                hue_order=selected_cities,
                palette=_palette,
                ax=_ax_cv,
                linewidth=2.2,
                legend=False,
            )
        for _ax, _title, _ylabel in [
            (_ax_sd, "Rolling 10-year standard deviation", "SD of annual total (mm)"),
            (_ax_cv, "Rolling 10-year coefficient of variation", "SD / mean (%)"),
        ]:
            if y_start <= 2000 <= y_end:
                _ax.axvline(2000, color="#555555", linestyle=":", linewidth=1.1, alpha=0.8)
            _ax.set_title(_title, loc="left", fontsize=10.5, fontweight="bold")
            _ax.set_xlabel("Year")
            _ax.set_ylabel(_ylabel)
            _ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
            sns.despine(ax=_ax, top=True, right=True, left=(theme == "Economist"))
        _ax_sd.legend(title=None, frameon=False, ncol=min(len(selected_cities), 3), loc="upper left", fontsize=8.5)
        _top = add_economist_header(
            _fig_var,
            "Year-to-year rainfall variability (10-year centred rolling window)",
            f"Source: {_var_src}, {y_start} to {y_end} | dotted line marks 2000",
            theme,
        )
        _fig_var.tight_layout(rect=(0, 0, 1, _top))

    mo.vstack([mo.md("## Year-to-year rainfall variability"), _fig_var])


@app.cell(hide_code=True)
def _(
    add_economist_header,
    annual,
    chart_theme,
    locations_df,
    mo,
    mticker,
    plt,
    population_df,
    selected_cities,
    sns,
    src,
    theme,
    y_end,
    y_start,
):
    per_person = (
        annual.merge(population_df, on=["city", "year"], how="inner")
        .merge(locations_df[["city", "area_km2"]], on="city", how="inner")
    )
    # 1 mm over 1 km^2 = 1,000 m^3 of rainwater
    per_person["m3_per_person"] = (
        per_person["total_mm"] * per_person["area_km2"] * 1000.0 / per_person["population"]
    )

    with chart_theme(theme) as _palette:
        if src == "both":
            _n = len(selected_cities)
            fig_pp, _axes = plt.subplots(_n, 1, figsize=(10, max(2.6 * _n, 4.5)), sharex=True)
            if _n == 1:
                _axes = [_axes]
            for _ax, _city in zip(_axes, selected_cities):
                _sub_om = per_person[(per_person["city"] == _city) & (per_person["source"] == "open_meteo")]
                _sub_noaa = per_person[(per_person["city"] == _city) & (per_person["source"] == "noaa_ghcnd")]
                _color = _palette.get(_city, "#333333")
                sns.lineplot(
                    data=_sub_om,
                    x="year",
                    y="m3_per_person",
                    ax=_ax,
                    color=_color,
                    linewidth=2.2,
                    marker="o",
                    markersize=4,
                    label="Open-Meteo",
                )
                if not _sub_noaa.empty:
                    sns.lineplot(
                        data=_sub_noaa,
                        x="year",
                        y="m3_per_person",
                        ax=_ax,
                        color="#1A1A1A",
                        linewidth=1.6,
                        linestyle="--",
                        marker="s",
                        markersize=3.5,
                        label="NOAA GHCN-Daily",
                    )
                _ax.set_title(_city, loc="left", fontsize=11, fontweight="bold")
                _ax.set_ylabel("m³ / person")
                _ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
                sns.despine(ax=_ax, top=True, right=True, left=(theme == "Economist"))
                _ax.legend(frameon=False, loc="upper right", fontsize=9)
            _axes[-1].set_xlabel("Year")
            _top = add_economist_header(
                fig_pp,
                "Annual rainfall per person",
                f"Cubic metres per resident (mm x city area / population), {y_start} to {y_end}",
                theme,
            )
            fig_pp.tight_layout(rect=(0, 0, 1, _top))
        else:
            _sub_pp = per_person[per_person["source"] == src]
            fig_pp, _ax = plt.subplots(figsize=(10, 4.9))
            sns.lineplot(
                data=_sub_pp,
                x="year",
                y="m3_per_person",
                hue="city",
                hue_order=selected_cities,
                palette=_palette,
                ax=_ax,
                linewidth=2.2,
                marker="o",
                markersize=4.5,
            )
            _ax.set_xlabel("Year")
            _ax.set_ylabel("Rainwater per person (m³ / year)")
            _ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
            sns.despine(ax=_ax, top=True, right=True, left=(theme == "Economist"))
            _ax.legend(title=None, frameon=False, ncol=min(len(selected_cities), 5), loc="upper right")
            _top = add_economist_header(
                fig_pp,
                "Annual rainfall per person",
                f"Cubic metres per resident ({src}, UN WUP 2018 + Census of India, {y_start} to {y_end})",
                theme,
            )
            fig_pp.tight_layout(rect=(0, 0, 1, _top))

    mo.vstack([mo.md("## Annual rainfall per person"), fig_pp])


@app.cell(hide_code=True)
def _(
    add_economist_header,
    chart_theme,
    filtered,
    mo,
    mticker,
    plt,
    selected_cities,
    sns,
    src,
    theme,
    y_end,
    y_start,
):
    month_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    monthly_src = "open_meteo" if src == "both" else src
    sub_m = filtered[filtered["source"] == monthly_src]

    monthly_medians = (
        sub_m.groupby(["city", "year", "month"], as_index=False)["precipitation_mm"]
        .sum()
        .groupby(["city", "month"], as_index=False)["precipitation_mm"]
        .median()
    )

    with chart_theme(theme) as _palette:
        fig_month, ax_m = plt.subplots(figsize=(10, 4.8))
        sns.lineplot(
            data=monthly_medians,
            x="month",
            y="precipitation_mm",
            hue="city",
            hue_order=selected_cities,
            palette=_palette,
            ax=ax_m,
            linewidth=2.4,
            marker="o",
            markersize=5,
        )
        ax_m.set_xticks(range(1, 13))
        ax_m.set_xticklabels(month_labels)
        ax_m.set_xlabel("")
        ax_m.set_ylabel("Median monthly rainfall (mm)")
        ax_m.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
        sns.despine(ax=ax_m, top=True, right=True, left=(theme == "Economist"))
        ax_m.legend(title=None, frameon=False, ncol=min(len(selected_cities), 5), loc="upper right")
        add_economist_header(
            fig_month,
            "Monthly seasonality",
            f"Median monthly rainfall total ({monthly_src}, {y_start} to {y_end})",
            theme,
        )
        fig_month.tight_layout(rect=(0, 0, 1, 0.86))

    mo.vstack([mo.md("## Monthly seasonality (median)"), fig_month])


@app.cell(hide_code=True)
def _(mo):
    ridgeline_mode = mo.ui.dropdown(
        options={
            "Day of year (Jan to Dec)": "day_of_year",
            "Wet-day intensity distribution (log mm)": "log_dist",
        },
        value="Day of year (Jan to Dec)",
        label="Daily ridgeline view",
    )
    mo.vstack([mo.md("## Daily rainfall inspector"), ridgeline_mode])
    return (ridgeline_mode,)


@app.cell(hide_code=True, expand_output=True)
def _(
    add_economist_header,
    chart_theme,
    filtered,
    np,
    pd,
    plt,
    ridgeline_mode,
    selected_cities,
    sns,
    src,
    theme,
    y_end,
    y_start,
):
    years_list = list(range(y_start, y_end + 1))
    n_years = len(years_list)
    mode = ridgeline_mode.value
    sources_to_plot = ["open_meteo", "noaa_ghcnd"] if src == "both" else [src]

    day_df = filtered[filtered["source"].isin(sources_to_plot)].copy()
    day_df["doy"] = pd.to_datetime(day_df["date"]).dt.day_of_year

    # Distinct per-year palette echoing the stacked ridge colours
    ridge_colors = sns.color_palette("husl", max(n_years, 1))
    month_starts = [1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335]
    month_names = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"]
    log_bins = np.logspace(np.log10(0.1), np.log10(500.0), 48)
    log_centers = np.sqrt(log_bins[:-1] * log_bins[1:])

    n_cities = len(selected_cities)
    if len(sources_to_plot) == 2:
        nrows, ncols = n_cities, 2
        figsize = (11.5, max(7.6 * nrows, 10.5))
    else:
        ncols = min(2, n_cities)
        nrows = int(np.ceil(n_cities / ncols))
        figsize = (11.5, max(8.2 * nrows, 10.5))

    with chart_theme(theme):
        fig_daily, axes_grid = plt.subplots(nrows, ncols, figsize=figsize, squeeze=False)
        flat_axes = axes_grid.ravel()

        panels = [
            (_city, _src_item)
            for _city in selected_cities
            for _src_item in sources_to_plot
        ]

        for _idx, (_city, _src_item) in enumerate(panels):
            _ax = flat_axes[_idx]
            _sub = day_df[(day_df["city"] == _city) & (day_df["source"] == _src_item)]

            if _sub.empty:
                _ax.text(
                    0.5,
                    0.5,
                    f"No {_src_item} data for {_city}",
                    ha="center",
                    va="center",
                    transform=_ax.transAxes,
                )
                _ax.set_title(f"{_city} ({_src_item})", loc="left", fontsize=10.5, fontweight="bold")
                continue

            if mode == "day_of_year":
                # Scale ridges by city 99th-percentile wet day so extreme cloudbursts overlap cleanly
                _p99 = float(np.nanpercentile(_sub["precipitation_mm"], 99))
                _scale = max(_p99, 5.0)
                _x_grid = np.arange(1, 367)

                for _y_idx, _yr in enumerate(years_list):
                    _offset = n_years - 1 - _y_idx
                    _col = ridge_colors[_y_idx]
                    _yr_sub = _sub[_sub["year"] == _yr]
                    _series = (
                        _yr_sub.groupby("doy")["precipitation_mm"]
                        .mean()
                        .reindex(_x_grid, fill_value=0.0)
                        .to_numpy()
                    )
                    _h = np.minimum(_series / _scale, 2.2) * 1.45
                    _z = 2 + _y_idx * 2
                    _ax.fill_between(
                        _x_grid,
                        _offset,
                        _offset + _h,
                        step="mid",
                        color=_col,
                        alpha=0.45,
                        zorder=_z,
                    )
                    _ax.step(
                        _x_grid,
                        _offset + _h,
                        where="mid",
                        color=_col,
                        linewidth=1.15,
                        zorder=_z + 1,
                    )
                _ax.set_xlim(1, 366)
                _ax.set_xticks(month_starts)
                _ax.set_xticklabels(month_names, fontsize=8.5)
                _ax.set_xlabel("Day of year (Jan to Dec)", fontsize=9)
                _title_suffix = f"99th pct = {_scale:.0f} mm"
            else:
                for _y_idx, _yr in enumerate(years_list):
                    _offset = n_years - 1 - _y_idx
                    _col = ridge_colors[_y_idx]
                    _vals = _sub.loc[
                        (_sub["year"] == _yr) & (_sub["precipitation_mm"] >= 0.1),
                        "precipitation_mm",
                    ].to_numpy()
                    if len(_vals) > 0:
                        _counts, _ = np.histogram(_vals, bins=log_bins)
                        _norm = _counts / max(_counts.max(), 1)
                    else:
                        _norm = np.zeros(len(log_centers))
                    _h = _norm * 1.65
                    _z = 2 + _y_idx * 2
                    _ax.fill_between(
                        log_centers,
                        _offset,
                        _offset + _h,
                        step="mid",
                        color=_col,
                        alpha=0.45,
                        zorder=_z,
                    )
                    _ax.step(
                        log_centers,
                        _offset + _h,
                        where="mid",
                        color=_col,
                        linewidth=1.2,
                        zorder=_z + 1,
                    )
                _ax.set_xscale("log")
                _ax.set_xlim(0.1, 500)
                _ax.set_xlabel("Daily rainfall on wet days (mm, log scale)", fontsize=9)
                _title_suffix = "wet days >= 0.1 mm"

            # Show readable year ticks (every 5 years plus endpoints)
            _tick_step = max(1, n_years // 5)
            _tick_indices = sorted(set(list(range(0, n_years, _tick_step)) + [n_years - 1]))
            _ax.set_yticks([n_years - 1 - i for i in _tick_indices])
            _ax.set_yticklabels([str(years_list[i]) for i in _tick_indices], fontsize=8.5)
            _ax.set_ylim(-0.3, n_years + 1.1)
            _ax.grid(False)
            for _spine in ["top", "right", "left", "bottom"]:
                _ax.spines[_spine].set_visible(True)
                _ax.spines[_spine].set_color("#222222")
                _ax.spines[_spine].set_linewidth(1.1)
            _src_label = "Open-Meteo" if _src_item == "open_meteo" else "NOAA"
            _ax.set_title(
                f"{_city} ({_src_label}, {_title_suffix})",
                loc="left",
                fontsize=10.5,
                fontweight="bold",
            )

        for _extra_ax in flat_axes[len(panels) :]:
            _extra_ax.set_visible(False)

        _sub_text = (
            f"Stacked daily rainfall traces by year ({y_start} to {y_end}, top to bottom)"
            if mode == "day_of_year"
            else f"Stacked wet-day rainfall histograms by year ({y_start} to {y_end}, top to bottom)"
        )
        _top = add_economist_header(fig_daily, "Daily rainfall ridgelines by city", _sub_text, theme)
        fig_daily.tight_layout(rect=(0, 0, 1, _top))

    fig_daily


@app.cell(hide_code=True)
def _(mo):
    dry_spell_window = mo.ui.dropdown(
        options={
            "Monsoon (Jun to Sep) for India, full year for Europe": "seasonal",
            "Full year for all cities": "full_year",
        },
        value="Monsoon (Jun to Sep) for India, full year for Europe",
        label="Dry-spell window",
    )
    mo.vstack(
        [
            mo.md(
                """
                ## Rainfall extremes and dry spells

                Tests whether rainfall has become more concentrated into extreme wet days and longer dry spells even when annual totals stay similar. Compares 1980 to 1999 against 2006 to 2025 using complete years (>= 300 observed days).
                """
            ),
            dry_spell_window,
        ]
    )
    return (dry_spell_window,)


@app.cell(hide_code=True, expand_output=True)
def _(
    add_economist_header,
    chart_theme,
    dry_spell_window,
    locations_df,
    mo,
    np,
    pd,
    plt,
    rainfall_df,
    selected_cities,
    sns,
    src,
    theme,
):
    ext_src = "open_meteo" if src == "both" else src
    ext_raw = rainfall_df[
        (rainfall_df["source"] == ext_src)
        & rainfall_df["city"].isin(selected_cities)
        & (rainfall_df["year"] >= 1980)
        & (rainfall_df["year"] <= 2025)
    ].copy()

    country_map = dict(zip(locations_df["city"], locations_df["country"]))
    window_mode = dry_spell_window.value

    def _max_dry_run(values: np.ndarray, threshold: float = 1.0) -> int:
        best = 0
        cur = 0
        for v in values:
            if v < threshold:
                cur += 1
                if cur > best:
                    best = cur
            else:
                cur = 0
        return best

    def _perm_pvalue(a: np.ndarray, b: np.ndarray, n_perm: int = 5000) -> float:
        if len(a) < 3 or len(b) < 3:
            return float("nan")
        obs = abs(float(np.mean(b) - np.mean(a)))
        pooled = np.concatenate([a, b])
        n_a = len(a)
        rng = np.random.default_rng(42)
        exceed = 0
        for _ in range(n_perm):
            perm = rng.permutation(pooled)
            if abs(float(np.mean(perm[n_a:]) - np.mean(perm[:n_a]))) >= obs:
                exceed += 1
        return (exceed + 1.0) / (n_perm + 1.0)

    # City-specific 99th-percentile daily rainfall threshold from 1980 to 2009 baseline
    p99_thresholds: dict[str, float] = {}
    for _c in selected_cities:
        _base = ext_raw[(ext_raw["city"] == _c) & (ext_raw["year"] <= 2009)]["precipitation_mm"]
        p99_thresholds[_c] = float(np.nanpercentile(_base, 99)) if not _base.empty else float("nan")

    ext_rows: list[dict] = []
    for (_c, _yr), _grp in ext_raw.sort_values("date").groupby(["city", "year"]):
        if len(_grp) < 300:
            continue
        _vals = _grp["precipitation_mm"].to_numpy(dtype=float)
        _total = float(np.sum(_vals))
        _top10 = float(np.sum(np.sort(_vals)[-10:])) if len(_vals) >= 10 else _total
        _top10_share = (100.0 * _top10 / _total) if _total > 0 else float("nan")

        _thresh = p99_thresholds.get(_c, float("nan"))
        _extreme_days = int(np.sum(_vals > _thresh)) if not np.isnan(_thresh) else 0

        _wet_vals = _vals[_vals >= 1.0]
        _sdii = float(np.mean(_wet_vals)) if len(_wet_vals) > 0 else 0.0

        if window_mode == "seasonal" and country_map.get(_c) == "India":
            _dry_sub = _grp[_grp["month"].isin([6, 7, 8, 9])]["precipitation_mm"].to_numpy(dtype=float)
        else:
            _dry_sub = _vals
        _longest_dry = _max_dry_run(_dry_sub, threshold=1.0)

        ext_rows.append(
            {
                "city": _c,
                "year": int(_yr),
                "total_mm": _total,
                "top10_share_pct": _top10_share,
                "extreme_days": _extreme_days,
                "longest_dry_spell": _longest_dry,
                "wet_day_intensity_mm": _sdii,
            }
        )

    extremes_df = pd.DataFrame(ext_rows).sort_values(["city", "year"])

    _dry_sub_desc = (
        "Max consecutive days under 1 mm (Jun to Sep in India, full year in Europe)"
        if window_mode == "seasonal"
        else "Max consecutive days under 1 mm across the full year"
    )
    metric_specs = [
        (
            "top10_share_pct",
            "Top-10-day rainfall share (%)",
            "Share of the year's total rain falling on its 10 wettest days",
            "% of annual rain",
        ),
        (
            "extreme_days",
            "Extreme wet days",
            "Days exceeding each city's 1980 to 2009 99th-percentile daily rainfall",
            "days / year",
        ),
        (
            "longest_dry_spell",
            "Longest dry spell",
            _dry_sub_desc,
            "consecutive days",
        ),
        (
            "wet_day_intensity_mm",
            "Wet-day intensity",
            "Average rainfall on days with at least 1 mm of rain",
            "mm / wet day",
        ),
    ]

    with chart_theme(theme) as _palette:
        fig_ext, _axes = plt.subplots(2, 2, figsize=(11.5, 9.2), sharex=True)
        for _ax, (_col, _title, _subtitle, _ylabel) in zip(_axes.ravel(), metric_specs):
            for _city in selected_cities:
                _cdf = extremes_df[extremes_df["city"] == _city].sort_values("year")
                if _cdf.empty:
                    continue
                _color = _palette.get(_city, "#333333")
                _roll = _cdf[_col].rolling(window=5, min_periods=3, center=True).mean()
                _ax.scatter(
                    _cdf["year"],
                    _cdf[_col],
                    color=_color,
                    alpha=0.25,
                    s=16,
                    zorder=2,
                )
                sns.lineplot(
                    x=_cdf["year"],
                    y=_roll,
                    ax=_ax,
                    color=_color,
                    linewidth=2.3,
                    label=_city,
                    zorder=3,
                )
            _ax.axvline(2000, color="#555555", linestyle=":", linewidth=1.1, alpha=0.8)
            _ax.set_title(_title, loc="left", fontsize=10.5, fontweight="bold", pad=18)
            _ax.text(
                0.0,
                1.03,
                _subtitle,
                transform=_ax.transAxes,
                fontsize=8.3,
                color="#4A5568" if theme == "Economist" else "#555555",
            )
            _ax.set_ylabel(_ylabel)
            _ax.set_xlabel("")
            sns.despine(ax=_ax, top=True, right=True, left=(theme == "Economist"))
            if _col == "top10_share_pct":
                _ax.legend(title=None, frameon=False, ncol=min(len(selected_cities), 3), loc="upper right", fontsize=8.5)
            elif _ax.get_legend() is not None:
                _ax.get_legend().remove()

        _axes[1, 0].set_xlabel("Year")
        _axes[1, 1].set_xlabel("Year")
        _win_note = (
            "Jun to Sep monsoon dry spells for India, full year for Europe"
            if window_mode == "seasonal"
            else "full-year dry spells for all cities"
        )
        _top = add_economist_header(
            fig_ext,
            "Rainfall extremes and dry spells (5-year centred rolling average)",
            f"Source: {ext_src} | {_win_note} | dotted line marks 2000",
            theme,
        )
        fig_ext.tight_layout(rect=(0, 0, 1, _top), h_pad=2.2)

    # Period comparison table: 1980-1999 vs 2006-2025
    table_specs = [
        ("total_mm", "Annual total (mm)"),
        ("top10_share_pct", "Top-10-day share (%)"),
        ("extreme_days", "Extreme days (> P99)"),
        ("longest_dry_spell", "Longest dry spell (days)"),
        ("wet_day_intensity_mm", "Wet-day intensity (mm/day)"),
    ]
    comp_rows: list[dict] = []
    for _city in selected_cities:
        _cdf = extremes_df[extremes_df["city"] == _city]
        _early = _cdf[(_cdf["year"] >= 1980) & (_cdf["year"] <= 1999)]
        _recent = _cdf[(_cdf["year"] >= 2006) & (_cdf["year"] <= 2025)]
        for _col, _label in table_specs:
            _a = _early[_col].dropna().to_numpy(dtype=float)
            _b = _recent[_col].dropna().to_numpy(dtype=float)
            if len(_a) == 0 or len(_b) == 0:
                continue
            _m_early = float(np.mean(_a))
            _m_recent = float(np.mean(_b))
            _diff = _m_recent - _m_early
            _pct = (100.0 * _diff / _m_early) if _m_early != 0 else float("nan")
            _pval = _perm_pvalue(_a, _b)
            comp_rows.append(
                {
                    "city": _city,
                    "metric": _label,
                    "1980_1999": round(_m_early, 1),
                    "2006_2025": round(_m_recent, 1),
                    "change": round(_diff, 1),
                    "change_pct": round(_pct, 1),
                    "p_value": round(_pval, 3) if not np.isnan(_pval) else None,
                }
            )

        # Variability rows: Brown-Forsythe permutation test on absolute deviations from period median
        _tot_a = _early["total_mm"].dropna().to_numpy(dtype=float)
        _tot_b = _recent["total_mm"].dropna().to_numpy(dtype=float)
        if len(_tot_a) >= 3 and len(_tot_b) >= 3:
            _sd_a = float(np.std(_tot_a, ddof=1))
            _sd_b = float(np.std(_tot_b, ddof=1))
            _sd_diff = _sd_b - _sd_a
            _sd_pct = (100.0 * _sd_diff / _sd_a) if _sd_a != 0 else float("nan")
            _med_a = float(np.median(_tot_a))
            _med_b = float(np.median(_tot_b))
            _dev_a = np.abs(_tot_a - _med_a)
            _dev_b = np.abs(_tot_b - _med_b)
            _p_sd = _perm_pvalue(_dev_a, _dev_b)
            comp_rows.append(
                {
                    "city": _city,
                    "metric": "Annual total SD (mm)",
                    "1980_1999": round(_sd_a, 1),
                    "2006_2025": round(_sd_b, 1),
                    "change": round(_sd_diff, 1),
                    "change_pct": round(_sd_pct, 1),
                    "p_value": round(_p_sd, 3) if not np.isnan(_p_sd) else None,
                }
            )

            _mean_a = float(np.mean(_tot_a))
            _mean_b = float(np.mean(_tot_b))
            _cv_a = (100.0 * _sd_a / _mean_a) if _mean_a != 0 else float("nan")
            _cv_b = (100.0 * _sd_b / _mean_b) if _mean_b != 0 else float("nan")
            _cv_diff = _cv_b - _cv_a
            _cv_pct = (100.0 * _cv_diff / _cv_a) if _cv_a != 0 else float("nan")
            _p_cv = (
                _perm_pvalue(_dev_a / _med_a, _dev_b / _med_b)
                if (_med_a != 0 and _med_b != 0)
                else float("nan")
            )
            comp_rows.append(
                {
                    "city": _city,
                    "metric": "Annual total CV (%)",
                    "1980_1999": round(_cv_a, 1),
                    "2006_2025": round(_cv_b, 1),
                    "change": round(_cv_diff, 1),
                    "change_pct": round(_cv_pct, 1),
                    "p_value": round(_p_cv, 3) if not np.isnan(_p_cv) else None,
                }
            )
    comparison_df = pd.DataFrame(comp_rows)

    mo.vstack(
        [
            fig_ext,
            mo.md("### Period comparison: 1980 to 1999 vs 2006 to 2025 (permutation test p-value)"),
            mo.ui.table(comparison_df, selection=None),
        ]
    )


if __name__ == "__main__":
    app.run()
