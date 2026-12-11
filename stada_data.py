"""Städar tradingjournalen (trades.xlsx) och sparar den rena datan i trades.csv."""
import pandas as pd

EXCEL = "trades.xlsx"
ARSBLAD = ["Trading 2024", "Trading 2025", "Trading 2026"]   # bladen med alla trades

# ----------------------------------------------------------------------
# DEL 1. Läs in datan från Excel
# I originaljournalen ligger en sammanfattning överst och tradetabellen längre ner.
# Därför letar vi upp raden där rubriken "Entry Date" står och läser tabellen därifrån.
# ----------------------------------------------------------------------
def las_blad(filen, blad):
    rå = pd.read_excel(filen, sheet_name=blad, header=None)
    rubrikrad = [i for i in range(40) if "Entry Date" in rå.iloc[i].astype(str).tolist()][0]
    t = pd.read_excel(filen, sheet_name=blad, header=rubrikrad)
    t.columns = [str(c).strip() for c in t.columns]
    t = t[["Entry Date", "Exit Date", "Symbol", "Strategy", "Realized P&L", "Portfolio Return"]]
    t.columns = ["inträde", "utgång", "instrument", "strategi", "vinst_kr", "avkastning"]
    t["blad"] = blad
    return t

alla = pd.concat([las_blad(EXCEL, b) for b in ARSBLAD], ignore_index=True)
antal_rader = len(alla)

# ----------------------------------------------------------------------
# DEL 2. Städa datan (och skriv ner vad som städades, det ska med i rapporten)
# ----------------------------------------------------------------------
logg = []

# 2a. Rader utan instrument eller vinst är startrader (kapitalets startvärde), inte trades.
före = len(alla)
alla = alla.dropna(subset=["instrument", "vinst_kr"])
logg.append(f"Tog bort {före - len(alla)} rader som inte är trades (startrader och trades utan vinst).")

# 2b. Ett datum var skrivet som text ("9 Maj 2024"). Vi rättar det för hand.
text_datum = alla["inträde"].apply(lambda v: isinstance(v, str))
alla.loc[text_datum, "inträde"] = alla.loc[text_datum, "inträde"].str.replace("9 Maj 2024", "2024-05-09")
logg.append(f"Rättade {int(text_datum.sum())} datum som var skrivet som text.")

alla["inträde"] = pd.to_datetime(alla["inträde"], errors="coerce")
alla["utgång"] = pd.to_datetime(alla["utgång"], errors="coerce")

# 2c. Trades utan giltigt datum tas bort.
före = len(alla)
alla = alla.dropna(subset=["inträde", "utgång"])
logg.append(f"Tog bort {före - len(alla)} trades som saknade giltigt datum.")

# 2d. Utgång före inträde är troligen skrivfel. Vi behåller traden men flaggar den.
fel_datum = int((alla["utgång"] < alla["inträde"]).sum())
logg.append(f"{fel_datum} trade(s) har utgångsdatum före inträdesdatum (troligen skrivfel). De behålls.")

# 2e. Kontrollera dubbletter (samma trade två gånger).
dubbletter = int(alla.duplicated(["inträde", "utgång", "instrument", "strategi", "vinst_kr"]).sum())
logg.append(f"Antal dubbletter: {dubbletter}.")

# 2e2. USTEC och US100 är samma index (Nasdaq 100) med olika namn hos olika mäklare.
# Vi slår ihop dem till ett namn, annars räknas de som två olika instrument.
antal_ustec = int((alla["instrument"] == "USTEC").sum())
alla["instrument"] = alla["instrument"].replace("USTEC", "US100")
logg.append(f"Döpte om {antal_ustec} trades från USTEC till US100 (samma index, Nasdaq 100).")

# 2f. Gör om vinst till ett tal och sortera i tidsordning.
alla["vinst_kr"] = alla["vinst_kr"].astype(float)
alla["avkastning_pct"] = alla["avkastning"].astype(float) * 100     # i procent av portföljen
alla = alla.sort_values("utgång").reset_index(drop=True)
logg.append(f"Kvar att analysera: {len(alla)} trades av {antal_rader} rader från början.")


# ----------------------------------------------------------------------
# DEL 3. Spara en ren fil med bara det som behövs (ingen portföljstorlek eller länkar)
# ----------------------------------------------------------------------
ren = alla[["inträde", "utgång", "instrument", "strategi", "avkastning_pct"]]
ren.to_csv("trades.csv", index=False)
print("\n".join(logg))
print("Sparade trades.csv")
