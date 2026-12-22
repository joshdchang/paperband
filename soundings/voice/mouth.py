"""What a mouth does with a syllable: which vowel, how early the consonant starts, and whether the lips close at the end.

Built up over four songs. A new song adds its own words in song/score.py (SAY); `soundings score` lists the ones that are missing."""
import re
from dataclasses import dataclass

import numpy as np

# First, second and third resonance in Hz. Two rows when the vowel turns ("night" is ah-ee), which it does late.
VOWEL = dict(
    ee=[(320, 2350, 2950)], ih=[(430, 2050, 2700)], eh=[(590, 1850, 2650)], ae=[(730, 1750, 2600)], ah=[(780, 1230, 2600)],
    aw=[(640, 1000, 2600)], uh=[(640, 1300, 2600)], uu=[(470, 1150, 2500)], oo=[(360, 980, 2500)], er=[(510, 1420, 2000)],
    ai=[(780, 1300, 2600), (440, 2050, 2750)], ei=[(560, 1950, 2700), (380, 2250, 2850)],
    oh=[(580, 1020, 2550), (430, 900, 2500)], au=[(780, 1300, 2600), (480, 1000, 2500)], oy=[(560, 900, 2500), (420, 2000, 2700)])

SAID = {}
for _vowel, _words in dict(
    ae="""an and ap as ask at back can dan drank glass grass had hand hands have lad last match past plant prac ran shad stand that""",
    ah="""are bod chard' dark father fox gar god got jar knock lot not on ons salt' star stars stop swal want watch water wires'""",
    ai="""bright by climb driv drive dry eye eyes find fine five fly high hind i i'll i'm lie life light light's like line mine my night qui quiet right rye
       side sky ti time why wide wires""",
    au="""about au' down hour house how loud mouth now out round sound""",
    aw="""'cause all au before call called dawn dog door fall floor for gone hall horse long lost more morn oak' off once' or salt saw short small talk wa walk
       walks wall warm wore your yours""",
    ee="""be bees breathe creek deep deer dream dy e2 each ear eels ery ey feel field he hear jeans keep knees leaf leave lis ly mb me need sea see seed seen
       she sleep sleeves street teeth we y y's years""",
    eh="""air any ar area bed bell breath den egg es et ev friend get had' hare's head hedge her herons left let lev many neck next pair pears red rest said
       says set sev smell spelled tell ten them then there there's they're wea went when where wren yes""",
    ei="""blamed came day eight face gain gave lake late make name place rain safe same saved say snail stay take they wait way""",
    er="""bird burn chard der ders er er's ered first for' heard hurt mer ter ther turn were words work you're""",
    ih="""been big click did drink dripped e fin fixed gers give hill him his if in ing is it it's its kitch live milk min ming minute ring riv sing sit still
       thing thing's think thinks this ting ting' tis ute will win wish with""",
    oh="""bo both bowl coat coats don't door' dow dows floor' go goes going gold hold home jokes know lowed lows most no oak oh old only open over ow own phone
       road rope slow smoke snow so soap stone though throat told whole window won't wrote""",
    oo="""blue do flew into lose moon move moved new oo ooh roof room root set' shoes soon spoon through too two who you you'd you've""",
    oy="""boy noise voice""",
    uh="""'ve a but com come cov cut does done en from gainst gust hon hum hung jump just love mother moved' nothing of once one ones other ples run scruff some
       son stuck sun than the thun un under up us ward was what""",
    uu="""book could foot good look looks put shook should to took would""",
).items():
    SAID.update({w: _vowel for w in _words.split()})

