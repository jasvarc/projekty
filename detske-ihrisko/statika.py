import json, math, inspect, os
MID=os.environ.get('MID','1')=='1'; BASE=os.environ.get('BASE','pin')
from Pynite import FEModel3D
# osi: X sirka, Y vyska, Z hlbka (Z=0 predna, Z=2 zadna), jednotky kN, m
m=FEModel3D()
m.add_material('C24',11e6,0.69e6,0.3,4.2)
def sec(n,b,h): 
    A=b*h; Iz=b*h**3/12; Iy=h*b**3/12; J=0.141*min(b,h)**4*max(b,h)/min(b,h)  # priblizne
    m.add_section(n,A,Iy,Iz,J)
sec('P',0.16,0.16); sec('B',0.16,0.20); sec('K',0.08,0.08)
xs=[0.08,3.92]; zs=[0.08,1.92]; HP=2.35; YB=2.40
for i,x in enumerate(xs):
    for j,z in enumerate(zs):
        m.add_node(f'b{i}{j}',x,0,z); m.add_node(f't{i}{j}',x,YB,z)
        m.add_member(f'P{i}{j}',f'b{i}{j}',f't{i}{j}','C24','P')
        m.def_support(f'b{i}{j}',True,True,True,False,False,False)  # kĺbová pata (konzervativne)
# nosniky
def beam(name,a,b): m.add_member(name,a,b,'C24','B')
m.add_member('BF','t00','t10','C24','B'); m.add_member('BR','t01','t11','C24','B')
m.add_member('BL','t00','t01','C24','B',rotation=0); m.add_member('BP','t10','t11','C24','B')
# vystuzenia (kolenne vzpery): nodes na stlpe y=1.85, na nosniku 0.45 od rohu
brs=[]
for i,x in enumerate(xs):
    for j,z in enumerate(zs):
        sx=1 if i==0 else -1; sz=1 if j==0 else -1
        # vzpera v rovine X-Y (v smere sirky) a Z-Y
        m.add_node(f'pa{i}{j}',x,1.85,z); m.add_node(f'pb{i}{j}',x,1.85,z)  # placeholder
for i,x in enumerate(xs):
    for j,z in enumerate(zs):
        pass
# jednoduchsie: stlp rozdelit nodom v y=1.85 a vzpery k bodom na nosniku (rozdelenie nosnikov)
m2=FEModel3D()
m=m2
m.add_material('C24',11e6,0.69e6,0.3,4.2)
sec('P',0.16,0.16); sec('B',0.16,0.20); sec('K',0.08,0.08)
for i,x in enumerate(xs):
    for j,z in enumerate(zs):
        m.add_node(f'b{i}{j}',x,0,z); m.add_node(f'm{i}{j}',x,1.89,z); m.add_node(f't{i}{j}',x,YB,z)
        m.add_member(f'P{i}{j}a',f'b{i}{j}',f'm{i}{j}','C24','P')
        m.add_member(f'P{i}{j}b',f'm{i}{j}',f't{i}{j}','C24','P')
        m.def_support(f'b{i}{j}',True,True,True,False,False,False)
# nosniky s medzi-uzlami: predny/zadny (x) rozdelit na 0.08,0.53,1.65?,2.0,2.35,3.47,3.92 ; bocne (z)
fx=[0.08,0.65,1.25,1.55,1.68,2.0,2.32,2.45,2.75,3.35,3.92] if MID else [0.08,0.53,1.25,1.65,2.0,2.35,2.75,3.47,3.92]; fz=[0.08,0.65,1.0,1.35,1.92]
def chain(prefix,pts,mk,rot=0):
    names=[]
    for k,p in enumerate(pts):
        n=mk(p); 
        if n not in m.nodes: 
            pass
        names.append(n)
    return names
for zi,(zz,tag) in enumerate([(0.08,'F'),(1.92,'R')]):
    for x in fx:
        n=f'{tag}x{x}'
        if x in (0.08,3.92): n=f't{0 if x==0.08 else 1}{0 if tag=="F" else 1}'
        elif n not in m.nodes: m.add_node(n,x,YB,zz)
    ns=[f'{tag}x{x}' if x not in (0.08,3.92) else f't{0 if x==0.08 else 1}{0 if tag=="F" else 1}' for x in fx]
    for a,b in zip(ns[:-1],ns[1:]): m.add_member(f'B{tag}{a}{b}',a,b,'C24','B')
