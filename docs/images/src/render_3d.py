"""Blender scenes for the ChuckStick drawings. All parts are simple models made here from estimated sizes (mm).
Usage: blender -b -P render_3d.py -- OUT_DIR SAMPLES SCENE...
Writes SCENE.png (transparent) and SCENE.json (label anchors in pixels). X runs from the mount to the whip tip."""
import bpy, sys, math, json, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
OUT, SAMPLES, *SCENES = sys.argv[sys.argv.index('--')+1:]
OD, ID, SLEEVE, TUBE_IN, WIRE, LEAD = 14, 10, 60, 30, 1.09, 26
CUT = (math.radians(95), math.radians(200))           # the quarter taken out in cutaways, facing the camera
def reset():
    global sc, M, A
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; A = {}
    def mat(n, rgb, rough, metal=0, alpha=1):
        m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Alpha'].default_value = alpha; return m
    M = dict(pipe=mat('pipe', (.40,.40,.21), .45), pipecut=mat('pipecut', (.62,.58,.36), .7), steel=mat('steel', (.055,.058,.065), .38, .7), whip=mat('whip', (.72,.74,.77), .25, 1),
      brass=mat('brass', (.83,.56,.17), .27, 1), copper=mat('copper', (.85,.34,.16), .30, 1), wire=mat('wire', (.55,.11,.03), .28, .55), epoxy=mat('epoxy', (.95,.42,.04), .35, 0, .8),
      solder=mat('solder', (.68,.70,.72), .3, 1), shrink=mat('shrink', (.022,.022,.025), .38), dark=mat('dark', (.01,.01,.01), .6), tape=mat('tape', (.75,.60,.08), .5))
def mesh(v, f, m, smooth=True):
    d = bpy.data.meshes.new('m'); d.from_pydata(v, [], f); d.update(); o = bpy.data.objects.new('m', d); sc.collection.objects.link(o); d.materials.append(M[m])
    import bmesh; b = bmesh.new(); b.from_mesh(d); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(d); b.free()
    if smooth:
        for p in d.polygons: p.use_smooth = True
        d.set_sharp_from_angle(angle=math.radians(35))
    return o
def lathe(prof, m, x=0, cut=False, n=96, capm=None):   # closed profile of (x, r), turned about the X axis
    a0, a1 = (CUT[1], CUT[0]+2*math.pi) if cut else (0, 2*math.pi); k = len(prof); steps = n+1 if cut else n; v = []; f = []
    for i in range(steps):
        a = a0+(a1-a0)*i/n; v += [(x+px, r*math.cos(a), r*math.sin(a)) for px, r in prof]
    for i in range(n):
        j = (i+1) % steps
        for q in range(k): w = (q+1) % k; f.append((i*k+q, i*k+w, j*k+w, j*k+q))
    mesh(v, f, m)
    if cut:
        for i in (0, steps-1): mesh(v[i*k:i*k+k], [tuple(range(k))], capm or m, False)
def tube(x0, x1, ri, ro, m, cut=False, capm=None): lathe([(x0, ri), (x1, ri), (x1, ro), (x0, ro)], m, 0, cut, capm=capm)
def rod(x0, x1, r, m, sides=64, bevel=.25):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=x1-x0, location=((x0+x1)/2, 0, 0), rotation=(0, math.pi/2, 0), vertices=sides); o = bpy.context.object; o.data.materials.append(M[m])
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
    if sides > 12:
        for p in o.data.polygons: p.use_smooth = True
        o.data.set_sharp_from_angle(angle=math.radians(35))
    return o