# Common words no song here has sung yet, by ear from ordinary American speech. Correct one if it comes out wrong.
for _vowel, _words in dict(
    ae="""has after answer ask'd bad bag band black cab camp can't cat catch clap cracked damp dance fast flat gather glad half hang hat jacket lamp land laugh
       mad man map matter pack pass path sad sand sang sat scratch shadow's snap stamp tap thank track trap van wag water's wrap""",
    ah="""bark barn bottle box calm car card clock cotton dollar drop far farm follow hard heart hot knot large locked mark park part pocket pond rock sharp
       shop smart sock start stopped top watched yard""",
    ai="""alive behind bike bite bride child cry crying died fight fire fried guy ice inside kind knife lied lights lying mile mind nine outside pie pile pipe
       quite ride rise shine shy sigh sight sign silence silent slide smile spider strike tide tied tiger tight tired tried white wild wine wise
       write""",
    au="""allow brown cloud clown couch count cow crowd crown drown flower ground growl hours louder mountain our ours owl pound power shout shower south
       throughout towel tower town""",
    aw="""across along always born bought broad caught corner cost cough court cross daughter draw drawer drawn fork form forth fought four frost hawk hor jaw
       law lawn nor north pause porch pour score shore song sore sort sought storm straw strong taught thought torn walked war warn wash wrong yawn""",
    ee="""tween beach bead beat believe beneath bleed cheap cheek clean cream deed eat even evening feed feet fever free freeze green green's greet heat key keys
       kneel leap least leaving mean meat meet money's peace piece queen reach read screen seat secret seem sheep sheet sleeping speak speed steal
       steam stream sweet tea teach these three tree trees weak week weep wheat wheel""",
    eh="""again already bear bend best bet better bread breast care careful chair check chest crest dead dead's dress edge else end ends ever every feather
       fed fell felt fence forget fresh friends guess hair heaven held help hen kept leather led lend less letter men mend mess message met metal
       nest net nev never pen pepper prayer presh rent scared send sent settle seven share shed shell slept spare spread square stairs step stepped
       swear sweat sweater tent test tread wear weather web well west wet whether yell yellow yesterday yet""",
    ei="""ache afraid ate awake away baby bake bay brave break breaking cake case change chase clay days fade faint fake fate flame frame gate gray great grey
       hate hay hey may maybe names nay neigh pain paint paper pay plate play played rail raise range sail shade shake shape snake space stage stain
       state station steak straight strange table tail taste they'd they'll today trade train tray wade wake waste wave waves weigh weight yay""",
    er="""birds burnt curve dirt early earth further girl girls hers learn nurse pearl perfect purse search serve shirt skirt stir third thirst thirsty tur
       turning ver whirl word world worm worse worst worth""",
    ih="""tears limps bit bitter brick bridge bring build built chill chimney city dig dish drift drip finger fish fix flip gift given grin hid hip hit inch ink kick kid
       king kiss kissed kit lid lift limb lips list listen little midnight mirror mist mix nick pick picked picture pig pin pink pit quick rib rich
       river's ship sick since sink sister six skin slip slipped spill spin spring stick sticks stitch string swim swing switch thin til tilt tip
       trick trip whisper whistle wind window's wings winter wrist zip""",
    oh="""alone below blow blown boat bone broke broken cloak close closed coal coast cold dough float foam fold folded folks froze frozen ghost glow goat
       grow grown hello hole home's hope hoped hose joke load loan lonely low moan nose note notes ocean over's pole post roast robe roll rolled
       rose row rowed sew show showed slowly soak sold soul spoke stole stove those toad toast toe tone woke wove yo zone""",
    oo="""chew choose clue cool crew cruise drew food fool fruit glue goose grew group huge juice june juror knew loop loose moo mood movie music news noon
       pool proof prove rude rule scoop shoe smooth stool sue suit super swoop threw tooth true truth tube tune use used view whose zoo""",
    oy="""boil boys choice coin join joy moist noise's oil point poison soil spoil toy toys voices""",
    uh="""above among bubble bucket bug bump bunch bus button buzz club country couple cousin cover crumb crumbs cup cups cuts dove drum drums dug dumb dust
       dusty enough flood front fun funny glove gloves gum gun honey hundred hunt husband hush judge jumped love's luck lucky lump lunch money
       monkey month much mud mum mustard number nut oven plum puddle pump rub rug rush rust rusty shut something struck stuff stunned sudden sum
       summer sunk supper swung thumb thunder tongue touch tough trunk trust tug tunnel uncle until upon won wonder young""",
    uu="""brook bull bush cook cooked could've cushion full hood hook hooks looked looking pull pulled push stood sugar wolf woman wood woods wool""",
).items():
    for _w in _words.split():
        SAID.setdefault(_w, _vowel)

