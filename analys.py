"""Analyserar trades.csv: nyckeltal, bootstrap, tabeller och diagram."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

MIN_TRADES = 10          # grupper med färre trades redovisas inte (för få för att säga något)

# ----------------------------------------------------------------------
# STEG 1. Läs in den städade datan
# ----------------------------------------------------------------------
alla = pd.read_csv("trades.csv", parse_dates=["inträde", "utgång"])
alla = alla.sort_values("utgång").reset_index(drop=True)

# ----------------------------------------------------------------------
# STEG 2. Räkna nyckeltal för en grupp av trades
# Avkastning mäts i procent av portföljen, eftersom portföljen har ändrats under åren.
# ----------------------------------------------------------------------
def nyckeltal(g):
    r = g["avkastning_pct"]
    vinster, förluster = r[r > 0], r[r < 0]
    kurva = r.cumsum()                                   # summerad avkastning i tidsordning
    nedgång = (kurva - kurva.cummax()).min()             # största fall från en toppnivå
    return pd.Series({
        "trades": len(r),
        "andel_vinst_%": round((r > 0).mean() * 100, 1),
        "summa_avk_%": round(r.sum(), 1),
        "snitt_per_trade_%": round(r.mean(), 3),
        "snitt_vinst_%": round(vinster.mean(), 3) if len(vinster) else np.nan,
        "snitt_förlust_%": round(förluster.mean(), 3) if len(förluster) else np.nan,
        "profit_factor": round(vinster.sum() / -förluster.sum(), 2) if len(förluster) else np.nan,
        "max_nedgång_%": round(nedgång, 1),
    })

# Per strategi, per instrument och per kombination
per_strategi = alla.groupby("strategi").apply(nyckeltal, include_groups=False)
per_instrument = alla.groupby("instrument").apply(nyckeltal, include_groups=False)
per_kombo = alla.groupby(["strategi", "instrument"]).apply(nyckeltal, include_groups=False)
per_instrument = per_instrument[per_instrument["trades"] >= MIN_TRADES].sort_values("summa_avk_%", ascending=False)
per_kombo = per_kombo[per_kombo["trades"] >= MIN_TRADES].sort_values("summa_avk_%", ascending=False)

# ----------------------------------------------------------------------
# STEG 3. Hur säkra är resultaten? (enkel statistik)
# Vi drar slumpmässiga urval ur tradesen 10 000 gånger (bootstrap) och ser hur mycket
# snittet per trade varierar. Om intervallet innehåller 0 kan resultatet lika gärna vara tur.
# ----------------------------------------------------------------------
rng = np.random.default_rng(1)
def konfidens(serie, n=10000):
    v = serie.to_numpy()
    snitt = [rng.choice(v, size=len(v), replace=True).mean() for _ in range(n)]
    return np.percentile(snitt, [2.5, 97.5])

rader = []
for namn, g in alla.groupby("strategi"):
    lo, hi = konfidens(g["avkastning_pct"])
    rader.append({"strategi": namn, "trades": len(g), "snitt_per_trade_%": round(g["avkastning_pct"].mean(), 3),
                  "95%_intervall_från": round(lo, 3), "95%_intervall_till": round(hi, 3),
                  "intervallet_innehåller_0": bool(lo <= 0 <= hi)})
säkerhet = pd.DataFrame(rader)

# ----------------------------------------------------------------------
# STEG 4. Spara tabeller och diagram
# ----------------------------------------------------------------------
per_strategi.to_csv("resultat_per_strategi.csv")
per_instrument.to_csv("resultat_per_instrument.csv")
per_kombo.to_csv("resultat_strategi_och_instrument.csv")
säkerhet.to_csv("resultat_säkerhet.csv", index=False)

# Diagram 1: summerad avkastning över tid per strategi
fig, ax = plt.subplots(figsize=(8, 4.5))
for namn, g in alla.groupby("strategi"):
    ax.plot(g["utgång"], g["avkastning_pct"].cumsum(), label=f"{namn} ({len(g)} trades)")
ax.axhline(0, color="grey", lw=0.8)
ax.set_title("Summerad avkastning per strategi"); ax.set_ylabel("% av portföljen"); ax.legend()
fig.tight_layout(); fig.savefig("diagram_kurva_strategi.png", dpi=150); plt.close(fig)

# Diagram 2: summerad avkastning per instrument
fig, ax = plt.subplots(figsize=(8, 4.5))
d = per_instrument["summa_avk_%"].sort_values()
ax.barh(d.index, d.values, color=["#c0504d" if v < 0 else "#4f81bd" for v in d.values])
ax.set_title(f"Summerad avkastning per instrument (minst {MIN_TRADES} trades)"); ax.set_xlabel("% av portföljen")
fig.tight_layout(); fig.savefig("diagram_instrument.png", dpi=150); plt.close(fig)

# Diagram 3: snitt per trade för varje kombination av strategi och instrument
tabell = per_kombo["snitt_per_trade_%"].unstack("strategi")
antal = per_kombo["trades"].unstack("strategi")
fig, ax = plt.subplots(figsize=(7, 5))
bild = ax.imshow(tabell.to_numpy(dtype=float), cmap="RdYlGn", vmin=-0.5, vmax=0.5, aspect="auto")
ax.set_xticks(range(len(tabell.columns))); ax.set_xticklabels(tabell.columns)
ax.set_yticks(range(len(tabell.index))); ax.set_yticklabels(tabell.index)
for i in range(tabell.shape[0]):
    for j in range(tabell.shape[1]):
        if not np.isnan(tabell.iat[i, j]):
            ax.text(j, i, f"{tabell.iat[i, j]:.2f}\n(n={int(antal.iat[i, j])})", ha="center", va="center", fontsize=8)
ax.set_title("Snitt per trade (%) per strategi och instrument")
fig.colorbar(bild, label="% av portföljen per trade")
fig.tight_layout(); fig.savefig("diagram_strategi_instrument.png", dpi=150); plt.close(fig)

# Skriv ut en sammanfattning på skärmen
print("\nPER STRATEGI\n", per_strategi.to_string())
print("\nPER INSTRUMENT\n", per_instrument.to_string())
print("\nSTRATEGI OCH INSTRUMENT\n", per_kombo.to_string())
print("\nSÄKERHET (bootstrap)\n", säkerhet.to_string(index=False))
