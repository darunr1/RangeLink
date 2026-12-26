import uuid,json
from pathlib import Path
def uid(): return str(uuid.uuid4())
def eff(): return '(effects (font (size 1 1)))'
def prop(n,v,x,y,hide=False):
 return f'(property "{n}" "{v}" (at {x} {y} 0) (effects (font (size 1 1)) {"(hide yes)" if hide else ""}))'
root=uid()
names=['3V3','GND','SCL','SDA','XSHUT','GPIO1','MCU_TX','MCU_RX']
specs=[('J1','MCU_LINK',8,40.64,53.34,names),('J2','TOF_LINK',6,91.44,53.34,names[:6]),('J3','UART_LINK',3,139.7,53.34,['MCU_TX','MCU_RX','GND'])]
libs=[]; items=[]; paths={}
def py(i,n): return round((n-1)*1.27-i*2.54,2)
for n in (8,6,3):
 pins=' '.join(f'(pin passive line (at -5.08 {py(i,n)} 0) (length 2.54) (name "Pin_{i+1}" {eff()}) (number "{i+1}" {eff()}))' for i in range(n))
 height=round((n+1)*1.27,2)
 libs.append(f'(symbol "AeroDock:Header{n}" (pin_names (offset 0.5)) (in_bom yes) (on_board yes) {prop("Reference","J",0,height+2)} {prop("Value","Header"+str(n),0,height+4)} (symbol "Header{n}_0_1" (rectangle (start -2.54 {height}) (end 2.54 {-height}) (stroke (width 0.254) (type default)) (fill (type background)))) (symbol "Header{n}_1_1" {pins}))')
for ref,val,n,x,y,signals in specs:
 u=uid(); paths[ref]=u
 fp=f'Connector_PinHeader_2.54mm:PinHeader_1x{n:02d}_P2.54mm_Vertical'
 items.append(f'(symbol (lib_id "AeroDock:Header{n}") (at {x} {y} 0) (unit 1) (in_bom yes) (on_board yes) (dnp no) (uuid "{u}") {prop("Reference",ref,x,round(y-(n+1)*1.27-2,2))} {prop("Value",val,x,round(y-(n+1)*1.27-4,2))} {prop("Footprint",fp,x,y,True)} (instances (project "AeroDock" (path "/{root}" (reference "{ref}") (unit 1)))))')
 for i,net in enumerate(signals):
  items.append(f'(label "{net}" (at {round(x-5.08,2)} {round(y-py(i,n),2)} 0) (effects (font (size 1 1)) (justify left bottom)) (uuid "{uid()}"))')
lib=' '.join(libs)
Path('AeroDock.kicad_sch').write_text(f'(kicad_sch (version 20250114) (generator eeschema) (uuid "{root}") (paper "A4") (title_block (title "AeroDock sensor carrier") (rev "0.1")) (lib_symbols {lib}) '+ ' '.join(items)+' (sheet_instances (path "/" (page "1"))))')
Path('AeroDock.kicad_sym').write_text('(kicad_symbol_lib (version 20241209) (generator kicad_symbol_editor) '+lib.replace('(symbol "AeroDock:', '(symbol "')+')')
Path('sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "AeroDock")(type "KiCad")(uri "${KIPRJMOD}/AeroDock.kicad_sym")(options "")(descr "Project symbols")))\n')
Path('AeroDock.kicad_pro').write_text('{}\n')
Path('paths.json').write_text(json.dumps(paths))
