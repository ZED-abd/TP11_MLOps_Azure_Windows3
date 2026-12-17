"""Estime le cout de calcul de scenarios Azure ML (seul le calcul est compte).
Prix a l'heure, region westeurope, Linux : a reverifier dans la calculatrice de prix Azure."""
DS3_V2 = 0.272        # USD / h, Standard_DS3_v2 (4 coeurs, 14 Go)
DS3_V2_BASSE = 0.054  # USD / h, la meme machine en priorite basse (low priority)
NC6S_V3 = 3.823       # USD / h, GPU V100
CREDIT = 100.0        # credit Azure for Students, a utiliser en 12 mois

SCENARIOS = [
    ("TP11 : 2 jobs de 30 min + bleu 3 h + vert 1 h", (0.5 + 0.5 + 3 + 1) * DS3_V2),
    ("Les 2 memes jobs en priorite basse", (0.5 + 0.5) * DS3_V2_BASSE),
    ("Cluster min_instances=0, 20 jobs de 30 min / mois", 20 * 0.5 * DS3_V2),
    ("Cluster min_instances=1 laisse allume un mois", 730 * DS3_V2),
    ("Endpoint oublie un mois (1 instance DS3_v2)", 730 * DS3_V2),
    ("Bleu + vert oublies un mois", 2 * 730 * DS3_V2),
    ("Une heure de GPU NC6s_v3", NC6S_V3),
]
for nom, cout in SCENARIOS:
    print(f"{nom:52} {cout:8.2f} USD   ({cout / CREDIT:6.1%} du credit)")
