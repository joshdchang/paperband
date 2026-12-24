"""Somebody from upstairs or downstairs, looking where they are told, to be cut out of their own wall for the last scene.  WHO=party|romans ./blend.sh stage.py guests 0 6"""
import os, importlib
WHO = os.environ.get("WHO", "party"); M = importlib.import_module("act_" + WHO); WIDE = M.WIDE; LOOKS = ((.85, .35, .10), (.62, .40, .80), (.80, .45, -.62)); AT = dict(party=218, romans=140)[WHO]
SHOTS = [(0, 6, 1, WIDE, 2100)]; now = [0]
if WHO == "party": M.eyeline = lambda f, at, face: LOOKS[now[0] // 2]
else: M.dog = lambda f: None; M.eye = lambda f, at, face: LOOKS[now[0] // 2]
def cast(f):
    """the same person, for cutting round"""
    now[0] = f; return M.cast(AT + 4 * (f % 2))
class Act:
    def __init__(A, S):
        if WHO == "romans": M.END = AT + 8
        A.S = S; A.a = M.Act(S)
    def at(A, f):
        now[0] = f
        if WHO == "romans": A.a.run(AT + 6)
        A.a.at(AT + 4 * (f % 2))
