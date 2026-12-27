"""Xili Lake main arch, reconstructed from the
front elevation and bird's-eye images by Zhang Lei and Ma Taiwei. All siting
is local and approximate. The folded parasol and movable crowd barriers are
the arrangement in the high view. They are not permanent fixtures.
"""
from kit import *

middle=5.5
silver="cad1d5:metal"
steel="9ea8a8:metal"
slate="535a61:metal"
rubber="2f3235"
blue="204794"
warm="cac0ad"
yellow="e7b739"

def arch():
    # Circular inside and outside profiles, with radial edges to the panels.
    # The small gaps reveal dark joints, not slits through to the sky.
    group("01 正门 · 校名墙与拱门")
    R=31.1
    depth=.824
    summit=10.34
    theta=math.acos(1-(summit-.093)/R)/23
    def p(t,x,d=0):
        return (354+x, middle+(R-d)*sin(t), summit+(R-d)*cos(t)-R)
    faces=[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
    for i in range(-23,23):
        a=i*theta
        b=(i+1)*theta
        u=a+(.00202 if i==0 else .00042)
        v=b-(.00202 if i==-1 else .00042)
        def block(start,stop,left,right,top,bottom,shade):
            vs=[p(t,x,d) for t in [start,stop] for x,d in
                [(left,bottom),(right,bottom),(right,top),(left,top)]]
            emit(vs,faces,shade)
        block(a,b,-1.255,1.252,.032,depth-.026,'454e54:metal')
        block(u,v,-1.29,1.29,0,depth,('e1e6e9','e7ecee','dadfe5','e3e8ed','dfe4e8')[i%5]+':metal@satin')
        # Folded returns and the two longitudinal joints on the soffit.
        for x in (-1.26,1.26):
            beam(p(u,x,depth+.006),p(v,x,depth+.006),.019,'67737b:metal',5)
        for x in [-.568,.568]:
            beam(p(u,x,depth+.004),p(v,x,depth+.004),.009,'5f676e',4)
        if i%2==0 and -19<i<19:
            for x in [-.89,.89]:
                a1=(u+v)*.5
                beam(p(a1,x,depth-.036),p(a1,x,depth+.039),.132,slate,12)
                beam(p(a1,x,depth+.038),p(a1,x,depth+.047),.105,'fff7d6:light',12)
    box(354,middle,9.404,2.72,.223,1.016,'b2bcc8:metal')
    box(355.387,middle,9.504,.057,.106,.89,'dee3ed:metal')
    sphere(354,middle,10.62,.98,"e9f1fc:metal@polished",n=40)
    for s in (-1,1):
        y0=middle+s*13.36
        rad=.61
        # The head of each column terminates against the sloping beam.
        count=32
        upper=[]
        lower=[]
        for i in range(count):
            x=354+cos(2*pi*i/count)*rad
            y=y0+sin(2*pi*i/count)*rad
            lower.append((x,y,.16))
            upper.append((x,y,summit-R+sqrt((R-depth)**2-(y-middle)**2)+.025))
        emit(lower+upper,[(i,(i+1)%count,count+(i+1)%count,i+count) for i in range(count)]
              +[tuple(range(count-1,-1,-1)),tuple(range(count,count*2))],'ddd9d1')
        for j in range(6):
            cylinder(354,y0,.21+j*1.015,.617,.025,"9e9e9c:metal",32)

def porters_lodge(s):
    """Tile returns, aluminium frames, sills and asymmetric entrance doors."""
    group('01 正门 · 值班室及通道')
    y=middle+s*16.27
    def part(x,u,z,w,d,h,shade):
        box(x,y+s*u,z,w,d,h,shade)
    for i in range(3):
        part(353.81-.235*i,0,.132+.159*i,6.2-.481*i,4.86-.205*i,.159,'b1a89a' if i==0 else 'ddd4c1')
        part(356.876-.473*i,0,.255+.159*i,.073,4.85-.205*i,.041,'918979')
    part(352.975,0,.604,5.042,4.26,1.106,warm)
    part(352.976,0,1.708,5.005,4.197,1.517,'3a5365:glass')
    part(352.95,0,3.225,5.275,4.59,.476,'ded6c6')
    part(352.95,0,3.692,5.31,4.628,.054,'858783:metal')
    # The inner bay is a glazed door reaching all the way to the landing.
    for x in [355.525,350.41]:
        face=1 if x>353 else -1
        part(x,-1.336,.633,.113,.806,2.204,'41596b:glass')
        part(x+face*.052,-1.324,.63,.035,.785,.156,steel)
        for u in (-2.09,-1.756,-.894,.207,1.228,2.056):
            h=2.578 if u in (-1.756,-.894) else 1.55
            part(x,u,3.267-h,.17,.067,h,'757c82:metal')
        part(x,.624,1.661,.218,2.985,.107,'c9c8be')
        for z in (2.828,3.155):
            part(x,0,z,.158,4.223,.066,'a2aab1:metal')
        for i in range(6):
            part(x+face*.102,-1.94+i*.71,3.24,.025,.016,.455,'928c83')
        for i in range(4):
            part(x+face*.009,-.709+i*.743,.658,.011,.019,.955,'948674')
        part(x+face*.092,-1.594,1.371,.044,.037,.44,silver)
    for side in (-1,1):
        for x in (350.46,351.68,352.95,354.21,355.464):
            part(x,side*2.111,1.66,.061,.096,1.585,steel)
        for z in (1.651,2.823):
            part(352.95,side*2.114,z,5.127,.093,.078,steel)
    for u in (-1.957,2.039):
        part(352.98,u,.61,5.213,.379,2.62,'d9cfbb')
        for z in (1.174,1.834,2.484,3.137):
            part(352.99,u,z,5.223,.384,.013,'918779')
    part(355.635,-1.076,3.277,.075,.869,.303,'f0f0e6')
    glyph('正 门',(355.68,y-s*1.076,3.425),.54,.166,pi/2,'29353d','sign',.014)
    for z,c in [(2.763,'e13e30'),(2.973,'274ec0')]:
        part(355.662,-1.991,z,.168,.206,.172,c+':enamel')
    # Narrow blue and white cabinets, one against the wall, one at the edge.
    x=355.99 if s<0 else 358.28
    u=.608 if s<0 else 1.33
    part(x,u,.612 if s<0 else .171,.62,1.082,2.062,'1d4289')
    z=.612 if s<0 else .171
    part(x+.323,u,z,.051,1.082,2.08,'e9eade')
    for j in range(2):
        for k in range(2):
            part(x+.362,u+(k-.5)*.478,z+.117+j*.966,.023,.42,.833,'233e59' if k else '436580')
    part(x,u,z+2.06,.765,1.209,.104,'f6f2ea')
    if s==1:
        for k in range(11):
            part(x+.078,1.33-.629,z+.616+k*.079,.395,.024,.031,'b4bcc0')


def canopies(s):
    """The zinc canopy over the turnstiles and the separate blue tent."""
    group('01 正门 · 雨棚与道闸')
    y=middle+s*11.235
    def at(x,r,h=0):
        return (x,y+s*r,3.564-.121*r*r+h)
    for i in range(12):
        u=-1.704+.284*i
        quad(at(350.38,u),at(355.56,u),at(355.56,u+.284),at(350.38,u+.284),
             ('657887','6b7983','7b878d')[i%3]+':metal')
    for r in (-1.704,-.852,0,.852,1.704):
        beam(at(350.34,r,.013),at(355.63,r,.013),.04,silver)
    for x in [350.41,351.71,352.99,354.27,355.57]:
        rail([at(x,t,-.013) for t in np.linspace(-1.704,1.704,13)],.045,silver)
        if x in (351.71,354.27):
            continue
        for r in (-1,1):
            cylinder(x,y+1.193*r,.169,.058,3.214,steel,8)
            for t in (.52,1.59):
                beam((x,y+s*r*1.193,2.694),at(x,r*t,-.054),.028,silver,5)
    # Tapered turnstile cabinets and folding arms under the canopies.
    for index,offset in enumerate([9.8,10.74,11.68,12.62]):
        y1=middle+s*offset
        box(353.14,y1,.188,1.779,.284,.965,'8c9ea4:metal')
        box(353.14,y1,1.139,1.834,.267,.109,'536777:metal')
        box(354.039,y1,.38,.039,.217,.733,'286c93')
        box(353.83,y1,1.261,.263,.201,.052,'1e3341:glass')
        box(353.867,y1,1.31,.039,.124,.009,'2eb6a5:light')
        if index<3:
            for j in range(3):
                a=.44+j*2*pi/3
                beam((353.3,y1+.146*s,.784),(353.3+.352*cos(a),y1+.675*s,.784+.355*sin(a)),.021,silver)
    for x in (351.24,354.17):
        for r in (-1,1):
            box(x,y+1.849*r,.134,.237,.109,.861,'547d9b:metal')
            box(x,y+1.849*r,.97,.283,.134,.075,silver)
    if s==1:
        # The later high view shows a second pitched fabric canopy.
        x0=355.73
        x1=359.22
        y1=16.923
        for sign in [-1,1]:
            v=y1+1.26*sign
            def cloth(u,q):
                return (u,y1+q*1.26*sign,3.792-q*.739-.049*sin(q*pi))
            for i in range(8):
                j=i/8.
                k=j+.125
                quad(cloth(x0,j),cloth(x1,j),cloth(x1,k),cloth(x0,k),
                     ('1251b4','165dba','1756bb')[i%3])
            for x in (x0+.043,x1-.043):
                cylinder(x,y1+1.227*sign,.2,.029,2.924,L,8)
                box(x,y1+1.227*sign,.154,.23,.213,.148,steel)
                rail([cloth(x,q) for q in np.linspace(0,1,9)],.019,'a2bcdb')
                beam((x,v,2.63),cloth(x,.715),.016,'e6e3ce',5)
            box((x0+x1)/2,v,2.908,x1-x0,.056,.182,'144a9f')
            box((x0+x1)/2,v,2.898,x1-x0,.071,.022,'e4e3df')
            for j in range(3):
                x=356.14+1.28*j
                box(x,y1+sign*1.396,.177,.085,.11,.894,silver)
                box(x,y1+sign*1.396,1.045,.12,.144,.128,'135b84')
        beam((x0,y1,3.792),(x1,y1,3.792),.028,'ced5df')
    # Red-striped vehicle barrier. The visible red disk is on the left.
    y1=middle+s*9.137
    box(352.925,y1,.182,.416,.39,1.146,'ddb243')
    box(352.919,y1,1.313,.438,.414,.113,'5d6670')
    box(352.705,middle+s*7.465,1.196,.079,3.532,.084,'d6dce0')
    for i in range(5):
        box(352.75,middle+s*(6.17+i*.622),1.197,.015,.207,.083,'af383f')
    yc=middle+s*6.44
    beam((352.75,yc,1.236),(352.801,yc,1.236),.195,'ece5cf',16)
    beam((352.801,yc,1.236),(352.821,yc,1.236),.169,'c22c24' if s<0 else blue,16)
    box(352.838,yc,1.205,.026,.221,.049,W)
    if s>0:
        for dz in (-1,1):
            beam((352.84,yc+.114,1.229),(352.84,yc+.057,1.229+dz*.053),.017,W,5)

def barrier(p0,p1,count):
    """Removable low fences with rounded corners, welded rungs and weighted feet."""
    dx,dy=p1[0]-p0[0],p1[1]-p0[1]
    span=hypot(dx,dy)/count
    turn=atan2(dy,dx)
    xy=frame(*p0,turn)
    for i in range(count+1):
        x=i*span
        box(*xy(x,0),.132,.356,.55,.063,'c19930',turn)
        box(*xy(x,0),.182,.278,.431,.067,yellow,turn)
        box(*xy(x,0),.235,.071,.098,.667,'b8bfc1:metal',turn)
        box(*xy(x,0),.847,.084,.104,.091,'dde3e3',turn)
        box(*xy(x,0),.593,.087,.093,.091,'e4dcaa',turn)
    for i in range(count):
        x=i*span
        for offset in (-1,1):
            u=x+(.112 if offset>0 else span-.112)
            rail([xy(u+offset*.108*(1-cos(a)),0,.768+.117*sin(a)) for a in np.linspace(0,pi/2,4)],.022,silver,5)
            beam(xy(u,0,.283),xy(u,0,.771),.022,silver,5)
            beam(xy(u,0,.411),xy(u-.107*offset,0,.41),.02,steel,5)
        beam(xy(x+.217,0,.885),xy(x+span-.217,0,.885),.022,'dde4e4:metal',6)
        beam(xy(x+.104,0,.286),xy(x+span-.104,0,.286),.023,silver,5)
        for u in np.linspace(x+.255,x+span-.255,max(3,round((span-.31)/.14))):
            box(*xy(u,0),.29,.022,.027,.593,silver,turn)

def lane(s):
    group('01 正门 · 车道及分隔栏')
    barrier((355.653,middle+5.51*s),(366.418,middle+5.92*s),4)
    barrier((354.16,middle+9.69*s),(361.92,middle+11.37*s),3)
    barrier((365.92,middle+13.46*s),(373.53,middle+16.46*s),3)
    for u,offset in [(356.3,6.432),(362.02,12)]:
        y=middle+s*offset
        cylinder(u,y,.138,.126,.057,slate,10)
        cylinder(u,y,.195,.063,.974,'c43224',10,.054)
        for j in range(3):
            cylinder(u,y,.356+j*.286,.066,.138,W,10)
        cylinder(u,y,1.159,.069,.054,W,8)
    # Rubber speed cushion. Alternate the colours of individual blocks.
    for i in range(11):
        y=middle+s*(6.493+.373*i)
        box(364.1,y,.135,.349,.366,.06,rubber)
        box(364.1,y,.182,.268,.365,.058,yellow if i%2 else rubber)
        for j in [-1,1]:
            cylinder(364.1+.091*j,y,.237,.017,.009,slate,5)
    for i in range(8):
        box(357.694,middle+s*(6.13+i*.351),.141,.175,.192,.024,'f1d988@paint')
    # Taper the vehicle lane next to the strip of fixed bollards.
    for a,b in [(354.57,357.77),(358.89,365.07)]:
        line((a,middle+s*(5.99+.038*(a-355))),(b,middle+s*(5.99+.038*(b-355))),.167,.096,.018,L+'@paint')


def parasol(x,y):
    group("01 正门 · 折叠遮阳伞")
    box(x,y,.136,.724,.574,.11,'aba89f',.13)
    box(x,y,.244,.613,.473,.065,'d7d3c6',.13)
    cylinder(x,y,.248,.079,.292,slate,10)
    cylinder(x,y,.374,.038,2.614,'363e46:metal',10)
    cylinder(x,y,2.971,.052,.126,'506b8a:metal',8,.036)
    folds=[(1.258,.188),(1.49,.152),(1.796,.113),(2.044,.084),
           (2.107,.092),(2.602,.091),(2.889,.065),(2.967,.023)]
    # Slightly twisted pleats, pinched where the cover is tied.
    def tip(i,j):
        z,r=folds[j]
        r*=1.22 if i%2 else .714
        a=2*pi*i/20+j*.117
        return (x+r*cos(a),y+r*sin(a),z+.054*sin(i*2*pi/5) if not j else z)
    for i in range(20):
        for j in range(len(folds)-1):
            quad(tip(i,j),tip(i+1,j),tip(i+1,j+1),tip(i,j+1),
                 ('1849a3','1c51b5','133583','245cc1')[i%4])
    cylinder(x,y,2.036,.118,.073,'112d61',12)
    for i in range(10):
        beam((x,y,1.438),tip(i*2+1,0),.009,slate,4)
    beam((x,y,2.054),(x+.154,y+.067,1.844),.022,'1d4594',4)
    beam((x+.154,y+.067,1.844),(x+.171,y+.021,1.698),.024,'163977',4)

def road_sign():
    group("01 正门 · 道路标识")
    x,y=358.19,19.47
    for j in (-1,1):
        cylinder(x,y+j*.332,.165,.027,2.595,'9aa4a3:metal',7)
        box(x,y+j*.332,.148,.744,.182,.093,slate)
        beam((x,y+j*.332,.494),(x-.299,y+j*.332,.193),.021,silver)
    box(x,y,.43,.083,.918,2.279,'d4d8d7')
    box(x+.051,y,.454,.031,.879,2.224,'284e85')
    for j in range(3):
        z=2.417-.463*j
        for k,col in enumerate(['e8e7d9','b13c2f','f4f1e8']):
            beam((x+.067+k*.016,y,z),(x+.087+k*.016,y,z),.195-.023*k,col,16)
        if j==0:
            beam((x+.13,y-.101,z-.093),(x+.13,y+.11,z+.103),.027,'a23530')
        elif j==1:
            beam((x+.13,y-.104,z+.085),(x+.13,y+.121,z-.084),.023,'ac3731')
            beam((x+.13,y-.104,z-.084),(x+.13,y+.121,z+.085),.023,'ac3731')
        else:
            glyph('15',(x+.128,y,z),.178,.132,pi/2,'23282b','sans',.012)
    for j in range(3):
        box(x+.082,y,.899-j*.206,.026,.854,.014,'b5cdde')
    for j,txt in enumerate(['限速慢行','行人优先','请勿鸣笛']):
        glyph(txt,(x+.107,y,1.215-j*.204),.709,.134,pi/2,'eff1dc','sign',.011)
    box(x+.081,y,.725,.024,.879,.027,'d7dcd6')

def barricade():
    # In the high view, seven raised bollards sit on the island.
    group("01 正门 · 中央分隔带")
    box(366.64,5.5,.125,.774,12.36,.063,'706e63')
    for i in range(16):
        box(366.64,-.241+.764*i,.169,.716,.758,.048,yellow if i%2 else rubber)
    for i in range(7):
        y=-.21+1.907*i
        cylinder(366.64,y,.201,.198,.089,'726552:metal',14)
        cylinder(366.64,y,.273,.151,.658,'dcb043:metal',14)
        cylinder(366.64,y,.821,.159,.069,'f8eed3',14)
        cylinder(366.64,y,.918,.157,.026,'d0d4cd:metal',14)

def fittings():
    for s in (-1,1):
        porters_lodge(s)
        canopies(s)
        lane(s)
    parasol(364.17,9.73)
    road_sign()
    barricade()