for xi,(xx,tag) in enumerate([(0.08,'L'),(3.92,'P')]):
    ns=[]
    for z in fz:
        if z in (0.08,1.92): ns.append(f't{0 if xx==0.08 else 1}{0 if z==0.08 else 1}')
        else:
            n=f'{tag}z{z}'; m.add_node(n,xx,YB,z); ns.append(n)
    for a,b in zip(ns[:-1],ns[1:]): m.add_member(f'B{tag}{a}{b}',a,b,'C24','B',rotation=90)

midbr=[]
if MID:
    for tag,zz in (('F',0.08),('R',1.92)):
        m.add_node(f'gb{tag}',2.0,0,zz); m.add_node(f'gm{tag}',2.0,2.10,zz)
        m.add_member(f'P2{tag}a',f'gb{tag}',f'gm{tag}','C24','P'); m.add_member(f'P2{tag}b',f'gm{tag}',f'{tag}x2.0','C24','P')
        if BASE=='fix': m.def_support(f'gb{tag}',True,True,True,True,True,True)
        else: m.def_support(f'gb{tag}',True,True,True,False,False,False)
        for xe in (1.68,2.32):
            nm_=f'K2{tag}{xe}'; m.add_member(nm_,f'gm{tag}',f'{tag}x{xe}','C24','K'); midbr.append(nm_)
# vzpery 45 stupnov 0.45 m: v rovine X-Y a Z-Y
def tn(tag,x,z): 
    n=f'{tag}{x}_{z}'
    return n
kb=[]
for i,x in enumerate(xs):
    for j,z in enumerate(zs):
        sx=0.57 if i==0 else -0.57; sz=0.57 if j==0 else -0.57
        # smer X: k nosniku v bode x+sx na priamke z
        for (dx,dz,t) in [(sx,0,'x'),(0,sz,'z')]:
            xe=x+dx; ze=z+dz
            # najblizsi existujuci uzol na nosniku
            tgt=None
            for nm,nd in m.nodes.items():
                if abs(nd.Y-YB)<1e-6 and abs(nd.X-xe)<0.09 and abs(nd.Z-ze)<0.09 and nm!=f't{i}{j}': tgt=nm
            if tgt is None:
                tgt=f'k{i}{j}{t}'; m.add_node(tgt,xe,YB,ze)
                # rozdelit nosnik: pre jednoduchost nahradime vlastny uzol pripojenim (tuhy kontakt) - uzol existuje v fx/fz
            name=f'K{i}{j}{t}'
            m.add_member(name,f'm{i}{j}',tgt,'C24','K'); kb.append(name)
kb+=midbr
for k in kb: m.def_releases(k,False,False,False,False,True,True,False,False,False,False,True,True)
m.add_member_self_weight if False else None
# vlastna tiaz: PyNite self_weight pri add_member_dist_load; pridame G ako plosne po clenoch
for nm,mb in m.members.items(): pass
sw={'P':0.0256*4.2,'B':0.032*4.2,'K':0.0064*4.2}
for nm,mb in m.members.items():
    s=mb.section.name if hasattr(mb.section,'name') else None
    key='P' if nm.startswith('P') and nm[0]=='P' and nm[1].isdigit() else ('K' if nm.startswith('K') else 'B')
    if key=='B':
        # vlastna tiaz: nosnik vodorovny
        m.add_member_dist_load(nm,'FY',-sw['B'],-sw['B'],case='G')
    elif key=='P':
        m.add_member_dist_load(nm,'FY',-sw[key],-sw[key],case='G')  # lokalne, priblizne
def node_at(x,z,y=YB):
    best=None;bd=9
    for nm,nd in m.nodes.items():
        d=abs(nd.X-x)+abs(nd.Z-z)+abs(nd.Y-y)
        if d<bd: bd=d;best=nm
    return best
# Q1 strecha: 12 kN dynamicky (siet), prve rozdelenie A: 6 predny + 6 zadny nosnik v strede
for nm,(x,z,P,case) in {'a1':(1.25,0.08,-6,'Q_roofA'),'a2':(2.75,1.92,-6,'Q_roofA'),
    'b1':(0.08,1.0,-6,'Q_roofB'),'b2':(3.92,1.0,-6,'Q_roofB'),
    'c1':(1.25,0.08,-3,'Q_roofC'),'c2':(2.75,0.08,-3,'Q_roofC'),'c3':(1.25,1.92,-3,'Q_roofC'),'c4':(2.75,1.92,-3,'Q_roofC')}.items():
    m.add_node_load(node_at(x,z),'FY',P,case)