def curve(pts, r, m, flat=1):
    c = bpy.data.curves.new('w', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 4; s = c.splines.new('NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u = True; s.order_u = 3
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new('w', c); sc.collection.objects.link(o); c.materials.append(M[m]); return o
P = lambda x, r, a: (x, r*math.cos(a), r*math.sin(a))
FR = math.radians(128)                                   # angle that faces the camera
def helix(x0, x1, r, turns, a1, m='wire'):               # ends at angle a1
    n = max(8, int(abs(turns)*28)); curve([P(x0+(x1-x0)*i/n, r, a1-2*math.pi*turns*(1-i/n)) for i in range(n+1)], WIRE/2, m)
def lug(x, hole, ro, ang, m='copper', tail=False):       # ring lug; the tail is folded back flat along the pipe
    tube(x, x+1, hole, ro, m); c, s = math.cos(ang), math.sin(ang); v = []
    if not tail: return
    for px in (x-9, x+1):
        for rr in (ro-.1, ro+.8): v += [(px, rr*c-2.2*s, rr*s+2.2*c), (px, rr*c+2.2*s, rr*s-2.2*c)]
    mesh(v, [(0,1,3,2), (4,5,7,6), (0,1,5,4), (2,3,7,6), (0,2,6,4), (1,3,7,5)], m, False)
STRAP = lambda a: curve([P(-4.6, 8.4, a), P(-4.6, 10.4, a), P(-2, 10.3, a), P(1, 9.4, a), P(5, 8.8, a), P(12, 8.7, a)], 1.05, 'copper')
def blob(x, r, a, s=1.7):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=s, location=P(x, r, a)); o = bpy.context.object; o.scale = (1.3, 1, .8); o.data.materials.append(M['solder'])
    for p in o.data.polygons: p.use_smooth = True
def adapter(dx=0, screw=False):
    pr = [(-19, 0)]; x = -19
    while x < -4.6: pr += [(x, 4.15), (x+.5, 4.76)]; x += 1.058
    lathe(pr+[(-4, 4.3), (-4, 0)], 'steel', dx); rod(-4+dx, 0+dx, 7.9, 'steel', 6, .5); rod(dx, 19+dx, 3.66, 'steel', 6, .2); rod(19+dx, 21.5+dx, 2.6, 'steel', 32, 0); rod(21.5+dx, 27+dx, 3.66, 'steel', 6, .6); rod(-19.3+dx, -18.9+dx, 2.3, 'dark', 32, 0)
    if screw: rod(-38+dx, -26+dx, 2.4, 'steel'); lathe([(-41, 0), (-41, 4.4), (-38, 2.4), (-38, 0)], 'steel', dx)
    A['adapter'] = P(-12+dx, 4.7, FR); A['collar'] = P(-2+dx, 7.6, FR); A['hex'] = P(12+dx, 3.6, FR)
def chuck(dx=0, cut=False, nose=0, grub=0):
    lathe([(1, 1.7), (1, 6.6), (1.4, 7), (14.6, 7), (15, 6.6), (15, 5.2), (22, 5.2), (22, 3.2), (14, 3.2), (14, 1.7)], 'brass', dx, cut)
    d = dx+nose; lathe([(17, 5.3), (17, 7.1), (17.5, 7.5), (25, 7.5), (25.5, 7.1), (29, 6.6), (33, 5.3), (35.5, 3.8), (35.5, 2.7), (31, 2.7), (26, 5.3)], 'brass', d, cut)
    for i in range(44):
        a = 2*math.pi*i/44
        if cut and CUT[0]-.08 < a < CUT[1]+.08: continue
        curve([P(17.8+d, 7.5, a), P(24.7+d, 7.5, a)], .28, 'brass')
    lathe([(16, 1.6), (16, 2.4), (25, 2.4), (28, 4.3), (31, 4.3), (34.6, 2.6), (34.6, 1.55)], 'brass', dx+nose*.5, cut)
    if nose:
        for a in (FR, FR+math.pi/2, FR-math.pi/2): curve([P(23+dx+nose*.5, 2.45, a), P(28+dx+nose*.5, 4.35, a), P(31+dx+nose*.5, 4.35, a), P(34.5+dx+nose*.5, 2.65, a)], .3, 'dark')
    o = rod(0, 4.6 if not grub else 5, 1.6, 'steel', 32, .2); a = math.radians(70) if cut else FR; o.location = P(8+dx, 5.2+grub, a); o.rotation_euler = (a-math.pi/2, 0, 0)
    if not cut:
      o2 = rod(0, .3, .8, 'dark', 6, 0); o2.location = P(8+dx, 7.55+grub, a); o2.rotation_euler = (a-math.pi/2, 0, 0)
    A['chuck'] = P(10+dx, 7, FR-.3); A['nose'] = P(28+d, 6.8, FR); A['collet'] = P(29+dx+nose*.5, 4.3, FR); A['grub'] = P(8+dx, 7.6+grub, a)
SHOT = {}
def base(cut=False, L=110, spiral=True, e=0, sleeve=True, strap=True, ep=True):
    adapter(-e*46, screw=e > 0); cx = 46 if cut else 0
    if cut: tube(0, cx, ID/2, OD/2, 'pipe', True, 'pipecut')
    tube(cx, L, ID/2, OD/2, 'pipe'); A['pipe'] = P(L-16, OD/2, FR); A['bore'] = P(38, 1, FR)
    if ep: lathe([(0, 3.75), (0, ID/2-.03), (29, ID/2-.03), (29, 0), (27.2, 0), (27.2, 3.75)], 'epoxy', -e*17, cut); A['epoxy'] = P(24 if cut else 14-e*23, 4.6 if cut else 5, math.radians(200) if cut else FR)
    if sleeve:
        s = e*0
        if cut: tube(0, cx, 7.05, 7.9, 'copper', True)
        tube(cx+s, SLEEVE+s, 7.05, 7.9, 'copper'); A['sleeve'] = P(52+s if cut else 34+s, 7.9, FR)
    la = math.radians(75)
    if strap:
        lug(-5.05-e*62, 5.25, 9.2, la); A['lug'] = P(-4.6-e*62, 8.6, FR)
        if not e: STRAP(la); blob(11, 8.6, la, 1.7); blob(-4.6, 9.2, la, 1.2); A['strap'] = P(0, 10.4, la)
    if spiral: helix(SLEEVE-3, L, OD/2+WIRE/2, (L-SLEEVE)/LEAD, FR+math.pi); blob(SLEEVE-2, 8.3, FR+math.pi-2*math.pi*(L-SLEEVE)/LEAD, 1.6)
def top(cut=False, L=110, e=0, spiral=True, whip=True, ep=True, pipe=True, nose=0, tail=True):
    c = 40 if cut else 0
    if pipe:
        if cut: tube(-c, 0, ID/2, OD/2, 'pipe', True, 'pipecut')
        tube(-L, -c, ID/2, OD/2, 'pipe'); A['pipe'] = P(-L+16, OD/2, FR)
    if ep: tube(-TUBE_IN+e*26, e*26, 2.55, ID/2-.03, 'epoxy', cut); A['epoxy'] = P(-22 if cut else -14+e*26, 4.6 if cut else 5, math.radians(200) if cut else FR)
    lug(e*66, 2.65, 7.8, math.radians(75), tail=tail); A['lug'] = P(.5+e*66, 7.4, FR)
    tube(-TUBE_IN+e*66, 13+e*66, 1.7, 2.5, 'brass', cut); A['tube'] = P(-18+e*66, 2.5, FR) if not cut else P(-27, 2.2, math.radians(200))
    chuck(e*86, cut, nose or e*22, e*7)
    if whip: rod(-L*.8+e*190, 95+e*190, 1.5, 'whip')
    A['whip'] = P(66 if not e else 262, 1.5, FR); A['whipin'] = P(-37, 1.5, FR)
    if spiral: helix(-L, -2.5, OD/2+WIRE/2, L/LEAD, math.radians(75)); blob(-6, 8.7, math.radians(75), 1.7); A['joint'] = P(-6, 9.6, math.radians(75))
def whole(stage=9, shrink=False):                        # the full stick with the plain pipe sections shortened
    CB, n = 118, 49; CT = CB+n*WIRE; Lp = CT+62
    tube(0, Lp, ID/2, OD/2, 'pipe'); r = OD/2+WIRE/2; a = math.radians(75)
    if stage >= 2:
        adapter(); tube(0, SLEEVE, 7.05, 7.9, 'copper'); lug(-5.05, 5.25, 9.2, a)
        if shrink: curve([P(-4.6, 8.4, a), P(-4.6, 10.4, a), P(-2, 10.2, a), P(.5, 8.9, a), P(3, 7.6, a)], 1.05, 'copper')
        else: STRAP(a)
        if not shrink: blob(11, 8.6, a, 1.7); blob(-4.6, 9.2, a, 1.2)
        A['sleeve'] = P(34, 7.9, FR); A['strap'] = P(0, 10.4, a); A['lug'] = P(-4.6, 9, FR)
    k = dict(A); shift = Lp
    before = set(sc.collection.objects); top(pipe=False, spiral=False, whip=stage >= 6, ep=False, tail=not shrink)
    for o in set(sc.collection.objects)-before: o.location.x += shift
    for q in ('lug', 'chuck', 'nose', 'whip', 'grub'): v = A[q]; A['top_'+q] = (v[0]+shift, v[1], v[2])
    A.update(k); A['pipe'] = P(CB-14, 7, FR)
    if stage >= 3 and not shrink: helix(CT, Lp-2.5, r, 2.2, a); blob(Lp-6, 8.7, a, 1.7)
    if stage >= 3: A['up'] = P(CT+30, 7.6, FR)
    if stage >= 4:
        for i in range(n): lathe([(CB+(i+.5)*WIRE+WIRE*.49*math.cos(t*math.pi/4), r+WIRE*.49*math.sin(t*math.pi/4)) for t in range(8)], 'wire', n=72)
        A['coil'] = P((CB+CT)/2, 8, FR)
    if stage >= 5 and not shrink: helix(SLEEVE-3, CB, r, 2.2, FR); blob(SLEEVE-1, 8.4, FR-2.2*2*math.pi, 1.6)
    if stage >= 5: A['low'] = P(CB-28, 7.6, FR); A['joint'] = P(SLEEVE-1, 8.6, FR)
    if shrink:                                           # black tube over the whole pipe, following the shapes under it
        out = [(1.5, 8.7), (SLEEVE-1, 8.7), (SLEEVE+4, 7.9), (CB-4, 7.9), (CB-.5, 9.0), (CT+.5, 9.0), (CT+4, 7.9), (Lp-5, 7.9), (Lp-1.5, 8.6), (Lp+2, 8.6), (Lp+3.5, 7.7)]
        lathe([(x, q-.7) for x, q in out]+out[::-1], 'shrink')
        helix(SLEEVE, CB, 7.75, 2.2, FR, 'shrink'); helix(CT, Lp-3, 7.75, 2.2, a, 'shrink')
        A['shrink'] = P(CB-28, 7.9, FR); A['shrink_lo'] = P(2.5, 8.7, FR); A['shrink_hi'] = P(Lp+2, 8.6, FR); A['bulge'] = P((CB+CT)/2, 9, FR)
    A['mid'] = (Lp/2, 0, 0); return Lp
def shoot(name, cx, width, w, h, el=.50, cz=0):
    d = Vector((-.32, -1, el)).normalized(); c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = width; c.clip_end = 5000; cam = bpy.data.objects.new('c', c); sc.collection.objects.link(cam)
    cam.location = Vector((cx, 0, cz))+d*900; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.camera = cam
    def area(loc, size, e, col=(1,1,1)):
        l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = size; l.color = col; o = bpy.data.objects.new('l', l); o.location = (cx+loc[0], loc[1], loc[2]); sc.collection.objects.link(o); o.rotation_euler = (Vector((cx, 0, 0))-o.location).to_track_quat('-Z', 'Y').to_euler()
    area((-160, -260, 380), 260, 9.0e6*.30); area((260, -340, 80), 160, 2.2e6*.35, (1, .95, .88)); area((40, 300, 220), 300, 3.2e6*.35, (.85, .93, 1))
    wd = bpy.data.worlds.new('w'); wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.80, .86, .92, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = .55; sc.world = wd
    r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = int(SAMPLES); sc.cycles.use_denoising = True; r.film_transparent = True; r.resolution_x, r.resolution_y = w, h; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 0
    try:
        pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices(); [setattr(x, 'use', True) for x in pr.devices]; sc.cycles.device = 'GPU'
    except Exception as x: print('CPU render', x)
    bpy.context.view_layer.update(); an = {}
    for k, v in A.items(): q = world_to_camera_view(sc, cam, Vector(v)); an[k] = [round(q.x*w, 1), round((1-q.y)*h, 1)]
    json.dump({'w': w, 'h': h, 'at': an}, open(os.path.join(OUT, name+'.json'), 'w')); r.filepath = os.path.join(OUT, name+'.png'); bpy.ops.render.render(write_still=True)
for n in SCENES:
    reset()
    if n == 'whole': L = whole(); shoot(n, L/2+27, 345, 1800, 520)
    if n == 'finished': L = whole(shrink=True); shoot(n, L/2+27, 345, 1800, 520)
    if n == 'base_cut': base(True, 100); shoot(n, 38, 135, 1700, 640)
    if n == 'top_cut': top(True, 72); shoot(n, 6, 135, 1700, 640)
    if n == 'base_exp': base(False, 100, e=1); shoot(n, 6, 208, 1700, 520)
    if n == 'top_exp': top(False, 60, e=1); shoot(n, 112, 350, 1800, 480)
    if n == 's_solder': top(False, 60, spiral=False, whip=False, ep=False, pipe=False, nose=20); shoot(n, 14, 105, 1100, 520)
    if n == 's_top': top(False, 70, spiral=False, whip=False); shoot(n, -12, 115, 1100, 520)
    if n == 's_base': base(False, 95, spiral=False); shoot(n, 30, 130, 1100, 520)
    if n == 's_upper': whole(3); shoot(n, 205, 130, 1100, 520)
    if n == 's_coil': whole(4); shoot(n, 160, 130, 1100, 520)
    if n == 's_lower': whole(5); shoot(n, 82, 130, 1100, 520)
    if n == 's_finish': whole(9, True); shoot(n, 205, 150, 1100, 520)
