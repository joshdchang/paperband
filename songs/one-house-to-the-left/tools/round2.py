from hooks import *
R = ". . . . . . . ."
E10 = R + " . ."
N = "Bb Bb F/A Dm Bb F/A C Bb Dm C"
write(dict(
 first=(C, f""". . . . . . . . . . | 5:DON'T - 3:un 6:PACK - - . . | 5:DON'T - 3:un 1':PACK - - . . | . 3:it's 5:ON 6:ly 5:TILL . 3:the 2:MOR - 1:ning |
  5:DON'T - 3:un 6:PACK - - . . | 5:DON'T - 3:un 1':PACK - 6:~ - . | . 1:i'm 2:ONE 3:HOUSE - 5:to 3:the 2:LEFT - - | {R} | {R} | {E10}"""),
 left=(N, f""". . . . . . . . . . | 5:DON'T - 3:un 6:PACK - - . . | 5:DON'T - 3:un 1':PACK - - . . | . 3:you're 5:ON 6:ly 5:THERE . 3:till 2:THURS - 1:day |
  5:DON'T - 3:un 6:PACK - - . . | 5:DON'T - 3:un 1':PACK - - . . | . 1:i'm 2:ONE 3:HOUSE - 5:to 3:the . 1':LEFT - | - - - . . . . . | {R} | {E10}"""),
 yet=(N, f""". . . . . . . . . . | 5:DON'T - 3:un 6:PACK - - . . | 5:DON'T - 3:un 1':PACK - - . . | . 3:you're 5:ON 6:ly 5:THERE . 3:till 2:THURS - 1:day |
  5:DON'T - 3:un 6:PACK - - . . | 5:DON'T - 3:un 1':PACK - - . . | . 1:i'm 2:ONE 3:HOUSE - 5:to 3:the . 6:LEFT - | - - - . . . . . | . . 1:is 2:it 3:YOU - 5:~ 2:yet | - - . . . . . . . ."""),
 hops=(N, f""". . . . . . . . . . | 3:DON'T - 1:un 5:PACK - - . . | 5:DON'T - 3:un 6:PACK - - . . | 6:DON'T - 5:un 1':PACK - - - 6:i'm 5:one . |
  6:HOUSE - 5:to 3:the 5:LEFT - - . | . . 3:DON'T - 5:un 2:PACK - - | - . . . . 1:till 2:THURS - 1:day - | {R} | {R} | {E10}"""),
 stay=(N, f""". . . . . . . . . . | 5:DON'T . 3:un 6:PACK - - - . | . 5:DON'T 3:un 1':PACK - - - - | . . 6:you're 5:ON 6:ly 5:THERE 3:till 2:THURS - 3:day |
  5:DON'T . 3:un 6:PACK - - - . | . 5:DON'T 3:un 1':PACK - - 7:~ - | - . . 3:i'm 5:ONE 6:HOUSE . 3:to 2:the 5:LEFT | - - - - . . . . | . . . . 5:DON'T . 3:un 2:PACK | - - - . . . . . . ."""),
 answer=(N, f""". . . . . . . . . . | 5:DON'T - 3:un 6:PACK - - . . | . . . . 1:i'm 2:ONE 3:HOUSE - | 5:to 3:the 2:LEFT - . . . . . . |
  5:DON'T - 3:un 1':PACK - - . . | . . . . 1:i'm 2:ONE 3:HOUSE - | 5:to 3:the 6:LEFT - - - . . . . | 5:DON'T - 3:un 6:PACK - - 5:DON'T - | 3:un 1':PACK - - - . . . | . 3:till 5:THURS - 2:day - - . . .""")))
