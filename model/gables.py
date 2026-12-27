"""End windows and paired balcony bays in the older Liuyuan wings."""
from kit import *
from halls import window

WALL="f0f1ee"
def return_bay(f,a,w):
    # The short southern walls are largely blank on the map, but the
    # residence aerial shows narrow stacks of windows on both jambs.
    u=w*.5
    g=random.Random(round(67*sum(f(0,0))))
    for k in range(8):
        b=k*3.43+.155
        window(f,a,u,-.057,b+.591,1.479,2.032,g.choice(['2a414e','334653','1e3945','364a51']))
        for s in [-1,1]:
            box(*f(u+s*.754,-.11),b+.55,.061,.211,2.106,'b0c1cc',a)
        box(*f(u,-.103),b+2.635,1.573,.184,.082,'abb8bd',a)
        if k and g.random()>.41:
            box(*f(u,-.214),b+.06,.872,.437,.465,'d9d8cb',a)
            box(*f(u+.051,-.45),b+.113,.691,.026,.337,'747d7c',a)
            for j in range(4):
                box(*f(u+.051,-.472),b+.153+j*.08,.663,.019,.022,'c0bcae',a)
    cylinder(*f(w-.18,-.085),.165,.071,27.49,'d2d3cf',6)
    for j in range(9):
        cylinder(*f(w-.18,-.085),.265+j*3.43,.083,.065,'9ca4a4',6)

def arch(f,a,w):
    # Projecting wall piers, rainwater pipes, pitched shade hood and the
    # south-facing dark collector panels visible on the university aerial.
    u=w*.5
    b=27.527
    for s in (-1,1):
        x=u+s*(w*.5-.499)
        box(*f(x,-1.393),.197,.984,.74,27.521,WALL,a)
        for k in range(8):
            base=.31+k*3.43
            box(*f(x,-1.787),base,.504,.102,2.947,'395363:glass',a)
            box(*f(x,-1.866),base+2.371,.541,.067,.046,'c7cdcd',a)
            box(*f(x,-1.874),base-.038,.671,.184,.126,'ccd1cf',a)
        # Three longitudinal purlins under the overhang. Their highest edges
        # stay below the roof skin even at the lower end.
        for dx in (.531,1.611,2.713):
            box(*f(u+s*dx,-.257),b+1.513-.362*dx,.166,4.337,.189,'dcdcd5',a)
        beam(f(u,-2.62,b+1.767),f(u+s*3.61,-2.62,b+.447),.188,'d8dedf',4)
        quad(f(u,-2.644,b+1.816),f(u+s*3.652,-2.644,b+.5),
             f(u+s*3.652,1.97,b+.5),f(u,1.97,b+1.816),'808d90')
        quad(f(u,-2.542,b+1.565),f(u+s*3.462,-2.542,b+.239),
             f(u+s*3.462,-2.542,b-.1),f(u,-2.542,b-.1),'e8e9e4')
        quad(f(u,-2.557,b+1.265),f(u+s*1.832,-2.557,b+.525),
             f(u+s*1.722,-2.557,b+.297),f(u,-2.557,b+.297),'51606a')
    for row in range(2):
        for i in range(8):
            x=u+(i-3.5)*1.354
            y=3.324+row*2.981
            shade='2f4251' if (i+row)%3==0 else '394955'
            quad(f(x-.655,y,b+.394),f(x+.655,y,b+.394),
                 f(x+.655,y+2.326,b+1.378),f(x-.655,y+2.326,b+1.378),shade+':glass')
            box(*f(x,y+2.35),b,.088,.132,1.344,'97a1ab:metal',a)
            beam(f(x-.66,y,b+.406),f(x-.66,y+2.316,b+1.398),.028,'a6aab1:metal',4)
        for dy,h in [(0,.384),(2.31,1.366)]:
            box(*f(u,3.324+row*2.981+dy),b+h,11.05,.098,.063,'a7adaf:metal',a)
    cylinder(*f(u+2.8,9.87),b,1.049,1.735,'8c9495:metal',14)
    for k in [0.,.68,1.51,1.726]:
        cylinder(*f(u+2.8,9.87),b+k,1.08,.065,'b5bbbb:metal',14)

