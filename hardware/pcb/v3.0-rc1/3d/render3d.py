"""Render the STL groups from model3d.py with VTK (run under xvfb-run).
python render3d.py MODELDIR OUT.png mode view   (mode: white|colour, view: iso|low|under)"""
import json, os, sys, glob
import vtk

D, OUTPNG, MODE, VIEW = sys.argv[1:5]
COL = json.load(open(os.path.join(D, "colours.json")))
COL["pcb"] = (0.95, 0.95, 0.95) if MODE == "white" else (0.05, 0.38, 0.18)
r = vtk.vtkRenderer()
r.SetBackground(1, 1, 1)
r.SetBackground2(0.86, 0.89, 0.93)
r.GradientBackgroundOn()
files = ["pcb-board.stl"] + sorted(os.path.basename(f) for f in glob.glob(os.path.join(D, "part-*.stl")))
if MODE != "white":
    files += sorted(os.path.basename(f) for f in glob.glob(os.path.join(D, "mod-*.stl")))
for fn in files:
    key = "pcb" if fn == "pcb-board.stl" else fn.split("-", 1)[1][:-4]
    rd = vtk.vtkSTLReader(); rd.SetFileName(os.path.join(D, fn))
    nm = vtk.vtkPolyDataNormals(); nm.SetInputConnection(rd.GetOutputPort()); nm.SetFeatureAngle(35); nm.SplittingOn()
    m = vtk.vtkPolyDataMapper(); m.SetInputConnection(nm.GetOutputPort())
    a = vtk.vtkActor(); a.SetMapper(m)
    p = a.GetProperty()
    c = (0.96, 0.96, 0.95) if MODE == "white" else COL.get(key, (0.7, 0.7, 0.7))
    p.SetColor(*c); p.SetAmbient(0.25); p.SetDiffuse(0.75); p.SetSpecular(0.25 if MODE != "white" else 0.08); p.SetSpecularPower(25)
    if key in ("screen", "glass_black"):
        p.SetSpecular(0.6)
    a.SetMapper(m)
    r.AddActor(a)
    if MODE == "white":
        fe = vtk.vtkFeatureEdges(); fe.SetInputConnection(rd.GetOutputPort()); fe.BoundaryEdgesOff(); fe.ManifoldEdgesOff(); fe.NonManifoldEdgesOff(); fe.FeatureEdgesOn(); fe.SetFeatureAngle(40)
        em = vtk.vtkPolyDataMapper(); em.SetInputConnection(fe.GetOutputPort()); em.ScalarVisibilityOff()
        ea = vtk.vtkActor(); ea.SetMapper(em); ea.GetProperty().SetColor(0.55, 0.57, 0.6); ea.GetProperty().SetLineWidth(1.2)
        r.AddActor(ea)
cam = r.GetActiveCamera()
cam.SetFocalPoint(45, 35, 2 if MODE == "white" else 0)
pos = {"iso": (45 + 95, 35 - 120, 120), "low": (45 + 70, 35 - 150, 45), "under": (45 + 90, 35 - 110, -70), "top": (45, 35, 220)}[VIEW]
cam.SetPosition(*pos); cam.SetViewUp(0, 0, 1) if VIEW != "top" else cam.SetViewUp(0, 1, 0)
cam.SetViewAngle(30)
r.ResetCamera(); cam.Zoom(1.35 if MODE == "white" else 1.25)
lk = vtk.vtkLightKit(); lk.SetKeyLightIntensity(0.9); lk.AddLightsToRenderer(r)
w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.AddRenderer(r); w.SetSize(2000, 1500); w.SetMultiSamples(8)
w.Render()
f = vtk.vtkWindowToImageFilter(); f.SetInput(w); f.Update()
wr = vtk.vtkPNGWriter(); wr.SetFileName(OUTPNG); wr.SetInputConnection(f.GetOutputPort()); wr.Write()
print("wrote", OUTPNG)
