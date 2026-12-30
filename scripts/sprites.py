"""Hand-placed pixel art. One character is one pixel, "." is transparent."""

# The same portrait as the profile picture, 28 x 28.
PORTRAIT_COLORS = {"a": "#ffd8ab", "b": "#fad8aa", "c": "#f4c9a6", "d": "#f0c09c", "e": "#9bd4ec", "f": "#e2af8d", "g": "#d0997f", "h": "#b4886d", "i": "#878b87", "j": "#9b705b", "k": "#955146", "l": "#584435", "m": "#b5192f", "n": "#722224", "o": "#371f14", "p": "#281d10", "q": "#2c180a", "r": "#251405"}
PORTRAIT = """
eeeeeeeeeeeeeeeeeeeeeeeeeeee
eeeeeeeeepprrrrrrreeeeeeeeee
eeeeeeepqooqrrqooooreeeeeeee
eeeeelopqqqqqprrqooooeeleeee
eeeeloorrqoooprrooqqoqleeeee
eeeepqqpqooqrrqroqqqoooeeeee
eeeloqrqqqqoqrqpqqqoqooleeee
eeeoopoqqooojlgorrpoqqoooeee
eeeooooprqojlqhrpoooorqoeeee
eeeoppoopofjoholgojloroleeee
eeeeropoojcgjjbdcgjgcoroeeee
eeeeoopqjdglqrjjdbhjjooeeeee
eeehgjoqcdhjjjljfcjljoeeeeee
eeejhglqaajjlrgfagorjleeeeee
eeehdjgocbaaaadabdfccleeeeee
eeeehhfbdaaaacabbddableeeeee
eeeehfcbddaabaadaccdbleeeeee
eeeeejhacddcabbfgggdgeeeeeee
eeeeekkhaddcabbdggfcjeeeeeee
eeeeejhlaaddabbaaabajeeeeeee
eeeeejhlbaaaaajjjjfheeeeeeee
eeeejnfckddabbbacabheeeeeeee
eeehnnfbgjdcbabfgddjeeeeeeee
eeemmnfadgkhfdaabdjheeeeeeee
ejnmmnfaacfhjhghgkkkeeeeeeee
mmmmmmgaabcfgjjonnmmkeeeeeee
mmmmmmmfaaaddffrnmmmmjjeeeee
mmmmmmmkfaaadddrmmmmmmmjeeee
""".split()

# Me from behind: the back of my head.
ME_COLORS = {
    "k": "#1a0d09", "H": "#38201a", "h": "#573526", "g": "#7a5038",
    "S": "#ffd8ab", "s": "#e2af8d", "d": "#b4886d",
}
HEAD = """
......gggggg.g......
....gghhhhhghhgg....
...ghhHHHHhHHHhhg.g.
..ghHHhHHHHHHHHHhhh.
..hHHHHHHHHHHhHHHHh.
.ghHhHHHHkHHHHHHHHHg
.hHHHHHHkHHHHHHHhHHh
.hHHHHHHHkkHHHHHHHH.
.HHHhHHHHHHHHHHHHHH.
.HHHHHHHHhHHHHHhHHH.
.HHkHHHhHHHHHkHHHHk.
.kHHHHkHHHhHHHHkHHk.
SskHHhHHHHHHHHHHHksS
SdkHHHHHkHHHkHHHHkdS
SdkHHkHHHHHHHHkHHkdS
SskHHHHkHHHkHHHHHksS
.sskkHHHHkHHHHkkkss.
...skkHkkHHkHHkks...
....sddkkdkkdkds....
.....dsSssssSSd.....
.....dSSSSSSSSd.....
""".split()

CAT_COLORS = {"b": "#0b0b0f", "r": "#3a3f4e", "e": "#d7f04a", "n": "#c98a94"}
CAT = """
.................r....r.
................rbr..rbr
................rbbrrbbr
................rbbbbbbr
.....rrrrrrrr..rbebbbebr
...rrbbbbbbbbrrrbebbbebr
..rbbbbbbbbbbbbbbbbnbbbr
.rbbbbbbbbbbbbbbbbbbbbr.
.rbbbbbbbbbbbbbbbbbbbr..
rbbbbbbbbbbbbbbbbbbbbr..
rbbbbbbbbbbbrbbbrbbbbr..
.rrrrrrrrrrrrrrrrrrrrr..
""".split()

# Spider-Man, crouch-ready on his little stand.
SPIDEY_COLORS = {"r": "#e0202e", "d": "#a31320", "w": "#ffffff", "b": "#2459c4", "n": "#173c8a", "k": "#14161c", "g": "#5b6675"}
SPIDEY = """
....rrrrr......
...rrrrrrr...rr
...rwwrwwr..rrr
...rwwrwwr..rd.
...drrrrrd.bb..
....drrrd.bb...
..bbrrkrrbb....
.bbrrkkkrrb....
.bb.rrkrr......
.rr.drrrd......
.rr.bbbbb......
...bbbnbbb.....
...bb...bbb....
...bb....bb....
...rr....rr....
..rrr....rrr...
.ggggggggggggg.
""".split()

PLANT_COLORS = {"g": "#2ea043", "G": "#238636", "l": "#56d364", "t": "#a5603c", "T": "#824a2e"}
PLANT = """
...l...l..
.gG.l.gG..
gGg.gGGg.l
.gGGgG..gG
g.GgGGgGg.
.gGGGGGg..
...GGG....
.TTTTTTT..
.ttttttt..
..ttttT...
..ttttT...
..tttTT...
""".split()
