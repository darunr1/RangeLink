import pcbnew as p,json
b=p.BOARD(); paths=json.load(open('paths.json'))
def mm(x): return int(round(x*1e6))
def v(x,y): return p.VECTOR2I(mm(x),mm(y))
nets={}
def net(name):
 if name not in nets:
  n=p.NETINFO_ITEM(b,'/'+name);b.Add(n);nets[name]=n
 return nets[name]
def header(ref,val,n,x,y,signals):
 name=f'PinHeader_1x{n:02d}_P2.54mm_Vertical';lib='Connector_PinHeader_2.54mm'
 f=p.FootprintLoad('/usr/share/kicad/footprints/'+lib+'.pretty',name)
 f.SetFPID(p.LIB_ID(lib,name));f.SetReference(ref);f.SetValue(val);f.SetPath(p.KIID_PATH('/'+paths[ref]));f.SetPosition(v(x,y));b.Add(f)
 f.Reference().SetPosition(v(x,y-2.8));f.Reference().SetTextSize(v(0.9,0.9));f.Reference().SetTextThickness(mm(.15))
 for i,s in enumerate(signals): f.FindPadByNumber(str(i+1)).SetNet(net(s))
def track(a,c,n,layer=p.F_Cu):
 t=p.PCB_TRACK(b);t.SetStart(v(*a));t.SetEnd(v(*c));t.SetWidth(mm(.3));t.SetLayer(layer);t.SetNet(net(n));b.Add(t)
names=['3V3','GND','SCL','SDA','XSHUT','GPIO1','MCU_TX','MCU_RX']
header('J1','MCU_LINK',8,40,40,names)
header('J2','TOF_LINK',6,60,40,names[:6])
header('J3','UART_LINK',3,72,55.24,['MCU_TX','MCU_RX','GND'])
for i,n in enumerate(names[:6]): track((40,40+i*2.54),(60,40+i*2.54),n)
for i,n in enumerate(names[6:]):
 y=55.24+i*2.54;track((40,y),(72,y),n)
pts=[(40,42.54),(35,42.54),(35,64),(76,64),(76,60.32),(72,60.32)]
for a,c in zip(pts,pts[1:]): track(a,c,'GND',p.B_Cu)
corners=[(32,35),(79,35),(79,67),(32,67)]
for a,c in zip(corners,corners[1:]+corners[:1]):
 s=p.PCB_SHAPE();s.SetShape(p.SHAPE_T_SEGMENT);s.SetStart(v(*a));s.SetEnd(v(*c));s.SetLayer(p.Edge_Cuts);s.SetWidth(mm(.05));b.Add(s)
def silk(s,x,y):
 t=p.PCB_TEXT(b);t.SetText(s);t.SetTextPos(v(x,y));t.SetTextSize(v(.85,.85));t.SetTextThickness(mm(.14));t.SetLayer(p.F_SilkS);b.Add(t)
silk('AERODOCK R0.1',51,36.8)
silk('MCU',44,38.5);silk('TOF',64,38.5);silk('UART',75,53)
for i,n in enumerate(names): silk(n,44,40+i*2.54)
for i,n in enumerate(names[:6]): silk(n,64,40+i*2.54)
for i,n in enumerate(['TX','RX','GND']): silk(n,75,55.24+i*2.54)
p.SaveBoard('AeroDock.kicad_pcb',b)
