"""Colours and surface styles that say the same thing are written once, with every shape's styled item pointing at
the one kept; a style of another colour, or name, stays its own."""
import pathlib,re,subprocess,sys,tempfile
from openpyxl import Workbook
exe=pathlib.Path(sys.argv[1]).resolve()
walls=[('0Jm4wmcl10lPX6wYa53Xr1','Concrete',(0.5,0.5,0.5)),('0Jm4wmcl10lPX6wYa53Xr2','Concrete',(0.5,0.5,0.5)),
       ('0Jm4wmcl10lPX6wYa53Xr3','Concrete',(0.8,0.2,0.2)),('0Jm4wmcl10lPX6wYa53Xr4','Steel',(0.5,0.5,0.5))]
lines=[]
for i,(guid,name,(r,g,b)) in enumerate(walls):
    n=100+20*i
    lines+=[f"#{n}=IFCCARTESIANPOINT(({3.*i},0.,0.));",f"#{n+1}=IFCAXIS2PLACEMENT3D(#{n},$,$);",f"#{n+2}=IFCLOCALPLACEMENT(#30,#{n+1});",
            f"#{n+3}=IFCRECTANGLEPROFILEDEF(.AREA.,$,#10,2.,1.);",f"#{n+4}=IFCEXTRUDEDAREASOLID(#{n+3},#3,#5,1.);",
            f"#{n+5}=IFCCOLOURRGB($,{r},{g},{b});",f"#{n+6}=IFCSURFACESTYLERENDERING(#{n+5},0.,$,$,$,$,IFCNORMALISEDRATIOMEASURE(0.5),IFCSPECULAREXPONENT(64.),.NOTDEFINED.);",
            f"#{n+7}=IFCSURFACESTYLE('{name}',.BOTH.,(#{n+6}));",f"#{n+8}=IFCSTYLEDITEM(#{n+4},(#{n+7}),$);",
            f"#{n+9}=IFCSHAPEREPRESENTATION(#6,'Body','SweptSolid',(#{n+4}));",f"#{n+10}=IFCPRODUCTDEFINITIONSHAPE($,$,(#{n+9}));",
            f"#{n+11}=IFCWALL('{guid}',$,'Wall {i}',$,$,#{n+2},#{n+10},$,$);"]
model=f"""ISO-10303-21;
HEADER;
FILE_DESCRIPTION(('ViewDefinition [ReferenceView]'),'2;1');
FILE_NAME('styles.ifc','2026-01-01T00:00:00',(),(),'IFCFilter test','IFCFilter test','');
FILE_SCHEMA(('IFC4'));
ENDSEC;
DATA;
#1=IFCPROJECT('0Jm4wmcl10lPX6wYa53Xre',$,'Test',$,$,$,$,(#6),#7);
#2=IFCCARTESIANPOINT((0.,0.,0.));
#3=IFCAXIS2PLACEMENT3D(#2,$,$);
#5=IFCDIRECTION((0.,0.,1.));
#6=IFCGEOMETRICREPRESENTATIONCONTEXT($,'Model',3,1.E-5,#3,$);
#7=IFCUNITASSIGNMENT((#8));
#8=IFCSIUNIT(*,.LENGTHUNIT.,$,.METRE.);
#9=IFCCARTESIANPOINT((0.,0.));
#10=IFCAXIS2PLACEMENT2D(#9,$);
#30=IFCLOCALPLACEMENT($,#3);
#31=IFCSITE('0Jm4wmcl10lPX6wYa53Xs1',$,'Site',$,$,#30,$,$,.ELEMENT.,$,$,$,$,$);
#32=IFCBUILDING('0Jm4wmcl10lPX6wYa53Xs2',$,'Building',$,$,#30,$,$,.ELEMENT.,$,$,$);
#33=IFCBUILDINGSTOREY('0Jm4wmcl10lPX6wYa53Xs3',$,'Level',$,$,#30,$,$,.ELEMENT.,0.);
#34=IFCRELAGGREGATES('0Jm4wmcl10lPX6wYa53Xs4',$,$,$,#1,(#31));
#35=IFCRELAGGREGATES('0Jm4wmcl10lPX6wYa53Xs5',$,$,$,#31,(#32));
#36=IFCRELAGGREGATES('0Jm4wmcl10lPX6wYa53Xs6',$,$,$,#32,(#33));
#37=IFCRELCONTAINEDINSPATIALSTRUCTURE('0Jm4wmcl10lPX6wYa53Xs7',$,$,$,({','.join(f'#{100+20*i+11}' for i in range(len(walls)))}),#33);
{chr(10).join(lines)}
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
 run=subprocess.run([str(exe),'split',str(root/'XY'),'--out',str(out),'--data-dir',str(root),'--rules',str(root/'rules.txt'),'--no-zip','--no-merge'],capture_output=True,text=True)
 assert run.returncode==0,run.stdout+run.stderr
 # the second grey wall's colour, rendering and style, and the Steel wall's grey colour and rendering
 assert '5 colours and styles written once, as others are the same' in run.stdout,run.stdout
 text=(out/'federate'/'XY'/'P-X-ZZZ-XY-M3D-000001.federate.ifc').read_text()
 ids={m.group(1):m.group(2) for m in re.finditer(r'^#(\d+)=(\w+)\(',text,re.M)}
 count=lambda t:sum(1 for v in ids.values() if v==t)
 assert count('IFCCOLOURRGB')==2 and count('IFCSURFACESTYLERENDERING')==2 and count('IFCSURFACESTYLE')==3,(count('IFCCOLOURRGB'),count('IFCSURFACESTYLERENDERING'),count('IFCSURFACESTYLE'))
 items=re.findall(r'=IFCSTYLEDITEM\(#\d+,\(#(\d+)\),\$\);',text)
 assert len(items)==4 and all(ids.get(s)=='IFCSURFACESTYLE' for s in items),items
 # the two grey concrete walls share a style; the red one and the steel one have their own
 assert len(set(items))==3,items
 for ref in re.findall(r'#(\d+)',text):
  assert ref in ids,f'#{ref} is referred to but not written'
print('Identical colours and styles are written once, and every styled item refers to one that is there')