# Q2 hojdacky (obe naraz): Fv=3.5, Fh 1.2 do x
m.add_node_load(node_at(0.08,1.0),'FY',-3.5,'Q_sw'); m.add_node_load(node_at(3.92,1.0),'FY',-3.5,'Q_sw')
m.add_node_load(node_at(0.08,1.0),'FX',1.2,'Q_swX'); m.add_node_load(node_at(3.92,1.0),'FX',-1.2,'Q_swX')
m.add_node_load(node_at(0.08,1.0),'FZ',1.2,'Q_swZ'); m.add_node_load(node_at(3.92,1.0),'FZ',1.2,'Q_swZ')
m.add_node_load(node_at(0.08,1.0),'FY',-3.5,'Q_sw1'); m.add_node_load(node_at(0.08,1.0),'FX',1.2,'Q_sw1')   # len lava
# Q1H tah siete (10 kN dyn., sag f=0.20 m): H_tot=P*L/(4f)=23 kN -> front/rear 2.9 kN/m, bocne 1.2 kN/m dovnutra
for nm,mb in m.members.items():
    if nm.startswith('BF'): m.add_member_dist_load(nm,'FZ',2.9,2.9,case='Q_net_roof')
    elif nm.startswith('BR'): m.add_member_dist_load(nm,'FZ',-2.9,-2.9,case='Q_net_roof')
    elif nm.startswith('BL'): m.add_member_dist_load(nm,'FX',1.2,1.2,case='Q_net_roof')
    elif nm.startswith('BP'): m.add_member_dist_load(nm,'FX',-1.2,-1.2,case='Q_net_roof')
# Q3 pneumatiky: 4+4 kN na zadnom nosniku, +0.5 horizontalne ťah ku stene
for x in ((1.55,2.45) if MID else (1.65,2.35)):
    n=node_at(x,1.92); m.add_node_load(n,'FY',-4.0,'Q_tire'); m.add_node_load(n,'FZ',-0.8,'Q_tireZ')
# Q4 stena: 2.5 kN vertikalne a 1.2 kN von (−Z) na predny nosnik (x 1.25–2.75)
for x in (1.25,2.0,2.75):
    n=node_at(x,0.08); m.add_node_load(n,'FY',-2.5/3,'Q_wall'); m.add_node_load(n,'FZ',-1.2/3,'Q_wall')
# siete na predke: tah 1.0 kN von v (0.53 a 3.47)
for x in (0.53,3.47):
    n=node_at(x,0.08); m.add_node_load(n,'FZ',-1.0,'Q_net'); m.add_node_load(n,'FY',-0.6,'Q_net')
# Vietor: +Z (od prednej k zadnej) a −Z, a X
for x in (0.53,1.25,2.0,2.75,3.47):
    n=node_at(x,0.08); m.add_node_load(n,'FZ',3.6/5,'W_z')   # pôsobí na stenu dopredu->dozadu (tlak)
for z in (0.53,1.0,1.47):
    m.add_node_load(node_at(0.08,z),'FX',1.0,'W_x')
    m.add_node_load(node_at(3.92,z),'FX',1.0/ 1,'W_x')
# Kombinacie
G=1.35
m.add_load_combo('SLS_Qroof',{'G':1.0,'Q_roofA':1.0})
cases={'U1_roofA':{'G':G,'Q_roofA':1.5},'U2_roofB':{'G':G,'Q_roofB':1.5},'U3_roofC':{'G':G,'Q_roofC':1.5},
 'U4_swing':{'G':G,'Q_sw':1.5,'Q_swX':1.5,'Q_swZ':1.5},'U5_swing1':{'G':G,'Q_sw1':1.5},
 'U6_tire':{'G':G,'Q_tire':1.5,'Q_tireZ':1.5},'U7_wall':{'G':G,'Q_wall':1.5,'Q_net':1.5},
 'U8_windZ':{'G':G,'W_z':1.5},'U9_windX':{'G':G,'W_x':1.5},
 'U10_roofA_windZ':{'G':G,'Q_roofA':1.5,'W_z':0.9},'U11_swing_roofC_windX':{'G':G,'Q_swX':1.5,'Q_sw':1.5,'Q_roofC':0.9*1,'W_x':0.9},
 'U13_roofA_net':{'G':G,'Q_roofA':1.5,'Q_net_roof':1.5},'U14_roofC_net_windX':{'G':G,'Q_roofC':1.5,'Q_net_roof':1.5,'W_x':0.9},'U15_swing_net':{'G':G,'Q_sw':1.5,'Q_swX':1.5,'Q_swZ':1.5,'Q_net_roof':1.5},'U12_wall_windZ':{'G':G,'Q_wall':1.5,'Q_net':1.5,'W_z':0.9}}
