
import numpy as np
import matplotlib.pyplot as plt

# ==================================================
# 1. GRUNDEINSTELLUNGEN
# ==================================================

rng = np.random.default_rng(42)

parteien = ["A", "B", "C", "D", "E"]

basis = np.array([0.35, 0.30, 0.17, 0.13, 0.05])

anzahl_wahlkreise = 100
waehler_pro_wahlkreis = 1000
anzahl_sitze = 100
anzahl_simulationen = 1000

# ==================================================
# 2. D'HONDT-VERFAHREN
# ==================================================

def dhondt(stimmen, sitze, sperrklausel=0.0):

    ergebnis = np.zeros(len(stimmen), dtype=int)

    anteile = stimmen / stimmen.sum()
    zugelassen = anteile >= sperrklausel

    if not np.any(zugelassen):
        raise ValueError("Keine Partei erreicht die Sperrklausel.")

    for _ in range(sitze):

        quotienten = np.where(
            zugelassen,
            stimmen / (ergebnis + 1),
            -1
        )

        gewinner = np.argmax(quotienten)
        ergebnis[gewinner] += 1

    return ergebnis


# ==================================================
# 3. ZUFÄLLIGE WAHLERGEBNISSE GENERIEREN
# ==================================================

def generiere_wahl():

    # Zufällige Stimmenanteile für 100 Wahlkreise
    anteile = rng.dirichlet(
        basis * 30,
        size=anzahl_wahlkreise
    )

    # Pro Wahlkreis 1000 Stimmen generieren
    stimmen = np.array([
        rng.multinomial(waehler_pro_wahlkreis, p)
        for p in anteile
    ])

    return stimmen


# ==================================================
# 4. DREI WAHLSYSTEME BERECHNEN
# ==================================================

def berechne_wahlsysteme(stimmen, sperrklausel=0.0):

    gesamt = stimmen.sum(axis=0)

    # A: Verhältniswahl
    a = dhondt(
        gesamt,
        anzahl_sitze,
        sperrklausel
    )

    # B: Mehrheitswahl
    gewinner = np.argmax(stimmen, axis=1)

    b = np.bincount(
        gewinner,
        minlength=len(parteien)
    )

    # C: Gemischtes Wahlsystem
    # 50 Direktmandate + 50 Listenmandate

    ausgewaehlte_wahlkreise = np.arange(0, 100, 2)

    direkt = np.bincount(
        gewinner[ausgewaehlte_wahlkreise],
        minlength=len(parteien)
    )

    liste = dhondt(
        gesamt,
        50,
        sperrklausel
    )

    c = direkt + liste

    return a, b, c


# ==================================================
# 5. MONTE-CARLO-SIMULATION
# ==================================================

ergebnisse = {
    "Verhältniswahl ohne Hürde": [],
    "Verhältniswahl mit 5%": [],
    "Mehrheitswahl": [],
    "Gemischt ohne Hürde": [],
    "Gemischt mit 5%": []
}

stimmen_ergebnisse = []

for i in range(anzahl_simulationen):

    # Ein Wahlergebnis für alle Modelle
    stimmen = generiere_wahl()

    gesamt = stimmen.sum(axis=0)
    stimmen_ergebnisse.append(gesamt)

    # Ohne Sperrklausel
    a_ohne, b, c_ohne = berechne_wahlsysteme(
        stimmen,
        sperrklausel=0.0
    )

    # Mit 5%-Sperrklausel
    a_mit, _, c_mit = berechne_wahlsysteme(
        stimmen,
        sperrklausel=0.05
    )

    ergebnisse["Verhältniswahl ohne Hürde"].append(a_ohne)
    ergebnisse["Verhältniswahl mit 5%"].append(a_mit)
    ergebnisse["Mehrheitswahl"].append(b)
    ergebnisse["Gemischt ohne Hürde"].append(c_ohne)
    ergebnisse["Gemischt mit 5%"].append(c_mit)


# In NumPy-Arrays umwandeln
for name in ergebnisse:
    ergebnisse[name] = np.array(ergebnisse[name])

stimmen_ergebnisse = np.array(stimmen_ergebnisse)

