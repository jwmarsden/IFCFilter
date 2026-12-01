"""A split run says which of combine.csv's models, in the disciplines it's run for, aren't in the input folders,
and adds the models there that combine.csv hasn't got at its end, with nothing in their combined column."""
import csv,pathlib,subprocess,sys,tempfile
from openpyxl import Workbook
exe=pathlib.Path(sys.argv[1]).resolve()
fixture=(pathlib.Path(__file__).parent/'fixtures'/'opening.ifc').read_text()
with tempfile.TemporaryDirectory() as temp:
 root=pathlib.Path(temp); (root/'XY').mkdir()
 for n in ('000001','000002','000004'):
  (root/'XY'/f'P-X-ZZZ-XY-M3D-{n}.ifc').write_text(fixture.replace('0Jm4wmcl10lPX6wYa53X','0Jm4wmcl10lPX6w'+n+'X'))
 register=root/'combine.csv'
 # 000003 is gone, as is a SKIP one; another discipline's model isn't looked for, so isn't reported; an extra column is kept;
 # and the last row has no line end, as a file saved by hand can have
 register.write_bytes(('﻿combined,model,discipline,zone,mb,elements,contents,name,notes\r\n'
  'GROUP,p-x-zzz-xy-m3d-000001,XY,ZZZ,1.0,,,,mine\r\n,P-X-ZZZ-XY-M3D-000003,XY,ZZZ,,,,,\r\n'
  'SKIP,P-X-ZZZ-XY-M3D-000005,xy,ZZZ,,,,,\r\n,P-X-ZZZ-AB-M3D-000001,AB,ZZZ,,,,,').encode('utf-8'))
 workbook=Workbook();workbook.active.append(('IFC_Filter','SiteID'));workbook.save(root/'site-id-attributes.xlsx')
 (root/'location-referencing.csv').write_text('LocationHierarchyCode,LocationHierarchyDescription\nLOC,Example\n')
 (root/'rules.txt').write_text('# none\n')
 cmd=[str(exe),'split',str(root/'XY'),'--out',str(root/'out'),'--data-dir',str(root),'--rules',str(root/'rules.txt'),'--combine',str(register),'--no-zip','--no-merge','--no-instance','--no-compact']
 run=subprocess.run(cmd,capture_output=True,text=True)
 assert run.returncode==0,run.stdout+run.stderr
 assert "2 models in combine.csv aren't in the input folders:" in run.stderr,run.stderr
 assert 'P-X-ZZZ-XY-M3D-000003 (XY)' in run.stderr and 'P-X-ZZZ-XY-M3D-000005 (xy, SKIP)' in run.stderr,run.stderr
 assert 'AB-M3D' not in run.stderr and '000001' not in run.stderr,run.stderr
 assert '2 models not in combine.csv added to it' in run.stdout,run.stdout
 text=register.read_bytes().decode('utf-8')
 assert text.startswith('﻿combined,model,discipline,zone,mb,elements,contents,name,notes\r\n') and '\n' not in text.replace('\r\n','')
 rows=list(csv.DictReader(text.lstrip('﻿').splitlines()))
 assert [r['model'] for r in rows]==['p-x-zzz-xy-m3d-000001','P-X-ZZZ-XY-M3D-000003','P-X-ZZZ-XY-M3D-000005','P-X-ZZZ-AB-M3D-000001','P-X-ZZZ-XY-M3D-000002','P-X-ZZZ-XY-M3D-000004'],rows
 assert rows[0]['notes']=='mine' and rows[0]['combined']=='GROUP'
 new=rows[4]
 assert new['combined']=='' and new['discipline']=='XY' and new['zone']=='ZZZ' and float(new['mb'])>=0 and new['notes']=='',new
 # and a second run has nothing more to add
 run=subprocess.run(cmd,capture_output=True,text=True)
 assert run.returncode==0 and 'added to it' not in run.stdout,run.stdout+run.stderr
 assert len(list(csv.DictReader(register.read_bytes().decode('utf-8').lstrip('﻿').splitlines())))==6
print('A split run reports combine.csv models that are gone, and adds the new ones to it')
