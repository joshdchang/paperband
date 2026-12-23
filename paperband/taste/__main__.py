"""paperband taste                       what he thought of every song, in his words
paperband taste SONG                  everything he said about one
paperband taste find WORD             every remark with that word in it
paperband taste add SONG "his words" [score=4] [liked=-1] [from=0] [to=5] [what=opening]
                                      write down what he said, the day he says it
paperband taste trial BATCH ...       give the listener something he already judged; no name lists them
paperband taste songs A B C ..        the same with whole songs
paperband taste guess A.mp3 B.mp3 ..  new songs, before he hears them, next to one or two he knows
paperband taste heard FOLDER "c > a = b"   what it answered; prints how often it has been right"""
import sys

from . import judge, ledger


def show(rows):
    for r in rows:
        mark = f"{r['score']}/5" if r["score"] is not None else {None: "   "}.get(r["liked"]) or f"{r['liked']:+g}"
        where = f" at {r['from'] or 0}-{r['to'] or 'end'} s" if r["from"] is not None or r["to"] is not None else ""
        print(f"{r['when'][:16]}  {mark:>4}  {r['song']} ({r['what']}{where})\n      \"{r['words'].strip()}\"")


def main(args):
    what, *rest = args or [""]
    if what in ("help", "-h"):
        print(__doc__)
    elif what == "":
        for slug, rows in sorted(ledger.by_song().items(), key=lambda kv: -max(r["liked"] or -9 for r in kv[1])):
            if rows[-1]["kind"] == "ours":
                last = rows[-1]
                print(f"{last['liked'] if last['liked'] is not None else '':>5}  {last['song'][:38]:38s} \"{last['words'].strip()[:110]}\"")
        judge.record()
    elif what == "find":
        show([r for r in ledger.rows() if r["words"] and rest[0].lower() in r["words"].lower()])
    elif what == "add":
        given = dict(a.split("=", 1) for a in rest[2:])
        num = lambda k: float(given[k]) if k in given else None
        show([ledger.add(rest[0], rest[1], score=num("score"), liked=num("liked"), begin=num("from"), end=num("to"), what=given.get("what", "whole song"), audio=given.get("audio"), song=given.get("song"))])
    elif what == "trial":
        if not rest:
            for k, v in ledger.batches().items():
                print(f"{k:26s} {len(v)} things, {ledger.worth(v[0])} to {ledger.worth(v[-1])}")
        for b in rest:
            judge.trial(b)
    elif what in ("songs", "guess"):
        getattr(judge, what)(rest)
    elif what == "heard":
        judge.heard(rest[0], " ".join(rest[1:]))
    else:
        rows = [r for r in ledger.rows() if r["slug"] == what and r["words"]]
        show(rows) if rows else print(f"nothing about {what}. paperband taste help")


main(sys.argv[1:])
