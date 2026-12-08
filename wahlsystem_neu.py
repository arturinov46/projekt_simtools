import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)

#=======================================================
# Historische Daten der Bundestagswahlen in Deutschland
#=======================================================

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

zustaende = parteien + ["Nichtwähler", "Ungültige"]

kontrolle = (
    df[zustaende].sum(axis=1)
    == df["Wahlberechtigte"]
)

print(kontrolle)

#==================================================
# Berechnung der prozentualen Anteile der Parteien
#==================================================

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

