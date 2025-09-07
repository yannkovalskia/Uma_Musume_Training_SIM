import random
import matplotlib.pyplot as plt
import pandas as pd
TURNS = 10
START_ENERGY = 100
ENERGY_LOW_THRESHOLD = 30
FAIL_BONUS_RANGE = (0.23, 0.40)
MOOD_PROBS = {
    "awful": 0.05,
    "bad":   0.15,
    "normal":0.40,
    "good":  0.25,
    "great": 0.15,
}

BASE_FAIL = {"speed":0.08,"stamina":0.08,"power":0.10,"guts":0.12,"wit":0.07}
BASE_GAIN = {"speed":18,"stamina":16,"power":15,"guts":13,"wit":10}
ENERGY_COST = {"speed":16,"stamina":18,"power":20,"guts":16,"wit":12}
MOOD_FAIL_MOD = {"awful":None,"bad":0.10,"normal":0,"good":-0.05,"great":-0.10}
MOOD_GAIN_MULT = {"awful":0,"bad":0.9,"normal":1,"good":1.05,"great":1.1}

def draw_mood():
    r = random.random()
    acc = 0
    for m,p in MOOD_PROBS.items():
        acc += p
        if r <= acc:
            return m
    return "normal"

def failure_prob(opt, energy, mood):
    if MOOD_FAIL_MOD[mood] is None: return 1.0
    p = BASE_FAIL[opt] + MOOD_FAIL_MOD[mood]
    if energy < ENERGY_LOW_THRESHOLD:
        p += random.uniform(*FAIL_BONUS_RANGE)
    return max(0.0, min(0.95, p))

def gain_stat(opt, energy, mood, success):
    if not success: return 0
    ef = 0.5 + 0.5*energy/100
    return BASE_GAIN[opt] * ef * MOOD_GAIN_MULT[mood] * random.uniform(0.9,1.1)

def rest_recovery():
    return random.uniform(25,40)

stats = {"speed":0,"stamina":0,"power":0,"guts":0,"wit":0}
energy = START_ENERGY
log = []

for t in range(1, TURNS+1):
    mood = draw_mood()
    print(f"\nTurn {t} | Mood: {mood} | Energy: {energy:.1f}")
    print("Stats:", {k:round(v,1) for k,v in stats.items()})

    if mood == "awful":
        print("Mood awful → cuma bisa REST")
        choice = "rest"
    else:
        choice = input("Pilih aksi (speed/stamina/power/guts/wit/rest): ").strip().lower()
        if choice not in ["speed","stamina","power","guts","wit","rest"]:
            print("Pilihan salah, otomatis REST")
            choice = "rest"

    if choice == "rest":
        rec = rest_recovery()
        energy = min(100, energy + rec)
        print(f"Rest! Energy pulih +{rec:.1f} → {energy:.1f}")
        log.append({"Turn":t,"Mood":mood,"Action":"rest","Energy":energy,**stats})
    else:
        fail_p = failure_prob(choice, energy, mood)
        success = random.random() > fail_p
        gain = gain_stat(choice, energy, mood, success)
        energy = max(0, energy - ENERGY_COST[choice])
        if success:
            stats[choice] += gain
            print(f"Training {choice} SUKSES! +{gain:.1f} → total {stats[choice]:.1f}")
        else:
            print(f"Training {choice} GAGAL!")
        log.append({"Turn":t,"Mood":mood,"Action":choice,"Success":success,
                    "Gain":round(gain,1),"Energy":energy,**stats})

# --- HASIL ---
print("\n=== Hasil Akhir ===")
print("Stats:", {k:round(v,1) for k,v in stats.items()})
print("Energy:", round(energy,1))

# --- VISUALISASI ---
df = pd.DataFrame(log)

# Energi
plt.figure()
plt.plot(df["Turn"], df["Energy"], marker="o")
plt.xlabel("Turn")
plt.ylabel("Energy")
plt.title("Energy over time")
plt.grid(True)
plt.show()

# Stats
plt.figure()
for col in ["speed","stamina","power","guts","wit"]:
    plt.plot(df["Turn"], df[col], label=col.capitalize(), marker="o")
plt.xlabel("Turn")
plt.ylabel("Stat value")
plt.title("Stat growth over time")
plt.legend()
plt.grid(True)
plt.show()
