import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import requests
import plotly

rng = np.random.default_rng(42)

#=======================================================
# Historische Daten der Bundestagswahlen in Deutschland
#=======================================================

print("\nHistorische Daten der Bundestagswahlen in Deutschland\n")

daten = {
    "Jahr": [
        1990, 1994, 1998, 2002, 2005,
        2009, 2013, 2017, 2021, 2025
    ],

    "CDU/CSU": [
        20358096, 19517156, 17329388, 18482641,
        16631049, 14658515, 18165446, 15317344,
        11177747, 14160402
    ],

    "SPD": [
        15545366, 17140354, 20181269, 18488668,
        16194665, 9990488, 11252215, 9539381,
        11901558, 8149124
    ],

    "Grüne": [
        2347407, 3424315, 3301624, 4110355,
        3838326, 4643272, 3694057, 4158400,
        6814408, 5762380
    ],

    "FDP": [
        5123233, 3258407, 3080955, 3538815,
        4648144, 6316080, 2083533, 4999449,
        5291013, 2148757
    ],

    "Linke": [
        1129578, 2066176, 2515454, 1916702,
        4118194, 5155933, 3755699, 4297270,
        2255864, 4356532
    ],

    "AfD": [
        0, 0, 0, 0, 0,
        0, 2056985, 5878115, 4809233, 10328780
    ],

    "BSW": [
        0, 0, 0, 0, 0,
        0, 0, 0, 0, 2472947
    ],

    "Wahlberechtigte": [
        60436560, 60452009, 60762751, 61432868,
        61870711, 62168489, 61946900, 61688485,
        61172771, 60510631
    ],

    "Wählende": [
        46995915, 47737999, 49947087, 48582761,
        48044134, 44005575, 44309925, 46976341,
        46707343, 49928653
    ],

    "Gültige": [
        46455772, 47105174, 49308512, 47996480,
        47287988, 43371190, 43726856, 46515492,
        46298387, 49649512
    ]
}

df = pd.DataFrame(daten)
df = df.set_index("Jahr")

print(df)

#=============================================
# Sonstige, Nichtwähler und ungültige Stimmen
#=============================================

print("\nBerechnung von Sonstige, Nichtwähler und ungültige Stimmen\n")

parteien = [
    "CDU/CSU", "SPD", "Grüne", "FDP",
    "Linke", "AfD", "BSW"
]

df["Sonstige"] = (
    df["Gültige"] - df[parteien].sum(axis=1)
)

df["Nichtwähler"] = (
    df["Wahlberechtigte"] - df["Wählende"]
)

df["Ungültige"] = (
    df["Wählende"] - df["Gültige"]
)

parteien.append("Sonstige")

print(df)

#==========================================
# Überprüfung der Summen der Stimmen
#==========================================

print("\nÜberprüfung der Summen der Stimmen\n")

zustaende = parteien + ["Nichtwähler", "Ungültige"]

kontrolle = (
    df[zustaende].sum(axis=1)
    == df["Wahlberechtigte"]
)

print(kontrolle)

#==================================================
# Berechnung der prozentualen Anteile der Parteien
#==================================================

print("\nBerechnung der prozentualen Anteile der Parteien\n")

stimmenanteile = df[parteien].div(
    df["Gültige"], axis=0
)

wahlergebnisse = stimmenanteile * 100

print(wahlergebnisse.round(2))

#==================================
# Verteilung der Wahlberechtigten
#==================================

waehlerverteilung = df[zustaende].div(
    df["Wahlberechtigte"], axis=0
)

print(waehlerverteilung.round(4))

#==========================================
# Visualisierung der Wahlergebnisse
#==========================================

farben = [
    "#222222",  # CDU/CSU
    "#E3000F",  # SPD
    "#46962B",  # Grüne
    "#FFED00",  # FDP
    "#BE3075",  # Linke
    "#009EE0",  # AfD
    "#792351",  # BSW
    "#999999"   # Sonstige
]

plt.figure(figsize=(12, 6))

for partei, farbe in zip(parteien, farben):

    plt.plot(
        wahlergebnisse.index,
        wahlergebnisse[partei],
        marker="o",
        label=partei,
        color=farbe
    )

plt.axhline(
    y=5,
    linestyle="--",
    color="grey",
    label="5%-Hürde"
)

plt.title("Entwicklung der Bundestagswahlergebnisse")
plt.xlabel("Wahljahr")
plt.ylabel("Zweitstimmenanteil in %")
plt.xticks(df.index)
plt.legend()
plt.grid(alpha=0.2)
plt.tight_layout()
plt.show()

#==================================================
# Wanderungsdaten der Wähler zwischen den Parteien
#==================================================

print("\nHistorische Wählerwanderungen zwischen den Parteien\n")

"""Historische Wählerwanderungen – Datenbasis für Simulationstools.
Zeilen: frühere Wahl; Spalten: spätere Wahl. Einheit: 1.000 Personen.
NaN = nicht veröffentlicht/noch nicht ermittelt, NICHT null.
Nur fortbestehende Wahlberechtigte in der Normalisierung; demografische
Zu- und Abgänge nicht als Parteiwechsel einbeziehen.
"""
import numpy as np
import pandas as pd

N = np.nan
S7 = ['CDU/CSU', 'SPD', 'Grüne', 'FDP', 'Linke', 'Sonstige', 'Nichtwähler']
S8 = S7[:5] + ['AfD'] + S7[5:]
S9 = S8[:6] + ['BSW'] + S8[6:]

def t(rows, old, new):
    return pd.DataFrame(rows, index=old, columns=new, dtype=float)

# Quellen: Originalpublikationen, jeweils bundesweite Schätzungen.
quellen = {
    1994: 'https://www.kas.de/c/document_library/get_file?groupId=252038&uuid=ecaf4795-e61c-1a2e-7825-70feb181c255',
    2002: 'https://www.kas.de/c/document_library/get_file?groupId=252038&uuid=33c2de5d-3d15-9db1-cc17-bab073699497',
    2009: 'https://www.kas.de/documents/252038/253252/7_dokument_dok_pdf_18443_1.pdf/41b3e428-ed77-8348-0d0d-75de93aad7b7?version=1.0',
    2013: 'https://www.kas.de/documents/262983/263032/7_file_storage_file_11092_1.pdf/af330abe-4d40-b822-fd75-18384ce9ec15?version=1.0',
    2017: 'https://www.kas.de/documents/268877/268926/7_file_storage_file_23782_1.pdf/4b5bf86d-991e-b23c-8029-7932d03cb8aa?version=1.0',
    2021: 'https://www.kas.de/documents/252038/11055681/Tabellenanhang%2Bzur%2BBundestagswahl%2Bin%2BDeutschland%2B2021.pdf/4c7b6511-c6f1-c035-8593-5e8e850c2154?version=1.0',
    2025: 'https://www.bertelsmann-stiftung.de/fileadmin/files/BSt/Publikationen/GrauePublikationen/EINWURF_01_2026_Waehlerwanderung.pdf',
}
quellen[1998] = quellen[2005] = quellen[1994]

wanderungen = {}
# 1994, 1998, 2005: nur Unionskonto, S. 15. Gegenrichtungen ebenfalls erfasst.
for jahr, ab, zu in [
    (1994, [14249,1527,243,737,209,N,1645], [14249,798,97,1258,26,N,1792]),
    (1998, [12900,2160,170,730,210,N,1320], [12900,810,180,810,120,N,1340]),
    (2005, [12670,960,130,1710,350,N,1440], [12670,1590,270,590,70,N,800]),
]:
    m = pd.DataFrame(N, index=S7, columns=S7)
    m.loc['CDU/CSU'] = ab
    m['CDU/CSU'] = zu
    wanderungen[jahr] = m

# 1998 -> 2002: vollständiger Kern, S. 1. Originaltabelle transponiert.
wanderungen[2002] = t([
    [12690,870,150,810,40,170,1260],
    [1990,13470,1070,610,220,190,1400],
    [150,570,1960,70,100,40,300],
    [830,270,130,1270,20,40,320],
    [90,510,100,40,1220,30,390],
    [480,320,100,140,50,730,930],
    [1450,1340,240,330,130,130,7220],
], S7, S7)
# Zusätzliche demografische Ströme 2002 (nicht im Kern enthalten).
demografie_2002 = pd.DataFrame({
    'Erstwähler_Zugang': [670,920,270,210,90,110,1010],
    'Zugezogene_Zugang': [120,210,60,40,20,20,570],
    'Gestorbene_Abgang': [1210,1100,80,180,130,110,460],
    'Weggezogene_Abgang': [100,120,30,20,30,30,130],
}, index=S7)

