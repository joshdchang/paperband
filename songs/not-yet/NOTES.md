# Not Yet

**The idea:** a child is always called in on the same two falling notes ("Jo-osh!", "din-ner!"), and doorbells and taunts use them too. The song is the answer, "Not yet!", on those
same two notes, played by the street itself. There is no drum kit and no synthesiser. The dark comes up the child each chorus: knees, ribs, chin. The last word is "Coming."

A recording found afterwards proves the premise: a man calling "Blon-die!" in 1940s film sound falls from 69.6 to 66.4, 3.2 semitones. It is the call at 0:02 and near the end.

**He asked for:** "Something super interesting, upbeat, and fast that builds sort of quickly, has a really amazing hook, and a really, really, really, really, really incredible bridge that is surprising. I want the whole thing to feel incredibly atmospheric and nostalgic but again, fast and with a beat. I think this is hard to do well both at the same time. Watch "Billie Eilish" is probably the best example. Just make it truly inspired and awesome. Use samples and compose them super nicely, just to write the moments that they mobe with and perfectly compleementwith the rest of the song. Actually make it entirely of samples. Build an engine that can use all these interesting creative samples that fit with the concept of the song in a super musical way, such that it is incredibly cool. That's not too moody and groovy. That's upbeat and interesting, also giving, on occasion, stuff time for it to live on its own. I mean you know the drill."

Then, while it was being made: "Avoid something that sounds jazzy or groovy. This is alt pop."

**Reference measured:** "Watch" runs at 82.5 (or 165) beats a minute. This is 163, which is the sprinkler's own rate: a tick every 0.184 s is an eighth, and its return sweep is exactly three to an eighth. Nothing was stretched.

It is written in C and sounds in A: a third lower, the hook sits where the voice is warm.

**What is withheld, and when it arrives:** bass and wide pads until chorus 1 (0:30); harmony until chorus 2; the third and fourth houses, the octave under and the full street until after the ball. No key change is used as a lift: the climb goes through four houses a minor third apart and lands where it began.

**The bridge:** a ball gets away. Bounce times are physics (each gap .885 of the last). Each landing lights a porch and moves the song to the next house, and each house's low note is the next one's high note. The bounces speed up until there are 330 a second, which is an E, the note the hook starts on.

The second chorus never gets to "over": "one more house, one more hill" goes on asking, a step higher each time, and the ball takes the end of the sentence. The third chorus finishes it.

**The engine** (`paperband/instruments/sampler.py`, `paperband/voice/talk.py`): tuned one-shots with rotation; long notes built from a recording's own steady part; `ring()`, which hears any noise through strings tuned to the chord (a playground that hums the harmony, a sprinkler that ticks in chords); real distance and Doppler (the van); and a harmonica shaped into vowels for the voice.

## Heard by a listening model (Codex, told nothing), not by a person

1. First full mix, beside Honey in the Wires and Stay Till the Static: ranked this first, "fairly high" confidence. "The most exciting piece of arrangement in any of the three songs" (the ball into chorus 3). Disliked: the laugh and bell after chorus 1 ("comedy sound effect"), the highest climb ("squeaky and insistent"), too many small effects under verse 1, a loud first slam, chorus 2 too like chorus 1, a voice that is plainly artificial. All six were changed.
2. Second mix against the first and Stay Till the Static: Static first, ours next, the two mixes hardly told apart. Disliked: a drum roll like a machine gun, a comic end refrain, loud slams, a predictable verse 2. Changed; the key came down a third.
3. Third mix against the second and Honey in the Wires: Honey first, the new mix over the old. Disliked: chorus 2 the same as chorus 1, a low grinding sound (the bass), notes that all begin and end alike. Changed: chorus 2 is cut short by the ball, the bass is cleaner.
4. That version against the one before and Static: Static first ("the most convincing sense of someone feeling something"), ours has "the strongest immediately singable hook". Drifted in verse 1 at 0:21; the roll before chorus 3 was "a slightly comic, malfunctioning machine". Changed: verse 1 is half as long and the first chorus comes at 0:30, not 0:44; the roll is shorter and further off; softer ticks, slams and doorbells; the others sing the second house.
5. The halved version against the one before and Static: ours first, "fairly high" confidence, then Static, then the older one. "I felt something more poignant" in the bridge; "a very good ending". Comic to it: a squeal before the first two choruses (a firework rocket, whistling up past 3.5 kHz) and the exposed vowels in verse 2 ("a little animated creature"). Changed: the rocket is far off and dull, the mouth moves less and slower in the verses with more low hum, "we chalked a whole house" comes down instead of bobbing, less crunch and ticking in the choruses.
6. 0:55 to 1:23 only, before and after those changes, the new one in there twice: the two copies ranked level and above the old one, "slight, with low confidence". Nothing called comic. Still wrong: "the same steady, nasal buzz through almost every note".