for k,v in cases.items(): m.add_load_combo(k,v)
m.add_load_combo('S1_roofA',{'G':1.0,'Q_roofA':1.0,'Q_net_roof':1.0}); m.add_load_combo('S2_roofB',{'G':1.0,'Q_roofB':1.0})
m.add_load_combo('S3_wall_windZ',{'G':1.0,'W_z':1.0,'Q_wall':1.0}); m.add_load_combo('S4_swing',{'G':1.0,'Q_sw':1.0,'Q_swX':1.0})
m.analyze(check_statics=False,log=False)
# Vyhodnotenie
fm,fv,fc,kcr=24.0,4.0,21.0,0.67
kmod,gm=0.7,1.3
fmd=kmod*fm/gm; fvd=kmod*kcr*fv/gm; fc0d=kmod*fc/gm; ft0d=kmod*14.5/gm
res={'fmd':fmd,'fvd':fvd,'fc0d':fc0d}
def nm_of(n): return n
out={}
worst={'B':{'M':0,'V':0,'N':0,'combo':'','mem':''},'P':{'M':0,'N':0,'V':0,'combo':'','mem':''},'K':{'N':0,'combo':'','mem':''}}
ucs={'B':0,'P':0,'K':0}
Wb=0.16*0.2**2/6  # silny smer
Wbw=0.2*0.16**2/6
Wp=0.16**3/6
for cn in cases:
    for nm,mb in m.members.items():
        typ='K' if nm.startswith('K') else ('P' if (nm[0]=='P' and nm[1].isdigit()) else 'B')
        ln=mb.L()
        Mz=max(abs(mb.max_moment('Mz',cn)),abs(mb.min_moment('Mz',cn)))
        My=max(abs(mb.max_moment('My',cn)),abs(mb.min_moment('My',cn)))
        Vy=max(abs(mb.max_shear('Fy',cn)),abs(mb.min_shear('Fy',cn)))
        Vz=max(abs(mb.max_shear('Fz',cn)),abs(mb.min_shear('Fz',cn)))
        Nx=max(abs(mb.max_axial(cn)),abs(mb.min_axial(cn)))
        mx=mb.max_axial(cn); mn=mb.min_axial(cn); Ncomp=-mn if mn<0 else 0; Nten=mx if mx>0 else 0
        if typ=='B':
            # nosnik: M okolo osi y (lokalne) -> ohyb v svislej rovine; konzervativne delime obe osi
            if nm.startswith('BL') or nm.startswith('BP'):
                Mv=max(Mz,My) ; 
            Mv=max(Mz,My); Mh=min(Mz,My)
            # urcenie smeru: bez rotacie jednoznacnost - pouzijeme kombinaciu s W najmensim (silny)/(slaby)
            sig_s=Mv*1e3/(Wb*1e9)*1e3*0+0
            sm=Mv/Wb/1000  # MPa  (kNm/m3 -> kPa -> MPa)
            sw_=Mh/Wbw/1000
            uc=sm/fmd+0.7*sw_/fmd if Mv>=Mh else sm/fmd
            ucv=1.5*max(Vy,Vz)/(0.16*0.2)/1000/fvd
            ucv_=1.5*max(Vy,Vz)/(0.16*0.2)/1000/fvd
            u=max(uc,ucv)
            ucs['B']=max(ucs['B'],u); res['Vmax']=max(res.get('Vmax',0),max(Vy,Vz)); res['ucv_max']=max(res.get('ucv_max',0),ucv_)
            if u>=worst['B'].get('uc',0): worst['B']={'uc':u,'combo':cn,'mem':nm,'Mv':Mv,'Mh':Mh,'sm':sm,'sw':sw_,'ucv':ucv,'V':max(Vy,Vz)}
        elif typ=='P':
            M=max(Mz,My)
            sc=Ncomp/0.0256/1000; sm=M/Wp/1000
            lam=(2.35*1.0)/ (0.16/math.sqrt(12))  # pinned-pinned beta=1 (konzervativne)
            lrel=lam/math.pi*math.sqrt(21/ (0.4*11000*0+ 7400) )  # E0.05=7400
            ky=0.5*(1+0.2*(lrel-0.3)+lrel**2); kc=1/(ky+math.sqrt(max(ky**2-lrel**2,1e-9)))
            u=sc/(kc*fc0d)+0.7*sm/fmd if Ncomp>0 else sm/fmd
            if Nten>0 and Ncomp==0: u=max(u, (Nten/0.0256/1000)/ft0d+sm/fmd)
            ucs['P']=max(ucs['P'],u)
            if u>=worst['P'].get('uc',0): worst['P']={'uc':u,'combo':cn,'mem':nm,'N':Ncomp,'M':M,'sc':sc,'sm':sm,'kc':kc,'lrel':lrel,'Nten':Nten}
        else:
            lam=ln/(0.08/math.sqrt(12)); lrel=lam/math.pi*math.sqrt(21/7400)
            ky=0.5*(1+0.2*(lrel-0.3)+lrel**2); kc=1/(ky+math.sqrt(max(ky**2-lrel**2,1e-9)))
            sc=Ncomp/0.0064/1000; u=sc/(kc*fc0d) if Ncomp>0 else (Nten/0.0064/1000)/ft0d
            ucs['K']=max(ucs['K'],u)
            if u>=worst['K'].get('uc',0): worst['K']={'uc':u,'combo':cn,'mem':nm,'N':max(Ncomp,Nten),'kc':kc,'L':ln}