# 2005 -> 2009: S. 94–97. Union -> Grüne: 220 laut Grünenkonto,
# Unionskonto druckt 22 (offenkundige Inkonsistenz zu Saldo und Gegenkonto).
wanderungen[2009] = t([
    [10550,460,220,1890,160,210,2040],
    [1340,7650,1370,720,1280,360,2600],
    [170,500,2150,110,270,210,320],
    [750,190,80,2650,60,130,550],
    [120,180,130,80,2570,130,730],
    [190,40,40,100,130,940,350],
    [960,560,290,480,430,300,N],
], S7, S7)

# 2009 -> 2013: PDF S. 13–16. AfD existiert nur als Zielzustand.
wanderungen[2013] = t([
    [11440,710,140,350,110,290,180,390],
    [920,6720,440,50,310,180,180,510],
    [560,990,2200,20,200,90,170,240],
    [2460,580,190,1440,110,430,230,560],
    [230,680,240,20,2550,340,280,560],
    [380,200,60,30,110,410,1080,250],
    [1520,870,200,100,240,210,320,N],
], S7, S8)

# 2013 -> 2017: PDF S. 14–17.
wanderungen[2017] = t([
    [11090,800,330,1620,200,1040,200,1610],
    [820,5920,760,550,700,510,200,1030],
    [300,380,1870,160,330,50,130,330],
    [260,100,50,1220,30,120,40,130],
    [110,270,160,90,1980,420,220,290],
    [60,40,10,80,20,1430,40,270],
    [140,190,90,180,170,730,870,270],
    [1990,1390,560,830,560,1470,430,N],
], S8, S8)

# 2017 -> 2021: PDF S. 12–15.
wanderungen[2021] = t([
    [7770,1990,1050,1320,90,410,590,1010],
    [460,5660,960,340,180,160,360,730],
    [130,700,2510,130,130,20,170,210],
    [830,520,370,2000,50,170,330,440],
    [110,820,610,160,1330,160,330,520],
    [490,420,80,380,70,2950,340,810],
    [100,240,270,90,60,160,960,380],
    [960,1250,510,480,200,630,590,N],
], S8, S8)

# 2021 -> 2025: Bertelsmann/YouGov, Abb. 4–10. Wahlberechtigte 2025.
# Sonstige und Nichtwähler: nur Ströme zu den einzeln ausgewiesenen Parteien.
# BSW war 2021 nicht wählbar, daher keine BSW-Ausgangszeile.
wanderungen[2025] = t([
    [7560,390,210,340,160,1220,210,150,480],
    [2000,5420,780,140,770,910,540,220,590],
    [660,730,3480,70,790,190,180,180,250],
    [1780,240,210,1280,130,880,180,160,250],
    [100,170,120,10,960,210,390,50,130],
    [190,50,10,30,10,3980,80,30,240],
    [400,260,210,70,370,850,340,N,N],
    [1240,760,450,170,610,1920,500,N,N],
], S8, S9)

wanderungen = dict(sorted(wanderungen.items()))

def uebergangsmatrix(m):
    """Nur vollständige Zeilen normieren. Unvollständige bleiben komplett NaN."""
    summen = m.sum(axis=1, skipna=False)
    return m.div(summen.where(summen > 0), axis=0)

P = {jahr: uebergangsmatrix(m) for jahr, m in wanderungen.items()}

for jahr, m in wanderungen.items():
    assert (m.stack().dropna() >= 0).all()
    voll = m.notna().all(axis=1)
    assert np.allclose(P[jahr].loc[voll].sum(axis=1), 1)
    assert P[jahr].loc[~voll].isna().all().all()

if __name__ == '__main__':
    for jahr, m in wanderungen.items():
        print(f'{jahr}: {m.notna().all(axis=1).sum()}/{len(m)} vollständige Ausgangszeilen')
    print('\nBruttoströme 2021 -> 2025 (in 1.000):')
    print(wanderungen[2025].to_string())
    print('\nÜbergangswahrscheinlichkeiten 2021 -> 2025 (Prozent):')
    print((100 * P[2025]).round(2).to_string())

#==================================
# Vorbereitung der Übergangsmatrix
#==================================

P_neu = P[2025].reindex(
    index=S9,
    columns=S9
).copy()

print(P_neu)

#===================================
#Sonstige Parteien
#===================================

fehlend = ["Sonstige", "Nichtwähler"]

referenz = P[2021].loc["Sonstige", fehlend]

P_neu.loc["Sonstige", fehlend] = referenz

bekannt = wanderungen[2025].loc["Sonstige"].dropna()

P_neu.loc["Sonstige", bekannt.index] = (
    bekannt / bekannt.sum()
    * (1 - referenz.sum())
)

#====================================
# Nichtwähler
#====================================

p_bleibt = P[2002].loc[
    "Nichtwähler", "Nichtwähler"
]

alt = wanderungen[2021].loc[
    "Nichtwähler"
].dropna()

p_sonstige = (
    (1 - p_bleibt)
    * alt["Sonstige"] / alt.sum()
)

P_neu.loc["Nichtwähler", "Nichtwähler"] = p_bleibt

P_neu.loc["Nichtwähler", "Sonstige"] = p_sonstige

bekannt = wanderungen[2025].loc[
    "Nichtwähler"
].dropna()

P_neu.loc["Nichtwähler", bekannt.index] = (
    bekannt / bekannt.sum()
    * (1 - p_bleibt - p_sonstige)
)

#==============================
# BSW
#==============================

bsw_bindung = 0.60

herkunft = wanderungen[2025]["BSW"]

P_neu.loc["BSW", herkunft.index] = (
    (1 - bsw_bindung)
    * herkunft / herkunft.sum()
)

P_neu.loc["BSW", "BSW"] = bsw_bindung

#=====================================
# Gewichtete Übergangsmatrix für 2029
#=====================================

P_2029 = P_neu.copy()

gewichte = np.array([1, 2, 3])

for partei in S9[:6]:

    p_bsw = P_neu.loc[partei, "BSW"]

    rest = (
        P_neu.loc[partei, S8]
        / (1 - p_bsw)
    )

    mittel = (
        gewichte[0] * P[2017].loc[partei, S8]
        + gewichte[1] * P[2021].loc[partei, S8]
        + gewichte[2] * rest
    ) / gewichte.sum()

    P_2029.loc[partei, S8] = (
        (1 - p_bsw) * mittel
    )

#===============================
# Kontrolle der Übergangsmatrix
#===============================

assert P_2029.notna().all().all()

assert (P_2029 >= 0).all().all()

assert (P_2029 <= 1).all().all()

assert np.allclose(
    P_2029.sum(axis=1), 1
)

print("Übergangsmatrix ist gültig.")

print((P_2029 * 100).round(2))

plt.figure(figsize=(11, 8))

plt.imshow(
    P_2029 * 100,
    cmap="Blues",
    vmin=0,
    vmax=100
)

plt.colorbar(label="Wahrscheinlichkeit in %")

plt.xticks(
    range(len(S9)),
    S9,
    rotation=45
)

plt.yticks(
    range(len(S9)),
    S9
)

for i in range(len(S9)):
    for j in range(len(S9)):

        wert = P_2029.iloc[i, j] * 100

        plt.text(
            j, i,
            f"{wert:.1f}",
            ha="center",
            va="center",
            color="white" if wert > 50 else "black"
        )

plt.title("Übergangsmatrix für die Bundestagswahl 2029")
plt.xlabel("Zukünftige Wahlentscheidung")
plt.ylabel("Bisherige Wahlentscheidung")
plt.tight_layout()
plt.show()

#===========================================
# Markov-Kette: Wahlergebnisse 2025 -> 2029
#===========================================

print("\nMarkov-Kette: Wahlergebnisse 2025 -> 2029\n")

x_2025 = df.loc[2025, S9]

x_2025 = x_2025 / x_2025.sum()

print(x_2025.round(4))

assert np.isclose(x_2025.sum(), 1)

x_2025 = df.loc[2025, S9]

x_2025 = x_2025 / x_2025.sum()

print("Ausgangsverteilung 2025:")
print((x_2025 * 100).round(2))

assert np.isclose(x_2025.sum(), 1)

x_2029 = x_2025 @ P_2029

print("Modellierte Wählerverteilung 2029:")
print((x_2029 * 100).round(2))

assert np.isclose(x_2029.sum(), 1)

assert (x_2029 >= 0).all()

print("Summe:", x_2029.sum())

prognose_2029 = x_2029.drop("Nichtwähler")

prognose_2029 = (
    prognose_2029 / prognose_2029.sum()
) * 100

print("Modellierte Zweitstimmenanteile 2029:")
print(prognose_2029.round(2))

assert np.isclose(prognose_2029.sum(), 100)

vergleich = pd.DataFrame({
    "2025": wahlergebnisse.loc[2025],
    "2029 (Modell)": prognose_2029
})

