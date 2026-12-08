"""A sign face of flat sheets in one plane has them layered apart, each out to the side it faces, a step further for
each sheet it lies on, and its parts merged into one element, as the assembly."""
import pathlib,re,subprocess,sys,tempfile
from openpyxl import Workbook
exe=pathlib.Path(sys.argv[1]).resolve()

# Square sheets in the x-z plane, at y = 0: (low x, low z, size, facing +y or -y)
sheets=[(0.,0.,1.,-1),   # the plate's back
        (0.,0.,1.,1),    # the plate's front
        (.25,.25,.5,1),  # a panel on it
        (.4,.4,.2,1),    # a legend on the panel
        (.02,.8,.15,1)]  # a symbol on the plate, beside the panel
lines=[]
parts=[]
next_id=100
for x,z,size,facing in sheets:
    corners=[(x,0.,z),(x+size,0.,z),(x+size,0.,z+size),(x,0.,z+size)]
    # (1,2,3) faces -y; the other way round faces +y
    triangles='((1,2,3),(1,3,4))' if facing<0 else '((3,2,1),(4,3,1))'
    points=','.join('(%r,%r,%r)'%c for c in corners)
    lines+=[f'#{next_id}=IFCCARTESIANPOINTLIST3D(({points}),$);',
            f'#{next_id+1}=IFCTRIANGULATEDFACESET(#{next_id},$,.F.,{triangles},$);',
            f"#{next_id+2}=IFCSHAPEREPRESENTATION(#6,'Body','Tessellation',(#{next_id+1}));",
            f'#{next_id+3}=IFCPRODUCTDEFINITIONSHAPE($,$,(#{next_id+2}));',
            f"#{next_id+4}=IFCBUILDINGELEMENTPROXY('0Jm4wmcl10lPX6wYa53X{next_id:02d}',$,'Sheet',$,$,#4,#{next_id+3},$,$);"]
    parts.append(next_id+4)
    next_id+=10
