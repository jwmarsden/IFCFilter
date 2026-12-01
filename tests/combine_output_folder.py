"""Combined output follows the register folder and replaces the earlier default output."""
import pathlib, subprocess, sys, tempfile
from openpyxl import Workbook

exe = pathlib.Path(sys.argv[1]).resolve()
fixture = pathlib.Path(__file__).parent / 'fixtures' / 'opening.ifc'
with tempfile.TemporaryDirectory() as temp:
    root = pathlib.Path(temp)
    (root / 'AR').mkdir()
    model = root / 'AR' / 'P-X-ZZZ-AR-M3D-000001.ifc'
    spatial = """#30=IFCSITE('0Jm4wmcl10lPX6wYa53Xri',$,'Site',$,$,#4,$,$,.ELEMENT.,$,$,$,$,$);
#31=IFCBUILDING('0Jm4wmcl10lPX6wYa53Xrj',$,'Building',$,$,#4,$,$,.ELEMENT.,$,$,$);
#32=IFCRELAGGREGATES('0Jm4wmcl10lPX6wYa53Xrk',$,$,$,#1,(#30));
#33=IFCRELAGGREGATES('0Jm4wmcl10lPX6wYa53Xrl',$,$,$,#30,(#31));
#34=IFCRELCONTAINEDINSPATIALSTRUCTURE('0Jm4wmcl10lPX6wYa53Xrm',$,$,$,(#15),#31);
"""
    model.write_text(fixture.read_text().replace('ENDSEC;\nEND-ISO-10303-21;', spatial + 'ENDSEC;\nEND-ISO-10303-21;'))
    (root / 'rules.txt').write_text('')
    wb = Workbook(); wb.active.append(('IFC_Filter', 'SiteID')); wb.save(root / 'site-id-attributes.xlsx')
    (root / 'location-referencing.csv').write_text('LocationHierarchyCode,LocationHierarchyDescription\nLOC,Example\n')
    register = root / 'combine.csv'
    register.write_text('combined,model,discipline,output_folder\nGROUP,P-X-ZZZ-AR-M3D-000001,AR,CC\n')
    old = root / 'out' / 'federate' / 'AR' / 'GROUP.federate.ifc'
    old.parent.mkdir(parents=True); old.write_text('old output')
    old.with_suffix('.manifest.csv').write_text('old manifest')
    result = subprocess.run([str(exe), 'split', str(root / 'AR'), '--out', str(root / 'out'), '--data-dir', str(root),
                             '--rules', str(root / 'rules.txt'), '--combine', str(register), '--no-zip'],
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr
    assert (root / 'out' / 'federate' / 'CC' / 'GROUP.federate.ifc').is_file()
    assert not old.exists() and not old.with_suffix('.manifest.csv').exists()
print('Combined output follows the configured folder')
