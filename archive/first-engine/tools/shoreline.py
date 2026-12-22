"""An alternate first four bars using the existing Take II performances."""

import json
from soundings import ROOT
from soundings.score import normalize
from tools.longplay import make as second_take


def make():
    s = second_take()
    s["title"] = "The Water Is Rising • Opening edit"
    s["harbor_join"] = "ring"
    s["intro_gain"] = -2.43
    # Recall the two trims from the Take II master. Its loudest peak is in the last
    # refrain. The new first chord shouldn't change how hard that peak hits the bus.
    s["master_gains_db"] = [3.7389830826931565, 1.6380545262971502]

    # Keep the mooring sounds just behind the horn. Use the same takes and timing.
    s["field"][0][3] = -46.7
    s["field"][1][3] = -46.6
    s["resonances"][0][1] = -38.3
    rides = s["rides"]
    rides["guitar"][:3] = [[0, 0.52], [0.93, 1.27], [5, 1.14], [12, 0.22]]
    rides["horizon"][:3] = [[0, -10], [6, -3.25], [9, 2.2], [11, 3.23714286]]
    # Restore the shared room to the existing automation on beat nine.
    first, second = rides["room"][:2]
    same = first[1] + 9 * (second[1] - first[1]) / (second[0] - first[0])
    rides["room"][:1] = [[0, -2.47], [2.73, -1.83], [9, same]]
    s["levels"][:4] = [[-18, -0.09], [-3, -0.12], [-0.52, 0.5], [0, 0.16]]
    return s


if __name__ == "__main__":
    song = make()
    normalize(song)
    (ROOT / "examples/rising-opening.json").write_text(
        json.dumps(song, indent=2, ensure_ascii=False) + "\n"
    )