print("Simulationen abgeschlossen:", anzahl_simulationen)


# ==================================================
# 6. STATISTISCHE AUSWERTUNG
# ==================================================

print("\nDURCHSCHNITTLICHE SITZVERTEILUNG\n")

mittelwerte = {}

for name, daten in ergebnisse.items():

    mittelwerte[name] = daten.mean(axis=0)

    print(name)

    for i, partei in enumerate(parteien):
        print(
            f"Partei {partei}: "
            f"{mittelwerte[name][i]:.2f} Sitze"
        )

    print()


# Vergleich der Sperrklausel bei Verhältniswahl
differenz = (
    mittelwerte["Verhältniswahl mit 5%"]
    - mittelwerte["Verhältniswahl ohne Hürde"]
)

print("EINFLUSS DER 5%-SPERRKLAUSEL\n")

for i, partei in enumerate(parteien):
    print(
        f"Partei {partei}: "
        f"{differenz[i]:+.2f} Sitze"
    )



# ==================================================
# 7. VISUALISIERUNG
# ==================================================

import matplotlib.pyplot as plt
import numpy as np

x = np.arange(len(parteien))
breite = 0.16

plt.figure(figsize=(13, 7))

modelle = list(mittelwerte.keys())

for i, modell in enumerate(modelle):
    plt.bar(
        x + (i - 2) * breite,
        mittelwerte[modell],
        breite,
        label=modell
    )

plt.xticks(x, parteien)
plt.xlabel("Partei")
plt.ylabel("Durchschnittliche Anzahl der Sitze")
plt.title("Vergleich der Wahlsysteme mit und ohne Sperrklausel")

plt.legend()
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.show()



# Sitzdifferenz für Partei E je Simulation

ohne = ergebnisse["Verhältniswahl ohne Hürde"][:, 4]
mit = ergebnisse["Verhältniswahl mit 5%"][:, 4]

differenzen = mit - ohne

# Kumulativen Durchschnitt berechnen
simulationen = np.arange(1, anzahl_simulationen + 1)

laufender_mittelwert = (
    np.cumsum(differenzen) / simulationen
)

plt.figure(figsize=(11, 6))

plt.plot(
    simulationen,
    laufender_mittelwert,
    label="Durchschnittliche Sitzdifferenz"
)

plt.axhline(0, linestyle="--", color="gray")

plt.xlabel("Anzahl der Simulationen")
plt.ylabel("Durchschnittliche Sitzdifferenz")
plt.title("Einfluss der 5%-Hürde auf Partei E")

plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.show()


# ==================================================
# 8. DISPROPORTIONALITÄT (GALLAGHER-INDEX)
# ==================================================

def gallagher(stimmen, sitze):
    stimmenanteile = stimmen / stimmen.sum() * 100
    sitzanteile = sitze / sitze.sum() * 100

    differenzen = sitzanteile - stimmenanteile

    return np.sqrt(0.5 * np.sum(differenzen ** 2))


gallagher_ergebnisse = {}

for name, daten in ergebnisse.items():

    werte = []

    for i in range(anzahl_simulationen):
        g = gallagher(
            stimmen_ergebnisse[i],
            daten[i]
        )
        werte.append(g)

    gallagher_ergebnisse[name] = np.array(werte)


print("\nDURCHSCHNITTLICHER GALLAGHER-INDEX\n")

for name, werte in gallagher_ergebnisse.items():
    print(f"{name}: {werte.mean():.3f}")


# Visualisierung

namen = list(gallagher_ergebnisse.keys())

durchschnitte = [
    gallagher_ergebnisse[name].mean()
    for name in namen
]

plt.figure(figsize=(11, 6))

plt.bar(namen, durchschnitte)

plt.ylabel("Durchschnittlicher Gallagher-Index")
plt.title("Disproportionalität der Wahlsysteme")
plt.xticks(rotation=25, ha="right")
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.show()


# ==================================================
# 9. STANDARDERROR UND KONFIDENZINTERVALLE
# ==================================================

from math import sqrt