model=f"""ISO-10303-21;
HEADER;
FILE_DESCRIPTION(('ViewDefinition [ReferenceView]'),'2;1');
FILE_NAME('sign.ifc','2026-01-01T00:00:00',(),(),'IFCFilter test','IFCFilter test','');
FILE_SCHEMA(('IFC4'));
ENDSEC;
DATA;
#1=IFCPROJECT('0Jm4wmcl10lPX6wYa53Xre',$,'Test',$,$,$,$,(#6),#7);
#2=IFCCARTESIANPOINT((0.,0.,0.));
#3=IFCAXIS2PLACEMENT3D(#2,$,$);
#4=IFCLOCALPLACEMENT(#30,#3);
#6=IFCGEOMETRICREPRESENTATIONCONTEXT($,'Model',3,1.E-5,#3,$);
#7=IFCUNITASSIGNMENT((#8));
#8=IFCSIUNIT(*,.LENGTHUNIT.,$,.METRE.);
{chr(10).join(lines)}
#20=IFCELEMENTASSEMBLY('0Jm4wmcl10lPX6wYa53Xa1',$,'Sign',$,$,#4,$,$,.FACTORY.,.USERDEFINED.);
#21=IFCRELAGGREGATES('0Jm4wmcl10lPX6wYa53Xa2',$,$,$,#20,({','.join(f'#{p}' for p in parts)}));
#22=IFCPROPERTYSINGLEVALUE('SiteID',$,IFCLABEL('SGN000001'),$);
#23=IFCPROPERTYSET('0Jm4wmcl10lPX6wYa53Xa3',$,'Asset',$,(#22));
#24=IFCRELDEFINESBYPROPERTIES('0Jm4wmcl10lPX6wYa53Xa4',$,$,$,(#20),#23);
#25=IFCPROPERTYSINGLEVALUE('IsSignFace',$,IFCLABEL('Yes'),$);
#26=IFCPROPERTYSET('0Jm4wmcl10lPX6wYa53Xa5',$,'Signs',$,(#25));
#27=IFCRELDEFINESBYPROPERTIES('0Jm4wmcl10lPX6wYa53Xa6',$,$,$,(#20),#26);
#30=IFCLOCALPLACEMENT($,#3);
#31=IFCSITE('0Jm4wmcl10lPX6wYa53Xs1',$,'Site',$,$,#30,$,$,.ELEMENT.,$,$,$,$,$);
#32=IFCBUILDING('0Jm4wmcl10lPX6wYa53Xs2',$,'Building',$,$,#4,$,$,.ELEMENT.,$,$,$);
#33=IFCBUILDINGSTOREY('0Jm4wmcl10lPX6wYa53Xs3',$,'Level',$,$,#4,$,$,.ELEMENT.,0.);
#34=IFCRELAGGREGATES('0Jm4wmcl10lPX6wYa53Xs4',$,$,$,#1,(#31));
#35=IFCRELAGGREGATES('0Jm4wmcl10lPX6wYa53Xs5',$,$,$,#31,(#32));
#36=IFCRELAGGREGATES('0Jm4wmcl10lPX6wYa53Xs6',$,$,$,#32,(#33));
#37=IFCRELCONTAINEDINSPATIALSTRUCTURE('0Jm4wmcl10lPX6wYa53Xs7',$,$,$,(#20),#33);
ENDSEC;
END-ISO-10303-21;
"""
with tempfile.TemporaryDirectory() as temp:
 root=pathlib.Path(temp); (root/'XY').mkdir()
 (root/'XY'/'P-X-ZZZ-XY-M3D-000001.ifc').write_text(model)
 workbook=Workbook();workbook.active.append(('Asset','SiteID'));workbook.save(root/'site-id-attributes.xlsx')
 (root/'location-referencing.csv').write_text('LocationHierarchyCode,LocationHierarchyDescription\nLOC,Example\n')
 (root/'rules.txt').write_text('site-set Asset\nsite-id SiteID\nlayer-if Signs.IsSignFace=Yes 1\n')
 out=root/'out'
 run=subprocess.run([str(exe),'split',str(root/'XY'),'--out',str(out),'--data-dir',str(root),'--rules',str(root/'rules.txt'),'--no-zip','--no-instance'],capture_output=True,text=True)
 assert run.returncode==0,run.stdout+run.stderr
 assert "1 assemblies' sheets layered apart by layer-if, 5 sheets up to 3 steps out, 0 left in the middle" in run.stdout,run.stdout
 assert '5 parts with no site ID took their assembly' in run.stdout,run.stdout
 text=(out/'federate'/'XY'/'P-X-ZZZ-XY-M3D-000001.federate.ifc').read_text()
 # one element, the sign, and no sheets of their own
 elements=re.findall(r"=IFC(?:BUILDINGELEMENTPROXY|ELEMENTASSEMBLY)\('[^']*',[^,]*,'([^']*)'",text)
 assert elements==['SGN000001'],elements
 # each sheet out a millimetre a step: the back one way, the front, panel, legend and symbol the other
 depths={}
 for line in text.splitlines():
  if '=IFCCARTESIANPOINTLIST3D(' not in line: continue
  triples=re.findall(r'\(([-\dE.]+),([-\dE.]+),([-\dE.]+)\)',line)
  ys={round(float(y),6) for x,y,z in triples}
  xs=[float(x) for x,y,z in triples]
  assert len(ys)==1,line
  depths[round(max(xs)-min(xs),3)]=depths.get(round(max(xs)-min(xs),3),set())|ys
 # from the back sheet, as the element is placed where it is
 back=min(min(ys) for ys in depths.values())
 depths={size:{round(y-back,6) for y in ys} for size,ys in depths.items()}
 assert depths=={1.0:{0.0,0.002},0.5:{0.003},0.2:{0.004},0.15:{0.003}},depths
print("A sign face's sheets are layered out to their sides, and merged into one element")
