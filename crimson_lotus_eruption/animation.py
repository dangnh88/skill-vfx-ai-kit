"""Crimson Lotus Eruption. Layout uses screen pixels relative to the flower's root."""
from math import atan2, cos, degrees, hypot, pi, sin, tau
from random import Random

PIVOT = [.5, .06]
SIZE = dict(rear=400, side=480, front=416, cup=352, bud=480,
            bud_left=480, bud_right=480, bud_light=480, heart=352)


def k(f, **values):
    return dict(t=round(f/60, 6), **{n:round(v, 5) if isinstance(v,float) else v for n,v in values.items()})


def sprite(name, x, y, z, keys, **opts):
    return dict(image=name, x=round(x,3), y=round(-y,3), z=z, keys=keys, **opts)


def glow(x, y, z, w, h, color, beats, blend='add', **opts):
    keys=[k(f,s=s,a=a) for f,s,a in beats]
    keys[0]['tint']=color
    return sprite('glow',x,y,z,keys,blend=blend,fixed=dict(sx=w/128,sy=h/128),**opts)


def shape(name, x, y, z, beats, **opts):
    # Length is measured from the hinge to the painted point.
    keys=[k(f,sx=width/(.88*SIZE[name]),sy=length/(.88*SIZE[name]),r=angle,a=a)
          for f,width,length,angle,a in beats]
    return sprite('lotus_'+name,x,y,z,keys,pivot=PIVOT,**opts)


def floor(rng):
    # Broad warm bounce on the cold stone, with a dark contact shadow under the flower.
    yield glow(0,-35,-10,2850,1900,'#1d0d12',[(0,1,0),(27,1,.48),(72,1,.66),(117,1,.94),(150,1,.58),(180,1,0)],'normal')
    yield glow(0,0,-8,1480,740,'#df451b',[(0,.1,0),(27,.58,.38),(73,.77,.48),(89,.69,.42),(98,.82,.58),(108,.9,.65),(117,1,.8),(135,1,.62),(161,.85,.22),(180,.6,0)])
    yield glow(0,10,-7,750,265,'#190309',[(0,0,0),(48,.42,.61),(90,.5,.9),(117,1,1),(145,.89,.78),(170,.6,0)],'normal')
    for side in [-1,1]:
        yield glow(side*177,48,-6,413,147,'#ff4811',[(0,0,0),(99,.22,0),(117,1,.66),(139,.95,.46),(163,.56,0)])
        yield glow(side*121,24,-3,299,101,'#160204',[(100,0,0),(116,1,.91),(135,1,.88),(159,.7,0)],'normal')
    # Trace the eight lobes from the center before the matching ember texture takes over.
    paths=[]
    for j in range(8):
        a=j*pi/4
        for sign in [-1,1]:
            path=[]
            for n in range(25):
                t=n/24
                r=283*t
                b=a+sign*.395*(1-t**3)
                path.append([round(r*cos(b),2),round(-.32*r*sin(b),2)])
            paths.append(path)
    yield dict(paths=paths,width=1.1,z=-5,blend='add',keys=[
        k(1,trace=0,a=0,tint='#ff5016'),k(9,trace=.19,a=.95),k(27,trace=1,a=.84,ease='out2'),
        k(48,trace=1,a=0)])
    yield sprite('lotus_mark',0,0,-4,[k(0,s=.16,a=0),k(13,s=.63,a=.10),k(27,s=1,a=.91,ease='out2'),
        k(55,a=.65),k(86,a=.95),k(96,a=.82),k(117,a=.83),k(145,a=.76),k(161,a=.71),
        k(174,a=.19),k(180,a=0)],fixed=dict(sx=666/596,sy=214/596),blend='add')
    # Three pressure fronts cross the ground. The last one lingers around the bloom.
    for i,(start,reach,opacity) in enumerate([(90,272,.58),(99,322,.72),(108,349,.87)]):
        end=[119,132,169][i]
        keys=[k(start,s=.15,a=0,r=i*113),k(start+3,s=.46,a=opacity),
              k(start+9,s=1,a=opacity,ease='out2'),k(end-7,s=1.045,a=opacity*.42),k(end,s=1.07,a=0)]
        if i==2:
            keys.insert(3,k(134,s=1.016,a=.77))
        yield sprite('lotus_wave',0,0,-2,keys,fixed=dict(sx=reach/240,sy=reach*.323/240),blend='add')
    yield sprite('lotus_wave',0,0,-3,[k(3,s=.12,a=0,r=0),k(25,s=.87,a=.6,r=13,ease='out2'),
        k(52,s=.89,a=.41,r=37),k(88,s=.52,a=.26,r=78),k(91,s=.45,a=0,r=84)],
        fixed=dict(sx=1.38,sy=.43),blend='add')
    for j in range(15):
        a=tau*(j+rng.uniform(-.2,.2))/15
        path=[]
        for n in range(14):
            r=23+n*rng.uniform(13,17)
            b=a+rng.uniform(-.055,.055)
            path.append([round(r*cos(b),2),round(-.33*r*sin(b),2)])
        yield dict(paths=[path],width=rng.uniform(.45,.94),z=-1,blend='add',keys=[
            k(107,trace=0,a=0,tint='#ff4f0b'),k(116,trace=1,a=.64),k(140,a=.42),k(166,a=0)])