def statistik(werte):
    werte = np.asarray(werte, dtype=float)

    n = len(werte)
    mittelwert = np.mean(werte)

    standardabweichung = np.std(werte, ddof=1)

    se = standardabweichung / sqrt(n)

    untergrenze = mittelwert - 1.96 * se
    obergrenze = mittelwert + 1.96 * se

    return mittelwert, se, untergrenze, obergrenze


print("\n95%-KONFIDENZINTERVALLE\n")

for name, werte in gallagher_ergebnisse.items():

    mw, se, unten, oben = statistik(werte)

    print(name)
    print(f"  Mittelwert: {mw:.3f}")
    print(f"  Standardfehler: {se:.3f}")
    print(f"  95%-KI: [{unten:.3f}; {oben:.3f}]")
    print()


# Gepaarten Vergleich der 5%-Hürde auswerten

differenzen = (
    gallagher_ergebnisse["Verhältniswahl mit 5%"]
    - gallagher_ergebnisse["Verhältniswahl ohne Hürde"]
)

mw, se, unten, oben = statistik(differenzen)

print("EINFLUSS DER 5%-HÜRDE AUF DEN GALLAGHER-INDEX")
print(f"Mittlere Differenz: {mw:+.3f}")
print(f"Standardfehler: {se:.3f}")
print(f"95%-KI: [{unten:.3f}; {oben:.3f}]")


# Konfidenzintervalle visualisieren

namen = list(gallagher_ergebnisse.keys())

mittel = []
fehler = []

for name in namen:
    mw, se, _, _ = statistik(gallagher_ergebnisse[name])

    mittel.append(mw)
    fehler.append(1.96 * se)

plt.figure(figsize=(11, 6))

plt.errorbar(
    range(len(namen)),
    mittel,
    yerr=fehler,
    fmt="o",
    capsize=5
)

plt.xticks(range(len(namen)), namen, rotation=25, ha="right")
plt.ylabel("Gallagher-Index")
plt.title("Geschätzte Disproportionalität mit 95%-Intervallen")
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.show()


# ==================================================
# 10. ROBUSTHEITSANALYSE
# ==================================================

konzentrationen = [15, 60]
sperrklauseln = [0.0, 0.05]

robustheit = {}

for konzentration in konzentrationen:

    # Eigener Zufallsstrom pro Konzentrationsmodell
    rng_robust = np.random.default_rng(
        2026 + konzentration
    )

    # Ergebnisse für beide Sperrklauseln
    for huerde in sperrklauseln:
        robustheit[(konzentration, huerde)] = []

    for _ in range(anzahl_simulationen):

        # Wahlkreise mit veränderter Streuung
        anteile = rng_robust.dirichlet(
            basis * konzentration,
            size=anzahl_wahlkreise
        )

        stimmen = np.array([
            rng_robust.multinomial(
                waehler_pro_wahlkreis, p
            )
            for p in anteile
        ])

        gesamt = stimmen.sum(axis=0)

        # Beide Hürden auf dieselbe Wahl anwenden
        for huerde in sperrklauseln:

            sitze = dhondt(
                gesamt,
                anzahl_sitze,
                sperrklausel=huerde
            )

            index = gallagher(gesamt, sitze)

            robustheit[(konzentration, huerde)].append(
                index
            )


# In Arrays umwandeln
for schluessel in robustheit:
    robustheit[schluessel] = np.array(
        robustheit[schluessel]
    )


# Ergebnisse ausgeben
print("\nROBUSTHEITSANALYSE\n")

for konzentration in konzentrationen:
    for huerde in sperrklauseln:

        werte = robustheit[(konzentration, huerde)]
        mw, se, unten, oben = statistik(werte)

        print(
            f"Konzentration: {konzentration}, "
            f"Sperrklausel: {huerde:.0%}"
        )
        print(f"Gallagher-Index: {mw:.3f}")
        print(f"95%-KI: [{unten:.3f}; {oben:.3f}]")
        print()


# Wechselwirkung berechnen:
# Wie verändert sich der Effekt der 5%-Hürde
# zwischen den beiden Konzentrationsmodellen?

effekt_15 = (
    robustheit[(15, 0.05)]
    - robustheit[(15, 0.0)]
)

