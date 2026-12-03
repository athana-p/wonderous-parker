# Shared helpers for the Blender (Cycles) renders: colours, felt / wood / glossy / glow materials, soft shapes.
# Everything is built by code (no model files). Run with the bpy module: see README.md.
import bpy, math
from mathutils import Vector, Euler, Quaternion

MB_K = 0.575          # a Blender metaball (stiffness 2, threshold 0.6) is this fraction of its radius when alone


def lin(h, a=1.0):
    """'#rrggbb' (sRGB) -> linear RGBA for shader inputs"""
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (a,)


def scene():
    return bpy.context.scene


def link(ob, coll=None):
    (coll or scene().collection).objects.link(ob); return ob


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for m in list(bpy.data.materials): bpy.data.materials.remove(m)


# ---------- materials ----------
def _mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    return m, nt, b


def _objcoords(nt):
    tc = nt.nodes.new('ShaderNodeTexCoord'); return tc.outputs['Object']


def felt(name, col, col2=None, sheen=1.0, sub=0.15, rough=0.92, bump=0.35, scale=160.0, var_scale=6.0, emit=0.0):
    """soft felted wool: sheen on the edges, a little light through it, a fine fuzzy bump; col2 = gentle blotches"""
    m, nt, b = _mat(name)
    b.inputs['Base Color'].default_value = lin(col)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = 0.55
    b.inputs['Sheen Tint'].default_value = (1, 1, 1, 1)
    b.inputs['Subsurface Weight'].default_value = sub; b.inputs['Subsurface Radius'].default_value = (1.0, 0.75, 0.55)
    b.inputs['Subsurface Scale'].default_value = 0.04
    co = _objcoords(nt)
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 10; n.inputs['Roughness'].default_value = 0.7
    nt.links.new(co, n.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.004
    nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    if col2:
        v = nt.nodes.new('ShaderNodeTexNoise'); v.inputs['Scale'].default_value = var_scale; v.inputs['Detail'].default_value = 2
        nt.links.new(co, v.inputs['Vector'])
        r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = 0.4; r.color_ramp.elements[1].position = 0.7
        r.color_ramp.elements[0].color = lin(col); r.color_ramp.elements[1].color = lin(col2)
        nt.links.new(v.outputs['Fac'], r.inputs['Fac']); nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
    if emit:
        b.inputs['Emission Color'].default_value = lin(col); b.inputs['Emission Strength'].default_value = emit
    return m


def glossy(name, col, rough=0.22, coat=0.6, freckles=None):
    """shiny bits: eyes, nose (freckles = darker speckles), glass, baubles"""
    m, nt, b = _mat(name)
    b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.08
    if freckles:
        co = _objcoords(nt)
        v = nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 90.0; nt.links.new(co, v.inputs['Vector'])
        r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = 0.08; r.color_ramp.elements[1].position = 0.16
        r.color_ramp.elements[0].color = lin(freckles); r.color_ramp.elements[1].color = lin(col)
        nt.links.new(v.outputs['Distance'], r.inputs['Fac']); nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
    return m


def plain(name, col, rough=0.6, sheen=0.3, metal=0.0):
    m, nt, b = _mat(name)
    b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = rough
    b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Metallic'].default_value = metal
    return m


def glow(name, col, strength=6.0):
    m, nt, b = _mat(name)
    b.inputs['Base Color'].default_value = lin(col)
    b.inputs['Emission Color'].default_value = lin(col); b.inputs['Emission Strength'].default_value = strength
    return m


def wood(name, col, dark, scale=3.0, axis='Z', rough=0.75):
    """painted / natural wood: soft grain bands"""
    m, nt, b = _mat(name)
    co = _objcoords(nt)
    w = nt.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = scale; w.inputs['Distortion'].default_value = 6.0
    w.inputs['Detail'].default_value = 3; w.bands_direction = axis
    nt.links.new(co, w.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = lin(dark); r.color_ramp.elements[1].color = lin(col)
    r.color_ramp.elements[0].position = 0.0; r.color_ramp.elements[1].position = 0.6
    nt.links.new(w.outputs['Fac'], r.inputs['Fac']); nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Sheen Weight'].default_value = 0.4
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 120.0; nt.links.new(co, n.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.15; bp.inputs['Distance'].default_value = 0.003
    nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


# ---------- shapes ----------
def mesh_from(ob_src, name, mat=None, smooth=True, parent=None, keep=False):
    """bake an evaluated object (metaball, curve...) into a plain mesh object"""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob_src.evaluated_get(dg)); me.name = name
    ob = bpy.data.objects.new(name, me); link(ob)
    ob.matrix_world = ob_src.matrix_world.copy()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    if mat: me.materials.append(mat)
    if not keep: bpy.data.objects.remove(ob_src, do_unlink=True)
    if parent: setp(ob, parent)
    return ob


def setp(ob, parent):
    """parent without moving: child keeps its local coordinates relative to the parent"""
    ob.parent = parent; ob.matrix_parent_inverse.identity(); return ob


def blob(name, elems, mat=None, res=0.012, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """soft rounded shape from metaball elements: ('ball', co, r) / ('ell', co, (rx, ry, rz), rot?) / ('cap', co, half_len, r, rot?)
    sizes are the real surface sizes (isolated); overlapping elements melt together."""
    mb = bpy.data.metaballs.new(name); mb.resolution = res; mb.render_resolution = res; mb.threshold = 0.6
    for e in elems:
        el = mb.elements.new(); el.stiffness = 2.0
        if e[0] == 'ball':
            el.type = 'BALL'; el.co = e[1]; el.radius = e[2] / MB_K
        elif e[0] == 'ell':
            el.type = 'ELLIPSOID'; el.co = e[1]; el.radius = 1 / MB_K
            el.size_x, el.size_y, el.size_z = e[2]
            if len(e) > 3: el.rotation = Euler(e[3]).to_quaternion()
        elif e[0] == 'cap':
            el.type = 'CAPSULE'; el.co = e[1]; el.radius = e[3] / MB_K; el.size_x = e[2] * MB_K
            if len(e) > 4: el.rotation = Euler(e[4]).to_quaternion()
    src = bpy.data.objects.new(name + '_mb', mb); link(src)
    src.location = loc; src.rotation_euler = rot
    bpy.context.view_layer.update()
    ob = mesh_from(src, name, mat)
    if parent: setp(ob, parent); ob.location = loc; ob.rotation_euler = rot
    return ob


def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); link(e); e.empty_display_size = 0.1
    if parent: setp(e, parent)
    e.location = loc; e.rotation_euler = rot; return e


def tube(name, pts, radius, mat, parent=None, closed=False, res=12, cyclic_smooth=True):
    """a soft strap / rope through points (local to parent)"""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 4
    cu.resolution_u = res; cu.use_fill_caps = True
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts): p.co = (c[0], c[1], c[2], 1)
    sp.use_endpoint_u = not closed; sp.use_cyclic_u = closed; sp.order_u = 4
    src = bpy.data.objects.new(name + '_cu', cu); link(src)
    bpy.context.view_layer.update()
    ob = mesh_from(src, name, mat)
    if parent: setp(ob, parent)
    return ob


def strap(name, pts, width, thick, mat, parent=None, closed=False):
    """a flat strap (harness webbing) through points, lying flat on the surface it wraps"""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.extrude = width / 2; cu.bevel_depth = thick / 2; cu.bevel_resolution = 2
    cu.resolution_u = 12; cu.use_fill_caps = True; cu.twist_mode = 'MINIMUM'
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts): p.co = (c[0], c[1], c[2], 1)
    sp.use_endpoint_u = not closed; sp.use_cyclic_u = closed; sp.order_u = 4
    src = bpy.data.objects.new(name + '_cu', cu); link(src)
    bpy.context.view_layer.update()
    ob = mesh_from(src, name, mat)
    if parent: setp(ob, parent)
    return ob


