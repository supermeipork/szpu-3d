"""Fine street furniture visible at eye height in the two residential courts."""
from kit import *

def glazed_pot(x,y,h):
    # Profile of the lip, collar, soil, lower edge and foot of a ceramic pot.
    rng=random.Random(round(x*87149+y*498))
    rims=[(.021,.385,'70594e'),(.056,.391,'8b6a57'),(.071,.38,'826554'),(.083,.38,'8c705f'),
          (.17,.396,'9f7f68'),(.445,.449,'8b6b57'),(.452,.465,'b38e75'),(.465,.471,'987865'),
          (.504,.467,'967761'),(.517,.478,'ab846c'),(.525,.485,'af8c76'),(.554,.482,'b69278'),
          (.565,.454,'977761'),(.566,.421,'634332'),(.524,.415,'57402c')]
    v=[]; faces=[]
    for j in range(len(rims)-1):
        dz,r,c=rims[j]
        up,rt,_=rims[j+1]
        for i in range(44):
            a=i*pi/22
            b=a+pi/22
            p=lambda a,r,z:(x+r*cos(a),y+r*sin(a),h+z)
            quad(p(a,r,dz),p(b,r,dz),p(b,rt,up),p(a,rt,up),c)
    cylinder(x,y,h+.464,.412,.064,'372a20',36)
    for i in range(95):
        a=rng.uniform(-pi,pi)
        s=rng.uniform(.12,.39)
        r=rng.uniform(.011,.032)
        p=x+s*cos(a);q=y+s*sin(a)
        sphere(p,q,h+.521,r,rng.choice(['765842','624933','523927','896851','473424']),1.,.72,n=6)

    # Ribbed rosettes. Each blade has a raised midrib and droops toward
    # its tip. The inner whorl is lighter, more upright and thinner.
    palette=['2b5b2c','486328','316433','5e832d','4a7733','579737','4c8a2c','708f45']
    for cluster in range(4):
        ang=cluster*2.32
        size=[1.,.61,.62,.53][cluster]
        origin=Vector((x+(.202*cos(ang) if cluster else 0.),
                       y+(.202*sin(ang) if cluster else 0.),h+.527))
        for j in range(21):
            k=j/20
            a=j*2.39996+ang+rng.uniform(-.47,.22)
            s=rng.uniform(.76,1.08)*size
            dr=s*(.73-.59*k)
            height=s*(.416+.652*k)
            fall=s*.76*(1-k)**2
            width=s*rng.uniform(.075,.116)
            u=Vector((cos(a),sin(a),0))
            v=Vector((-sin(a),cos(a),0))
            z=Vector((0,0,1))
            c=tinted(rng.choice(palette),.88+.28*k)
            def point(t,m):
                sil=(sin(pi*max(0.,min(1.,t)))**.71)*width*(1.25-t*.45)
                cu=dr*t*(1.1-.1*t)
                cv=.043*sin(t*3.754+j)
                h0=height*t*(1.93-.93*t)-fall*t*t*t
                return tuple(origin+u*cu+v*(cv+sil*m)+z*(h0+.31*sil*abs(m)+m*sil*.2*sin(j+t*6)))
            for step in range(7):
                t=step/7
                t1=t+1/7
                for side in [-1,1]:
                    quad(point(t,0),point(t1,0),point(t1,side),point(t,side),
                         tinted(c,(1.08 if side>0 else .89)*(.83+.23*t))+':leaf')
                if step and step<6 and j%3==0:
                    beam(point(t,0),point(t1,0),.0023,'8eaa61',3)

def booth(f,h,angle,short,label):
    theme='183e67' if short else '164d7f'
    def cub(u,v,z,w,d,k,c):
        box(*f(u,v),h+z,w,d,k,c,angle)
    def tube(u,v,z,r,length,c):
        beam(f(u,v,h+z),f(u,v-length,h+z),r,c,12)
    # Nameplate positioned on the service bay, clear of the sliding door.
    center=-.445
    cub(center,-1.316,.478,1.394,.055,.43,'5e7076:metal')
    cub(center,-1.348,.494,1.369,.024,.4,'dce2df')
    glyph(label,f(center,-1.371,h+.693),.91,.264,angle,theme,'sign',.017)
    for i in [-1,1]:
        for j in [-1,1]:
            tube(center+i*.613,-1.354,.697+j*.137,.021,.025,'8d9494:metal')
            cub(center+i*.613,-1.38,.697+j*.137,.022,.004,.003,'455053')
    # Brushed kick strip, rain grooves, sliding service window handles.
    for i in range(13):
        cub(-1.502+.167*i,-1.247,.419,.011,.035,.55,'bbc3c0')
    cub(-.456,-1.28,.216,2.222,.04,.09,'7e8988:metal')
    for j in range(2):
        cub(.514-.188*j,-1.314,1.138,.022,.052,.933,'c0c7c3:metal')
        cub(.492-.183*j,-1.345,1.395,.027,.036,.18,'343b40')
    for j in range(3):
        cub(-.53,-1.401+j*.051,1.093,1.874,.013,.012,'c0c6c5:metal')
    cub(1.1,-1.368,.315,.765,.027,.184,'717a7b:metal')
    for j in range(3):
        cub(1.1,-1.384,.354+j*.042,.64,.02,.02,'3d4b4d')
    tube(.821,-1.357,.91,.052,.052,'707d81:metal')
    tube(.821,-1.412,.91,.023,.007,'212938')
    # Fitted channels on the canopy, thin divisions and corner fasteners.
    awning=2.05 if short else 2.37
    cub(0,-1.766,3.03,awning*2,.034,.017,'a6b3b7:metal')
    for i in range(4):
        u=awning*(-.98+.65*i)
        cub(u,-1.762,2.725,.006,.015,.317,'153353')
        for z in [2.73,2.995]:tube(u+.019,-1.763,z,.0074,.014,'93abae:metal')
    for s in [-1,1]:
        for j in range(8):
            z=.28+j*.307
            tube(s*1.546,-1.286,z,.008,.015,'828e8d:metal')
        cub(1.597*s,-1.265,.215,.041,.137,2.34,'7a8587:metal')
    # Printed notice behind an acrylic frame, fixed to the front sash.
    ux=-.53
    for s in [-1,1]:
        cub(ux+.163*s,-1.331,1.474,.014,.012,.444,'9ca7a5')
        cub(ux,-1.331,1.694+.218*s,.335,.015,.011,'9ca7a5')
    glyph('温馨提示',f(ux,-1.336,h+1.865),.226,.049,angle,'f7f8ef','sign',.0014)
    glyph('下车推行',f(ux,-1.335,h+1.733),.234,.051,angle,'414e55','sign',.0011)
    glyph('有序停放',f(ux,-1.335,h+1.642),.234,.051,angle,'414e55','sign',.0011)
    glyph('请勿占道',f(ux,-1.335,h+1.55),.234,.051,angle,'414e55','sign',.0011)
