import sys, vtk, os
D=os.getcwd()
COL={"base":(0.86,0.87,0.89),"lid":(0.97,0.97,0.96),"pcb":(0.93,0.93,0.92),"parts":(0.25,0.25,0.28),
     "mods":(0.15,0.35,0.65),"disp":(0.12,0.12,0.14),"glass":(0.05,0.08,0.13),"pms":(0.75,0.76,0.78),"bme":(0.45,0.2,0.55),"ant":(0.85,0.55,0.15)}
def render(out, groups, pos, focal, up=(0,0,1), zoom=1.3, size=(1800,1350), opac=None, para=False, reset=True):
    r=vtk.vtkRenderer(); r.SetBackground(1,1,1); r.SetBackground2(0.86,0.89,0.93); r.GradientBackgroundOn()
    for g in groups:
        key=g.split("_")[0]
        rd=vtk.vtkSTLReader(); rd.SetFileName(os.path.join(D,g+".stl"))
        nm=vtk.vtkPolyDataNormals(); nm.SetInputConnection(rd.GetOutputPort()); nm.SetFeatureAngle(35); nm.SplittingOn()
        m=vtk.vtkPolyDataMapper(); m.SetInputConnection(nm.GetOutputPort())
        a=vtk.vtkActor(); a.SetMapper(m); p=a.GetProperty(); p.SetColor(*COL[key]); p.SetAmbient(0.25); p.SetDiffuse(0.75); p.SetSpecular(0.15); p.SetSpecularPower(20)
        if key=="glass": p.SetSpecular(0.7)
        if opac and key in opac: p.SetOpacity(opac[key])
        r.AddActor(a)
        if key in ("base","lid"):
            fe=vtk.vtkFeatureEdges(); fe.SetInputConnection(rd.GetOutputPort()); fe.BoundaryEdgesOff(); fe.ManifoldEdgesOff(); fe.NonManifoldEdgesOff(); fe.SetFeatureAngle(50)
            em=vtk.vtkPolyDataMapper(); em.SetInputConnection(fe.GetOutputPort()); em.ScalarVisibilityOff()
            ea=vtk.vtkActor(); ea.SetMapper(em); ea.GetProperty().SetColor(0.5,0.52,0.56); ea.GetProperty().SetLineWidth(1.0)
            if opac and key in opac: ea.GetProperty().SetOpacity(opac[key])
            r.AddActor(ea)
    cam=r.GetActiveCamera(); cam.SetFocalPoint(*focal); cam.SetPosition(*pos); cam.SetViewUp(*up); cam.SetViewAngle(30)
    if para: cam.ParallelProjectionOn()
    if reset: r.ResetCamera(); cam.Zoom(zoom)
    else: r.ResetCameraClippingRange()
    lk=vtk.vtkLightKit(); lk.SetKeyLightIntensity(0.85); lk.AddLightsToRenderer(r)
    w=vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.AddRenderer(r); w.SetSize(*size); w.SetMultiSamples(8); w.Render()
    f=vtk.vtkWindowToImageFilter(); f.SetInput(w); f.Update()
    wr=vtk.vtkPNGWriter(); wr.SetFileName(out); wr.SetInputConnection(f.GetOutputPort()); wr.Write(); print(out)
O=sys.argv[1]; os.makedirs(O,exist_ok=True)
C=(45,35,30)
closed=["base","lid","disp","glass"]
inside=["pcb","parts","mods","disp","pms","bme","ant"]
render(f"{O}/1-front-on-wall.png",closed,(45+70,35-60,30+230),C,up=(0,1,0),zoom=1.25)
render(f"{O}/2-iso-top-front.png",closed,(45+110,35-150,30+130),C)
render(f"{O}/3-iso-back-left.png",closed,(45-130,35+140,30+90),C)
render(f"{O}/4-back-keyholes.png",["base","lid"],(45,35,-250),C,up=(0,1,0),zoom=1.2)
render(f"{O}/5-exploded.png",[g+"_x" for g in ["base","lid"]+inside],(45+170,35-230,60+120),(45,35,62),zoom=1.05)
render(f"{O}/6-board-in-base.png",["base","pcb","parts","mods","pms","bme"],(45+100,35-140,30+150),C,zoom=1.3)
render(f"{O}/7-base-bme68x-mount.png",["base","bme"],(45+40,35+120,30+110),(25,0,15),zoom=1.0)
render(f"{O}/8-lid-underside-antenna.png",["lid","ant"],(45+90,35+120,-150),(45,35,45),zoom=1.3)
render(f"{O}/9-section-at-usbc.png",[g+"_secA" for g in ["base","lid"]+inside],(-250,35,30),(20,35,30),zoom=1.3,para=True)
render(f"{O}/10-section-at-sensors.png",[g+"_secB" for g in ["base","lid"]+inside],(-250,35,30),(70,35,30),zoom=1.3,para=True)
render(f"{O}/11-section-at-bme-antenna.png",[g+"_secC" for g in ["base","lid"]+inside],(-250,35,30),(22,35,30),zoom=1.3,para=True)
render(f"{O}/12-see-through.png",["lid","base"]+inside,(45+110,35-150,30+130),C,opac={"lid":0.22,"base":0.22})