def prim(kind, name, mat=None, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), parent=None, subd=0, bevel=0.0, **kw):
    """a primitive with optional bevel + subdivision for soft toy edges"""
    fn = {'cube': bpy.ops.mesh.primitive_cube_add, 'sphere': bpy.ops.mesh.primitive_uv_sphere_add, 'cyl': bpy.ops.mesh.primitive_cylinder_add,
          'cone': bpy.ops.mesh.primitive_cone_add, 'torus': bpy.ops.mesh.primitive_torus_add, 'plane': bpy.ops.mesh.primitive_plane_add,
          'ico': bpy.ops.mesh.primitive_ico_sphere_add}[kind]
    fn(**kw)
    ob = bpy.context.object; ob.name = name
    ob.scale = scale; ob.rotation_euler = rot
    if bevel:
        b = ob.modifiers.new('bevel', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'NONE'
    if subd:
        s = ob.modifiers.new('subd', 'SUBSURF'); s.levels = subd; s.render_levels = subd
    for p in ob.data.polygons: p.use_smooth = True
    if mat: ob.data.materials.append(mat)
    if parent: setp(ob, parent)
    ob.location = loc
    return ob


def fur(ob, count=3000, length=0.02, children=20, rough=0.006, radius=0.0011, clump=0.0, seed=1, kink=False):
    """a short dense coat of fibres: the fuzzy edge of felt / a fluffy dog"""
    m = ob.modifiers.new('fur', 'PARTICLE_SYSTEM'); psys = m.particle_system; psys.seed = seed
    ps = psys.settings; ps.type = 'HAIR'; ps.count = count; ps.hair_length = length
    ps.emit_from = 'FACE'; ps.use_even_distribution = True; ps.render_type = 'PATH'; ps.hair_length = length
    ps.child_type = 'INTERPOLATED'; ps.child_percent = children; ps.rendered_child_count = children; ps.child_radius = 0.02
    ps.roughness_1 = rough * 1.5; ps.roughness_1_size = 0.05; ps.roughness_2 = rough * 2.5; ps.roughness_2_size = 0.5; ps.roughness_endpoint = rough
    ps.clump_factor = clump; ps.root_radius = 1.0; ps.tip_radius = 0.15; ps.radius_scale = radius
    ps.display_step = 3; ps.render_step = 3
    ps.material = 1
    return psys


def vinyl(name, col, rough=0.42, sub=0.2, coat=0.25, decal=None, sheen=0.12, fuzz=0.0, vcol=None):
    """smooth soft-vinyl toy skin (the Q look: clean, soft light through the edges, a gentle sheen).
    decal = (png, cx, cz, w, h): a picture painted on the +Y side of the object, projected flat onto x/z (object space)"""
    m, nt, b = _mat(name)
    b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = rough
    b.inputs['Subsurface Weight'].default_value = sub; b.inputs['Subsurface Radius'].default_value = (1.0, 0.6, 0.45); b.inputs['Subsurface Scale'].default_value = 0.05
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.3
    b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = 0.35
    base = None
    if vcol:                     # colour painted on the vertices (e.g. ears fading into the head)
        at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = vcol; base = at.outputs['Color']; nt.links.new(base, b.inputs['Base Color'])
    if fuzz:                     # a velvety micro-bump (flocked toys): very fine, very gentle
        co = _objcoords(nt); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 400.0; n.inputs['Detail'].default_value = 4
        nt.links.new(co, n.inputs['Vector']); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = fuzz; bp.inputs['Distance'].default_value = 0.001
        nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    if decal:
        path, cx, cz, w, h = decal
        tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])
        def lin_map(src, k, c):
            n = nt.nodes.new('ShaderNodeMath'); n.operation = 'MULTIPLY_ADD'; nt.links.new(src, n.inputs[0]); n.inputs[1].default_value = k; n.inputs[2].default_value = c; return n.outputs[0]
        cb = nt.nodes.new('ShaderNodeCombineXYZ')
        nt.links.new(lin_map(sp.outputs['X'], 1 / w, 0.5 - cx / w), cb.inputs['X']); nt.links.new(lin_map(sp.outputs['Z'], 1 / h, 0.5 - cz / h), cb.inputs['Y'])
        im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(path, check_existing=False); im.image.alpha_mode = 'STRAIGHT'
        im.extension = 'CLIP'; im.interpolation = 'Cubic'; nt.links.new(cb.outputs[0], im.inputs['Vector'])
        ns = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Normal'], ns.inputs[0])
        front = nt.nodes.new('ShaderNodeMath'); front.operation = 'GREATER_THAN'; nt.links.new(ns.outputs['Y'], front.inputs[0]); front.inputs[1].default_value = 0.1
        fa = nt.nodes.new('ShaderNodeMath'); fa.operation = 'MULTIPLY'; nt.links.new(im.outputs['Alpha'], fa.inputs[0]); nt.links.new(front.outputs[0], fa.inputs[1])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
        nt.links.new(fa.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = lin(col); nt.links.new(im.outputs['Color'], mx.inputs[7])
        if base: nt.links.new(base, mx.inputs[6])
        nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    return m