def caster():
    yield glow(-423,139,85,167,30,'#070306',[(0,1,1),(207,1,1)],'normal',role='caster')
    yield glow(-399,122,84,285,106,'#ff661e',[(0,1,0),(40,1,.24),(89,1,.18),(117,1,.52),(151,1,.22),(180,1,0)],role='caster')
    yield sprite('lotus_caster',-421,141,86,[k(0,s=.417),k(207,s=.417)],pivot=[.60,.045],role='caster')
    yield glow(-382,35,87,45,45,'#ffac52',[(0,0,0),(23,.7,.73),(70,.57,.5),(89,.76,.82),(94,1,1),(114,.7,.48),(139,0,0)],role='caster')


def bud():
    # The closed painting takes over as the rising petals meet. During opening
    # its two halves peel away around the same root, revealing the inner tier.
    beats=[(26,4,5,0,0),(39,54,83,0,.12),(55,149,166,0,.59),(71,213,206,0,1),
           (79,198,194,0,1),(87,193,189,0,1),(90,193,189,0,1)]
    yield shape('bud',0,0,37,beats+[(92,194,188,0,0)],group='bud')
    for sign,side in [(-1,'left'),(1,'right')]:
        layer=shape('bud_'+side,0,0,36,[(89,193,189,0,0),(90,193,189,0,1),
            (96,185,170,sign*19,1),(100,170,149,sign*34,.65),(103,147,144,sign*43,0)])
        layer['keys'][2]['ease']='out2'
        yield layer
    yield shape('bud_light',0,0,38,[(50,128,149,0,0),(71,213,206,0,.15),(79,198,194,0,.37),
        (87,193,189,0,.86),(90,193,189,0,1),(92,194,188,0,0)],blend='add')
    yield glow(0,-84,5,400,405,'#f42405',[(24,.1,0),(70,1,.63),(89,.8,.78),(100,1,.46),(120,1,0)])
    yield glow(0,-125,44,135,185,'#ff9816',[(75,.3,0),(89,.74,.24),(93,1,.48),(100,.83,0)])


# Each row gives tier, paint, depth, right-hand tip, relative breadth and fold angle.
# The two low foreground fans reach down past the root. The high pair frames the heart.
PETALS = [
    (2,'rear',10, 120,-210,.93, 14),
    (2,'side',12, 319,-137,1.05, 27),
    (2,'front',18, 245, 61,1.09, 38),
    (1,'cup',16,  68,-147,.71, 10),
    (1,'side',22, 173,-112,1.20, 20),
    (0,'cup',26,  48,-106,.71,  9),
    (0,'cup',47, 102, -77,.80, 22),
]