vergleich["Differenz"] = (
    vergleich["2029 (Modell)"] - vergleich["2025"]
)

print(vergleich.round(2))

vergleich[["2025", "2029 (Modell)"]].plot(
    kind="bar",
    figsize=(12, 6),
    color=["#808080", "#4084C4"]
)

plt.axhline(
    y=5,
    linestyle="--",
    color="red",
    label="5%-Hürde"
)

plt.title("Bundestagswahl 2025 und Markov-Modell 2029")
plt.xlabel("Partei")
plt.ylabel("Zweitstimmenanteil in %")
plt.xticks(rotation=0)
plt.legend()
plt.grid(axis="y", alpha=0.2)
plt.tight_layout()
plt.show()

#================================================
# Monte Carlo Simulation der Bundestagswahl 2029
#================================================

print("\nMonte Carlo Simulation der Bundestagswahl 2029\n")

anzahl_simulationen = 10000
kappa = 100

simulationen = []

def simuliere_matrix(P, kappa):

    matrix = P.to_numpy(dtype=float)
    P_sim = np.zeros_like(matrix)

    for i in range(len(matrix)):

        zeile = matrix[i]

        positiv = zeile > 0

        alpha = zeile[positiv] * kappa

        P_sim[i, positiv] = rng.dirichlet(alpha)

    return P_sim

start = x_2025.reindex(P_2029.index).to_numpy()

for i in range(anzahl_simulationen):

    # Zufällige Übergangsmatrix
    P_sim = simuliere_matrix(P_2029, kappa)

    # Markov-Berechnung
    x_sim = start @ P_sim

    simulationen.append(x_sim)

simulationen = pd.DataFrame(
    simulationen,
    columns=P_2029.columns
)

print(simulationen)

print(simulationen.shape)

sim_stimmenanteile = simulationen.drop(
    columns="Nichtwähler"
)

sim_stimmenanteile = sim_stimmenanteile.div(
    sim_stimmenanteile.sum(axis=1),
    axis=0
) * 100

print(sim_stimmenanteile.round(2))

assert np.allclose(
    simulationen.sum(axis=1), 1
)

assert np.allclose(
    sim_stimmenanteile.sum(axis=1), 100
)

assert (sim_stimmenanteile >= 0).all().all()

print("Alle Simulationen sind mathematisch gültig.")

mittelwerte = sim_stimmenanteile.mean()

print("Mittelwerte der Monte-Carlo-Simulation:")
print(mittelwerte.round(2))

plt.figure(figsize=(12, 6))

sim_stimmenanteile.boxplot()

plt.axhline(
    y=5,
    linestyle="--",
    color="red",
    label="5%-Hürde"
)

plt.title("Monte-Carlo-Simulation – Bundestagswahlmodell 2029")
plt.xlabel("Partei")
plt.ylabel("Zweitstimmenanteil in %")
plt.legend()
plt.grid(axis="y", alpha=0.2)
plt.tight_layout()
plt.show()

#==========================
# Schritt 7 – Wahlumfragen
#==========================

print("\nAbrufen der aktuellen Wahlumfragen von dawum.de\n")

url = "https://api.dawum.de/newest_surveys.json"

response = requests.get(url, timeout=30)
response.raise_for_status()

umfragedaten = response.json()

print("Letzte Aktualisierung der Datenbank:")
print(umfragedaten["Database"]["Last_Update"])

heute = pd.Timestamp.now(
    tz="Europe/Berlin"
).normalize().tz_localize(None)

zeitgrenze = heute - pd.Timedelta(days=29)

bundestag_id = next(
    i for i, parlament in umfragedaten["Parliaments"].items()
    if parlament["Shortcut"] == "Bundestag"
)

umfragen = []

for umfrage in umfragedaten["Surveys"].values():

    datum = pd.to_datetime(umfrage["Date"])

    befragungsende = pd.to_datetime(
        umfrage["Survey_Period"]["Date_End"],
        errors="coerce"
    )

    if (
        str(umfrage["Parliament_ID"]) == bundestag_id
        and zeitgrenze <= befragungsende <= heute
        and datum <= heute
    ):
        umfragen.append(umfrage)

print("Anzahl der gefundenen Umfragen:", len(umfragen))

neueste_pro_institut = {}

for umfrage in umfragen:

    institut_id = str(umfrage["Institute_ID"])

    if (
        institut_id not in neueste_pro_institut
        or umfrage["Date"] >
        neueste_pro_institut[institut_id]["Date"]
    ):
        neueste_pro_institut[institut_id] = umfrage

print("Anzahl der Institute:", len(neueste_pro_institut))

parteien_umfragen = [
    "CDU/CSU", "SPD", "Grüne", "FDP",
    "Linke", "AfD", "BSW", "Sonstige"
]

umfrage_liste = []

for institut_id, umfrage in neueste_pro_institut.items():

    ergebnis = {
        "Institut": umfragedaten["Institutes"][institut_id]["Name"],
        "Datum": umfrage["Date"],
        "Befragte": umfrage["Surveyed_Persons"]
    }

    for partei_id, wert in umfrage["Results"].items():

        partei = umfragedaten["Parties"][str(partei_id)]["Shortcut"]

        if partei not in parteien_umfragen:
            partei = "Sonstige"

        ergebnis[partei] = ergebnis.get(partei, 0) + float(wert)

    umfrage_liste.append(ergebnis)

df_umfragen = pd.DataFrame(umfrage_liste)

if df_umfragen.empty:
    raise ValueError("Keine aktuellen Umfragen gefunden.")

df_umfragen = df_umfragen.set_index("Institut")

df_umfragen = df_umfragen.reindex(
    columns=["Datum", "Befragte"] + parteien_umfragen
)

print(df_umfragen)

vollstaendige_umfragen = df_umfragen[
    parteien_umfragen
].dropna()

if vollstaendige_umfragen.empty:
    raise ValueError("Keine vollständigen Umfragen vorhanden.")

print(
    "Berücksichtigte Institute:",
    len(vollstaendige_umfragen)
)

print(
    "Ausgeschlossene Institute:",
    len(df_umfragen) - len(vollstaendige_umfragen)
)

umfrage_mittelwert = vollstaendige_umfragen.mean()

print("Durchschnitt der Wahlumfragen:")
print(umfrage_mittelwert.round(2))

print("Summe:", umfrage_mittelwert.sum())

umfrage_std = vollstaendige_umfragen.std()

umfrage_auswertung = pd.DataFrame({
    "Mittelwert": umfrage_mittelwert,
    "Standardabweichung": umfrage_std,
    "Minimum": vollstaendige_umfragen.min(),
    "Maximum": vollstaendige_umfragen.max()
})

print(umfrage_auswertung.round(2))

farben_umfragen = [
    "#222222",
    "#E3000F",
    "#46962B",
    "#FFED00",
    "#BE3075",
    "#009EE0",
    "#792351",
    "#999999"
]

print("\nVisualisierung der Wahlumfragen – Durchschnittswerte\n")

plt.figure(figsize=(12, 6))

balken = plt.bar(
    umfrage_mittelwert.index,
    umfrage_mittelwert.values,
    color=farben_umfragen
)

plt.bar_label(
    balken,
    fmt="%.2f%%",
    padding=3
)

plt.axhline(
    y=5,
    linestyle="--",
    color="red",
    label="5%-Hürde"
)

plt.title("Durchschnitt der Bundestagswahlumfragen zum 10.12.2026")
plt.ylabel("Stimmenanteil in %")
plt.xlabel("Partei")

plt.figtext(
    0.5, 0.01,
    "Daten: dawum.de | ODC-ODbL | Eigene Berechnung",
    ha="center",
    fontsize=9
)

plt.legend()
plt.grid(axis="y", alpha=0.2)
plt.tight_layout(rect=[0, 0.04, 1, 1])
plt.show()


# ==========================================
# Schritt 8 – Historische Wahlergebnisse
# + erwartete Entwicklung aus DAWUM
# ==========================================

# Historische Wahlergebnisse (die hast du schon als DataFrame 'wahlergebnisse')
# Reihen: Jahre
# Spalten: CDU/CSU, SPD, Grüne, FDP, Linke, AfD, BSW, Sonstige

# Aktueller DAWUM-Wahltrend (08.12.2026)
# Quelle: https://dawum.de/Bundestag/

dawum_trend = pd.Series({
    "CDU/CSU": 20.0,
    "SPD": 14.4,
    "Grüne": 14.9,
    "FDP": 4.1,
    "Linke": 9.6,
    "AfD": 28.4,
    "BSW": 3.0,
    "Sonstige": 5.6
}, name=2029)

# Historische Daten kopieren
plot_daten = wahlergebnisse.copy()

