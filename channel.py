# Channel Matrix Generation using 3GPP TR 38.901
# Project: 4G LTE Network Design for Balapur
# Author: Swaraj Baswade

import numpy as np
import math

# ================= PARAMETERS =================
np.random.seed(15)  # reproducibility

fc = 1.8  # GHz
c = 3e8
fc_Hz = fc * 1e9
lambda0 = c / fc_Hz

hBS = 25       # Base station height (UMa)
hUT = 1.5      # User height
Pt = 46        # Transmit power (dBm)
Pr_min = -100  # Receiver sensitivity

d2D = 600.0
d3D = math.sqrt(d2D**2 + (hBS - hUT)**2)

N = 20  # clusters
M = 20  # rays per cluster

# ================= STEP 2: LOS PROBABILITY =================
PrLOS = 18/d2D + math.exp(-d2D/63) * (1 - 18/d2D)
print(f"LOS Probability: {PrLOS:.4f} (NLOS expected)")

# ================= STEP 3: PATH LOSS =================
PL_NLOS = 13.54 + 39.08 * math.log10(d3D) + 20 * math.log10(fc)
SF = np.random.normal(0, 6.0)  # shadow fading
PL_total = PL_NLOS + SF

print(f"Path Loss (NLOS): {PL_NLOS:.2f} dB")
print(f"Shadow Fading: {SF:.2f} dB")
print(f"Total Path Loss: {PL_total:.2f} dB")

# ================= STEP 4: LARGE SCALE PARAMETERS =================
mu_lgDS = -6.28 - 0.204 * math.log10(fc)
DS = 10**(mu_lgDS)

# ================= STEP 5: CLUSTER DELAYS =================
r_tau = 2.3
tau_n = np.sort(-r_tau * DS * np.log(np.random.uniform(0, 1, N)))
tau_n -= tau_n.min()

# ================= STEP 6: CLUSTER POWERS =================
Zn = np.random.normal(0, 3, N)
Pn_raw = np.exp(-tau_n * (r_tau - 1) / (r_tau * DS)) * 10**(-Zn/10)

# Remove weak clusters
threshold = 10 * np.log10(Pn_raw.max()) - 25
Pn_raw = np.where(10 * np.log10(Pn_raw) >= threshold, Pn_raw, 0)

Pn = Pn_raw / Pn_raw.sum()

# ================= STEP 7–10: RANDOM PHASES =================
Phi = np.random.uniform(-np.pi, np.pi, (N, M))

# ================= STEP 11: CHANNEL COEFFICIENT =================
Hn = np.zeros(N, dtype=complex)

for n in range(N):
    if Pn[n] == 0:
        continue

    h_sum = 0
    for m in range(M):
        h_sum += np.exp(1j * Phi[n, m])

    Hn[n] = math.sqrt(Pn[n] / M) * h_sum

# Total channel power
total_power = np.sum(np.abs(Hn)**2)

# ================= STEP 12: RECEIVED POWER =================
rx_power = Pt + 10 * math.log10(total_power) - PL_total

print("\n================ RESULT ================")
print(f"Received Power: {rx_power:.2f} dBm")
print(f"Threshold: {Pr_min} dBm")

if rx_power > Pr_min:
    print("LINK OK ✅")
else:
    print("LINK FAILED ❌")