# How long before the beat the mouth starts the word (ms), how far the breath closes (0 shut, 1 open), and how much the lips hum through it.
# The vowel is what lands on the beat; a consonant that lands on the beat makes the whole word sound late.
STARTS = [
    (("squ", "str", "spr", "scr", "spl"), 112, .12, 0), (("st", "sl", "sh", "sp", "sm", "sn", "sw", "sk"), 98, .16, 0),
    (("pl", "pr", "dr", "tr", "cl", "cr", "fl", "fr", "bl", "br", "gl", "gr", "ch"), 72, .14, 0), (("s", "z"), 78, .2, 0),
    (("f", "ph", "th"), 60, .34, 0), (("p", "t", "k", "c", "q"), 56, .06, 0), (("b", "d", "g"), 46, .14, .2), (("h", "wh"), 50, .45, 0),
    (("m", "n", "kn"), 48, .62, 1), (("l",), 50, .62, .7), (("w", "r", "y"), 44, .6, .6), (("v", "j"), 44, .4, .4)]
WHOLE = {"~": (0, 1, 0), "one": (46, .55, .7), "ones": (46, .55, .7), "once": (46, .55, .7), "you": (40, .6, .5), "you're": (40, .6, .5), "who": (50, .45, 0)}


@dataclass(frozen=True)
class Begins:
    """How a word's first sound is made. Without this every word is only its vowel. None of it is words: it is what lets two notes on one pitch be two notes."""
    place: tuple = ()  # the three resonances while the mouth is there; nan means the vowel's own
    held: float = 0.0  # seconds before the note that it lets go
    moves: float = .05  # seconds from there into the vowel
    open: float = 1.0  # how much of the voice still gets out
    breath: tuple = ()  # (seconds long, lowest Hz, highest Hz, dB under the vowel)


_N = np.nan
LIPS, TEETH, ROOF, BACK = (260, 880, 2250), (290, 1720, 2650), (280, 2050, 2750), (290, _N, 2300)
_hiss, _hush, _soft = (4800, 10500, -17), (2600, 7000, -17), (3500, 9500, -29)
BEGINS = [
    (("str", "st"), Begins(TEETH, .004, .045, .02, ((.05, *_hiss), (.012, 3200, 9000, -19)))), (("sp", "sm"), Begins(LIPS, .004, .045, .03, ((.055, *_hiss),))), (("sk", "sc", "squ"), Begins(BACK, .004, .045, .02, ((.055, *_hiss), (.014, 1500, 4200, -20)))),
    (("sh",), Begins(ROOF, .01, .06, .04, ((.075, *_hush),))), (("ch", "tr", "j", "dr"), Begins(ROOF, .008, .055, .03, ((.035, *_hush),))), (("sl", "sn", "sw", "s", "ce", "ci"), Begins(TEETH, .012, .05, .04, ((.075, *_hiss),))), (("z",), Begins(TEETH, .012, .05, .3, ((.05, 4800, 10000, -24),))),
    (("thr", "f", "ph"), Begins(LIPS, .01, .05, .1, ((.05, *_soft),))), (("the", "that", "this", "they", "then", "there", "than", "them", "these", "those", "though", "v"), Begins(TEETH, .006, .045, .45)), (("th",), Begins(TEETH, .01, .05, .12, ((.045, *_soft),))),
    (("kn", "n"), Begins(TEETH, .006, .04, .5)), (("m",), Begins(LIPS, .006, .04, .5)), (("p",), Begins(LIPS, .012, .045, .01, ((.012, 700, 4200, -24),))), (("k", "c", "q"), Begins(BACK, .016, .045, .01, ((.016, 1500, 4500, -20),))),
    (("t",), Begins(TEETH, .014, .045, .01, ((.015, 3000, 9000, -18),))), (("b",), Begins(LIPS, .004, .045, .12)), (("g",), Begins(BACK, .004, .05, .12)), (("d",), Begins(TEETH, .004, .045, .12, ((.008, 2800, 7500, -26),))),
    (("who", "h"), Begins((), .0, .05, .25, ((.05, 1200, 5200, -27),))), (("wh", "w", "one"), Begins((300, 700, 2250), .02, .085, .5)), (("wr", "r"), Begins((340, 1150, 1650), .02, .08, .5)), (("l",), Begins((350, 1150, 2750), .012, .055, .5)), (("y",), Begins((280, 2150, 2850), .02, .08, .5))]