# Erwartungswert für 2029 anhängen
plot_daten.loc[2029] = dawum_trend

# Sicherheitshalber Reihenfolge der Spalten festlegen
parteien_plot = [
    "CDU/CSU", "SPD", "Grüne", "FDP",
    "Linke", "AfD", "BSW", "Sonstige"
]

plot_daten = plot_daten[parteien_plot]

# Farben wie bisher
farben = {
    "CDU/CSU": "#222222",
    "SPD": "#E3000F",
    "Grüne": "#46962B",
    "FDP": "#FFED00",
    "Linke": "#BE3075",
    "AfD": "#009EE0",
    "BSW": "#792351",
    "Sonstige": "#999999"
}

print("\nVisualisierung der historischen Wahlergebnisse und des DAWUM-Trends für 2029\n")

plt.figure(figsize=(13, 7))

for partei in parteien_plot:
    x = plot_daten.index.tolist()
    y = plot_daten[partei].tolist()

    # historische Linie bis 2025
    plt.plot(
        x[:-1],
        y[:-1],
        marker="o",
        linewidth=2,
        color=farben[partei],
        label=partei
    )

    # gestrichelte Verbindung von 2025 zu 2029
    plt.plot(
        x[-2:],
        y[-2:],
        marker="o",
        linewidth=2,
        linestyle="--",
        color=farben[partei]
    )

# 5%-Hürde
plt.axhline(
    y=5,
    linestyle="--",
    color="red",
    alpha=0.7,
    label="5%-Hürde"
)

plt.title("Bundestagswahlergebnisse 1990–2025 mit erwarteter Entwicklung (DAWUM-Trend)")
plt.xlabel("Jahr")
plt.ylabel("Zweitstimmenanteil in %")
plt.xticks(plot_daten.index)
plt.grid(alpha=0.2)
plt.legend(ncol=2)
plt.tight_layout()
plt.show()

#====================================================
# Kombinierte Monte-Carlo-Simulation und DAWUM-Trend
#====================================================

print("\nKombination der Monte-Carlo-Simulation mit dem DAWUM-Trend für 2029\n")

umfragen_basis = umfrage_mittelwert.reindex(
    sim_stimmenanteile.columns
)

assert umfragen_basis.notna().all()

umfragen_basis = (
    umfragen_basis / umfragen_basis.sum()
) * 100

print(umfragen_basis.round(2))

gewicht_historisch = 0.25
gewicht_umfragen = 0.75

sim_kombiniert = (
    gewicht_historisch * sim_stimmenanteile
    + gewicht_umfragen * umfragen_basis
)

print(sim_kombiniert.round(2))

mittelwert_kombiniert = sim_kombiniert.mean()
median_kombiniert = sim_kombiniert.median()
std_kombiniert = sim_kombiniert.std()

auswertung_kombiniert = pd.DataFrame({
    "Mittelwert": mittelwert_kombiniert,
    "Median": median_kombiniert,
    "Standardabweichung": std_kombiniert
})

print(auswertung_kombiniert.round(2))

modellvergleich = pd.DataFrame({
    "Wahlergebnis 2025": wahlergebnisse.loc[2025],
    "Historisches Modell": sim_stimmenanteile.mean(),
    "Wahlumfragen": umfragen_basis,
    "Kombiniertes Modell": mittelwert_kombiniert
})

print(modellvergleich.round(2))

print("\nVisualisierung der kombinierten Monte-Carlo-Simulation und DAWUM-Trend\n")

plt.figure(figsize=(12, 6))

sim_kombiniert.boxplot()

plt.axhline(
    y=5,
    linestyle="--",
    color="red",
    label="5%-Hürde"
)

plt.title("Kombiniertes Bundestagswahlmodell 2029")
plt.xlabel("Partei")
plt.ylabel("Zweitstimmenanteil in %")
plt.legend()
plt.grid(axis="y", alpha=0.2)
plt.tight_layout()
plt.show()

plot_daten = wahlergebnisse.copy()

plot_daten.loc[2029] = mittelwert_kombiniert

farben_plot = [
    "#222222", "#E3000F", "#46962B",
    "#FFED00", "#BE3075", "#009EE0",
    "#792351", "#999999"
]

print("\nVisualisierung der historischen Wahlergebnisse und des kombinierten Modells für 2029\n")

plt.figure(figsize=(13, 7))

for partei, farbe in zip(plot_daten.columns, farben_plot):

    plt.plot(
        plot_daten.index[:-1],
        plot_daten[partei].iloc[:-1],
        marker="o",
        color=farbe,
        label=partei
    )

    plt.plot(
        plot_daten.index[-2:],
        plot_daten[partei].iloc[-2:],
        marker="o",
        linestyle="--",
        color=farbe
    )

plt.axhline(
    y=5,
    linestyle="--",
    color="red",
    label="5%-Hürde"
)

plt.title("Bundestagswahlergebnisse 1990–2025 und Modellrechnung 2029")
plt.xlabel("Jahr")
plt.ylabel("Zweitstimmenanteil in %")
plt.xticks(plot_daten.index)
plt.legend()
plt.grid(alpha=0.2)
plt.tight_layout()
plt.show()


# ==========================================
# Schritt 9 – Bootstrap der Wahlumfragen
# ==========================================

# Umfragedaten vorbereiten
umfragen_bootstrap = vollstaendige_umfragen.reindex(
    columns=sim_stimmenanteile.columns
).copy()

# Jede Umfrage auf 100 % normieren
umfragen_bootstrap = umfragen_bootstrap.div(
    umfragen_bootstrap.sum(axis=1),
    axis=0
) * 100

# Kontrolle der Umfragedaten
assert umfragen_bootstrap.notna().all().all()
assert (umfragen_bootstrap >= 0).all().all()

anzahl_institute = len(umfragen_bootstrap)
anzahl_simulationen = len(sim_stimmenanteile)

if anzahl_institute < 2:
    raise ValueError("Zu wenige Institute für Bootstrap.")

# Zufallsgenerator
rng_umfragen = np.random.default_rng(43)

# Bootstrap-Simulation
sim_umfragen = []

for i in range(anzahl_simulationen):

    # Zufällige Auswahl der Institute mit Zurücklegen
    indizes = rng_umfragen.integers(
        0,
        anzahl_institute,
        size=anzahl_institute
    )

    # Bootstrap-Stichprobe
    stichprobe = umfragen_bootstrap.iloc[indizes]

    # Mittelwert der Stichprobe
    mittelwert = stichprobe.mean()

    # Ergebnis speichern
    sim_umfragen.append(mittelwert)

# Ergebnisse in DataFrame umwandeln
sim_umfragen = pd.DataFrame(
    sim_umfragen,
    columns=umfragen_bootstrap.columns,
    index=sim_stimmenanteile.index
)

# ==========================================
# Kombination beider Simulationen
# ==========================================

gewicht_historisch = 0.25
gewicht_umfragen = 0.75

sim_kombiniert = (
    gewicht_historisch * sim_stimmenanteile
    + gewicht_umfragen * sim_umfragen
)

# Kontrolle der Simulationsergebnisse
assert np.allclose(sim_umfragen.sum(axis=1), 100)
assert np.allclose(sim_kombiniert.sum(axis=1), 100)
assert (sim_kombiniert >= 0).all().all()

# ==========================================
# Statistische Auswertung
# ==========================================

mittelwert_kombiniert = sim_kombiniert.mean()
median_kombiniert = sim_kombiniert.median()
std_kombiniert = sim_kombiniert.std()

auswertung_kombiniert = pd.DataFrame({
    "Mittelwert": mittelwert_kombiniert,
    "Median": median_kombiniert,
    "Standardabweichung": std_kombiniert
})

print("\nKombinierte Wahlprognose 2029:")
print(auswertung_kombiniert.round(2))

# ==========================================
# Visualisierung
# ==========================================

plt.figure(figsize=(12, 6))

sim_kombiniert.boxplot()

plt.axhline(
    y=5,
    linestyle="--",
    color="red",
    label="5%-Hürde"
)

plt.title("Kombinierte Monte-Carlo-Simulation 2029 mit Bootstrap")
plt.xlabel("Partei")
plt.ylabel("Zweitstimmenanteil in %")
plt.legend()
plt.grid(axis="y", alpha=0.2)
plt.tight_layout()
plt.show()


# ==========================================
# Schritt 10 – Statistische Auswertung
# ==========================================

anzahl_simulationen = len(sim_kombiniert)

# Statistische Kennzahlen
mittelwert_kombiniert = sim_kombiniert.mean()
median_kombiniert = sim_kombiniert.median()

varianz = sim_kombiniert.var(ddof=1)
standardabweichung = sim_kombiniert.std(ddof=1)

