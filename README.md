# Examensarbete: analys av mina historiska trades

Analys av 433 trades från min tradingjournal (2024–2026). Jag jämför tre strategier (Breakout, Smart Money och Slingshot) och flera instrument på andel vinster, profit factor och största nedgång. Med bootstrap testar jag om resultaten kan bero på tur.

## Filer

| Fil | Innehåll |
| --- | --- |
| `trades.xlsx` | Min tradingjournal: årsbladen 2024–2026 |
| `stada_data.py` | Städar Excel-filen och sparar den rena datan i `trades.csv` |
| `analys.py` | Räknar nyckeltal och bootstrap, och sparar tabeller och diagram |

## Så kör du projektet

1. Installera Python 3.
2. Ladda ner alla filer och lägg dem i samma mapp.
3. Öppna ett terminalfönster i mappen.
4. Installera biblioteken som behövs:
   ```
   pip install pandas numpy matplotlib openpyxl
   ```
5. Städa datan:
   ```
   python stada_data.py
   ```
   Det skapar `trades.csv` och skriver ut vad som städades.
6. Kör analysen:
   ```
   python analys.py
   ```
   Det skapar fyra resultattabeller (`resultat_*.csv`) och tre diagram (`diagram_*.png`) i samma mapp, och skriver ut en sammanfattning.
