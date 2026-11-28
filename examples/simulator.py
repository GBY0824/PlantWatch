"""Synthetic waterworks, no live I/O. Simplified hydraulic/thermal equations, not calibrated."""
import math,datetime
class Plant:
    def __init__(self):
        self.t=1800000000.;self.temp=25.;self.tr_temp=25.;self.level=3.;self.position=100.;self.energy=0.
    def step(self,dt=5,*,hz=50,target=100,ambient=25,wear=1,cooling=1,cavitation=1,trip=False,stuck=False,bias=1,phase_loss=False,offline=False,delay=0):
        self.t+=dt
        if not stuck:self.position+=max(-dt*2,min(dt*2,target-self.position))
        speed=0 if trip else hz;h0=90*(speed/50)**2*cavitation
        # Head curves H_p=H0-kp Q², H_system=20+ks Q²; valve throttling increases ks.
        kp=40/1500**2;ks=30/1500**2*(100/max(self.position,5))**2
        q=math.sqrt(max(0,h0-20)/(kp+ks));head=20+ks*q*q if q else 0
        hydraulic=9.80665*q*head/3600;power=hydraulic/(.68*wear) if q else 0
        # Balanced RMS approximations for a 380 V motor, true PF assumed constant.
        current=power*1000/(math.sqrt(3)*380*.88);phase=[current,current,current] if not phase_loss else [0,current*1.45,current*1.45]
        # Lumped thermal inertia, exact step response for constant inputs; cooling multiplier changes thermal resistance.
        target_temp=ambient+20*(sum(i*i for i in phase)/3)/(518**2)/cooling
        self.temp=target_temp+(self.temp-target_temp)*math.exp(-dt/600)
        tr_target=ambient+25*(current/600)**2/cooling
        self.tr_temp=tr_target+(self.tr_temp-tr_target)*math.exp(-dt/1000)
        self.level=max(0,min(6,self.level+(q-1400)*dt/3600/600));self.energy+=power*dt/3600
        return dict(ts=self.t,hz=speed,flow=q*bias,actual_flow=q,head=head,power=power,ia=phase[0],ib=phase[1],ic=phase[2],temp=self.temp,ambient_temp=ambient,transformer_temp=self.tr_temp,level=self.level,position=self.position,target_position=target,settled=abs(self.position-target)<.01,energy=self.energy,run=not trip and speed>0,trip=trip,closed=not trip,open=trip,offline=offline,delay=delay)

def node(row,kind,fields):
    stamp=lambda t:datetime.datetime.fromtimestamp(t,datetime.timezone.utc).isoformat()
    return dict(kind=kind,issues=[],points=[dict(field=f,value=row[f],quality='offline' if row['offline'] else 'good',timestamp=stamp(row['ts']-row['delay']),node=f) for f in fields])
