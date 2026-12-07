#!/usr/bin/env python3
"""Makes poster-24x36.html from poster.html: same design, 288 px taller, scaled to 24x36 in."""
s = open('poster.html').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
rep('@page { size: 18in 24in; margin: 0; }', '@page { size: 24in 36in; margin: 0; }')
rep('html, body { width: 1728px; height: 2304px; }',
    'html { width: 2304px; height: 3456px; overflow: hidden; } body { width: 1728px; height: 2592px; zoom: 1.33333; }')
# rocket marks follow the slightly larger painting; co-op sticker follows the debug section
rep('left:1196px; top:104px">1<', 'left:1202px; top:107px">1<')
rep('left:1592px; top:900px">2<', 'left:1608px; top:930px">2<')
rep('left:1650px; top:660px">3<', 'left:1667px; top:676px">3<')
rep('left:1284px; top:616px; width:340px', 'left:1292px; top:634px; width:340px')
rep('left:1432px; top:1376px; width:214px; height:222px;', 'left:1410px; top:1490px; width:240px; height:250px;')
rep('<img src="art/s-coop.png" style="top:0; height:200px"><p class="b" style="font-size:20px">', '<img src="art/s-coop.png" style="top:0; height:226px"><p class="b" style="font-size:22px">')
rep('</style>', '''
/* 24x36 overrides */
#space { height: 1180px; }
h1 { top: 122px; }
.sub { top: 520px; }
.sub + .sub { top: 558px !important; }
#mars { top: 612px; }
#build { top: 752px; }
.tanks { margin-top: 34px; }
#codes { top: 1180px; height: 340px; }
#codes .title { top: 26px; } #codes .grid { top: 92px; }
#codes h3 { font-size: 31px; } #codes p { font-size: 22px; }
#debug { top: 1520px; height: 520px; }
.term { top: 100px; }
.row { height: 70px; }
.row .bug { font-size: 38px; } .row .says { font-size: 32px; white-space: nowrap; } .row .q { font-size: 31px; } .row .q small { font-size: 22px; }
#memes { top: 2040px; height: 420px; }
#memes .grid { top: 14px; }
#memes .meme { height: 394px; }
#memes .meme img { height: 342px; top: -16px; }
#memes .meme p { font-size: 24px; }
#foot { top: 2460px; height: 132px; }
#foot .big { top: 43px; } #foot .btn { top: 37px; } #foot .credit { top: 54px; }
</style>''')
open('poster-24x36.html', 'w').write(s)
