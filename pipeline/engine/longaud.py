import json,aud,numpy as np
WD='/home/claude/work/L/'; TM=json.load(open(WD+'timing.json')); TOT=TM[-1]['end']+3.2; L=lambda i:TM[i]['start']
pts=[(0,.62),(L(2)-.3,.55),(L(3),.22),(L(5),.3),(L(8),.35),(L(11),.42),(L(14),.55),(L(16),.4),(L(17),.5),(L(21),.45),(L(24),.62),(L(27),.42),(L(28),.55),(L(29),.4),(L(31),.6),(L(33),.8),(L(35),.65),(L(38),.55),(L(39),.7),(L(42),.85),(L(44)-.8,.9),(L(44)-.5,.08),(L(45),.35),(L(46),.75),(L(47),.2),(L(49),.45),(L(51),.4),(L(52),.18),(L(53),.25),(TOT,.35)]
bp=[(0,92),(L(3),64),(L(17),72),(L(24),84),(L(28),92),(L(35),104),(L(42),120),(L(44),60),(L(46),112),(L(48),66),(TOT,64)]
I=lambda t:float(np.interp(t,*zip(*pts))); B=lambda t:float(np.interp(t,*zip(*bp)))
b=aud.bed(TOT,I,B,seed=7); fx=np.zeros_like(b)
for i in(5,17,24,28,35,42): aud.add(fx,aud.whoosh(.7,.6),L(i)-.5); aud.add(fx,aud.boom(.8),L(i)-.05)
aud.add(fx,aud.boom(.8),.02)
for i in(2,8,11,14,22,27,30,38,49,52): aud.add(fx,aud.whoosh(.6,.38),L(i)-.4)
for t,d in((L(1)-.2,3.),(L(39)-3,3.),(L(44)-4.2,3.8)): aud.add(fx,aud.riser(d,.7),t)
for t,d,k in((L(14),4,.35),(L(20),8,.3),(L(25),10,.25),(L(32),14,.55),(L(45),11,.6)): aud.add(fx,aud.rumble(d,k),t)
aud.add(fx,aud.boom(1.),L(39)); aud.add(fx,aud.boom(1.1,1.8),L(44)+1.6); aud.add(fx,aud.boom(.7),L(47))
v,_=aud.sf.read(WD+'voice.wav'); aud.master(WD+'mix.wav',b,fx,v,mg=.72)
