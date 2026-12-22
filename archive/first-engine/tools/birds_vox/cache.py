from .edit import LAB, performance
import numpy as np
import sys

tasks = (
    [(k, "lead") for k in (16, 20, 22, 23, 24, 28, 30, 31, 32, 33, 35)]
    + [
        (k, "double")
        for k in (
            10,
            11,
            16,
            17,
            20,
            21,
            22,
            23,
            24,
            25,
            26,
            28,
            29,
            30,
            31,
            32,
            33,
            35,
        )
    ]
    + [(23, "high"), (24, "low"), (32, "third"), (25, "sixth")]
)
tasks += [
    (108, "lead"),
    (109, "double"),
    (110, "double"),
    (106, "lead"),
    (105, "double"),
]
if __name__ == "__main__":
    for k, role in tasks:
        dest = LAB / (str(k) + "-" + role + ".npy")
        if dest.exists() and "--force" not in sys.argv:
            continue
        x = performance(k, role)
        assert np.isfinite(x).all() and 0.05 < abs(x).max() < 1.31
        np.save(dest, x)
        print(k, role, round(float(abs(x).max()), 3), flush=True)
