"""MFET 410 course tool list for the SPH-410 and SPH-430 (mm). Tool numbers match the reference programs
and the Fusion tool libraries. 'stick' = tool stick-out below the holder nose (gauge from holder)."""
LATHE_TOOLS = [
 dict(T=1, kind='turning general', desc='OD rough, CNMG 120408 (80 deg rhombic), RE 0.8, right-hand', RE=0.8, shape='C', hand='R', tip=3),
 dict(T=2, kind='turning general', desc='OD finish, DNMG 150608 (55 deg rhombic), RE 0.8, right-hand', RE=0.8, shape='D', hand='R', tip=3),
 dict(T=3, kind='turning grooving', desc='OD groove, 3.0 mm wide, RE 0.2', RE=0.2, width=3.0, tip=3),
 dict(T=4, kind='turning threading', desc='OD thread, ISO 60 deg full profile, P 2.0', pitch=2.0, tip=8),
 dict(T=5, kind='drill', desc='Indexable insert drill, dia. 25, on center', D=25.0, LCF=100, tip=7),
 dict(T=6, kind='turning boring', desc='Boring bar dia. 20, CCMT 09T304, RE 0.4 (rough)', RE=0.4, bar=20.0, reach=80, tip=2),
 dict(T=7, kind='turning boring', desc='Boring bar dia. 20, CCMT 09T302, RE 0.4 (finish)', RE=0.4, bar=20.0, reach=80, tip=2),
 # SPH-430
 dict(T=8, kind='turning face grooving', desc='Face grooving tool, 3.0 mm wide, RE 0.2, first-cut dia. 100 to 150', RE=0.2, width=3.0, dmin=100.0, dmax=150.0, tip=0),
 dict(T=9, kind='turning boring', desc='Boring bar dia. 32, CCMT 120408, RE 0.8 (rough)', RE=0.8, bar=32.0, reach=100, tip=2),
 dict(T=10, kind='turning boring', desc='Boring bar dia. 32, CCMT 09T304, RE 0.4 (finish)', RE=0.4, bar=32.0, reach=100, tip=2),
]
MILL_TOOLS = [
 dict(T=1, kind='spot drill', desc='Spot drill dia. 10, 90 deg, carbide', D=10.0, SIG=90, LCF=20, OAL=70, stick=58, holder=32),
 dict(T=2, kind='drill', desc='Drill dia. 11.0, 118 deg, carbide, 8xD length', D=11.0, SIG=118, LCF=95, OAL=142, stick=100, holder=32),
 dict(T=3, kind='counter bore', desc='Counterbore dia. 18, flat bottom, carbide', D=18.0, LCF=25, OAL=110, stick=75, holder=32),
 dict(T=4, kind='drill', desc='Drill dia. 7.8, 118 deg, carbide (ream allowance 0.2)', D=7.8, SIG=118, LCF=75, OAL=120, stick=90, holder=32),
 dict(T=5, kind='reamer', desc='Reamer dia. 8 H7, carbide', D=8.0, LCF=35, OAL=120, stick=90, holder=32),
 dict(T=6, kind='slot mill', desc='Side-and-face cutter dia. 63 x 20 wide, 6 teeth, arbor dia. 27', D=63.0, LCF=20, NOF=6, arbor=27.0, OAL=120, stick=85, holder=50),
 dict(T=7, kind='flat end mill', desc='End mill dia. 20, 4 flutes, carbide, 38 flute length', D=20.0, LCF=38, NOF=4, OAL=100, stick=60, holder=40),
 dict(T=8, kind='flat end mill', desc='End mill dia. 10, 3 flutes, carbide, center cutting (oil port spotface)', D=10.0, LCF=22, NOF=3, OAL=75, stick=40, holder=32),
 dict(T=9, kind='drill', desc='Drill dia. 5.0, 140 deg, carbide (M6 tap drill)', D=5.0, SIG=140, LCF=28, OAL=70, stick=40, holder=32),
 dict(T=10, kind='drill', desc='Drill dia. 4.0, 140 deg, carbide, 8xD length (oil port to bore)', D=4.0, SIG=140, LCF=36, OAL=80, stick=50, holder=32),
 dict(T=11, kind='tap', desc='Tap M6 x 1, spiral point, HSS-E', D=6.0, pitch=1.0, LCF=14, OAL=80, stick=50, holder=32),
 # SPH-430
 dict(T=12, kind='drill', desc='Drill dia. 13.5, 118 deg, carbide, 5xD length', D=13.5, SIG=118, LCF=70, OAL=124, stick=75, holder=32),
 dict(T=13, kind='counter bore', desc='Counterbore dia. 20, flat bottom, carbide', D=20.0, LCF=25, OAL=110, stick=60, holder=32),
 dict(T=14, kind='drill', desc='Drill dia. 9.8, 118 deg, carbide (ream allowance 0.2)', D=9.8, SIG=118, LCF=50, OAL=103, stick=60, holder=24),
 dict(T=15, kind='reamer', desc='Reamer dia. 10 H7, carbide', D=10.0, LCF=40, OAL=100, stick=60, holder=24),
]
def mill(T): return next(t for t in MILL_TOOLS if t['T']==T)
def lathe(T): return next(t for t in LATHE_TOOLS if t['T']==T)