effekt_60 = (
    robustheit[(60, 0.05)]
    - robustheit[(60, 0.0)]
)

wechselwirkung = effekt_60.mean() - effekt_15.mean()

# Da die beiden Konzentrationsmodelle getrennte
# Simulationsfolgen verwenden:
se_wechselwirkung = np.sqrt(
    np.var(effekt_15, ddof=1) / anzahl_simulationen
    + np.var(effekt_60, ddof=1) / anzahl_simulationen
)

print("WECHSELWIRKUNG")
print(f"Geschätzter Effekt: {wechselwirkung:+.3f}")
print(f"Standardfehler: {se_wechselwirkung:.3f}")


# Visualisierung
plt.figure(figsize=(10, 6))

for huerde in sperrklauseln:

    werte = [
        robustheit[(k, huerde)].mean()
        for k in konzentrationen
    ]

    plt.plot(
        konzentrationen,
        werte,
        marker="o",
        label=f"Sperrklausel {huerde:.0%}"
    )

plt.xlabel("Konzentration der Dirichlet-Verteilung")
plt.ylabel("Durchschnittlicher Gallagher-Index")
plt.title("Robustheit gegenüber regionalen Unterschieden")
plt.xticks(konzentrationen)
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.show()


# ==================================================
# 11. MARKOV-KETTEN: MEHRERE WAHLPERIODEN
# ==================================================

# Übergangsmatrix
P = np.array([
    [0.85, 0.08, 0.04, 0.02, 0.01],
    [0.07, 0.85, 0.05, 0.02, 0.01],
    [0.04, 0.05, 0.85, 0.04, 0.02],
    [0.03, 0.03, 0.05, 0.85, 0.04],
    [0.02, 0.02, 0.05, 0.06, 0.85]
])

assert np.allclose(P.sum(axis=1), 1)

anzahl_perioden = 10
anzahl_pfade = 1000
modell_waehler = 100000

rng_markov = np.random.default_rng(2026)


# --------------------------------------------------
# Parteipräferenzen weiterentwickeln
# --------------------------------------------------

def naechste_praeferenzen(anzahlen, generator):

    neue_anzahlen = np.zeros(
        len(parteien), dtype=int
    )

    for i, anzahl in enumerate(anzahlen):

        wechsel = generator.multinomial(
            int(anzahl), P[i]
        )

        neue_anzahlen += wechsel

    return neue_anzahlen


# --------------------------------------------------
# Wahl mit aktuellen Präferenzen erzeugen
# --------------------------------------------------

def generiere_periodenwahl(anteile, generator):

    regionale_anteile = generator.dirichlet(
        anteile * 30,
        size=anzahl_wahlkreise
    )

    stimmen = np.array([
        generator.multinomial(
            waehler_pro_wahlkreis, p
        )
        for p in regionale_anteile
    ])

    return stimmen


# --------------------------------------------------
# Simulation mehrerer Wahlperioden
# --------------------------------------------------

stimmen_pfade = np.zeros(
    (anzahl_pfade, anzahl_perioden, len(parteien))
)

sitze_pfade = {
    name: np.zeros(
        (anzahl_pfade, anzahl_perioden, len(parteien))
    )
    for name in namen
}

gallagher_pfade = {
    name: np.zeros((anzahl_pfade, anzahl_perioden))
    for name in namen
}


for pfad in range(anzahl_pfade):

    # Jeder Pfad beginnt mit derselben Basisverteilung
    anzahlen = rng_markov.multinomial(
        modell_waehler, basis
    )

    for periode in range(anzahl_perioden):

        if periode > 0:
            anzahlen = naechste_praeferenzen(
                anzahlen, rng_markov
            )

        anteile = anzahlen / anzahlen.sum()

        stimmen = generiere_periodenwahl(
            anteile, rng_markov
        )

        gesamt = stimmen.sum(axis=0)

        stimmen_pfade[pfad, periode] = (
            gesamt / gesamt.sum()
        )

        a_ohne, b, c_ohne = berechne_wahlsysteme(
            stimmen, sperrklausel=0.0
        )

        a_mit, _, c_mit = berechne_wahlsysteme(
            stimmen, sperrklausel=0.05
        )

        sitzwerte = [
            a_ohne, a_mit, b, c_ohne, c_mit
        ]

        for name, sitze in zip(namen, sitzwerte):

            sitze_pfade[name][pfad, periode] = sitze

            gallagher_pfade[name][pfad, periode] = (
                gallagher(gesamt, sitze)
            )