Partway through, Josh's verdicts on two other songs arrived ("a clown show", "just sort of pumps", a "grating" voice). This song was checked against them: the voice has as much under 250 Hz as the hum he loves (-6 to -9 dB of the whole), scoops were cut, and the doorbells went down.

**Lines cut with the verse**, still liked: "There's a tooth in my pocket. It's mine." / "The road gives the sun back all night." / "The dog has a word for the moon, and he says it and looks for who said it."

## Verdicts

| Version | When | His words | What I think caused it | What I changed |
| --- | --- | --- | --- | --- |

## Sounds used

All CC0 or public domain. VCSL (Versilian Community Sample Library, CC0, github.com/sgossner/VCSL): harmonica (the voice), strumstick, wine glasses, tubular glockenspiel.
31 files first downloaded from BigSoundBank were deleted unused: its robots file does not allow automated downloads of its sounds.

| Sound | Source | Licence |
| --- | --- | --- |
| FOODDrnk_Opening a can of beer or soda with opener;_CS_USC (`canopen`) | USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith https://archive.org/details/SSE_Library_FOOD_DRINK | CC0 1.0 |
| CRWDChld_Large group of children cheer and yell at_CS_USC (`cheer`) | USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith https://archive.org/details/SSE_Library_CROWDS | CC0 1.0 |
| VOXMale_Dagwood calling Blondie_CS_USC (`dagwood`) | USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith https://archive.org/details/SSE_Library_VOICES | CC0 1.0 |
| BELLDoor_Door bell; door chime (Columbia Pictures)_CHS_USC (`doorchime`) | USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith https://archive.org/details/SSE_Library_BELLS | CC0 1.0 |
| SPRTCourt_Basketball being dropped no cement_CS_USC (`dropball`) | USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith https://archive.org/details/SSE_Library_SPORTS | CC0 1.0 |
| Skateboard_Fahren_Kurz.wav (`f105053`) | mbezzola https://freesound.org/s/105053/ (via FSD50K) | CC0 1.0 |
| DINGDONG.wav (`f110165`) | 2887679652 https://freesound.org/s/110165/ (via FSD50K) | CC0 1.0 |
| whistlingrocket_4.wav (`f140721`) | j1987 https://freesound.org/s/140721/ (via FSD50K) | CC0 1.0 |
| whistlingrocket_2.wav (`f140723`) | j1987 https://freesound.org/s/140723/ (via FSD50K) | CC0 1.0 |
| car door close.wav (`f173009`) | ninebilly https://freesound.org/s/173009/ (via FSD50K) | CC0 1.0 |
| toy_guitar_elastic_09.wav (`f173047`) | sergeeo https://freesound.org/s/173047/ (via FSD50K) | CC0 1.0 |
| toy_guitar_elastic_08.wav (`f173048`) | sergeeo https://freesound.org/s/173048/ (via FSD50K) | CC0 1.0 |
| toy_guitar_elastic_11.wav (`f173054`) | sergeeo https://freesound.org/s/173054/ (via FSD50K) | CC0 1.0 |
| opening bottle 2 1.7.10.wav (`f184789`) | toiletrolltube https://freesound.org/s/184789/ (via FSD50K) | CC0 1.0 |
| Bike wheel, coasting, medium speed.wav (`f218300`) | SpliceSound https://freesound.org/s/218300/ (via FSD50K) | CC0 1.0 |
| BlownBottle.mp3 (`f268586`) | xspackets https://freesound.org/s/268586/ (via FSD50K) | CC0 1.0 |
| firework_single.wav (`f335983`) | zihengc https://freesound.org/s/335983/ (via FSD50K) | CC0 1.0 |
| Wheel_spin_roll_longboard.wav (`f344709`) | Jamitch2 https://freesound.org/s/344709/ (via FSD50K) | CC0 1.0 |
| Skateboard 1.wav (`f353955`) | Moo_Wonders https://freesound.org/s/353955/ (via FSD50K) | CC0 1.0 |
| Ding Dong (`f361564`) | MatthewWong https://freesound.org/s/361564/ (via FSD50K) | CC0 1.0 |
| Single Firework.wav (`f394174`) | morganpurkis https://freesound.org/s/394174/ (via FSD50K) | CC0 1.0 |
| Olympus Trip 35.wav (`f409094`) | hmilleo https://freesound.org/s/409094/ (via FSD50K) | CC0 1.0 |
| Kodak Instamatic.wav (`f409095`) | hmilleo https://freesound.org/s/409095/ (via FSD50K) | CC0 1.0 |
| Old camera flash.wav (`f410559`) | MichelleGrobler https://freesound.org/s/410559/ (via FSD50K) | CC0 1.0 |
| Run along the road.wav (`f420400`) | Magdaadga https://freesound.org/s/420400/ (via FSD50K) | CC0 1.0 |
| Bicycle - rear hub ratchet clicking.wav (`f433861`) | jodybruchon https://freesound.org/s/433861/ (via FSD50K) | CC0 1.0 |
| snapping ruler vibration.aif (`f82801`) | payattention https://freesound.org/s/82801/ (via FSD50K) | CC0 1.0 |
| Screen Door Closing.wav (`f89739`) | InishBushka https://freesound.org/s/89739/ (via FSD50K) | CC0 1.0 |
| R08-21-Children Laughing (`giggle`) | USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith https://archive.org/details/Red_Library_Crowds_Children | CC0 1.0 |
| R08-39-Children Move and Speak in Hushed Tones (`hush`) | USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith https://archive.org/details/Red_Library_Crowds_Children | CC0 1.0 |
| R21-41-Electric Light Hum (`lighthum`) | USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith https://archive.org/details/Red_Library_Sci-Fi | CC0 1.0 |
| AMBSchl_Kids play on school playground outdoors_CS_USC (`playground`) | USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith https://archive.org/details/SSE_Library_AMBIENCE | CC0 1.0 |
| R08-12-Kids Playing Outside (`playing`) | USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith https://archive.org/details/Red_Library_Crowds_Children | CC0 1.0 |
| WINDDsgn_Light wind with metal squeaks; sign or porch_CS_USC (`porchsign`) | USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith https://archive.org/details/SSE_Library_WIND | CC0 1.0 |
| AMBSchl_School yard noise; running; ball bouncing;_CS_USC (`schoolyard`) | USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith https://archive.org/details/SSE_Library_AMBIENCE | CC0 1.0 |
| DOORWood_Wooden screen door closing_CHS_USC (`screendoor`) | USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith https://archive.org/details/SSE_Library_DOORS | CC0 1.0 |
| R09-29-Screen Door (`screendoor2`) | USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith https://archive.org/details/Red_Library_Doors | CC0 1.0 |
| DOORWood_Old shack screen door; opens & closes with_CHS_USC (`shackdoor`) | USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith https://archive.org/details/SSE_Library_DOORS | CC0 1.0 |
| WATRSpray_Garden sprinkler; impact; Rainbird_CS_USC (`sprinkler`) | USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith https://archive.org/details/SSE_Library_WATER | CC0 1.0 |
| CRWDAngr_Young kids playing in water sprinkler; crazy_CS_USC (`sprinklerkids`) | USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith https://archive.org/details/SSE_Library_CROWDS | CC0 1.0 |
| R04-40-Department Store Chimes (`storechimes`) | USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith https://archive.org/details/Red_Library_Bells_Horns_Whistles | CC0 1.0 |
| CRWDChld_Kids yelling ?yeah!?_CS_USC (`yeah`) | USC Hugh M. Hefner Moving Image Archive / Sunset Editorial, digitised by Craig Smith https://archive.org/details/SSE_Library_CROWDS | CC0 1.0 |