standardfehler = (
    standardabweichung / np.sqrt(anzahl_simulationen)
)

# Zusammenfassung der Ergebnisse
statistische_auswertung = pd.DataFrame({
    "Mittelwert": mittelwert_kombiniert,
    "Median": median_kombiniert,
    "Varianz": varianz,
    "Standardabweichung": standardabweichung,
    "Standardfehler": standardfehler
})

print("\nStatistische Auswertung – Bundestagswahl 2029:")
print(statistische_auswertung.round(4))

# Vergleich der Streuung beider Modelle
vergleich_streuung = pd.DataFrame({
    "Historisches Modell": sim_stimmenanteile.std(),
    "Kombiniertes Modell": sim_kombiniert.std()
})

print("\nVergleich der Standardabweichungen:")
print(vergleich_streuung.round(4))

# Visualisierung
vergleich_streuung.plot(
    kind="bar",
    figsize=(12, 6),
    color=["#3478B5", "#D49B43"]
)

plt.title("Vergleich der Streuung beider Simulationsmodelle")
plt.xlabel("Partei")
plt.ylabel("Standardabweichung in Prozentpunkten")
plt.xticks(rotation=0)
plt.grid(axis="y", alpha=0.2)
plt.tight_layout()
plt.show()


# ==========================================
# Schritt 11 – Konfidenz- und Prognoseintervalle
# ==========================================

# Konfidenzintervalle des Mittelwerts
KI_unten = mittelwert_kombiniert - 1.96 * standardfehler
KI_oben = mittelwert_kombiniert + 1.96 * standardfehler

# Prognoseintervalle anhand der Quantile
PI_unten = sim_kombiniert.quantile(0.025)
PI_oben = sim_kombiniert.quantile(0.975)

# Zusammenfassung der Ergebnisse
intervalle = pd.DataFrame({
    "Mittelwert": mittelwert_kombiniert,
    "Median": median_kombiniert,
    "KI unten": KI_unten,
    "KI oben": KI_oben,
    "PI unten": PI_unten,
    "PI oben": PI_oben
})

print("\nKonfidenz- und Prognoseintervalle:")
print(intervalle.round(2))

# ==========================================
# Visualisierung der Prognoseintervalle
# ==========================================

fehler_unten = median_kombiniert - PI_unten
fehler_oben = PI_oben - median_kombiniert

plt.figure(figsize=(12, 6))

plt.errorbar(
    x=median_kombiniert.index,
    y=median_kombiniert.values,
    yerr=[fehler_unten.values, fehler_oben.values],
    fmt="o",
    color="#3478B5",
    capsize=6,
    markersize=7,
    label="Median und 95%-Prognoseintervall"
)

plt.axhline(
    y=5,
    linestyle="--",
    color="red",
    label="5%-Hürde"
)

plt.title("Bundestagswahl 2029 – Prognoseintervalle")
plt.xlabel("Partei")
plt.ylabel("Zweitstimmenanteil in %")
plt.legend()
plt.grid(axis="y", alpha=0.2)
plt.tight_layout()
plt.show()


# ==========================================
# Schritt 12 – Stabilität und Rechenbudget
# ==========================================

# Bisherige Simulation als Pilotlauf
N_pilot = len(sim_kombiniert)

SE_pilot = sim_kombiniert.std() / np.sqrt(N_pilot)

# Gewünschter Standardfehler in Prozentpunkten
SE_ziel = 0.05

# Notwendiger Simulationsumfang je Partei
N_neu = np.ceil(
    N_pilot * (SE_pilot / SE_ziel)**2
).astype(int).clip(lower=2)

rechenbudget = pd.DataFrame({
    "SE Pilotlauf": SE_pilot,
    "SE Ziel": SE_ziel,
    "Benötigte Simulationen": N_neu
})

print("\nRechenbudget je Partei:")
print(rechenbudget.round(4))

N_empfohlen = N_neu.max()

print("\nEmpfohlener Simulationsumfang:")
print(N_empfohlen)

# ==========================================
# Neuer Hauptlauf zur Überprüfung
# ==========================================

N_haupt = 1000

rng_budget_umfragen = np.random.default_rng(44)

start_budget = x_2025.reindex(P_2029.index).to_numpy()

hauptlauf = []

for i in range(N_haupt):

    # Neue historische Übergangsmatrix
    P_sim = simuliere_matrix(P_2029, kappa)

    x_sim = start_budget @ P_sim

    historisch = pd.Series(
        x_sim,
        index=P_2029.columns
    ).drop("Nichtwähler")

    historisch = historisch / historisch.sum() * 100

    # Neue Bootstrap-Stichprobe der Umfragen
    indizes = rng_budget_umfragen.integers(
        0,
        len(umfragen_bootstrap),
        size=len(umfragen_bootstrap)
    )

    umfragen = umfragen_bootstrap.iloc[indizes].mean()

    # Kombination beider Datenquellen
    kombiniert = (
        gewicht_historisch * historisch
        + gewicht_umfragen * umfragen
    )

    hauptlauf.append(kombiniert)

hauptlauf = pd.DataFrame(hauptlauf)

assert np.allclose(hauptlauf.sum(axis=1), 100)

# Standardfehler des neuen Hauptlaufs
SE_haupt = hauptlauf.std() / np.sqrt(N_haupt)

# Vergleich
stabilitaet = pd.DataFrame({
    "Mittelwert Pilotlauf": sim_kombiniert.mean(),
    "Mittelwert Hauptlauf": hauptlauf.mean(),
    "SE Pilotlauf": SE_pilot,
    "SE Hauptlauf": SE_haupt,
    "Ziel erreicht": SE_haupt <= SE_ziel
})

print("\nStabilität der Simulation:")
print(stabilitaet.round(4))

print("\nGesamte Simulationsdurchläufe:")
print(N_pilot + N_haupt)

if (SE_haupt <= SE_ziel).all():
    print("1.000 Simulationen sind ausreichend.")
else:
    print("Ein größerer Simulationsumfang ist empfehlenswert.")


# ==========================================
# Schritt 13 – Robustheitsanalyse
# ==========================================

N_robust = min(1000, len(sim_umfragen))

parteien_robust = sim_stimmenanteile.columns

umfragen_robust = sim_umfragen.iloc[:N_robust].reindex(
    columns=parteien_robust
).reset_index(drop=True)

start_robust = x_2025.reindex(P_2029.index).to_numpy(
    dtype=float
)

# ==========================================
# Funktion für historische Simulationen
# ==========================================

def simuliere_robustheit(matrix, konzentration):

    matrix = matrix.reindex(
        index=P_2029.index,
        columns=P_2029.columns
    )

    assert matrix.notna().all().all()
    assert (matrix >= 0).all().all()
    assert np.allclose(matrix.sum(axis=1), 1)

    ergebnisse = np.zeros(
        (N_robust, len(matrix.columns))
    )

    for i, zeile in enumerate(matrix.to_numpy()):

        rng_robust = np.random.default_rng(45 + i)

        positiv = zeile > 0

        alpha = zeile[positiv] * konzentration

        ziehungen = rng_robust.dirichlet(
            alpha,
            size=N_robust
        )

        ergebnisse[:, positiv] += (
            start_robust[i] * ziehungen
        )

    ergebnisse = pd.DataFrame(
        ergebnisse,
        columns=matrix.columns
    )

    # Nur gültige Parteistimmen berücksichtigen
    ergebnisse = ergebnisse[parteien_robust]

    ergebnisse = ergebnisse.div(
        ergebnisse.sum(axis=1),
        axis=0
    ) * 100

    return ergebnisse


# Kombination mit den Wahlumfragen
def kombiniere_robustheit(historisch, gewicht_h=0.25):

    return (
        gewicht_h * historisch
        + (1 - gewicht_h) * umfragen_robust
    )


# Basismodell
historisch_basis = simuliere_robustheit(
    P_2029, 100
)

basis_robust = kombiniere_robustheit(
    historisch_basis, 0.25
)

szenarien = {}

# ==========================================
# 13.1 Gewichtung der Datenquellen
# ==========================================

szenarien["Datenquellen"] = {}

for gewicht_h in [1.00, 0.75, 0.50, 0.25, 0.00]:

    name = (
        f"{gewicht_h*100:.0f}:"
        f"{(1-gewicht_h)*100:.0f}"
    )

    szenarien["Datenquellen"][name] = (
        kombiniere_robustheit(
            historisch_basis,
            gewicht_h
        )
    )

# ==========================================
# 13.2 BSW-Wählertreue
# ==========================================

szenarien["BSW-Wählertreue"] = {}

herkunft_bsw = wanderungen[2025]["BSW"]

