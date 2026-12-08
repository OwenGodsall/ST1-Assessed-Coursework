"""Fake AS7343 rig for testing rig_tests.py without hardware.

MockRig answers the commands of manual_read.ino (x, g, t, 1, 0) in the same
reply format, and keeps the sketch's power-on state (256x, 1x, LED off). The
base values are the 4x water means of spectrometer-data/juice-sessions/raw-readings-20261202-115338.csv
(five kept readings per band), scaled to other integrations and gains.

Simulated time: each x advances the clock by the timing model below, and
rig.advance() replaces time.sleep. Nothing waits in real time.

Fault hooks:
    leak_factor          net counts multiplied on every torch reading (1.01 = 1 percent leak)
    drift_exp_amp, drift_tau_s   exponential warm-up drift on net counts
    drift_lin_pct_per_min        linear drift on net counts, percent per minute
    reinsertion_sd       SD of the A offset drawn at each reinsertion (about 0.003 is the brief's value)
    light_scale          multiplies all net counts (raise it to saturate FY 555 earlier)
"""

import math
import random

BANDS = ["F1_405", "F2_425", "F3_475", "F4_515", "F5_550", "F6_640",
         "F7_690", "F8_745", "FZ_450", "FY_555", "FXL_600", "NIR_855"]
WAVELENGTH = {"F1_405": 405, "F2_425": 425, "F3_475": 475, "F4_515": 515, "F5_550": 550,
              "F6_640": 640, "F7_690": 690, "F8_745": 745, "FZ_450": 450, "FY_555": 555,
              "FXL_600": 600, "NIR_855": 855}
GAINS = ["64x", "128x", "256x"]
GAIN_SCALE = {"64x": 0.25, "128x": 0.5, "256x": 1.0}
INTEGRATIONS = [1, 2, 4, 8]

# (dark, net) at 4x, 256x, water, from the 2 December file.
WATER_4X = {
    "F1_405": (0.2, 458.8), "F2_425": (1.0, 4877.2), "F3_475": (2.0, 14884.0),
    "F4_515": (3.0, 25051.2), "F5_550": (1.0, 10442.4), "F6_640": (5.0, 16186.2),
    "F7_690": (7.0, 7248.8), "F8_745": (4.6, 804.0), "FZ_450": (2.0, 21825.2),
    "FY_555": (5.0, 34753.6), "FXL_600": (5.0, 27047.4), "NIR_855": (17.0, 1155.0),
}

REL_NOISE = 0.0003     # per-reading relative noise, from the repeat blanks (about 0.03 percent)
ADD_NOISE = 0.5        # additive count noise
SAMPLE_A = 0.6         # absorbance of the mock coloured sample on every band

# Timing model: two reads of three integration cycles of 281 ms x k, plus two 200 ms settles.
CYCLE_S = 0.281
OVERHEAD_S = 0.45


class MockRig:
    def __init__(self, seed=1, light_scale=1.0, leak_factor=1.0, drift_exp_amp=0.0,
                 drift_tau_s=900.0, drift_lin_pct_per_min=0.0, reinsertion_sd=0.0005,
                 rel_noise=REL_NOISE, add_noise=ADD_NOISE, fail_next=0):
        self.rng = random.Random(seed)
        self.light_scale = light_scale
        self.leak_factor = leak_factor
        self.drift_exp_amp = drift_exp_amp
        self.drift_tau_s = drift_tau_s
        self.drift_lin_pct_per_min = drift_lin_pct_per_min
        self.reinsertion_sd = reinsertion_sd
        self.rel_noise = rel_noise
        self.add_noise = add_noise
        self.fail_next = fail_next      # number of x commands that return a sketch error
        self.gain_idx = 2               # sketch power-on: 256x
        self.int_idx = 0                # sketch power-on: 1x
        self.led = False
        self.now = 0.0
        self.torch = False
        self.sample_on = False
        self.offset = 0.0
        self.offsets = []        # every reinsertion offset drawn, for checking the analysis
        self.measurements = 0

    # --- state changed by the operator (see Operator) and by time
    def advance(self, seconds):
        self.now += seconds

    def reinsert(self):
        self.offset = self.rng.gauss(0, self.reinsertion_sd)
        self.offsets.append(self.offset)

    # --- sketch commands
    def command(self, ch):
        if ch == "1":
            self.led = True
            return ["led on"]
        if ch == "0":
            self.led = False
            return ["led off"]
        if ch == "g":
            self.gain_idx = (self.gain_idx + 1) % 3
            return [f"gain {GAINS[self.gain_idx]}"]
        if ch == "t":
            self.int_idx = (self.int_idx + 1) % 4
            return [f"int {INTEGRATIONS[self.int_idx]}x"]
        if ch == "x":
            return self.measure()
        return ["unknown command"]

    def measure(self):
        self.measurements += 1
        k = INTEGRATIONS[self.int_idx]
        gain = GAINS[self.gain_idx]
        self.now += 2 * 3 * CYCLE_S * k + OVERHEAD_S
        if self.fail_next > 0:
            self.fail_next -= 1
            return ["error: dark read failed"]
        drift = (1 + self.drift_exp_amp * math.exp(-self.now / self.drift_tau_s)
                 + self.drift_lin_pct_per_min / 100 * self.now / 60)
        lines = [f"gain,{gain},int_{k}x", "band,dark,lit,net,flag"]
        for band in BANDS:
            dark4, net4 = WATER_4X[band]
            net = net4 * (k / 4) * GAIN_SCALE[gain] * self.light_scale
            if self.sample_on:
                net *= 10 ** -(SAMPLE_A + self.offset)
            net *= drift
            if self.torch:
                net *= self.leak_factor
            net *= 1 + self.rng.gauss(0, self.rel_noise)
            net += self.rng.gauss(0, self.add_noise)
            dark = max(0, round(dark4 + self.rng.gauss(0, self.add_noise)))
            lit = min(65535, dark + max(0, round(net)))
            net_i = lit - dark
            flag = "saturated" if lit >= 65000 else ("weak" if net_i < 50 else "ok")
            lines.append(f"{band},{dark},{lit},{net_i},{flag}")
        lines.append("end")       # the LED is left as '1' or '0' set it, as in the revised sketch
        return lines


class MockSerial:
    """Stands in for serial.Serial. Replies are queued as the sketch would send them."""

    def __init__(self, rig):
        self.rig = rig
        self.queue = ["ready: 1 on, 0 off, i scan, r measure 8, x measure 12, g gain, t integration"]

    def readline(self):
        if not self.queue:
            return b""
        return (self.queue.pop(0) + "\r\n").encode()

    def write(self, data):
        for ch in data.decode():
            self.queue.extend(self.rig.command(ch))
        return len(data)

    def reset_input_buffer(self):
        self.queue.clear()

    def close(self):
        pass


class Operator:
    """Answers each prompt by setting the rig to the state the prompt describes.

    Prompts that name the liquid ("with water", "with the sample") set the cuvette
    contents. "lift the cuvette" is a reinsertion. The torch is on only for prompts
    that mention it.
    """

    def __init__(self, rig):
        self.rig = rig

    def __call__(self, prompt):
        low = prompt.lower()
        self.rig.torch = "torch" in low
        if "with water" in low:
            self.rig.sample_on = False
        elif "with the sample" in low:
            self.rig.sample_on = True
        if "lift the cuvette" in low:
            self.rig.reinsert()
        return ""