def tip(angle,length):
    return sin(angle*pi/180)*length,cos(angle*pi/180)*length


def petals(config,rng):
    peak,burn=config['peakFrame'],config['burnFrame']
    for index,(tier,name,z,tx,ty,breadth,fold) in enumerate(PETALS):
        start=config['openFrames'][tier]
        for sign in [-1,1]:
            length=hypot(tx,ty)*(1 if sign==1 else .985)
            angle=degrees(atan2(tx,-ty))+(1.4 if sign<0 else 0)
            end=peak-[15,7,0][tier]
            mid=start+round((end-start)*.55)
            size=.88*SIZE[name]
            closed=154-13*index
            # Folded petals rise in a loose crown, turn inward and disappear
            # under the closed painting. The same hinges drive the release.
            birth=27+(index*3+int(sign>0))%13
            vanish=burn+22+((index*3+sign)%6)
            poses=[
                (birth,66+fold*.6,9,.08,0),(birth+8,52+fold*.62,closed*.48,.54,.97),
                (55,33+fold*.56,closed*.88,.82,1),(66,fold*.53,closed,.81,.86),
                (72,fold*.25,closed*.98,.64,0),(start,fold*.32,closed*.86,.45,0),
                (start+2,fold*.32+(angle-fold*.32)*.16,closed*.94,.64,1),
                (mid,angle*.79+fold*.07,length*.89,.93,1),
                (end,angle,length,1,1),(peak+4,angle-.6,length*.995,.995,1),
                (burn,angle-1.1,length*.986,.985,1),(burn+11,angle-4,length*.97,.99,1),
                (vanish,angle-10,length*.89,.86,0)]
            keys=[]
            mirror=-sign if name=='rear' else sign
            root=sign*([-3,7,0][tier])
            for f,r,h,w,a in poses:
                opts={}
                if f==burn: opts['wash']=0
                if f==burn+11: opts['wash']=.36
                if f==vanish: opts['wash']=1
                if f in (55,66,end): opts['ease']='out2'
                keys.append(k(f,sx=mirror*breadth*w*h/size,sy=h/size,r=sign*r,a=a,**opts))
            yield sprite('lotus_'+name,root,0,z,keys,pivot=PIVOT,breakup='petal',group=['inner','middle','outer'][tier])
            # Sample the rotating tip itself. Linear interpolation between the
            # endpoints would cut across the arc while the petal unfurls.
            tipkeys=[]
            for f in range(start,end+1):
                j=max(i for i,p in enumerate(poses) if p[0]<=f)
                a,b=poses[j:j+2]
                u=(f-a[0])/(b[0]-a[0])
                if b[0]==end:
                    u=1-(1-u)**2
                x,y=tip(sign*(a[1]+u*(b[1]-a[1])),a[2]+u*(b[2]-a[2]))
                tipkeys.append(k(f,x=x,y=y,s=.34,a=min(.65,(f-start)/3,(end+2-f)/6),tint='#ff7316'))
            tipkeys.append(k(end+3,a=0,s=.12))
            yield sprite('glow',root,0,z+1,tipkeys,blend='add',
                         trail=dict(start=start/60,seconds=.055,width=3.1,color='#ff6315'))
            # Curl away a few small petal-shaped remnants from the moving burn front.
            for j in range(4):
                f=burn+2+j*4+rng.randrange(3)
                r=angle-4*j
                x,y=tip(sign*r,length*(.95-.17*j))
                dx=sign*rng.uniform(18,54);dy=rng.uniform(31,72)
                s=rng.uniform(.026,.065)
                yield sprite('lotus_cup',0,0,55,[k(f,x=x,y=y,s=0,a=0,r=sign*r),
                    k(f+3,x=x+dx*.27,y=y+dy*.21,s=s,a=1,r=sign*(r+22)),
                    k(f+10,x=x+dx*.79,y=y+dy*.67,s=s*.67,a=.88,r=sign*(r+63)),
                    k(min(174,f+20),x=x+dx,y=y+dy,s=0,a=0,r=sign*(r+117))],blend='add')
    yield shape('rear',0,0,15,[(99,26,83,0,0),(103,104,137,0,1),(110,140,166,0,1),
        (132,139,163,0,1),(145,131,160,0,1),(158,105,154,0,0)],breakup='petal',group='middle')


