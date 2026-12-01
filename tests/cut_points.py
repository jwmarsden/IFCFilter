"""A face set an opening cuts keeps its faces as they are, but its points are written to 1 micrometre, not with all
the digits a merge's arithmetic gives them."""
import pathlib,re,subprocess,sys,tempfile
from openpyxl import Workbook
exe=pathlib.Path(sys.argv[1]).resolve()
# A 4 x 4 x 1 m box as six quadrilaterals, its corners off by a few billionths, as moved points come out
corners=[(x+1.23456789012345e-9,y-9.87654321098765e-9,z+3.33333333333333e-9) for z in (0.,1.) for y in (0.,4.) for x in (0.,4.)]
points=','.join('(%r,%r,%r)'%c for c in corners)
faces=[(1,3,4,2),(5,6,8,7),(1,2,6,5),(3,7,8,4),(1,5,7,3),(2,4,8,6)]
model=f"""ISO-10303-21;
HEADER;
FILE_DESCRIPTION(('ViewDefinition [ReferenceView]'),'2;1');
FILE_NAME('cut.ifc','2026-01-01T00:00:00',(),(),'IFCFilter test','IFCFilter test','');
FILE_SCHEMA(('IFC4'));
ENDSEC;
DATA;
#1=IFCPROJECT('0Jm4wmcl10lPX6wYa53Xre',$,'Test',$,$,$,$,(#6),#7);
#2=IFCCARTESIANPOINT((0.,0.,0.));
#3=IFCAXIS2PLACEMENT3D(#2,$,$);
#4=IFCLOCALPLACEMENT(#30,#3);
#5=IFCDIRECTION((0.,0.,1.));
#6=IFCGEOMETRICREPRESENTATIONCONTEXT($,'Model',3,1.E-5,#3,$);
#7=IFCUNITASSIGNMENT((#8));
#8=IFCSIUNIT(*,.LENGTHUNIT.,$,.METRE.);
#9=IFCCARTESIANPOINT((0.,0.));
#10=IFCAXIS2PLACEMENT2D(#9,$);
#11=IFCCARTESIANPOINTLIST3D(({points}),$);
{chr(10).join(f'#{40+i}=IFCINDEXEDPOLYGONALFACE(({",".join(map(str,f))}));' for i,f in enumerate(faces))}
#12=IFCPOLYGONALFACESET(#11,.T.,({",".join(f'#{40+i}' for i in range(len(faces)))}),$);
#13=IFCSHAPEREPRESENTATION(#6,'Body','Tessellation',(#12));
#14=IFCPRODUCTDEFINITIONSHAPE($,$,(#13));
#15=IFCWALL('0Jm4wmcl10lPX6wYa53Xrf',$,'Wall',$,$,#4,#14,$,$);
#16=IFCRECTANGLEPROFILEDEF(.AREA.,$,#10,1.,1.);
#17=IFCEXTRUDEDAREASOLID(#16,#3,#5,1.2);
#18=IFCSHAPEREPRESENTATION(#6,'Body','SweptSolid',(#17));
#19=IFCPRODUCTDEFINITIONSHAPE($,$,(#18));
#20=IFCCARTESIANPOINT((2.,2.,-0.1));
#21=IFCAXIS2PLACEMENT3D(#20,$,$);
#22=IFCLOCALPLACEMENT(#4,#21);
#23=IFCOPENINGELEMENT('0Jm4wmcl10lPX6wYa53Xrg',$,'Opening',$,$,#22,#19,$,.OPENING.);
#24=IFCRELVOIDSELEMENT('0Jm4wmcl10lPX6wYa53Xrh',$,$,$,#15,#23);
#30=IFCLOCALPLACEMENT($,#3);
#31=IFCSITE('0Jm4wmcl10lPX6wYa53Xs1',$,'Site',$,$,#30,$,$,.ELEMENT.,$,$,$,$,$);
#32=IFCBUILDING('0Jm4wmcl10lPX6wYa53Xs2',$,'Building',$,$,#4,$,$,.ELEMENT.,$,$,$);
#33=IFCBUILDINGSTOREY('0Jm4wmcl10lPX6wYa53Xs3',$,'Level',$,$,#4,$,$,.ELEMENT.,0.);
#34=IFCRELAGGREGATES('0Jm4wmcl10lPX6wYa53Xs4',$,$,$,#1,(#31));
#35=IFCRELAGGREGATES('0Jm4wmcl10lPX6wYa53Xs5',$,$,$,#31,(#32));
#36=IFCRELAGGREGATES('0Jm4wmcl10lPX6wYa53Xs6',$,$,$,#32,(#33));
#37=IFCRELCONTAINEDINSPATIALSTRUCTURE('0Jm4wmcl10lPX6wYa53Xs7',$,$,$,(#15),#33);
ENDSEC;
END-ISO-10303-21;
"""
with tempfile.TemporaryDirectory() as temp:
 root=pathlib.Path(temp); (root/'XY').mkdir()
 (root/'XY'/'P-X-ZZZ-XY-M3D-000001.ifc').write_text(model)
 workbook=Workbook();workbook.active.append(('IFC_Filter','SiteID'));workbook.save(root/'site-id-attributes.xlsx')
 (root/'location-referencing.csv').write_text('LocationHierarchyCode,LocationHierarchyDescription\nLOC,Example\n')
 (root/'rules.txt').write_text('# none\n')
 out=root/'out'
 run=subprocess.run([str(exe),'split',str(root/'XY'),'--out',str(out),'--data-dir',str(root),'--rules',str(root/'rules.txt'),'--no-zip'],capture_output=True,text=True)
 assert run.returncode==0,run.stdout+run.stderr
 assert '1 left as they were, as openings touch them, but for their points written to a micrometre' in run.stdout,run.stdout
 text=(out/'federate'/'XY'/'P-X-ZZZ-XY-M3D-000001.federate.ifc').read_text()
 lists=[l for l in text.splitlines() if '=IFCCARTESIANPOINTLIST3D(' in l]
 wall=[l for l in lists if l.count('(')==len(corners)+2]
 assert len(wall)==1,lists
 numbers=re.findall(r'-?\d+\.\d*(?:E-?\d+)?',wall[0].split('(',1)[1])
 assert len(numbers)==3*len(corners),wall
 assert all(len(n.split('.')[1])<=6 for n in numbers),wall[0]
 written=[float(n) for n in numbers]
 assert all(abs(w-c)<=5e-7 for w,c in zip(written,[v for c in corners for v in c])),wall[0]
 # its faces are left as they were: four-sided, not made triangles
 assert '=IFCPOLYGONALFACESET(' in text and 'IFCTRIANGULATEDFACESET' not in text
 assert len(re.findall(r'=IFCINDEXEDPOLYGONALFACE\(\(\d+,\d+,\d+,\d+\)\)',text))==6
print('A face set an opening cuts keeps its faces, with its points written to 1 micrometre')