for bindung in [0.40, 0.60, 0.80]:

    P_bsw = P_2029.copy()

    # Verteilung der abwandernden BSW-Wähler
    P_bsw.loc["BSW", herkunft_bsw.index] = (
        (1 - bindung)
        * herkunft_bsw / herkunft_bsw.sum()
    )

    P_bsw.loc["BSW", "BSW"] = bindung

    historisch_bsw = simuliere_robustheit(
        P_bsw, 100
    )

    szenarien["BSW-Wählertreue"][
        f"{bindung*100:.0f}%"
    ] = kombiniere_robustheit(historisch_bsw)

# ==========================================
# 13.3 Dirichlet-Konzentrationsparameter
# ==========================================

szenarien["Konzentrationsparameter"] = {}

for kappa_test in [30, 100, 300]:

    historisch_kappa = simuliere_robustheit(
        P_2029,
        kappa_test
    )

    szenarien["Konzentrationsparameter"][
        str(kappa_test)
    ] = kombiniere_robustheit(historisch_kappa)

# ==========================================
# 13.4 Historische Matrixgewichtung
# ==========================================

szenarien["Historische Gewichtung"] = {}

gewichtungen_historisch = {
    "1:1:1": np.array([1, 1, 1]),
    "1:2:3": np.array([1, 2, 3]),
    "1:2:4": np.array([1, 2, 4])
}

for name, gewichte_test in gewichtungen_historisch.items():

    P_test = P_2029.copy()

    for partei in S9[:6]:

        p_bsw = P_neu.loc[partei, "BSW"]

        rest = (
            P_neu.loc[partei, S8]
            / (1 - p_bsw)
        )

        mittel = (
            gewichte_test[0] * P[2017].loc[partei, S8]
            + gewichte_test[1] * P[2021].loc[partei, S8]
            + gewichte_test[2] * rest
        ) / gewichte_test.sum()

        P_test.loc[partei, S8] = (
            (1 - p_bsw) * mittel
        )

    historisch_test = simuliere_robustheit(
        P_test, 100
    )

    szenarien["Historische Gewichtung"][name] = (
        kombiniere_robustheit(historisch_test)
    )

# ==========================================
# 13.5 Statistische Auswertung
# ==========================================

robustheit_mittelwerte = {}
robustheit_std = {}
robustheit_intervalle = {}

for parameter, varianten in szenarien.items():

    robustheit_mittelwerte[parameter] = pd.DataFrame({
        name: daten.mean()
        for name, daten in varianten.items()
    })

    robustheit_std[parameter] = pd.DataFrame({
        name: daten.std()
        for name, daten in varianten.items()
    })

    robustheit_intervalle[parameter] = pd.DataFrame({
        name: daten.quantile(0.975)
              - daten.quantile(0.025)
        for name, daten in varianten.items()
    })

    print(f"\nRobustheitsanalyse: {parameter}")

    print("\nMittelwerte:")
    print(robustheit_mittelwerte[parameter].round(2))

    print("\nStandardabweichungen:")
    print(robustheit_std[parameter].round(4))

    print("\nBreite der 95%-Prognoseintervalle:")
    print(robustheit_intervalle[parameter].round(2))

# ==========================================
# 13.6 Sensitivität je Parameter
# ==========================================

sensitivitaet = pd.DataFrame({
    parameter: daten.max(axis=1) - daten.min(axis=1)
    for parameter, daten
    in robustheit_mittelwerte.items()
})

print("\nSensitivität der Parteien in Prozentpunkten:")
print(sensitivitaet.round(2))

# ==========================================
# 13.7 Einzelne Visualisierungen
# ==========================================

parteifarben = {
    "CDU/CSU": "#222222",
    "SPD": "#E3000F",
    "Grüne": "#46962B",
    "FDP": "#FFED00",
    "Linke": "#BE3075",
    "AfD": "#009EE0",
    "BSW": "#792351",
    "Sonstige": "#999999"
}

for parameter in szenarien.keys():

    plt.figure(figsize=(12, 6))

    if parameter == "Konzentrationsparameter":

        daten = robustheit_std[parameter]

        plt.ylabel(
            "Standardabweichung in Prozentpunkten"
        )

    else:

        daten = robustheit_mittelwerte[parameter]

        plt.ylabel("Stimmenanteil in %")

        plt.axhline(
            y=5,
            linestyle="--",
            color="red",
            alpha=0.5,
            label="5%-Hürde"
        )

    for partei in daten.index:

        plt.plot(
            daten.columns,
            daten.loc[partei],
            marker="o",
            color=parteifarben[partei],
            label=partei
        )

    plt.title(f"Robustheitsanalyse – {parameter}")
    plt.xlabel(parameter)
    plt.legend()
    plt.grid(alpha=0.2)
    plt.tight_layout()
    plt.show()


# ==========================================
# Schritt 14 – Backtesting
# ==========================================

stichtag_bt = pd.Timestamp("2022-12-29")
zeitgrenze_bt = stichtag_bt - pd.Timedelta(days=29)

N_bt = 1000

zustaende_bt = S8.copy()

parteien_bt = [
    p for p in zustaende_bt
    if p != "Nichtwähler"
]

# ==========================================
# 14.1 Historische Übergangsmatrix
# ==========================================

P_bt = pd.DataFrame(
    0.0,
    index=zustaende_bt,
    columns=zustaende_bt
)

gewichte_bt = {
    2013: 1,
    2017: 2,
    2021: 3
}

for partei in parteien_bt:

    zeile = pd.Series(
        0.0,
        index=zustaende_bt
    )

    gewichtssumme = 0

    # Sonstige: neueste verfügbare vollständige Zeile
    jahre_bt = (
        {2021: 1}
        if partei == "Sonstige"
        else gewichte_bt
    )

    for jahr, gewicht in jahre_bt.items():

        matrix = P[jahr].reindex(
            index=zustaende_bt,
            columns=zustaende_bt
        )

        werte = matrix.loc[partei]

        if werte.notna().all():

            zeile += gewicht * werte
            gewichtssumme += gewicht

    if gewichtssumme == 0:
        raise ValueError(f"Keine Daten für {partei}")

    P_bt.loc[partei] = zeile / gewichtssumme

# Fehlende Nichtwählerübergänge ergänzen
p_nichtwaehler = P[2002].loc[
    "Nichtwähler", "Nichtwähler"
]

nw_stroeme = wanderungen[2021].loc[
    "Nichtwähler", parteien_bt
]

P_bt.loc["Nichtwähler", parteien_bt] = (
    (1 - p_nichtwaehler)
    * nw_stroeme / nw_stroeme.sum()
)

P_bt.loc["Nichtwähler", "Nichtwähler"] = (
    p_nichtwaehler
)

# Matrix überprüfen
assert P_bt.notna().all().all()
assert (P_bt >= 0).all().all()
assert np.allclose(P_bt.sum(axis=1), 1)

# ==========================================
# 14.2 Ursprüngliches Wahlergebnis 2021
# ==========================================

# Quelle: Bundeswahlleiterin
# Endgültiges Ergebnis vor Teilwiederholung 2024

start_bt = pd.Series({
    "CDU/CSU": 8775471 + 2402827,
    "SPD": 11955434,
    "Grüne": 6852206,
    "FDP": 5319952,
    "Linke": 2270906,
    "AfD": 4803902
}, dtype=float)

start_bt["Sonstige"] = 46442023 - start_bt.sum()

start_bt["Nichtwähler"] = 61181072 - 46854508

start_bt = start_bt.reindex(zustaende_bt)

start_bt = start_bt / start_bt.sum()

# Naives Referenzmodell
naiv_bt = start_bt[parteien_bt]

naiv_bt = naiv_bt / naiv_bt.sum() * 100

# ==========================================
# 14.3 Historische Monte-Carlo-Simulation
# ==========================================

rng_bt = np.random.default_rng(46)

simulationen_bt = np.zeros(
    (N_bt, len(zustaende_bt))
)

for i, zeile in enumerate(P_bt.to_numpy()):

    positiv = zeile > 0

    alpha = zeile[positiv] * 100

    ziehungen = rng_bt.dirichlet(
        alpha,
        size=N_bt
    )

    simulationen_bt[:, positiv] += (
        start_bt.iloc[i] * ziehungen
    )

sim_hist_bt = pd.DataFrame(
    simulationen_bt,
    columns=zustaende_bt
)

sim_hist_bt = sim_hist_bt[parteien_bt]

sim_hist_bt = sim_hist_bt.div(
    sim_hist_bt.sum(axis=1),
    axis=0
) * 100

# ==========================================
# 14.4 Historische Wahlumfragen abrufen
# ==========================================

response_bt = requests.get(
    "https://api.dawum.de/",
    timeout=120
)

response_bt.raise_for_status()

daten_bt = response_bt.json()