res['worst']=worst
# reakcie
rx={}
for cn in list(cases)+['S3_wall_windZ','S4_swing']:
    for i in (0,1):
        for j in (0,1):
            n=m.nodes[f'b{i}{j}']
            rx.setdefault(cn,{})[f'b{i}{j}']=[n.RxnFX[cn],n.RxnFY[cn],n.RxnFZ[cn]]
maxup=0;maxdown=0;maxH=0;mu=''
for cn,v in rx.items():
    for k,(fx_,fy_,fz_) in v.items():
        if fy_>maxdown: maxdown=fy_
        if fy_<maxup: maxup=fy_;mu=cn
        maxH=max(maxH,math.hypot(fx_,fz_))
res['reakcie']={'max_dole_kN':maxdown,'max_hore_kN':maxup,'combo_uplift':mu,'max_H_kN':maxH}
# priehyb SLS: nosnik predny (BF) pod roofA
defl={}
for cn in ['S1_roofA','S2_roofB','S3_wall_windZ','S4_swing']:
    dy=min(n.DY[cn] for n in m.nodes.values()); dh=max(max(abs(n.DX[cn]),abs(n.DZ[cn])) for n in m.nodes.values())
    defl[cn]={'dy_mm':dy*1000,'dh_mm':dh*1000}
res['defl']=defl; res['uc']=ucs
ex={'Mmid':0,'Vmid':0,'Vcorner':0,'Mcorner':0}
for cn in cases:
    for nm,mb in m.members.items():
        if not nm.startswith('B'): continue
        for end,xx in (('i',0),('j',mb.L())):
            nd=mb.i_node.name if end=='i' else mb.j_node.name
            M=max(abs(mb.moment('Mz',xx,cn)),abs(mb.moment('My',xx,cn))); V=max(abs(mb.shear('Fy',xx,cn)),abs(mb.shear('Fz',xx,cn)))
            if nd in ('Fx2.0','Rx2.0'): ex['Mmid']=max(ex['Mmid'],M); ex['Vmid']=max(ex['Vmid'],V)
            if nd in ('t00','t01','t10','t11'): ex['Vcorner']=max(ex['Vcorner'],V); ex['Mcorner']=max(ex['Mcorner'],M)
res['spoje']=ex
json.dump(res,open('statika_v11.json','w'),indent=1,default=float)
print(json.dumps(res,indent=1,default=float))
