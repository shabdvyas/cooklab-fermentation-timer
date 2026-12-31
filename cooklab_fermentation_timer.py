"""CookLab Fermentation Timer - temperature-adjusted ferment schedules."""
from dataclasses import dataclass
from datetime import datetime, timedelta

@dataclass
class Ferment:
    name: str
    base_hours: float      # duration at the reference temperature
    ref_temp_c: float = 24.0
    q10: float = 2.0       # rate roughly doubles per +10 C
    stages: tuple = ()     # (fraction_of_total, instruction)

FERMENTS = [
    Ferment("Sourdough bulk ferment", 5, 24, 2.0,
            ((0.0, "Mix and rest"), (0.25, "Stretch and fold #1"),
             (0.5, "Stretch and fold #2"), (1.0, "Shape the loaf"))),
    Ferment("Yoghurt incubation", 8, 43, 1.6,
            ((0.0, "Inoculate warm milk"), (0.7, "Check set, do not stir"),
             (1.0, "Chill to stop fermentation"))),
    Ferment("Kimchi (room temp phase)", 48, 20, 2.0,
            ((0.0, "Pack jars, press below brine"), (0.5, "Taste for tang"),
             (1.0, "Move to fridge"))),
    Ferment("Kombucha first ferment", 168, 24, 1.8,
            ((0.0, "Add SCOBY and starter tea"), (0.6, "Start tasting daily"),
             (1.0, "Bottle for second ferment"))),
]

def adjusted_hours(ferment, kitchen_temp_c):
    """Q10 model: warmer kitchen -> faster ferment -> fewer hours."""
    rate_factor = ferment.q10 ** ((kitchen_temp_c - ferment.ref_temp_c) / 10)
    return ferment.base_hours / rate_factor

def schedule(ferment, kitchen_temp_c, start):
    hours = adjusted_hours(ferment, kitchen_temp_c)
    print(f"\n{ferment.name} at {kitchen_temp_c} C: about {hours:.1f} hours")
    for fraction, instruction in ferment.stages:
        when = start + timedelta(hours=hours * fraction)
        print(f"  {when:%a %H:%M}  (+{hours * fraction:5.1f} h)  {instruction}")
    return hours

def readiness(ferment, kitchen_temp_c, elapsed_hours):
    target = adjusted_hours(ferment, kitchen_temp_c)
    ratio = elapsed_hours / target
    if ratio < 0.8:
        return f"under-fermented ({ratio:.0%} of the way) - wait longer"
    if ratio <= 1.15:
        return f"ready ({ratio:.0%} of target time) - proceed now"
    return f"likely over-fermented ({ratio:.0%} of target) - chill/use immediately"

def main():
    start = datetime(2026, 12, 30, 9, 0)
    print("Fermentation schedules starting", start.strftime("%a %d %b %H:%M"))
    for ferment in FERMENTS:
        schedule(ferment, kitchen_temp_c=28, start=start)
    print("\nReadiness checks at 28 C:")
    dough = FERMENTS[0]
    for elapsed in (2, 3.5, 6):
        print(f"  Sourdough after {elapsed} h: {readiness(dough, 28, elapsed)}")
    print("\nCold kitchen (18 C) vs warm (30 C) for sourdough:")
    for temp in (18, 24, 30):
        print(f"  {temp} C -> {adjusted_hours(dough, temp):.1f} hours")

if __name__ == "__main__":
    main()