def heart():
    yield shape('heart',0,-1,39,[(0,0,0,0,0),(6,14,24,0,1),(18,21,34,0,1),
        (28,18,28,0,1),(45,9,19,0,0)])
    yield glow(0,-8,40,103,99,'#ff7b13',[(0,0,0),(8,.9,1),(24,.68,.91),(44,.5,0)])
    yield glow(0,-66,40,272,242,'#ff5807',[(90,.1,0),(95,.8,.84),(108,.9,.73),
        (117,1,.81),(133,.91,.66),(151,.31,0)])
    yield shape('heart',0,-20,42,[(90,25,32,0,0),(94,97,115,0,1),(101,123,139,0,1),
        (117,135,137,0,1),(132,124,132,0,1),(145,107,117,0,1),(158,59,88,0,0)],breakup='petal')
    yield glow(0,-84,48,123,129,'#fff0a4',[(90,0,0),(94,1.26,1),(99,.68,.8),(103,.95,1),
        (108,.68,.77),(111,1.28,1),(117,.84,.83),(132,.7,.84),(146,.28,0)])
    yield glow(0,-2,51,172,72,'#ff8e14',[(0,0,0),(17,.34,.6),(70,.57,.84),(89,.63,1),
        (94,.91,1),(103,.77,.88),(111,1.25,1),(117,.74,.82),(136,.64,.79),(160,.38,.24),(174,0,0)])


def embers(rng):
    # Inward spirals use explicit keys so a backward seek follows the same arc.
    for i in range(62):
        f=rng.randrange(3,70); life=min(90-f,rng.randrange(17,33))
        a=rng.random()*tau; radius=rng.uniform(132,335)
        keys=[]
        for j in range(6):
            t=j/5; r=radius*(1-t)**1.2; b=a+t*1.03
            keys.append(k(f+round(t*life),x=r*cos(b),y=.32*r*sin(b)+t*50,
                          s=(.036 if i%5==0 else .21)*(.4+sin(pi*t)),r=degrees(-b)-65,
                          a=min(1,t*5,(1-t)*6),tint='#ffffff' if i%5==0 else '#ffad38'))
        yield sprite('lotus_cup' if i%5==0 else 'dot',0,0,33,keys,blend='add')
    for f,count,radius,height in [(4,13,9,9),(30,29,66,52),(90,31,20,94),(99,38,95,83),
                                  (108,55,207,64),(130,46,195,80),(143,26,116,51)]:
        yield dict(particles='dot',x=0,y=height,z=62,delay=round(f/60,6),blend='add',
            emitter=dict(count=count,emit=.15 if f<140 else .08,life=.44 if f<140 else .34,life_var=.095,
                angle=90,angle_var=57,speed=111,speed_var=60,gravity=[12,23],radial=37,
                area=[radius,height*.65],size=[9.5,.4],size_var=4.2,color=['#fff1a2',1,'#ff3d03',0]))
    for i in range(29):
        f=rng.randrange(108,132);a=rng.random()*tau;r=rng.uniform(218,307)
        x,y=r*cos(a),.32*r*sin(a)
        dx,dy=55*cos(a),rng.uniform(23,59)
        s=rng.uniform(.026,.070)
        yield sprite('lotus_side',0,0,59,[k(f,x=x,y=y,s=0,r=65,a=0),
            k(f+5,x=x+dx*.4,y=y+dy*.26,s=s,r=52,a=1),
            k(f+19,x=x+dx,y=y+dy,s=s*.62,r=19,a=.76),
            k(f+32,x=x+dx+9,y=y+dy+22,s=0,r=-27,a=0)],blend='add')