print("\nMARKOV-SIMULATION ABGESCHLOSSEN")
print("Unabhängige Pfade:", anzahl_pfade)
print("Wahlperioden je Pfad:", anzahl_perioden)


# ==================================================
# 12. AUSWERTUNG DER MARKOV-SIMULATION
# ==================================================

perioden = np.arange(1, anzahl_perioden + 1)

mittlere_stimmen = stimmen_pfade.mean(axis=0) * 100

print("\nDURCHSCHNITTLICHE STIMMENANTEILE\n")

for t in range(anzahl_perioden):

    print(f"Wahlperiode {t + 1}")

    for i, partei in enumerate(parteien):
        print(
            f"Partei {partei}: "
            f"{mittlere_stimmen[t, i]:.2f}%"
        )

    print()


# ==================================================
# 13. VISUALISIERUNGEN DER MARKOV-KETTEN
# ==================================================

# Diagramm 6: Entwicklung der Stimmenanteile

plt.figure(figsize=(11, 6))

for i, partei in enumerate(parteien):

    plt.plot(
        perioden,
        mittlere_stimmen[:, i],
        marker="o",
        label=f"Partei {partei}"
    )

plt.xlabel("Wahlperiode")
plt.ylabel("Durchschnittlicher Stimmenanteil (%)")
plt.title("Entwicklung der Parteipräferenzen")
plt.xticks(perioden)
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.show()


# Diagramm 7: Entwicklung der Disproportionalität

plt.figure(figsize=(11, 6))

for name in namen:

    mittel = gallagher_pfade[name].mean(axis=0)

    plt.plot(
        perioden,
        mittel,
        marker="o",
        label=name
    )

plt.xlabel("Wahlperiode")
plt.ylabel("Durchschnittlicher Gallagher-Index")
plt.title("Disproportionalität über mehrere Wahlperioden")
plt.xticks(perioden)
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.show()


# Diagramm 8: Durchschnittliche Sitze von Partei E

plt.figure(figsize=(11, 6))

for name in namen:

    mittel = sitze_pfade[name].mean(axis=0)

    plt.plot(
        perioden,
        mittel[:, 4],
        marker="o",
        label=name
    )

plt.xlabel("Wahlperiode")
plt.ylabel("Durchschnittliche Sitze von Partei E")
plt.title("Partei E im Vergleich der Wahlsysteme")
plt.xticks(perioden)
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.show()


# ==================================================
# EINZELNE WAHLERGEBNISSE BETRACHTEN
# ==================================================

wahl_nummer = 575  # Gewünschte Simulation

index = wahl_nummer - 1

stimmen = stimmen_ergebnisse[index]
stimmenanteile = stimmen / stimmen.sum() * 100

print(f"\nERGEBNIS DER SIMULATION {wahl_nummer}\n")

for i, partei in enumerate(parteien):
    print(
        f"Partei {partei}: "
        f"{stimmen[i]} Stimmen "
        f"({stimmenanteile[i]:.2f}%)"
    )

print("\nSITZVERTEILUNGEN\n")

for name, daten in ergebnisse.items():
    print(f"{name}: {daten[index]}")


# Visualisierung einer einzelnen Wahl

x = np.arange(len(parteien))
breite = 0.16

plt.figure(figsize=(13, 7))

for i, (name, daten) in enumerate(ergebnisse.items()):
    plt.bar(
        x + (i - 2) * breite,
        daten[index],
        breite,
        label=name
    )

plt.xticks(x, parteien)
plt.xlabel("Partei")
plt.ylabel("Anzahl der Sitze")
plt.title(f"Sitzverteilung der Simulation {wahl_nummer}")

plt.legend()
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.show()