bundestag_id_bt = next(
    i for i, parlament
    in daten_bt["Parliaments"].items()
    if parlament["Shortcut"] == "Bundestag"
)

neueste_bt = {}

for umfrage in daten_bt["Surveys"].values():

    datum = pd.to_datetime(
        umfrage["Date"],
        errors="coerce"
    )

    befragungsende = pd.to_datetime(
        umfrage["Survey_Period"]["Date_End"],
        errors="coerce"
    )

    if (
        str(umfrage["Parliament_ID"]) == bundestag_id_bt
        and zeitgrenze_bt <= befragungsende <= stichtag_bt
        and datum <= stichtag_bt
    ):

        institut = str(umfrage["Institute_ID"])

        if (
            institut not in neueste_bt
            or umfrage["Date"] >
            neueste_bt[institut]["Date"]
        ):

            neueste_bt[institut] = umfrage

# ==========================================
# 14.5 Umfragedaten aufbereiten
# ==========================================

aliase_bt = {
    p.casefold(): p for p in parteien_bt
}

aliase_bt.update({
    "union": "CDU/CSU",
    "cdu": "CDU/CSU",
    "csu": "CDU/CSU",
    "die linke": "Linke",
    "bündnis 90/die grünen": "Grüne"
})

umfrage_liste_bt = []

for umfrage in neueste_bt.values():

    ergebnis = {}

    for partei_id, wert in umfrage["Results"].items():

        name = daten_bt["Parties"][
            str(partei_id)
        ]["Shortcut"]

        if wert is None:
            continue

        partei = aliase_bt.get(
            name.strip().casefold(),
            "Sonstige"
        )

        ergebnis[partei] = (
            ergebnis.get(partei, 0) + float(wert)
        )

    umfrage_liste_bt.append(ergebnis)

df_umfragen_bt = pd.DataFrame(
    umfrage_liste_bt
).reindex(
    columns=parteien_bt
).dropna()

if len(df_umfragen_bt) < 2:
    raise ValueError(
        "Zu wenige historische Umfragen vorhanden."
    )

df_umfragen_bt = df_umfragen_bt.div(
    df_umfragen_bt.sum(axis=1),
    axis=0
) * 100

umfrage_mittelwert_bt = df_umfragen_bt.mean()

print("\nHistorische Umfragen:")
print(df_umfragen_bt.round(2))

print("\nUmfragedurchschnitt Dezember 2022:")
print(umfrage_mittelwert_bt.round(2))

# ==========================================
# 14.6 Bootstrap der historischen Umfragen
# ==========================================

rng_umfragen_bt = np.random.default_rng(47)

anzahl_institute_bt = len(df_umfragen_bt)

sim_umfragen_bt = []

for i in range(N_bt):

    indizes = rng_umfragen_bt.integers(
        0,
        anzahl_institute_bt,
        size=anzahl_institute_bt
    )

    stichprobe = df_umfragen_bt.iloc[indizes]

    sim_umfragen_bt.append(stichprobe.mean())

sim_umfragen_bt = pd.DataFrame(
    sim_umfragen_bt,
    columns=parteien_bt
)

# ==========================================
# 14.7 Kombiniertes Modell
# ==========================================

sim_kombiniert_bt = (
    0.25 * sim_hist_bt
    + 0.75 * sim_umfragen_bt
)

assert np.allclose(
    sim_kombiniert_bt.sum(axis=1), 100
)

# ==========================================
# 14.8 Tatsächliches Wahlergebnis 2025
# ==========================================

# Erst jetzt wird das tatsächliche Ergebnis verwendet
tatsaechlich_bt = wahlergebnisse.loc[2025].copy()

# BSW für einen vergleichbaren Parteienstand
# unter Sonstige zusammenfassen
tatsaechlich_bt["Sonstige"] += tatsaechlich_bt["BSW"]

tatsaechlich_bt = tatsaechlich_bt[parteien_bt]

# ==========================================
# 14.9 Vergleich der Prognosen
# ==========================================

vergleich_bt = pd.DataFrame({
    "Tatsächlich 2025": tatsaechlich_bt,
    "Naives Modell": naiv_bt,
    "Historisch": sim_hist_bt.mean(),
    "Umfragen": umfrage_mittelwert_bt,
    "Kombiniert": sim_kombiniert_bt.mean()
})

print("\nBacktesting – Vergleich der Ergebnisse:")
print(vergleich_bt.round(2))

# ==========================================
# 14.10 Prognosefehler berechnen
# ==========================================

fehler_bt = vergleich_bt.drop(
    columns="Tatsächlich 2025"
).sub(
    tatsaechlich_bt,
    axis=0
)

MAE = fehler_bt.abs().mean()

RMSE = np.sqrt(
    (fehler_bt**2).mean()
)

fehler_auswertung = pd.DataFrame({
    "MAE": MAE,
    "RMSE": RMSE
}).sort_values("MAE")

print("\nVergleich der Prognosequalität:")
print(fehler_auswertung.round(3))

# ==========================================
# 14.11 Tatsächliches Ergebnis vs. Prognose
# ==========================================

vergleich_plot = vergleich_bt[
    ["Tatsächlich 2025", "Kombiniert"]
].sort_values("Tatsächlich 2025")

ax = vergleich_plot.plot(
    kind="barh",
    figsize=(12, 6),
    color=["#999999", "#3478B5"],
    width=0.7
)

for balken in ax.containers:

    ax.bar_label(
        balken,
        fmt="%.1f%%",
        padding=3
    )

plt.title("Backtesting – Wahl 2025 und kombinierte Prognose")
plt.xlabel("Zweitstimmenanteil in %")
plt.ylabel("Partei")
plt.xlim(0, vergleich_plot.max().max() * 1.2)
plt.legend()
plt.grid(axis="x", alpha=0.2)

plt.figtext(
    0.5, 0.01,
    "Daten: dawum.de (odbl.dawum.de) | Bundeswahlleiterin",
    ha="center",
    fontsize=9
)

plt.tight_layout(rect=[0, 0.04, 1, 1])
plt.show()

# ==========================================
# 14.12 Einzelne Visualisierung von MAE und RMSE
# ==========================================

for kennzahl in ["MAE", "RMSE"]:

    werte = fehler_auswertung[
        kennzahl
    ].sort_values(ascending=False)

    farben = [
        "#3478B5" if modell == "Kombiniert"
        else "#999999"
        for modell in werte.index
    ]

    plt.figure(figsize=(10, 5))

    balken = plt.barh(
        werte.index,
        werte.values,
        color=farben
    )

    plt.bar_label(
        balken,
        fmt="%.2f",
        padding=5
    )

    plt.title(f"Backtesting – Modellvergleich ({kennzahl})")
    plt.xlabel("Prognosefehler in Prozentpunkten")
    plt.xlim(0, werte.max() * 1.2)
    plt.grid(axis="x", alpha=0.2)
    plt.tight_layout()
    plt.show()


# ==========================================
# Schritt 15 – Abschließende Wahlprognose
# ==========================================

sim_final = sim_kombiniert.copy()

# Abschließende statistische Kennzahlen
prognose_final = pd.DataFrame({
    "Mittelwert": sim_final.mean(),
    "Median": sim_final.median(),
    "PI unten": sim_final.quantile(0.025),
    "PI oben": sim_final.quantile(0.975)
})

# Wahrscheinlichkeit der Überschreitung der 5%-Hürde
prognose_final["P >= 5%"] = (
    (sim_final >= 5).mean() * 100
)

# Wahrscheinlichkeit, stärkste Partei zu werden
einzelparteien = sim_final.drop(columns="Sonstige")

maxima = einzelparteien.eq(
    einzelparteien.max(axis=1),
    axis=0
)

# Bei Gleichstand wird die Wahrscheinlichkeit aufgeteilt
staerkste_partei = maxima.div(
    maxima.sum(axis=1),
    axis=0
).mean() * 100

prognose_final["P stärkste Partei"] = staerkste_partei

# Sonstige sind keine einzelne Partei
prognose_final.loc[
    "Sonstige",
    ["P >= 5%", "P stärkste Partei"]
] = np.nan

print("\nAbschließende Wahlprognose 2029:")
print(prognose_final.round(2))

parteifarben = {
    "CDU/CSU": "#222222",
    "SPD": "#E3000F",
    "Grüne": "#46962B",
    "FDP": "#FFED00",
    "Linke": "#BE3075",
    "AfD": "#009EE0",
    "BSW": "#792351",
    "Sonstige": "#999999",
    "Nichtwähler": "#BBBBBB"
}

# ==========================================
# 15.1 Wahlprognose mit Prognoseintervallen
# ==========================================

plt.figure(figsize=(12, 6))