def tongues(rng):
    # Small detached petals rise past the silhouette. Their rotation and
    # unequal spacing keep the two sides of the bloom from moving in lockstep.
    for i,(x,y,size,angle) in enumerate([
        (-349,-69,26,-125),(-287,-122,17,-63),(-221,-143,14,76),
        (-184,-184,12,36),(-82,-207,10,-24),(42,-223,9,22),
        (214,-169,32,48),(307,-83,15,69),(334,-9,18,73),
        (267,37,12,51),(-291,14,19,49),(-190,84,12,-42)
    ]):
        side=1 if x>0 else -1
        f=98+i%5 if abs(x)<230 else 108+i%3
        scale=size/310
        keys=[k(f,x=x*.66,y=-y*.65,s=0,a=0,r=angle-48),
              k(117,x=x,y=-y,s=scale,a=1,r=angle,ease='out2'),
              k(133,x=x+side*16,y=-y+15,s=scale*.68,a=.82,r=angle+21),
              k(149+i%7,x=x+side*28,y=-y+48,s=0,a=0,r=angle+87)]
        yield sprite('lotus_cup',0,0,61,keys,blend='add')
        yield glow(x,y,60,49,36,'#ff4806',[(f,0,0),(117,1,.28),(127,1,0)])
    # Narrow tongues of fire curl above the painted tips during the hold.
    for side in [-1,1]:
        for x,y,tilt in [(121,-207,4),(318,-135,15),(69,-143,3),(171,-109,8)]:
            for j in range(3):
                f=114+j*5+rng.randrange(3)
                height=rng.uniform(19,41)
                path=[]
                for n in range(19):
                    t=n/18
                    path.append([side*(tilt*t+5*sin(t*6+j)*t),height*t])
                yield dict(paths=[path],x=x*side,y=-y,z=54,blend='add',width=1.7-j*.4,keys=[
                    k(f,trace=0,a=0,tint='#ffb22b'),k(f+4,trace=.52,a=.84),
                    k(f+9,trace=1,a=.48,x=side*2,y=4,tint='#ff3909'),
                    k(f+16,trace=1,a=0,x=side*6,y=15)])
    for i in range(48):
        x=rng.uniform(-285,285)
        y=rng.uniform(90,217)-abs(x)*.21
        f=rng.randrange(91,125)
        s=rng.uniform(.09,.21)
        yield sprite('shard',0,0,60,[k(f,x=x*.8,y=y-48,s=0,a=0,r=25,tint='#fff59a'),
            k(f+7,x=x,y=y,s=s,a=1,r=17),k(f+17,x=x+8,y=y+33,s=s*.62,a=.93,r=38,tint='#ff6808'),
            k(f+28,x=x+17,y=y+53,s=0,a=0,r=63)],blend='add')


def lotus_layers(config):
    rng=Random(159)
    cx,cy=config['center']
    for group in (floor(rng),caster(),bud(),petals(config,rng),heart(),embers(rng),tongues(rng)):
        for layer in group:
            if layer.get('image') in ('lotus_cup','lotus_side') and 'pivot' not in layer:
                layer['minify']=True
                for key in layer['keys']:
                    key['sx']=round(key['s']*.56,5)
            if layer.get('breakup')=='petal' and 'wash' not in layer['keys'][-1]:
                for key,amount in zip(layer['keys'][-3:],(0,.51,1)):
                    key['wash']=amount
            layer['x']=layer.get('x',0)+cx-480
            layer['y']=layer.get('y',0)+300-cy
            yield layer
            name=layer.get('image','').removeprefix('lotus_')
            if name in ('rear','side','front','cup','heart','bud') and 'pivot' in layer:
                strength=.42 if name=='heart' else .19
                keys=[]
                for key in layer['keys']:
                    a=key.get('a',1)*strength*max(0,1-key.get('wash',0)*3)
                    keys.append(dict(key,sx=key['sx']*SIZE[name]/192,sy=key['sy']*SIZE[name]/192,a=a))
                yield sprite('lotus_'+name+'_glow',layer['x'],-layer['y'],layer['z']+.4,keys,
                             pivot=PIVOT,blend='add')
