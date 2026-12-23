from hooks import *
R = ". . . . . . . ."
E10 = R + " . ."
write(dict(
 yet=(A, f""". . . . . . . . 3:is 5:it | 6:YOU - - 5:yet - . . . | . . 3:is 5:it 1':YOU - - 6:yet | - . . . . . 3:i 5:woke 6:up . |
  1':ONE - 6:HOUSE - 5:to 3:the 2:LEFT - | - - . . . . 1:is 2:it | 3:YOU - - - 5:~ - 2:yet - - . | {R} | {R} | {E10}"""),
 coat=(A, f""". . . . . . . . . . | 5:whose - 1':COAT - - 6:is 5:THIS - | . . 5:whose - 1':COAT - 6:is 3:THIS | - - . . 1:it 2:FITS - . . . |
  5:whose - 1':COAT - - 6:is 5:THIS - | . . 3:i 5:woke 6:up . 1':ONE - | 6:HOUSE - 5:to 3:the 2:LEFT - - . . . | . . 1:whose 2:coat 3:is 2:THIS - - | {R} | {E10}"""),
 unpack=(C, f""". . . . . . . . . . | 5:DON'T - 3:un 6:PACK - - . . | 5:DON'T - 3:un 1':PACK - - . . | . 3:it's 5:ON 6:ly 5:TILL . 3:the 2:MOR - 1:ning |
  5:DON'T - 3:un 6:PACK - - . . | 5:DON'T - 3:un 1':PACK - 6:~ - . | . 1:i'm 2:ONE 3:HOUSE - 5:to 3:the 2:LEFT - - | {R} | {R} | {E10}"""),
 stand=(B, f""". . . . . . . . . . | 1':STAND - - 6:where 5:you 6:ARE - - | . . . . . . 5:~ - | 6:STAND - - 5:where 3:you 2:ARE - - . . |
  1':STAND - - 6:where 5:you 6:ARE - - | . . 3:i'll 5:be 6:THERE . 5:on 3:THURS | - 2:day - . . . . . . . | 3:STAND - 5:where 3:you 2:ARE - - . | {R} | {E10}""".replace(". . . . . . 5:~ -", ". . . . . . . .")),
 thursday=(A, f""". . . . . . . . . . | 5:THURS - 1':DAY - - . . 5:i'm | 6:NEXT - 5:to 3:YOU - - . . | . . . . . . . . . . |
  5:THURS - 1':DAY - - . . 5:put | 6:YOUR 5:hand 3:FLAT . 5:on 3:the 2:WALL - | - - . . . . . . . . | 1:MINE - 2:is 3:ON 5:the 2:O - 1:ther | 2:SIDE - - . . . . . | {E10}"""),
 onehouse=(C, f""". . . . . . . . . . | 1:ONE - 5:HOUSE - - . . . | 2:ONE - 6:HOUSE - - . . . | 3:ONE - 1':HOUSE - - 6:to 5:the 3:LEFT - 5:of |
  6:YOU - - . . . . . | 5:ONE - 3:HOUSE - - . . . | 5:ONE - 6:HOUSE - - 5:to 3:the 2:LEFT - 1:of | 2:ME - - - . . . . | {R} | {E10}"""),
 bed=(B, f""". . . . . . . 3:who's 5:in 6:my | 1':BED - 6:NOW - - . . . | 5:is 6:she 3:KIND - - . . . | . . . . . . . 3:who's 5:in 6:my |
  1':BED - 6:NOW - - . . . | 5:is 6:she 2:WARM - - . . . | . . . . . . 3:i 5:woke 3:up . | 5:ONE - 6:HOUSE - 5:to 3:the 2:LEFT - | - - . . . . . . | {E10}"""),
 lookto=(C, f""". . . . . . . . . . | 1':LOOK - 5:to - - . . . | 6:she's - 3:GONE - - . . . | 1':LOOK - 5:to - - . 3:she's . 2:GONE - |
  - - . . . . 3:i 5:woke | 6:up . 1':ONE - 6:HOUSE - 5:to 3:the | 2:LEFT - - . . . . . 1:look - | 5:to - - - - . . . | {R} | {E10}"""),
 ran=(B, f""". . . . . . . . 3:i 5:RAN | - 6:all 1':NIGHT - - - . . | . . 5:it 3:was 5:ONE - 2:HOUSE - | - - . . . . . . 3:i 5:RAN |
  - 6:all 1':NIGHT - - 6:~ - . | . . 5:it 6:was 3:ONE - 2:HOUSE - | - - . . . . 1:you 2:were 3:FAST 5:a | 6:SLEEP - 5:in 3:the 2:NEXT - 1:ONE - | - - . . . . . . | {E10}"""),
 bath=(A, f""". . . . . . . . 3:i 5:can | 6:HEAR - 5:you 3:RUN . 5:the 1':BATH - | - - . . . . 3:i 5:can | 6:HEAR - - 5:you - . . . 3:i 5:can |
  6:HEAR - 5:you 3:RUN . 5:the 1':BATH - | - 6:~ - . . . . . | . . 1:i'm 2:ONE 3:HOUSE - 5:to 3:the 2:LEFT - | - - . . . . . . | {R} | {E10}"""),
 stairs=(A, f""". . . . . . . . . . | 5:who's 3:THAT - 5:on 6:the 1':STAIRS - - | . . 5:in 3:MY . 5:COAT - - | . . . . . . . . . . |
  5:who's 3:THAT - 5:on 6:the 1':STAIRS - - | . . 6:in 5:MY . 3:COAT - 2:~ | - . . . . . . 1:are 2:you 3:COM | - 5:ing 3:or 2:GO - 1:ing - . | {R} | {E10}"""),
 leave=(B, f""". . . . . . . . . . | 5:LEAVE - 6:the 5:BED 3:WARM - . . | 5:LEAVE - 6:the 1':BED 6:WARM - . . | . . 3:for 5:who 6:EV - 5:er 3:I - . |
  5:LEAVE - 6:the 5:BED 3:WARM - . . | 5:LEAVE - 6:the 1':BED 6:WARM - . . | . . 3:for 5:who 3:EV - 2:er 1:I - . | 2:AM - - - . . . . | {R} | {E10}""")))