for partei in prognose_final.index:

    median = prognose_final.loc[partei, "Median"]

    unten = prognose_final.loc[partei, "PI unten"]
    oben = prognose_final.loc[partei, "PI oben"]

    plt.errorbar(
        x=partei,
        y=median,
        yerr=[[median - unten], [oben - median]],
        fmt="o",
        color=parteifarben[partei],
        capsize=6,
        markersize=8
    )

plt.axhline(
    y=5,
    linestyle="--",
    color="red",
    label="5%-Hürde"
)

plt.title("Bundestagswahl 2029 – Finale Modellprognose")
plt.xlabel("Partei")
plt.ylabel("Zweitstimmenanteil in %")
plt.legend()
plt.grid(axis="y", alpha=0.2)
plt.tight_layout()
plt.show()

# ==========================================
# 15.2 Wahrscheinlichkeit der 5%-Hürde
# ==========================================

p_huerde = prognose_final["P >= 5%"].dropna()

plt.figure(figsize=(12, 6))

balken = plt.bar(
    p_huerde.index,
    p_huerde.values,
    color=[parteifarben[p] for p in p_huerde.index]
)

plt.bar_label(
    balken,
    fmt="%.1f%%",
    padding=3
)

plt.ylim(0, 110)
plt.title("Modellwahrscheinlichkeit für mindestens 5 %")
plt.ylabel("Wahrscheinlichkeit in %")
plt.grid(axis="y", alpha=0.2)
plt.tight_layout()
plt.show()

# ==========================================
# 15.3 Wahrscheinlichkeit, stärkste Partei
# zu werden
# ==========================================

p_staerkste = prognose_final[
    "P stärkste Partei"
].dropna()

plt.figure(figsize=(12, 6))

balken = plt.bar(
    p_staerkste.index,
    p_staerkste.values,
    color=[parteifarben[p] for p in p_staerkste.index]
)

plt.bar_label(
    balken,
    fmt="%.1f%%",
    padding=3
)

plt.ylim(0, 110)
plt.title("Modellwahrscheinlichkeit, stärkste Partei zu werden")
plt.ylabel("Wahrscheinlichkeit in %")
plt.grid(axis="y", alpha=0.2)
plt.tight_layout()
plt.show()

# ==========================================
# 15.4 Historische Wahlergebnisse und Prognose
# ==========================================

plot_final = wahlergebnisse.copy()

plot_final.loc[2029] = prognose_final["Mittelwert"]

plt.figure(figsize=(14, 7))

for partei in plot_final.columns:

    # Historische Wahlergebnisse
    plt.plot(
        plot_final.index[:-1],
        plot_final[partei].iloc[:-1],
        marker="o",
        color=parteifarben[partei],
        label=partei
    )

    # Prognose für 2029
    plt.plot(
        plot_final.index[-2:],
        plot_final[partei].iloc[-2:],
        marker="o",
        linestyle="--",
        color=parteifarben[partei]
    )

plt.axhline(
    y=5,
    linestyle=":",
    color="red",
    label="5%-Hürde"
)

plt.axvline(
    x=2025,
    linestyle=":",
    color="grey"
)

plt.title("Bundestagswahlergebnisse 1990–2025 und Prognose 2029")
plt.xlabel("Wahljahr")
plt.ylabel("Zweitstimmenanteil in %")
plt.xticks(plot_final.index)
plt.legend()
plt.grid(alpha=0.2)
plt.tight_layout()
plt.show()

# ==========================================
# 15.5 Sankey-Diagramm mit Matplotlib
# ==========================================

from matplotlib.path import Path
from matplotlib.patches import PathPatch, Rectangle


def sankey_wanderung(
    matrix,
    jahr_alt,
    jahr_neu,
    titel,
    einheit
):

    startparteien = list(matrix.index)
    zielparteien = list(matrix.columns)

    # Fehlende Werte nur für die Darstellung auslassen
    werte = matrix.fillna(0).to_numpy(dtype=float)

    summen_links = werte.sum(axis=1)
    summen_rechts = werte.sum(axis=0)

    abstand = 0.028

    max_knoten = max(
        len(startparteien),
        len(zielparteien)
    )

    skalierung = (
        0.85 - (max_knoten - 1) * abstand
    ) / werte.sum()

    # Vertikale Positionen berechnen
    def positionen(summen):

        position = 0.94
        ergebnis = []

        for summe in summen:

            ergebnis.append(position)

            position -= (
                summe * skalierung + abstand
            )

        return np.array(ergebnis)

    links_oben = positionen(summen_links)
    rechts_oben = positionen(summen_rechts)

    verschiebung_links = links_oben.copy()
    verschiebung_rechts = rechts_oben.copy()

    fig, ax = plt.subplots(figsize=(14, 9))

    x_links = 0.22
    x_rechts = 0.76
    breite = 0.025

    # Wählerströme zeichnen
    for i, startpartei in enumerate(startparteien):

        for j, zielpartei in enumerate(zielparteien):

            wert = werte[i, j]

            if wert <= 0:
                continue

            hoehe = wert * skalierung

            y0 = verschiebung_links[i]
            y1 = verschiebung_rechts[j]

            x0 = x_links + breite
            x1 = x_rechts

            kurve = (x1 - x0) * 0.45

            punkte = [
                (x0, y0),
                (x0 + kurve, y0),
                (x1 - kurve, y1),
                (x1, y1),

                (x1, y1 - hoehe),

                (x1 - kurve, y1 - hoehe),
                (x0 + kurve, y0 - hoehe),
                (x0, y0 - hoehe),

                (x0, y0)
            ]

            codes = [
                Path.MOVETO,
                Path.CURVE4,
                Path.CURVE4,
                Path.CURVE4,
                Path.LINETO,
                Path.CURVE4,
                Path.CURVE4,
                Path.CURVE4,
                Path.CLOSEPOLY
            ]

            pfad = Path(punkte, codes)

            fluss = PathPatch(
                pfad,
                facecolor=parteifarben[startpartei],
                edgecolor="none",
                alpha=0.35
            )

            ax.add_patch(fluss)

            verschiebung_links[i] -= hoehe
            verschiebung_rechts[j] -= hoehe

    # Kurze Einheit für die Beschriftung
    einheit_kurz = (
        " Mio." if "Mio." in einheit else " %"
    )

    # Linke Parteiknoten
    for i, partei in enumerate(startparteien):

        hoehe = summen_links[i] * skalierung

        ax.add_patch(Rectangle(
            (x_links, links_oben[i] - hoehe),
            breite,
            hoehe,
            color=parteifarben[partei]
        ))

        ax.text(
            x_links - 0.015,
            links_oben[i] - hoehe / 2,
            f"{partei} ({summen_links[i]:.2f}{einheit_kurz})",
            ha="right",
            va="center",
            fontsize=10
        )

    # Rechte Parteiknoten
    for j, partei in enumerate(zielparteien):

        hoehe = summen_rechts[j] * skalierung

        ax.add_patch(Rectangle(
            (x_rechts, rechts_oben[j] - hoehe),
            breite,
            hoehe,
            color=parteifarben[partei]
        ))

        ax.text(
            x_rechts + breite + 0.015,
            rechts_oben[j] - hoehe / 2,
            f"{partei} ({summen_rechts[j]:.2f}{einheit_kurz})",
            ha="left",
            va="center",
            fontsize=10
        )

    # Jahreszahlen
    ax.text(
        x_links + breite / 2,
        0.98,
        str(jahr_alt),
        ha="center",
        fontsize=14,
        fontweight="bold"
    )

    ax.text(
        x_rechts + breite / 2,
        0.98,
        str(jahr_neu),
        ha="center",
        fontsize=14,
        fontweight="bold"
    )

    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    plt.title(
        titel,
        fontsize=16,
        pad=20
    )

    plt.tight_layout()
    plt.show()

# ==========================================
# 15.6 Historische Wählerwanderung 2021–2025
# ==========================================

# Umrechnung von Tausend in Millionen Personen
wanderung_hist = wanderungen[2025] / 1000

sankey_wanderung(
    wanderung_hist,
    2021,
    2025,
    "Wählerwanderung 2021–2025 – bekannte Bruttoströme",
    " Mio."
)

# ==========================================
# 15.7 Modellierte Wählerwanderung 2025–2029
# ==========================================

# Ausgangsverteilung an Matrix anpassen
ausgang = x_2025.reindex(P_2029.index)

# Wählerströme aus der Markov-Kette berechnen
wanderung_prognose = P_2029.mul(
    ausgang,
    axis=0
) * 100

assert np.isclose(
    wanderung_prognose.to_numpy().sum(), 100
)

sankey_wanderung(
    wanderung_prognose,
    2025,
    2029,
    "Modellierte Wählerwanderung 2025–2029 (Markov-Modell)",
    " % der Modellpopulation"
)