CAUGHT, TIED = Begins((), 0, .05, .35), Begins((), 0, .05, .85)  # a word that starts on its vowel: the throat catches if it is meant, and hardly does if not


def opens(w, meant):
    """How this word's first sound is made."""
    w = word(w)
    return next((how for heads, how in BEGINS if w.startswith(heads)), CAUGHT if meant else TIED)


def closes(w):
    """Ends on a sound that stops the breath: t, k, p, d, s."""
    return bool(re.search(r"(p|t|k|ck|d|b|g|pe|te|ke|de|ch|tch|ts|ps|ks|st|ft|ct|pt|sk|s|se|ce|sh|x)$", word(w))) and word(w) not in ("is", "his", "as", "was", "goes")


# The mouth the first songs had (Leave It On, Honey in the Wires): two rounder vowels and slightly quicker consonants. For own().
EARLY_VOWELS = dict(aw=[(620, 980, 2600)], oh=[(560, 1000, 2550), (420, 880, 2500)])
EARLY_STARTS = [
    (("squ", "str", "spr"), 112, .12, 0), (("st", "sl", "sh", "sp"), 98, .16, 0), (("pl", "dr", "tr", "cl", "fl"), 72, .14, 0), (("s",), 78, .2, 0),
    (("f", "ph", "th"), 60, .34, 0), (("p", "t", "k", "c"), 54, .06, 0), (("b", "d", "g"), 46, .14, .2), (("h",), 50, .45, 0), (("m", "n", "kn"), 48, .62, 1),
    (("l",), 50, .62, .7), (("w", "r", "y"), 44, .6, .6), (("v", "'v", "j"), 44, .4, .4)]
HUMS = SHUTS = None  # a song that says for itself which words hum and which shut; see own()


def own(vowels=None, said=None, starts=None, whole=None, hums=None, shuts=None):
    """A song that decides all of this for itself, word by word, instead of leaving it to the tables and the spelling. The first songs were written
    that way, and they only sound like themselves with their own lists. said: {vowel: "words that have it"}; hums, shuts: sets of words."""
    global STARTS, HUMS, SHUTS
    if vowels is not None:
        VOWEL.update(vowels)
    if said is not None:
        SAID.clear()
        SAID.update({w: v for v, words in said.items() for w in words.split()})
    if starts is not None:
        STARTS = starts
    if whole is not None:
        WHOLE.clear()
        WHOLE.update(whole)
    HUMS, SHUTS = hums if hums is not None else HUMS, shuts if shuts is not None else SHUTS


def word(s):
    """The bare word: no punctuation, and none of the marks that say how to sing it (singer.py)."""
    return s.lower().strip(".,?…:!;*^<_\\/=")


def start(w):
    """(ms early, how far the breath closes, how much the lips hum)."""
    w = word(w)
    if w in WHOLE:
        return WHOLE[w]
    for heads, lead, depth, lips in STARTS:
        if w.startswith(heads):
            return lead, depth, lips
    return 0, .82, 0


def hums(w):
    """Ends on m, n or ng: the lips or tongue close and the note goes on through the nose."""
    if HUMS is not None:
        return word(w) in HUMS
    return bool(re.search(r"(m|n|ng|me|ne|mb|nd|nt|mp|nk|ns|nds|ned|med)$", word(w)))


def shuts(w):
    """Ends on a stop or a hiss that cuts the note: it can't fade away, it has to be closed."""
    if SHUTS is not None:
        return word(w) in SHUTS
    return bool(re.search(r"(p|t|k|ck|b|pe|te|ke|ch|tch|ts|ps|ks|ped|ked|st|ft|ct|pt|sk|sh|th|ff|gh)$", word(w))) and word(w) not in ("the", "through", "though", "high")
