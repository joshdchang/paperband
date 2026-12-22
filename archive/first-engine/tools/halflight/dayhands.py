"""Open D up a tone, high E and B held over the moving bass."""

from .noon import s
from .strings import take

TUNING = (38, 45, 50, 54, 57, 62)
ROOTS = ["5x0100", "000000", "x22000", "x02000"]  # Aadd9 E C#m7 Bsus4


def picked():
    frets = []
    motion = []
    for i in range(17):
        v = (i // 2) % 4
        base = ROOTS[v]
        b = i * 4
        if i % 2 == 0 and i < 16:
            grip = base[:4]
            frets.extend(
                [
                    (b, grip + "00"),
                    (b + 0.81, grip + "20"),
                    (b + 1.33, grip + "07"),
                    (b + 2.35, grip + "04"),
                    (b + 2.85, grip + "02"),
                ]
            )
            how = (
                "0.61.41 2.2.20 4.2.22 6.1.47 8.2.25 10.1.39 12.1.44"
                if base[0] != "x"
                else "0.51.42 2.2.21 4.2.24 6.1.46 8.2.26 10.1.38 12.1.43"
            )
        elif i == 16:
            frets.append((b, base))
            how = "0.64321.46"
        else:
            frets.extend([(b, base), (b + 0.87, base[:4] + "20"), (b + 1.42, base)])
            how = "0.41.42 2.2.21 4.2.29 6.2.39 10.3.27 14.2.21"
        motion.append((b, how, 0.97 if i % 4 != 3 else 0.91))
    x = take(s, 2, frets, motion, 514, 0.48, 1.34, 0.14, TUNING)
    s.write("Pluck", x)


def rhythm():
    # The right hand is in motion continuously. Tune the beginnings and
    # endings of the breaths against the top-string strokes.
    A = "0.65432.51 2.4.17 4.32.24 6.123.42 8.54.26 10.32.23 12.4321.41 14.23.23"
    B = "0.6543.45 2.32.21 4.4321.43 6.23.27 10.123.36 12.543.29 14.23.24"
    C = "0.654321.51 3.2.16 4.4321.35 6.23.28 8.654.39 10.32.23 12.4321.44 14.23.24"
    D = "0.6543.43 2.2.24 4.4321.38 6.123.36 8.54.27 10.2.21 12.4321.42"
    F = "0.65432.45 4.43.24 6.123.39 10.23.24 12.4321.41"
    H = "0.654321.47 4.32.24 6.123.33 8.54.25 10.23.22 12.432.39 14.23.22"
    patterns = [F, B, A, D, C, B, A, D, H, B, A, B, C, D, A, F, "0.654321.47"]
    frets = []
    for i in range(17):
        v = (i // 2) % 4
        b = i * 4
        frets.append((b, ROOTS[v]))
        if i in (1, 9):
            frets.extend([(b + 1.25, "5x0120"), (b + 2.81, ROOTS[v])])
        if i in (3, 11):
            frets.extend([(b + 1.26, "000002"), (b + 2.81, ROOTS[v])])
        if i in (4, 12):
            frets.extend([(b + 2.43, "x22020")])
        if i in (5, 13):
            frets.extend([(b + 2.18, "x22002"), (b + 2.81, ROOTS[v])])
        if i in (7, 15):
            frets.extend([(b + 1.34, "x02002"), (b + 2.71, ROOTS[v])])
    x = take(
        s,
        2,
        frets,
        [(i * 4, p, 0.99 if i < 8 else 1.08) for i, p in enumerate(patterns)],
        181,
        0.44,
        0.68,
        -0.32,
        TUNING,
    )
    s.write("Palm", x)


if __name__ == "__main__":
    picked()
    rhythm()
