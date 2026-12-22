"""Bundle the third performance, its music and the source instrument."""

from tools.package_ii import package
from tools.room_iii import SESSION, ORDER

if __name__ == "__main__":
    package(SESSION, ORDER, "III", ("tools/shoreline.py", "tools/rising_iii.py"))
