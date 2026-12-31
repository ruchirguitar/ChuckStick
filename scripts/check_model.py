#!/usr/bin/env python3
"""Second opinion on the planner's coil numbers, written separately from solver.js.

    node scripts/band_table.js | python3 scripts/check_model.py

Test 1: is Wheeler's inductance formula right for these coils? Compared with Nagaoka's exact current-sheet result.
Test 2: does treating the coil as a lumped inductor hold? Compared with the coil as a line that has the same total
inductance (Nagaoka) plus its own capacitance, spread along its length. Corum's velocity-factor shortcut is not used:
it is meant for larger, spaced coils, and gives a 1 uH coil of this size about five times its real inductance.
Neither test replaces measuring a finished antenna."""
import json, math, sys
C=299.792458
def ellip(m):                          # K and E by the arithmetic-geometric mean
    a,b,c=1,math.sqrt(1-m),math.sqrt(m); s=c*c/2; p=1
    while abs(c)>1e-14: a,b,c=(a+b)/2,math.sqrt(a*b),(a-b)/2; s+=p*c*c; p*=2
    K=math.pi/(2*a); return K,K*(1-s)
def nagaoka(n,D,l):                    # henry; D and l in metres
    k2=D*D/(D*D+l*l); k=math.sqrt(k2); K,E=ellip(k2)
    kn=4/(3*math.pi*math.sqrt(1-k2))*((1-k2)/k2*K-(1-2*k2)/k2*E-k)
    return 4e-7*math.pi*n*n*math.pi*D*D/4/l*kn
z0=lambda h,d:60*(math.log(4*h/d)-1)
def line(Z,X,t): return Z*(X+Z*t)/(Z-X*t)     # reactance X seen through a line with tan(theta)=t
def resonance(r,model):
    D=.014; dw=.003; od={'18':.00109,'20':.00087}[r['awg']]; Dm=D+od; n=r['n']; l=n*od
    top=(r['gap']+35+r['Lw'])/1000; gap=r['gap']/1000; h0=r['ct']/1000-l; L=r['L']*1e-6
    def total(f):
        b=2*math.pi*f/C; w=top-gap
        X=line(z0(top,D),-z0(top,dw)/math.tan(b*w),math.tan(b*gap))
        if model=='lumped': X+=2*math.pi*f*1e6*L
        else:
            Lm=nagaoka(n,Dm,l)/l; Cm=1/(z0(h0+l+top,Dm)*C*1e6)      # per metre
            Z=math.sqrt(Lm/Cm); vf=1/(C*1e6*math.sqrt(Lm*Cm))
            X=line(Z,X,math.tan(b/vf*l))
        return X+z0(h0,D)*math.tan(b*h0)
    f=r['f']*.5
    while total(f)<0 and f<r['f']*2: f*=1.0005
    return f
rows=[r for r in json.load(sys.stdin) if r['fits']]
print('Band   AWG  Wheeler uH  Nagaoka uH  diff    design MHz  line-model MHz  diff')
for r in rows:
    od={'18':1.09,'20':.87}[r['awg']]; N=nagaoka(r['n'],(14+od)/1000,r['n']*od/1000)*1e6
    a,b=r['f'],resonance(r,'line')
    print(f"{r['name']:6} {r['awg']}  {r['L']:9.2f} {N:11.2f} {100*(r['L']/N-1):+6.1f}%  {a:9.3f} {b:13.3f} {100*(b/a-1):+8.1f}%")
