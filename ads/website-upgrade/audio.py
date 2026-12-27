"""Audio asal, disintesis sepenuhnya (tiada sampel berlesen)."""
import numpy as np, wave
R=48000; D=22; N=R*D; L=np.zeros(N); Rr=np.zeros(N); rng=np.random.default_rng(4)
T=lambda d:np.arange(int(d*R))/R
def add(x,t,g=1,p=0):
    i=int(t*R); x=x[:N-i]; L[i:i+len(x)]+=x*g*np.sqrt((1-p)/2)*1.41; Rr[i:i+len(x)]+=x*g*np.sqrt((1+p)/2)*1.41
def noise(d,lo,hi):
    n=int(d*R); F=np.fft.rfft(rng.standard_normal(n)); f=np.fft.rfftfreq(n,1/R); F*=1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4); x=np.fft.irfft(F,n); return x/np.abs(x).max()
def env(n,a,r): t=np.arange(n)/R; d=n/R; return np.clip(t/a,0,1)*np.clip((d-t)/r,0,1)
hz=lambda m:440*2**((m-69)/12)
def click(t,g=.6): x=noise(.03,1500,7000)*np.exp(-T(.03)*220); add(x,t,g); add(x*.7,t+.09,g)
def pluck(m,d=.5,b=6): t=T(d); return sum(np.sin(2*np.pi*hz(m)*k*t)*np.exp(-t*(b+3*k))/k for k in(1,2,3,4))*np.clip(t/.003,0,1)
def pad(ms,d): t=T(d); x=sum(np.sin(2*np.pi*hz(m)*q*t+m)+.3*np.sin(4*np.pi*hz(m)*q*t) for m in ms for q in(.997,1.003)); return x/len(ms)/2*env(len(t),.15,.35)
# web lama: dengung kipas + modem halus + tik spinner
add(noise(4.3,80,500)*env(int(4.3*R),.05,.2),0,.09)
for i,(a,b) in enumerate([(1200,2200),(980,1650),(1270,2225),(1070,2100)]):
    t=T(.38); add((np.sin(2*np.pi*a*t)+np.sin(2*np.pi*b*t))*env(len(t),.02,.05),.25+i*.4,.02)
for i in range(12): add(noise(.012,2000,6000)*np.exp(-T(.012)*400),.3+i*.27,.10)
t=T(.22); add(np.sign(np.sin(2*np.pi*190*t))*env(len(t),.005,.1),1.45,.05)
click(4.0,.8)
# transformasi: whoosh menaik + riser + arpeggio
n=noise(6,300,6000); tt=T(6); add(n*(tt/6)**2*np.clip((6-tt)/.35,0,1),4.3,.16)
w=noise(1.1,200,3500); add(w*np.sin(np.pi*T(1.1)/1.1)**2,4.15,.4)
f=110*2**(2*(tt/6)); add(np.sin(2*np.pi*np.cumsum(f)/R)*(tt/6)**1.5*np.clip((6-tt)/.3,0,1),4.3,.10)
sub=T(.9); add(np.sin(2*np.pi*(55*sub+22*(1-np.exp(-sub*6))/6*2))*np.exp(-sub*5),4.45,.6)
sc=[57,60,64,67,69,72,76,79]
for i in range(44):
    q=i/44; add(pluck(sc[(i*3)%8]+(12 if i>22 else 0),.4,9),4.8+i*.125,.05+.09*q,.7*np.sin(i))
for i in range(14): x=noise(.32,500,5000); add(x*np.sin(np.pi*T(.32)/.32)**2,4.9+i*.32,.07,.8*np.sin(i*2))
# muzik ceria 120 bpm bermula 10.7
B=.5; t0=10.7; ch=[[57,60,64,69],[53,57,60,65],[48,55,60,64],[55,59,62,67]]
end=20.2
for b in range(int((end-t0)/B)):
    t=t0+b*B; c=ch[(b//4)%4]
    if b%4==0: add(pad([m for m in c],min(2.05,20.5-t)),t,.13)
    k=T(.28); add(np.sin(2*np.pi*(48*k+7*(1-np.exp(-k*30))))*np.exp(-k*13),t,.42)
    if b%2: add(noise(.16,900,7000)*np.exp(-T(.16)*28),t,.16)
    for h in(0,.25): add(noise(.05,7000,16000)*np.exp(-T(.05)*90),t+h,.05,.3)
    for h in(0,.25):
        x=T(.23); add(np.tanh(2*np.sin(2*np.pi*hz(c[0]-24)*x))*env(len(x),.005,.05),t+h,.12)
        add(pluck(c[(b*2+int(h*4))%4]+12,.45,7),t+h,.10,.4*np.sin(b*1.7+h*9))
# pop pendaratan, chime checkout, tap
for i,e in enumerate([10.7,11.0,11.3,11.6]):
    x=T(.14); add(np.sin(2*np.pi*(420+110*i)*(x+x*x*3))*np.exp(-x*28),e,.35); add(pluck(76+[0,3,5,8][i],.8,5),e,.13)
for i,m in enumerate([72,76,79,84]): add(pluck(m,1.2,3.5),12.45+i*.07,.16,(i-1.5)*.3)
click(16.05,.55)
for i,m in enumerate([79,84,88]): add(pluck(m,1.1,4),16.2+i*.09,.2,(i-1)*.4)
for m in(45,57,60,64,69,72): add(pluck(m,1.6,2.6),20.2,.13)
x=np.stack([L,Rr],1); x[-int(.5*R):]*=np.linspace(1,0,int(.5*R))[:,None]
x=np.tanh(x*1.1); x*=.85/np.abs(x).max()
w=wave.open('build/audio.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes())
