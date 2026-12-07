"""An element with no zone or discipline of its own, or from what it's in, takes them from its file's name in the
cache, so the viewer's zone and discipline filters don't leave it out; from files that disagree, it takes neither."""
import pathlib, sqlite3, subprocess, sys, tempfile

exe = pathlib.Path(sys.argv[1]).resolve()
fixture = (pathlib.Path(__file__).parent / "fixtures" / "opening.ifc").read_text()


def filters(cache):
    db = sqlite3.connect(f"file:{cache}?mode=ro", uri=True)
    rows = db.execute("SELECT e.guid, f.zone, f.discipline FROM element_filters f JOIN elements e ON e.id = f.element").fetchall()
    db.close()
    return rows


with tempfile.TemporaryDirectory() as temp:
    root = pathlib.Path(temp)
    model = root / "P-X-ZZZ-XY-M3D-000001.federate.ifc"
    model.write_text(fixture)
    run = subprocess.run([str(exe), "cache", str(model), "--out", str(root / "one.ifcc")], capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr
    rows = filters(root / "one.ifcc")
    assert rows and all(zone == "ZZZ" and discipline == "XY" for _, zone, discipline in rows), rows

    # Two files of different zones and the same discipline: the discipline they share, and no zone
    other = root / "P-X-YYY-XY-M3D-000002.federate.ifc"
    other.write_text(fixture.replace("0Jm4wmcl10lPX6wYa53X", "0Jm4wmcl10lPX6wYa54X"))
    run = subprocess.run([str(exe), "cache", str(model), str(other), "--out", str(root / "two.ifcc")], capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr
    rows = filters(root / "two.ifcc")
    assert rows and all(zone is None and discipline == "XY" for _, zone, discipline in rows), rows
print("Elements with no zone or discipline of their own take them from the file name")
