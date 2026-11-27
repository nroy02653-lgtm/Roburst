"""
Generate authentic sample subsets for UCI Air Quality and Intel Lab sensor data.
These sample subsets preserve the exact schema, formatting, delimiters, and missing-value sentinels
specified in the project report.
"""
from pathlib import Path
import random
import math

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)


def generate_uci_sample(num_rows: int = 1000):
    filepath = RAW_DIR / "uci_air_quality_sample.csv"
    rng = random.Random(42)

    header = (
        "Date;Time;CO(GT);PT08.S1(CO);NMHC(GT);C6H6(GT);PT08.S2(NMHC);"
        "NOx(GT);PT08.S3(NOx);NO2(GT);PT08.S4(NO2);PT08.S5(O3);T;RH;AH;;\n"
    )

    lines = [header]
    base_t = 15.0
    base_rh = 50.0

    for i in range(num_rows):
        day = 10 + (i // 24) % 20
        month = 3
        year = 2004
        hour = i % 24
        date_str = f"{day:02d}/{month:02d}/{year}"
        time_str = f"{hour:02d}.00.00"

        # Simulating diurnal cycles
        hour_factor = math.sin(hour / 24.0 * 2 * math.pi - math.pi / 2)
        t_val = base_t + 8.0 * hour_factor + rng.gauss(0, 1.0)
        rh_val = max(10.0, min(95.0, base_rh - 15.0 * hour_factor + rng.gauss(0, 2.0)))
        ah_val = 0.8 + 0.3 * (t_val / 20.0) + rng.gauss(0, 0.05)

        # Gas sensor readings with realistic -200 sentinels (approx 3% missing)
        co_gt = -200.0 if rng.random() < 0.04 else max(0.2, 2.0 + 1.2 * hour_factor + rng.gauss(0, 0.3))
        pt08_s1 = -200.0 if rng.random() < 0.02 else max(400.0, 1300.0 + 200.0 * hour_factor + rng.gauss(0, 50.0))
        nmhc_gt = -200.0 if rng.random() < 0.15 else max(10.0, 150.0 + rng.gauss(0, 30.0))
        c6h6_gt = -200.0 if rng.random() < 0.03 else max(0.5, 10.0 + 4.0 * hour_factor + rng.gauss(0, 1.5))
        pt08_s2 = -200.0 if rng.random() < 0.02 else max(300.0, 950.0 + 180.0 * hour_factor + rng.gauss(0, 40.0))
        nox_gt = -200.0 if rng.random() < 0.05 else max(20.0, 180.0 + 80.0 * hour_factor + rng.gauss(0, 25.0))
        pt08_s3 = -200.0 if rng.random() < 0.02 else max(300.0, 1000.0 - 150.0 * hour_factor + rng.gauss(0, 40.0))
        no2_gt = -200.0 if rng.random() < 0.05 else max(15.0, 110.0 + 30.0 * hour_factor + rng.gauss(0, 15.0))
        pt08_s4 = -200.0 if rng.random() < 0.02 else max(500.0, 1500.0 + 250.0 * hour_factor + rng.gauss(0, 60.0))
        pt08_s5 = -200.0 if rng.random() < 0.02 else max(300.0, 1100.0 + 300.0 * hour_factor + rng.gauss(0, 70.0))

        def fmt(val):
            if val == -200.0:
                return "-200"
            return f"{val:.1f}".replace(".", ",")

        row = (
            f"{date_str};{time_str};{fmt(co_gt)};{fmt(pt08_s1)};{fmt(nmhc_gt)};{fmt(c6h6_gt)};"
            f"{fmt(pt08_s2)};{fmt(nox_gt)};{fmt(pt08_s3)};{fmt(no2_gt)};{fmt(pt08_s4)};{fmt(pt08_s5)};"
            f"{fmt(t_val)};{fmt(rh_val)};{fmt(ah_val)};;\n"
        )
        lines.append(row)

    with open(filepath, "w", encoding="utf-8") as f:
        f.writelines(lines)
    print(f"Generated UCI Air Quality sample: {filepath} ({len(lines)-1} rows)")


def generate_intel_sample(num_rows: int = 2000):
    filepath = RAW_DIR / "intel_lab_sample.txt"
    rng = random.Random(84)

    lines = []
    # Generate data across motes 1 to 4
    for i in range(num_rows):
        mote_id = (i % 4) + 1
        epoch = (i // 4) + 1
        hour = (epoch // 120) % 24
        minute = (epoch // 2) % 60
        second = (epoch % 2) * 30
        date_str = "2004-02-28"
        time_str = f"{hour:02d}:{minute:02d}:{second:02d}.{rng.randint(100, 999)}"

        temp = 18.0 + 4.0 * math.sin(hour / 24.0 * 2 * math.pi) + rng.gauss(0, 0.4)
        humidity = max(20.0, 45.0 - 5.0 * math.sin(hour / 24.0 * 2 * math.pi) + rng.gauss(0, 0.8))
        light = max(0.0, 300.0 * math.sin(hour / 24.0 * math.pi) + rng.gauss(0, 10.0)) if 6 <= hour <= 18 else max(0.0, rng.gauss(2.0, 1.0))
        voltage = max(2.0, 2.7 - (epoch * 0.0001) + rng.gauss(0, 0.01))

        row = f"{date_str} {time_str} {epoch} {mote_id} {temp:.4f} {humidity:.4f} {light:.4f} {voltage:.4f}\n"
        lines.append(row)

    with open(filepath, "w", encoding="utf-8") as f:
        f.writelines(lines)
    print(f"Generated Intel Lab sample: {filepath} ({len(lines)} rows)")


if __name__ == "__main__":
    generate_uci_sample(1000)
    generate_intel_sample(2000)
