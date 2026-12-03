
import numpy as np
import matplotlib.pyplot as plt

# ==================================================
# 1. GRUNDEINSTELLUNGEN
# ==================================================

rng = np.random.default_rng(42)

parteien = ["A", "B", "C", "D", "E"]

basis = np.array([0.35, 0.28, 0.20, 0.12, 0.05])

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
