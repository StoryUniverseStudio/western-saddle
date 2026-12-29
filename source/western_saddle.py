"""Builds the Western saddle node group: a western saddle body, with carved leather, a suede seat and padded thigh rolls. Imported by the other scripts."""
import bpy, math
from mathutils import Vector

def group(name):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.is_modifier = True; I = g.interface
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    return g, I, S


class Nodes:
    """Short names for adding maths and geometry nodes."""
    def __init__(self, g): self.g, self.n, self.gi, self.made = g, 0, None, {}; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.name = f'{self.n}'; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b)
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = int(v) if s.type == 'INT' else v
        else: self.L(v, s)
    def m(self, op, *a):
        if all(isinstance(v, (int, float)) for v in a) and op in ('ADD', 'MULTIPLY', 'SUBTRACT', 'DIVIDE'): return {'ADD': lambda x, y: x + y, 'MULTIPLY': lambda x, y: x * y, 'SUBTRACT': lambda x, y: x - y, 'DIVIDE': lambda x, y: x / y}[op](*a)
        return self.once(('m', op, *a), lambda: self.fill(self.N('ShaderNodeMath', operation=op), a))
    def once(self, key, make):   # the same sum is only worked out once
        key = tuple(v.as_pointer() if hasattr(v, 'as_pointer') else v for v in key)
        if key not in self.made: self.made[key] = make()
        return self.made[key]
    def fill(self, n, a): [self.put(v, n.inputs[i]) for i, v in enumerate(a)]; return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def ab(self, a): return self.m('ABSOLUTE', a)
    def pw(self, a, b): return self.m('POWER', self.mx(a, 0.), b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def cl(self, v, a=0., b=1.): return self.mn(self.mx(v, a), b)
    def sw(self, f, a, b): return self.add(self.mul(self.sub(1., f), a), self.mul(f, b))
    def ease(self, v, a, b):   # smooth 0 to 1 as v goes from a to b
        t = self.cl(self.div(self.sub(v, a), self.sub(b, a))); return self.mul(t, t, self.sub(3., self.mul(2., t)))
    def gauss(self, t): return self.m('EXPONENT', self.mul(t, t, -1.))
    def xyz(self, a, b, c):
        return self.once(('xyz', a, b, c), lambda: self.fill(self.N('ShaderNodeCombineXYZ'), (a, b, c)))
    def sep(self, v): return self.once(('sep', v), lambda: self.fill(self.N('ShaderNodeSeparateXYZ'), (v,)).node.outputs[:3])
    def rnd(self, i, a=0., b=1.):
        c = self.N('FunctionNodeInputInt'); c.integer = i; n = self.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value = a; f[1].default_value = b
        self.L(c.outputs[0], n.inputs['ID']); self.L(self.gi['Seed'], n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    def choose(self, sock, names):
        n = self.N('GeometryNodeMenuSwitch', data_type='INT'); n.enum_items.clear()
        for i, q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value = i
        self.L(self.gi[sock], n.inputs[0]); return n.outputs[0]
    def pick(self, idx, *v):
        n = self.N('GeometryNodeIndexSwitch', data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; self.L(idx, n.inputs[0]); [self.put(q, n.inputs[i + 1]) for i, q in enumerate(v)]; return n.outputs[0]
    def noise(self, p, f, det=2., o=0.):   # about -1 to 1
        off = [self.rnd(q, 0., 60.) for q in (1, 2, 3)]; n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = det
        f = f if isinstance(f, tuple) else (f,) * 3; self.L(self.xyz(*(self.add(self.mul(v, f[q]), off[q], o * (q + 1)) for q, v in enumerate(p))), n.inputs['Vector']); return self.mul(self.sub(n.outputs[0], .5), 2.4)
    def cells(self, p, size, smooth=.2):   # distance to the middle of each dent
        v = self.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .9; v.inputs['Smoothness'].default_value = smooth
        size = size if isinstance(size, tuple) else (size,) * 3; self.L(self.xyz(*(self.add(self.div(q, size[w]), self.rnd(w + 5, 0., 60.)) for w, q in enumerate(p))), v.inputs['Vector']); return v.outputs['Distance']
    def keep(self, geo, vals, domain='POINT'):   # stores values so that later nodes see the originals
        c = self.N('GeometryNodeCaptureAttribute', domain=domain); [c.capture_items.new('FLOAT', q) for q in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[q]) for q, v in vals.items()]; return c.outputs[0], c.outputs
    def move(self, geo, pos): n = self.N('GeometryNodeSetPosition'); self.L(geo, n.inputs['Geometry']); self.L(pos, n.inputs['Position']); return n.outputs[0]
    def store(self, geo, name, v, t='FLOAT', domain='POINT'):
        q = self.N('GeometryNodeStoreNamedAttribute', data_type=t, domain=domain); q.inputs['Name'].default_value = name; self.L(geo, q.inputs['Geometry']); self.L(v, next(s for s in q.inputs if s.name == 'Value' and s.enabled)); return q.outputs[0]
    def named(self, name): n = self.N('GeometryNodeInputNamedAttribute', data_type='FLOAT'); n.inputs['Name'].default_value = name; return n.outputs['Attribute']
    def on_face(self, v): n = self.N('GeometryNodeFieldOnDomain', data_type='FLOAT', domain='FACE'); self.L(v, n.inputs[0]); return n.outputs[0]
    def paint(self, geo, mat, where=None):
        n = self.N('GeometryNodeSetMaterial'); self.L(geo, n.inputs['Geometry']); self.L(self.gi[mat], n.inputs['Material'])
        if where is not None: self.L(where, n.inputs['Selection'])
        return n.outputs[0]
    def finish(self, geo, smooth, angle):
        n = self.N('GeometryNodeSetShadeSmooth'); self.L(geo, n.inputs[0]); self.L(smooth, n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); geo = n.outputs[0]
        n = self.N('GeometryNodeSetShadeSmooth', domain='EDGE'); self.L(geo, n.inputs[0]); self.L(self.lt(self.N('GeometryNodeInputMeshEdgeAngle').outputs[0], angle), n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); self.L(n.outputs[0], self.N('NodeGroupOutput').inputs[0])
    def curve(self, v, vals):   # a smooth line through evenly spaced values, as v goes from 0 to 1
        return self.once(('curve', v, *vals), lambda: self.curve_(v, vals))
    def curve_(self, v, vals):
        n = self.N('ShaderNodeFloatCurve'); c = n.mapping; c.use_clip = False; p = c.curves[0].points; k = len(vals) - 1
        p[0].location = (0., vals[0]); p[1].location = (1., vals[-1])
        for i in range(1, k): p.new(i / k, vals[i])
        for q in p: q.handle_type = 'AUTO'
        c.update(); self.L(self.cl(v), n.inputs['Value']); return n.outputs[0]
    def vm(self, op, a, b=None, scale=None):
        n = self.N('ShaderNodeVectorMath', operation=op); self.put(a, n.inputs[0]); self.put(b, n.inputs[1]) if b is not None else None; self.put(scale, n.inputs['Scale']) if scale is not None else None
        return n.outputs['Value'] if op in ('LENGTH', 'DOT_PRODUCT', 'DISTANCE') else n.outputs[0]
    def hold(self, geo, **vals):   # like keep, for vectors
        c = self.N('GeometryNodeCaptureAttribute'); [c.capture_items.new('VECTOR', k) for k in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[k]) for k, v in vals.items()]; return c.outputs[0], c.outputs
    def index(self): return self.once(('GeometryNodeInputIndex',), lambda: self.N('GeometryNodeInputIndex').outputs[0])
    def here(self): return self.once(('GeometryNodeInputPosition',), lambda: self.N('GeometryNodeInputPosition').outputs[0])
    def normal(self): return self.once(('GeometryNodeInputNormal',), lambda: self.N('GeometryNodeInputNormal').outputs[0])
    def flip(self, geo): n = self.N('GeometryNodeFlipFaces'); self.L(geo, n.inputs[0]); return n.outputs[0]
    def on_surface(self, geo, uv, value, at):   # the value of a surface at a place on its map
        n = self.N('GeometryNodeSampleUVSurface', data_type='FLOAT_VECTOR'); self.L(geo, n.inputs['Mesh']); self.L(value, n.inputs['Value']); self.L(uv, n.inputs['UV Map'] if 'UV Map' in n.inputs else n.inputs['Source UV Map']); self.L(at, n.inputs['Sample UV']); return n.outputs[0]



def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v


def swap(q, f, a, b):
    n = q.N('GeometryNodeSwitch', input_type='GEOMETRY'); q.L(f, n.inputs[0]); q.L(a, n.inputs[1]) if a else None; q.L(b, n.inputs[2]) if b else None; return n.outputs[0]


def join(q, *geo):
    j = q.N('GeometryNodeJoinGeometry'); [q.L(a, j.inputs[0]) for a in geo[::-1]]; return j.outputs[0]


# The saddle is made flat and then laid over a horse's back. A place on it is (x, a, h): x towards the horse's head, a measured outwards along the back from the spine, and h away from it.
P1, L1, START, FAR, P2, DROP = 1.0472, .155, .175, .34, 1.36, .1248   # the slope of the back, how soon it is reached, where the sides begin to curve in, how far they go on, how steep they get, and how high the spine is above the origin
BEND = (P2 - P1) / FAR


def place(x, a, h):
    """The same sums as the node group, for putting things on the saddle. Gives the position and the direction away from the horse."""
    side, a = (-1 if a < 0 else 1), abs(a); r = L1 / P1; f = min(a, L1) / r; y, z = r * math.sin(f), -r * (1 - math.cos(f)); s = min(max(a - L1, 0), START - L1); y += s * math.cos(P1); z -= s * math.sin(P1)
    s = min(max(a - START, 0), FAR); g = P1 + BEND * s; y += (math.sin(g) - math.sin(P1)) / BEND; z += (math.cos(g) - math.cos(P1)) / BEND; s = max(a - START - FAR, 0); y += s * math.cos(P2); z -= s * math.sin(P2); f = f if a < L1 else g
    return Vector((x, side * (y + h * math.sin(f)), z + h * math.cos(f) + DROP)), Vector((0, side * math.sin(f), math.cos(f)))


def spline(P, n):   # a smooth line through the points
    out = []; m = len(P)
    for k in range(n):
        t = k / (n - 1) * (m - 1); i = min(int(t), m - 2); f = t - i; a, b, c, d = (P[min(max(j, 0), m - 1)] for j in (i - 1, i, i + 1, i + 2)); out.append(tuple(q + .5 * f * (r - p + f * (2 * p - 5 * q + 4 * r - s + f * (3 * (q - r) + s - p))) for p, q, r, s in zip(a, b, c, d)))
    return out


# Outlines, in metres. The leather sheets are (x, a), from the top down: rear edge, then front edge.
FLAP = [(-.070, .127), (-.104, .133), (-.126, .152), (-.134, .180), (-.128, .216), (-.108, .250), (-.080, .276)], [(.185, .090), (.166, .115), (.142, .145), (.128, .180), (.122, .216), (.110, .250), (.090, .276)]
SKIRT = [(-.392, .003), (-.392, .06), (-.392, .12), (-.390, .18), (-.380, .245), (-.355, .300), (-.330, .322)], [(.27, .003), (.27, .06), (.27, .12), (.27, .18), (.268, .23), (.250, .285), (.215, .318)]
JOCKEY = [(-.374, .003), (-.374, .05), (-.373, .10), (-.364, .155), (-.345, .205), (-.318, .240), (-.285, .255)], [(-.02, .003), (-.02, .05), (-.02, .10), (-.02, .155), (-.02, .205), (-.02, .240), (-.03, .255)]
FENDER = [(-.085, .20), (-.090, .32), (-.108, .40), (-.142, .47), (-.148, .545), (-.100, .590), (-.042, .600), (-.016, .642), (-.008, .70)], [(.112, .20), (.104, .30), (.096, .38), (.086, .45), (.076, .51), (.066, .56), (.056, .60), (.046, .645), (.038, .70)]
FLEECE = [(-.384, .003), (-.384, .06), (-.384, .12), (-.382, .18), (-.372, .24), (-.347, .294), (-.325, .315)], [(.264, .003), (.264, .06), (.264, .12), (.264, .18), (.262, .226), (.244, .279), (.21, .311)]
# The front, seen from the front as (y, z) from the middle down one side: the padded thigh rolls behind, and the smooth arch in front
ROLL = [(0, .170), (.045, .162), (.090, .147), (.135, .128), (.173, .107), (.199, .082), (.205, .055), (.192, .026), (.170, -.008), (.160, -.042), (.154, -.074)]
ARCH = [(0, .132), (.048, .129), (.092, .117), (.124, .095), (.141, .066), (.147, .036), (.147, .006), (.145, -.020), (.142, -.034), (.140, -.046), (.138, -.056)]
MIDDLE = -.035


def both(P): return [(-y, z) for y, z in P[:0:-1]] + P


def frill_path(n=65):   # along the front of the arch: position, and the direction away from the middle
    pts = [(y, z, .246 - .012 * smooth(abs(i / 160 - .5) * 2, .3, 1)) for i, (y, z) in enumerate(spline(both(ARCH), 161)) if z > -.026]; d = [0.]
    for p, q in zip(pts, pts[1:]): d.append(d[-1] + math.dist(p[:2], q[:2]))
    out = []; j = 0
    for k in range(n):
        s = d[-1] * k / (n - 1)
        while j < len(d) - 2 and d[j + 1] < s: j += 1
        f = (s - d[j]) / (d[j + 1] - d[j]); out.append([p + (q - p) * f for p, q in zip(pts[j], pts[j + 1])])
    for k in range(n):
        a, b = out[max(k - 1, 0)], out[min(k + 1, n - 1)]; ty, tz = b[0] - a[0], b[1] - a[1]; l = math.hypot(ty, tz); oy, oz = -tz / l, ty / l; s = 1 if oy * out[k][0] + oz * (out[k][1] - MIDDLE) > 0 else -1; out[k] += [oy * s, oz * s]
    return out, d[-1]


def resting(h, n=33):   # the height of the horse's back plus h, for each distance sideways from 0 to 24 cm
    T = [place(0, i / 400 * .6, h)[0] for i in range(401)]; out = []
    for i in range(n):
        y = i / (n - 1) * .24; j = next(j for j in range(400) if T[j + 1].y >= y); f = (y - T[j].y) / (T[j + 1].y - T[j].y); out.append(T[j].z + (T[j + 1].z - T[j].z) * f - DROP)
    return out


def smooth(v, a, b): t = min(max((v - a) / (b - a), 0), 1); return t * t * (3 - 2 * t)


# The embroidery on the seat: two curling vines each side, with leaves. A leaf is (x, y, angle, length, bend, width).
def vines():
    paths, leaves = [], []
    for (cx, cy), R, s, a0, turn in (((-.120, .050), .034, 1, -1.05, 1.35), ((.012, .046), .029, -1, -2.05, 1.30)):
        th = [a0 + s * i / 119 * turn * math.tau for i in range(120)]; P = [(cx + math.cos(a) * R * (1 - .74 * i / 119), cy + math.sin(a) * R * (1 - .74 * i / 119)) for i, a in enumerate(th)]; st = (-.058, .0025); j = P[0]; l = math.dist(P[0], P[1]); d = [(q - p) / l for p, q in zip(P[0], P[1])]; H = math.dist(j, st); c1 = (st[0] + math.copysign(H * .4, j[0] - st[0]), st[1]); c2 = (j[0] - d[0] * H * .4, j[1] - d[1] * H * .4)
        paths.append([tuple((1 - u) ** 3 * a + 3 * (1 - u) ** 2 * u * b + 3 * (1 - u) * u * u * c + u ** 3 * e for a, b, c, e in zip(st, c1, c2, j)) for u in (i / 40 for i in range(40))] + P)
        for q, k in zip((.04, .17, .30, .43, .56, .70), (1.25, 1.2, 1.1, 1., .85, .7)): g = int(q * 119); leaves.append((*P[g], th[g] + s * math.pi / 2 - s * .85, (.031 if q < .6 else .022) * k, s * 1.25, .0062 * k))
        leaves.append((*P[119], th[119] + s * math.pi / 2, .026, s * 2.6, .0060))
    return paths, leaves


def settings(I, S):
    p = I.new_panel('Size'); S(p, 'Seat length', 'Float', .445, .36, .54, 'DISTANCE', 'From the front of the seat to the back'); S(p, 'Seat back', 'Float', .105, .04, .18, 'DISTANCE', 'How far the back of the seat stands above the lowest point'); S(p, 'Thigh rolls', 'Float', 1., 0, 1.4, tip='How far the padded rolls stand out in front of the thighs'); S(p, 'Horn height', 'Float', .083, .05, .12, 'DISTANCE'); S(p, 'Skirt depth', 'Float', .32, .26, .42, 'DISTANCE', 'From the spine to the bottom of the skirt'); S(p, 'Fender length', 'Float', .50, .35, .65, 'DISTANCE', 'The part under the leg'); S(p, 'Leather thickness', 'Float', .0045, .002, .008, 'DISTANCE'); S(p, 'Frill', 'Float', 1., 0, 1.6, tip='How far its points stand out. 0 is a plain edge'); S(p, 'Frill points', 'Int', 20, 6, 50)
    p = I.new_panel('Sewing'); S(p, 'Stitch', 'Float', .0062, .003, .03, 'DISTANCE', 'From one stitch to the next'); S(p, 'Embroidery', 'Bool', True, tip='Vines and leaves on the seat')
    p = I.new_panel('Wear'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different saddle for each number'); S(p, 'Creases', 'Float', .5, 0, 1, 'FACTOR', 'Leather that no longer lies flat'); S(p, 'Edge wear', 'Float', .6, 0, 1, 'FACTOR'); S(p, 'Dirt', 'Float', .4, 0, 1, 'FACTOR')
    p = I.new_panel('Materials'); [S(p, n, 'Material', tip=t) for n, t in (('Tooled leather', 'Flaps, skirts and the back of the seat'), ('Smooth leather', 'Fenders, thigh rolls and horn'), ('Black leather', 'The frill'), ('Suede', 'The seat'), ('Fleece', 'The lining against the blanket'), ('Stitching', ''), ('Embroidery thread', 'The leaves'), ('Vine thread', 'The vines and the border'))]


def part(name):   # one part of the saddle, as its own node group
    g, I, S = group(f'Western saddle, {name.lower()}'); g.is_modifier = False; settings(I, S); S(None, 'Level', 'Int', 0, 0, 2, tip='0 is Hero, 1 is Standard and 2 is Background')
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx, cl, ease, pick, noise, curve, xyz, sep = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.cl, q.ease, q.pick, q.noise, q.curve, q.xyz, q.sep; sin, cos = (lambda v: m('SINE', v)), (lambda v: m('COSINE', v)); lvl = gi['Level']; close = q.lt(lvl, 1.5); hero = q.lt(lvl, .5); T, mess = gi['Leather thickness'], gi['Creases']; cell = pick(lvl, .0028, .0100, .045); here = sep(q.here())
    long = lambda x: q.sw(q.lt(x, .08), x, add(.08, mul(sub(x, .08), div(gi['Seat length'], .445)))); flat0 = lambda: mul(here[0], 0.)
    def steps(size, least=6.): return add(1., mx(m('ROUND', div(size, cell)), least))
    def lay(x, a, h, sd):   # onto the horse's back
        r = L1 / P1; f1 = div(mn(a, L1), r); st = cl(sub(a, L1), 0., START - L1); s = cl(sub(a, START), 0., FAR); g_ = add(P1, mul(BEND, s)); s3 = mx(sub(a, START + FAR), 0.); f = q.sw(q.lt(a, L1), g_, f1)
        y = add(mul(r, sin(f1)), mul(st, math.cos(P1)), div(sub(sin(g_), math.sin(P1)), BEND), mul(s3, math.cos(P2))); z = add(mul(-r, sub(1., cos(f1))), mul(st, -math.sin(P1)), div(sub(cos(g_), math.cos(P1)), BEND), mul(s3, -math.sin(P2))); return xyz(x, mul(sd, add(y, mul(h, sin(f)))), add(z, mul(h, cos(f)), DROP))
    def grid(nu, nv):
        n = q.N('GeometryNodeMeshGrid'); n.inputs[0].default_value = n.inputs[1].default_value = 1.; n.inputs[2].default_value, n.inputs[3].default_value = nu, nv; geo, C = q.keep(n.outputs[0], dict(u=add(here[0], .5), v=add(here[1], .5))); return geo, C['u'], C['v']
    def dress(geo, mat, U, V, **k):
        geo = q.store(geo, 'UVMap', xyz(U, V, 0.), 'FLOAT2', 'CORNER')
        for name, v in dict(dict(cavity=0., wear=0., edge=0., grime=0., tone=0., plain=0.), **k).items(): geo = q.store(geo, name, v if not isinstance(v, float) else add(flat0(), v))
        return q.paint(geo, mat) if isinstance(mat, str) else mat(geo)
    dirt = lambda p, o, much=.6: mul(gi['Dirt'], cl(add(.18, mul(ease(noise(p, 6., 5., o), -.4, .7), much))))
    # ---- sewing
    def stitch():   # one stitch, 1 long, 1 wide and 1 high
        c = q.N('GeometryNodeMeshCube'); c.inputs[0].default_value = (1., 1., 1.); q.L(pick(lvl, 5., 2., 2.), c.inputs[1]); q.L(pick(lvl, 4., 2., 2.), c.inputs[2]); q.L(pick(lvl, 3., 2., 2.), c.inputs[3]); rx = sub(1., mul(here[0], here[0], 3.)); return q.move(c.outputs[0], xyz(here[0], mul(here[1], add(.4, mul(rx, .6))), mul(here[2], add(.5, mul(rx, .5)), m('SQRT', mx(sub(1., mul(here[1], here[1], 2.6)), .1)))))
    one = stitch()
    def put(points, along, out, size, mat, when=None):
        r = q.N('FunctionNodeAlignRotationToVector', axis='X'); q.L(along, r.inputs['Vector']); r2 = q.N('FunctionNodeAlignRotationToVector', axis='Z', pivot_axis='X'); q.L(r.outputs[0], r2.inputs['Rotation']); q.L(out, r2.inputs['Vector']); i = q.N('GeometryNodeInstanceOnPoints'); q.L(points, i.inputs['Points']); q.L(one, i.inputs['Instance']); q.L(r2.outputs[0], i.inputs['Rotation']); q.L(size, i.inputs['Scale']); r = q.N('GeometryNodeRealizeInstances'); q.L(i.outputs[0], r.inputs[0])
        n = q.N('GeometryNodeSetMaterial'); q.L(q.store(q.store(r.outputs[0], 'UVMap', xyz(here[0], add(here[1], here[2]), 0.), 'FLOAT2', 'CORNER'), 'grime', mul(gi['Dirt'], .5)), n.inputs['Geometry']); q.L(gi[mat], n.inputs['Material']); return swap(q, close if when is None else mul(close, when), None, n.outputs[0])
    def row(top, uv, path, side=1., count=240, closed=False, lift=.0004, wide=.0017):   # a row of stitches along a line on a surface. path gives the place on its map
        if closed: c = q.N('GeometryNodeCurvePrimitiveCircle'); c.inputs['Resolution'].default_value = count
        else: l = q.N('GeometryNodeCurvePrimitiveLine'); c = q.N('GeometryNodeResampleCurve'); c.inputs['Count'].default_value = count; q.L(l.outputs[0], c.inputs[0])
        t = q.N('GeometryNodeSplineParameter').outputs['Factor']; at = path(t); geo, C = q.hold(c.outputs[0], P=q.on_surface(top, uv, q.here(), at), N=q.vm('SCALE', q.on_surface(top, uv, q.normal(), at), scale=side)); line = q.move(geo, q.vm('ADD', C['P'], q.vm('SCALE', C['N'], scale=lift)))
        cp = q.N('GeometryNodeCurveToPoints', mode='LENGTH'); q.L(line, cp.inputs[0]); q.L(gi['Stitch'], cp.inputs['Length']); return put(cp.outputs[0], cp.outputs['Tangent'], C['N'], xyz(mul(gi['Stitch'], .74), wide, .0022), 'Stitching')
    # ---- sheets of leather
    def outline(kind, u, v): L_, R_ = (spline(e, 33) for e in kind); return [add(mul(curve(v, [p[i] for p in L_]), sub(1., u)), mul(curve(v, [p[i] for p in R_]), u)) for i in (0, 1)]
    def sheet(kind, sd, high, mat, lx, ly, n, rows, uo, thick=None, bow=0., deep=None, over=None, layers=(4., 3., 2.), plain=.017, sides='RL'):
        """One sheet. high gives the height of its underside. n is how square the corners are. over is something it is draped on."""
        nu, nv = 60, 90; th = T if thick is None else thick; geo, u, v = grid(nu, nv); x, a = outline(kind, u, v); a = add(a, mul(bow, sub(1., q.pw(q.ab(sub(mul(u, 2.), 1.)), 2.)), v, v, v)); a = deep(a) if deep else a; geo = q.move(geo, lay(long(x), a, high(x, a), sd))
        if over is not None:   # rests on the seat where the seat is higher
            r = q.N('GeometryNodeRaycast'); p = sep(q.here()); q.L(over, r.inputs['Target Geometry']); q.L(xyz(p[0], p[1], 1.), r.inputs['Source Position']); r.inputs['Ray Direction'].default_value = (0., 0., -1.); r.inputs['Ray Length'].default_value = 2.; up = mul(r.outputs['Is Hit'], mx(sub(add(sep(r.outputs['Hit Position'])[2], .0022), p[2]), 0.)); b = q.N('GeometryNodeBlurAttribute'); q.L(up, b.inputs['Value']); b.inputs['Iterations'].default_value = 26; b2 = q.N('GeometryNodeBlurAttribute'); q.L(mx(up, mul(b.outputs[0], 1.05)), b2.inputs['Value']); b2.inputs['Iterations'].default_value = 7; geo = q.move(geo, xyz(p[0], p[1], add(p[2], b2.outputs[0], .0008)))
        i = q.index(); at = q.N('GeometryNodeFieldAtIndex', data_type='FLOAT_VECTOR'); q.L(q.here(), at.inputs['Value']); q.L(sub(i, 1.), at.inputs['Index']); ac = q.N('GeometryNodeAccumulateField'); q.L(mul(q.gt(m('MODULO', i, float(nv)), .5), q.vm('DISTANCE', q.here(), at.outputs[0])), ac.inputs['Value']); q.L(m('FLOOR', div(i, float(nv))), ac.inputs['Group ID']); geo, C = q.hold(geo, P=xyz(u, v, 0.), F=xyz(x, ac.outputs['Leading'], a)); uv, flat = C['P'], C['F']
        c = q.N('GeometryNodeMeshCube'); c.inputs[0].default_value = (1., 1., 1.); q.L(steps(lx), c.inputs[1]); q.L(steps(ly), c.inputs[2]); q.L(pick(lvl, *layers), c.inputs[3]); X, Y, t = mul(here[0], 2.), mul(here[1], 2.), add(here[2], .5); big = mx(q.ab(X), q.ab(Y)); f = div(big, q.pw(add(q.pw(q.ab(X), n), q.pw(q.ab(Y), n), 1e-9), 1. / n)); X, Y = mul(X, f), mul(Y, f); rim = q.gt(big, .9999); inn = mul(rim, th, .5, sub(1., m('SQRT', mx(sub(1., mul(here[2], here[2], 3.96)), 0.))))
        U = add(.5, mul(X, .4999, sub(1., div(inn, lx / 2)))); W = add(.5, mul(Y, .4999, sub(1., div(inn, ly / 2)))); ex, ey = mul(X, X), mul(Y, Y); e = mul(sub(1., big), div(add(mul(ex, lx / 2), mul(ey, ly / 2)), add(ex, ey, 1e-6))); slab, K = q.keep(c.outputs[0], dict(e=e, t=t)); slab, C = q.hold(slab, P=q.on_surface(geo, uv, q.here(), xyz(U, W, 0.)), N=q.vm('SCALE', q.on_surface(geo, uv, q.normal(), xyz(U, W, 0.)), scale=sd), F=q.on_surface(geo, uv, flat, xyz(U, W, 0.)))
        e, t = K['e'], K['t']; fx, fv, fa = sep(C['F']); p = (fx, fa, uo + sd); wob = mul(mess, noise(p, 26., 2., 61.), .0005, close); press = mul(add(*[q.gauss(div(sub(e, r), .0012)) for r in rows]), .0005, hero) if rows else 0.; slab = q.move(slab, q.vm('ADD', C['P'], q.vm('SCALE', C['N'], scale=add(mul(t, th), wob, mul(press, -1., t) if rows else 0.)))); slab = q.flip(slab) if sd < 0 else slab
        rub = cl(add(mul(sub(1., ease(e, .002, .020)), .55), mul(ease(noise(p, 7., 3., 5.), .15, .9), .45))); slab = dress(slab, mat, add(fx, uo), add(fv, mul(sd, .31), uo * 1.7), edge=sub(1., ease(e, .0003, .0045)), wear=mul(gi['Edge wear'], rub), grime=dirt(p, 17.), tone=q.rnd(31 + int(uo)), plain=sub(1., ease(e, plain - .001, plain + .001)), cavity=mul(press, 900.) if rows else 0.)
        N_ = 1. / n
        def edge(r):
            def path(s): c_, s_ = cos(mul(s, math.tau)), sin(mul(s, math.tau)); f = q.pw(add(q.pw(q.ab(c_), n), q.pw(q.ab(s_), n)), -N_); return xyz(add(.5, mul(c_, f, .5 - r / lx)), add(.5, mul(s_, f, .5 - r / ly)), 0.)
            return row(geo, uv, path, sd, 400, True, add(T, .0004))
        return join(q, slab, *[edge(r) for r in rows])
    pair = lambda f: join(q, f(1.), f(-1.))
    # ---- the seat: a padded bowl of suede, with a rolled edge, that goes on down outside to the skirts
    LOW = resting(.036)
    def seat_at(s, turn):   # s: 0 the middle, 27 the edge, 31 round the roll, 38 the bottom outside, 44 the middle underneath. turn: 0 the front, 0.5 the back
        c, w = mul(cos(mul(turn, math.tau)), -1.), sin(mul(turn, math.tau)); back = q.gt(c, 0.); sg = lambda v: m('SIGN', v); k = ease(c, -.42, .72); r = cl(div(s, 27.)); tall = div(gi['Seat back'], .105)
        X = lambda r: add(-.055, mul(sg(c), -1., q.sw(back, .240, .205), q.pw(q.ab(c), q.sw(back, .55, .92)), r)); Y = lambda r: mul(.182, sg(w), q.pw(q.ab(w), .85), r); crown = lambda y: sub(.034, mul(.100, q.pw(div(q.ab(y), .17), 2.3)))
        def up(x, y, r): return add(crown(y), mul(sub(sub(.136, mul(.036, q.pw(div(q.ab(y), .165), 4.5))), crown(y)), tall, k, q.pw(r, 2.7)), mul(.007, k, q.gauss(div(sub(r, .84), .12))), mul(.062, ease(x, -.06, .20), sub(1., mul(.55, ease(q.ab(y), .03, .15)))))
        x, y = X(r), Y(r); z = add(up(x, y, r), mul(.0045, q.pw(sub(1., ease(m('SQRT', add(q.pw(div(q.ab(add(x, .055)), .170), 2.), q.pw(div(q.ab(y), .128), 2.))), .86, 1.)), .6)))
        ox, oy = mul(-1., q.sw(back, c, q.pw(c, 1.25))), mul(w, .85); ol = m('SQRT', add(mul(ox, ox), mul(oy, oy), 1e-9)); ox, oy = div(ox, ol), div(oy, ol); b = cl(div(sub(s, 27.), 4.)); o_, z_ = curve(b, (0., .013, .027, .039, .047)), curve(b, (0., .007, .007, 0., -.012)); grow = add(.25, mul(.75, k)); x1 = add(x, mul(ox, o_, grow)); y1 = add(y, mul(oy, .62, o_, grow)); z1 = add(z, mul(z_, add(.3, mul(.7, k))))
        t = cl(div(sub(s, 31.), 7.)); t17 = q.pw(t, 1.7); x2 = add(x1, mul(ox, .050, t17, k)); y2 = add(y1, mul(oy, -.030, t17, k)); low = curve(div(q.ab(add(y1, mul(oy, -.030, k))), .24), LOW); z2 = add(mul(z1, sub(1., t)), mul(mn(low, sub(z1, .004)), t), mul(-.020, sin(mul(t, math.pi)), k))
        d = cl(div(sub(s, 38.), 6.)); w_ = ease(d, 0., .25); x3 = add(-.055, mul(add(x2, .055), sub(1., d))); y3 = mul(y2, sub(1., d)); z3 = q.sw(w_, z2, mn(sub(curve(div(q.ab(y3), .24), LOW), .004), sub(crown(y3), .006))); return xyz(long(x3), y3, add(z3, DROP))
    def ball(seg, rings):
        n = q.N('GeometryNodeMeshUVSphere'); q.put(seg, n.inputs[0]); q.put(rings, n.inputs[1]); n.inputs[2].default_value = 1.; tn = m('FRACT', add(div(m('ARCTAN2', here[1], here[0]), math.tau), 1.)); return q.keep(n.outputs[0], dict(d=div(m('ARCCOSINE', cl(here[2], -1., 1.)), math.pi), turn=tn))
    def guide_(): geo, C = ball(128, 88); return q.move(geo, seat_at(mul(C['d'], 44.), C['turn']))   # a plain copy to rest things on
    if name == 'Seat':
        # the suede, the roll and the back
        guide = guide_()
        geo, C = ball(pick(lvl, 420., 112., 28.), pick(lvl, 264., 44., 22.)); s = mul(C['d'], 44.); round_ = C['turn']; bare = q.move(geo, seat_at(s, round_)); p = sep(q.here()); flat = (p[0], p[1], 0.); suede = q.lt(s, 23.8); wob = mul(mess, close, suede, add(mul(noise(flat, 17., 3., 71.), .0011), mul(noise(flat, 60., 2., 73.), .0003))); stitched = add(q.gauss(div(sub(s, 25.9), .16)), q.gauss(div(sub(s, 24.75), .16)), q.gauss(div(sub(s, 24.), .10))); shaped = q.move(bare, q.vm('ADD', q.here(), q.vm('SCALE', q.normal(), scale=sub(wob, mul(hero, stitched, .0008)))))
        mid = lambda v: q.on_face(v); face_s = mid(s); smid = add(p[0], .055)
        peri = [0.]; pts = []
        for i in range(129): a_ = math.tau * i / 128; c_, w_ = -math.cos(a_), math.sin(a_); pts.append((-.055 - (.240 if c_ > 0 else .205) * math.copysign(abs(c_) ** (.55 if c_ > 0 else .92), c_), .19 * math.copysign(abs(w_) ** .85, w_)))
        for a_, b_ in zip(pts, pts[1:]): peri.append(peri[-1] + math.dist(a_, b_))
        # the map of the back runs round it and down it, so the carving isn't stretched
        outside = q.gt(face_s, 30.); drop = curve(div(sub(s, 30.), 8.), [0., .024, .038, .053, .068, .083, .098, .113, .126]); UV_ = [q.sw(outside, p[0], curve(round_, peri[::4])), q.sw(outside, p[1], drop)]
        def seat_paint(geo): return q.paint(q.paint(q.paint(geo, 'Tooled leather'), 'Smooth leather', q.gt(face_s, 38.)), 'Suede', q.lt(face_s, 24.))
        sit = mul(q.gauss(div(add(p[0], .07), .085)), q.gauss(div(p[1], .075))); seat = dress(shaped, seat_paint, *UV_, edge=mul(q.gauss(div(sub(s, 24.), .12)), .8), wear=mul(gi['Edge wear'], cl(add(mul(sit, .95), mul(ease(q.ab(p[1]), .11, .17), .45, q.gt(p[0], -.12)), mul(q.gauss(div(sub(s, 28.), 1.6)), .5)))), grime=dirt(flat, 21., .5), tone=q.rnd(33), plain=sub(1., ease(s, 30.6, 30.75)), cavity=cl(mul(hero, stitched, .55)))
        top, u, v = grid(60, 361); ring = lambda v: m('FRACT', add(v, 0.)); top = q.move(top, seat_at(add(20., mul(u, 11.)), v)); top, C = q.hold(top, P=xyz(u, v, 0.)); ringed = [row(top, C['P'], lambda t, k=k: xyz((k - 20) / 11, add(.13, mul(t, .74)), 0.), 1., 300) for k in (25.9, 24.75)]
        seat = join(q, seat, *ringed)
        # ---- embroidery: every stitch goes from one place on the seat to another
        cloth, u, v = grid(150, 110); X_, Y_ = add(-.055, mul(sub(u, .5), .36)), mul(sub(v, .5), .25); r = q.N('GeometryNodeRaycast'); q.L(guide, r.inputs['Target Geometry']); q.L(xyz(long(X_), Y_, 1.), r.inputs['Source Position']); r.inputs['Ray Direction'].default_value = (0., 0., -1.); r.inputs['Ray Length'].default_value = 2.; cloth, C = q.hold(q.move(cloth, r.outputs['Hit Position']), P=xyz(u, v, 0.)); cuv = C['P']
        def tack(count, A, B, wide, mat, high=.0015):
            ln = q.N('GeometryNodeMeshLine'); q.put(count, ln.inputs['Count']); at = lambda P: xyz(add(.5, div(add(P[0], .055), .36)), add(.5, div(P[1], .25)), 0.); a0, b0 = at(A), at(B); geo, C = q.hold(ln.outputs[0], A=q.on_surface(cloth, cuv, q.here(), a0), B=q.on_surface(cloth, cuv, q.here(), b0), N=q.on_surface(cloth, cuv, q.normal(), a0)); way = q.vm('SUBTRACT', C['B'], C['A']); mid_ = q.vm('ADD', q.vm('SCALE', q.vm('ADD', C['A'], C['B']), scale=.5), q.vm('SCALE', C['N'], scale=.0005)); return put(q.move(geo, mid_), way, C['N'], xyz(q.vm('LENGTH', way), wide, high), mat, gi['Embroidery'])
        paths, leaves = vines(); i = q.index(); bits = []
        for P in paths:   # each vine is two threads side by side, on both sides of the seat
            n = pick(lvl, 110., 46., 1.); tot = mul(n, 4.); lane = m('FLOOR', div(i, n)); k = m('MODULO', i, n); sd = sub(mul(m('MODULO', lane, 2.), 2.), 1.); off = mul(sub(mul(q.gt(lane, 1.5), 2.), 1.), .0009); N33 = 65; Q = [P[round(j / (N33 - 1) * (len(P) - 1))] for j in range(N33)]; fx_, fy_ = [[p[z] for p in Q] for z in (0, 1)]
            nx, ny = [], []
            for j in range(N33): a_, b_ = Q[max(j - 1, 0)], Q[min(j + 1, N33 - 1)]; l = math.dist(a_, b_); nx.append(-(b_[1] - a_[1]) / l); ny.append((b_[0] - a_[0]) / l)
            def at(t): return add(curve(t, fx_), mul(curve(t, nx), off)), mul(sd, add(curve(t, fy_), mul(curve(t, ny), off)))
            bits.append(tack(tot, at(div(k, n)), at(div(add(k, .97), n)), pick(lvl, .0017, .0022, .002), 'Vine thread'))
        for n, rx_, ry_ in ((250., .146, .103), (240., .140, .097)):
            n = mul(n, pick(lvl, 1., .4, .01)); ov = lambda t: (add(-.055, mul(-rx_, cos(t), q.sw(q.lt(cos(t), 0.), 1., .80))), mul(ry_, sin(t))); bits.append(tack(n, ov(mul(div(i, n), math.tau)), ov(mul(div(add(i, .95), n), math.tau)), pick(lvl, .0018, .0026, .002), 'Vine thread'))
        leaves = [(x, y, a, l, b, w, s) for x, y, a, l, b, w in leaves for s in (1, -1)] + [(-.066, 0., math.pi, .075, 0., .0105, 1), (-.050, 0., 0., .060, 0., .0090, 1)]; NL, NS = len(leaves), 60
        val = lambda n, k: pick(n, *[float(f[k]) for f in leaves]); wide_at = lambda n, t: mul(val(n, 5), q.pw(sin(mul(math.pi, q.pw(t, .75))), .75), sub(1., mul(.16, q.pw(sub(1., q.ab(sin(mul(math.pi * 3, t)))), 2.)))); angle = lambda n, t: add(val(n, 2), mul(val(n, 4), q.pw(t, 1.5)))
        ln = q.N('GeometryNodeMeshLine'); ln.inputs['Count'].default_value = NL * NS; n, t = m('FLOOR', div(i, float(NS))), div(m('MODULO', i, float(NS)), NS - 1.); ac = [q.N('GeometryNodeAccumulateField') for _ in (0, 1)]; [(q.L(mul(f(angle(n, t)), val(n, 3), 1. / (NS - 1)), z.inputs['Value']), q.L(n, z.inputs['Group ID'])) for z, f in zip(ac, (cos, sin))]; spines = q.move(ln.outputs[0], xyz(add(val(n, 0), ac[0].outputs['Leading']), add(val(n, 1), ac[1].outputs['Leading']), 0.))
        def leaf_at(n, t, across):   # across: -1 to 1, from one edge of the leaf to the other
            f = mul(cl(t), NS - 1.); lo = m('FLOOR', mn(f, NS - 1.001)); got = []
            for z in (0., 1.): a = q.N('GeometryNodeSampleIndex', data_type='FLOAT_VECTOR'); q.L(spines, a.inputs['Geometry']); q.L(q.here(), a.inputs['Value']); q.L(add(mul(n, float(NS)), lo, z), a.inputs['Index']); got.append(sep(a.outputs[0]))
            fr = sub(f, lo); w = mul(wide_at(n, cl(t)), across); an = angle(n, cl(t)); x = add(q.sw(fr, got[0][0], got[1][0]), mul(sin(an), w, -1.)); y = add(q.sw(fr, got[0][1], got[1][1]), mul(cos(an), w)); return x, mul(val(n, 6), y)
        per = pick(lvl, 46., 16., 1.); n = m('FLOOR', div(i, mul(per, 2.))); k = m('MODULO', i, per); sd = sub(mul(m('MODULO', m('FLOOR', div(i, per)), 2.), 2.), 1.); bits.append(tack(mul(per, 2. * NL), leaf_at(n, div(k, per), sd), leaf_at(n, div(add(k, .95), per), sd), pick(lvl, .0015, .0022, .002), 'Vine thread'))
        per = pick(lvl, 26., 9., 1.); n = m('FLOOR', div(i, mul(per, 2.))); k = m('MODULO', i, per); sd = sub(mul(m('MODULO', m('FLOOR', div(i, per)), 2.), 2.), 1.); t = add(.03, mul(div(k, per), .87)); bits.append(tack(mul(per, 2. * NL), leaf_at(n, t, 0.), leaf_at(n, add(t, .075), mul(sd, .9)), mul(div(val(n, 3), per), 1.0), 'Embroidery thread', .0018))
        seat = join(q, seat, *bits); made = seat
    if name == 'Thigh rolls':
        # ---- the front: padded thigh rolls that narrow forwards to a smooth arch
        RB, FA = spline(both(ROLL), 161)[80:], spline(both(ARCH), 161)[80:]; pick_ = lambda P, k: [p[k] for p in P[::2]]; KN = [0.] * 5 + [.25, .5, .75] + [1.] * 6; GROW = [.60, .76, .875, .96, 1., 1., 1., 1., 1., .975, .92, .82, .76, .74]; OFF = [.044, .013, 0., .010, .034] + [.034 - .048 * t for t in (.25, .5, .75)] + [-.014, -.003, 0., -.004, -.03, -.10]; loop = lambda V: [p[0] for p in spline([(v,) for v in V + V[:1]], 85)]
        BLEND = [min(max(v, 0), 1) for v in loop(KN)]
        def front_at(w, along):   # w: 0 to 1 round the padding, from inside the rolls, over the outside, to the front. along: -1 to 1 from side to side
            i_ = q.ab(along); cw = q.gauss(div(sub(i_, .53), .17)); t = curve(w, BLEND); rb = [curve(i_, pick_(RB, k)) for k in (0, 1)]; fa = [curve(i_, pick_(FA, k)) for k in (0, 1)]; ry, rz = rb[0], sub(rb[1], MIDDLE); shape = add(1., mul(sub(gi['Thigh rolls'], 1.), .14, cw)); ry, rz = mul(ry, shape), mul(rz, shape); py, pz = q.sw(t, ry, fa[0]), q.sw(t, rz, sub(fa[1], MIDDLE)); on = mul(q.gt(w, .3), q.lt(w, .6)); big = add(curve(w, loop(GROW)), mul(on, .085, cw, sin(mul(math.pi, q.pw(t, .8)))))
            xr = add(.118, mul(-.040, cw), mul(.012, ease(i_, .7, 1.))); xf = sub(.246, mul(.012, ease(i_, .3, 1.))); return xyz(add(q.sw(t, xr, xf), curve(w, loop(OFF))), mul(m('SIGN', along), py, big), add(mx(add(mul(pz, big), MIDDLE), curve(div(mul(q.ab(py), big), .24), resting(.0265))), DROP))
        R14 = lambda ctrl: ctrl / 14
        def seam_and_pad(w, along, geo, sign): i_ = q.ab(along); seam = mul(q.gauss(div(sub(i_, .235), .011)), ease(w, .2, .26), sub(1., ease(w, .62, .70))); plump = mul(q.gauss(div(sub(i_, .50), .17)), q.gauss(div(sub(w, R14(5.78)), .187))); return q.move(geo, q.vm('ADD', q.here(), q.vm('SCALE', q.normal(), scale=mul(sign, sub(mul(.007, plump), mul(.0042, seam)))))), seam
        n = q.N('GeometryNodeMeshCylinder'); n.inputs['Radius'].default_value = 1.; n.inputs['Depth'].default_value = 1.; q.L(pick(lvl, 230., 56., 18.), n.inputs['Vertices']); q.L(pick(lvl, 300., 80., 22.), n.inputs['Side Segments']); geo, C = q.keep(n.outputs[0], dict(w=m('FRACT', add(div(m('ARCTAN2', here[1], here[0]), math.tau), 1.)), al=mul(here[2], 2.))); w, al = C['w'], C['al']; geo = q.move(geo, front_at(w, al)); geo, seam = seam_and_pad(w, al, geo, 1.); p = sep(q.here()); f3 = (p[0], p[1], p[2]); cw = q.gauss(div(sub(q.ab(al), .53), .17)); crease = mul(mess, close, noise((mul(w, 3.), mul(al, 1.2), 0.), (9., 30., 1.), 3., 81.), .0006, cw); geo = q.move(geo, q.vm('ADD', q.here(), q.vm('SCALE', q.normal(), scale=crease)))
        d2 = [0.]; [d2.append(d2[-1] + math.dist(a_, b_)) for a_, b_ in zip(RB, RB[1:])]; front = dress(geo, 'Smooth leather', mul(m('SIGN', al), curve(q.ab(al), d2[::2])), mul(w, .46), wear=mul(gi['Edge wear'], cl(add(.15, mul(.75, cw, q.gauss(div(sub(w, R14(3.9)), .07)))))), grime=dirt(f3, 23., .5), cavity=mul(seam, .5), tone=q.rnd(35))
        top, u, v = grid(100, 241); w, al = mul(u, 11 / 14), sub(mul(v, 2.), 1.); top = q.move(top, front_at(w, al)); top, _ = seam_and_pad(w, al, top, FRONT_OUT); top, C = q.hold(top, P=xyz(u, v, 0.)); W14 = lambda c: c / 11
        lines = [row(top, C['P'], lambda t: xyz(W14(4.33), add(.0875, mul(t, .825)), 0.), FRONT_OUT, 300)] + [row(top, C['P'], lambda t, s=s: xyz(add(W14(4.55), mul(t, W14(4.9))), .5 + s * .1312, 0.), FRONT_OUT, 90) for s in (1, -1)]; front = join(q, front, *lines); made = front
    if name == 'Frill':
        # ---- the frill: a doubled black strip on the front of the arch, sewn twice, which puckers it into points
        F, LEN = frill_path(); R1, R2 = -.019, -.007
        def frill_at(u, v):
            G = [curve(v, [f[k] for f in F]) for k in range(5)]; ph = mul(v, gi['Frill points']); fr = m('FRACT', ph); peak = sub(1., q.ab(sub(mul(fr, 2.), 1.))); wave = cos(mul(ph, math.tau)); b_ = add(-.027, mul(.027, mn(div(u, .55), 1.))); tip = mul(div(mx(sub(u, .55), 0.), .45), add(.009, mul(.015, gi['Frill'], q.pw(peak, .85)))); free = ease(u, .52, 1.); g1, g2 = q.gauss(div(sub(b_, R1), .0022)), q.gauss(div(sub(b_, R2), .0022)); puff = mul(.0030, sub(1., mul(q.lt(u, .55), hero, add(g1, g2)))); w_ = add(b_, tip)
            return xyz(add(G[2], .0045, puff, mul(-.0062, gi['Frill'], wave, q.pw(free, 1.1)), mul(-.0012, wave, q.gauss(div(sub(b_, R2), .004))), mul(.005, free)), add(G[0], mul(G[3], w_)), add(G[1], mul(G[4], w_), DROP))
        top, u, v = grid(40, 700); top = q.move(top, frill_at(u, v)); top, C = q.hold(top, P=xyz(u, v, 0.)); fuv = C['P']
        c = q.N('GeometryNodeMeshCube'); c.inputs[0].default_value = (1., 1., 1.); q.L(pick(lvl, 40., 12., 4.), c.inputs[1]); q.L(add(1., mul(gi['Frill points'], pick(lvl, 26., 8., 2.))), c.inputs[2]); q.L(pick(lvl, 4., 3., 2.), c.inputs[3]); u, v, t = add(.5, mul(here[0], .9998)), add(.5, mul(here[1], .9998)), here[2]; rim = q.gt(u, .9995); u = sub(u, mul(rim, .04, sub(1., m('SQRT', mx(sub(1., mul(t, t, 3.96)), 0.))))); slab, K = q.keep(c.outputs[0], dict(u=u, v=v, t=t)); at = xyz(u, v, 0.); slab, C = q.hold(slab, P=q.on_surface(top, fuv, q.here(), at), N=q.on_surface(top, fuv, q.normal(), at)); slab = q.move(slab, q.vm('ADD', C['P'], q.vm('SCALE', C['N'], scale=mul(K['t'], .0042, FRILL_OUT)))); slab = slab if FRILL_OUT > 0 else q.flip(slab)
        frill = dress(slab, 'Black leather', mul(K['v'], LEN), mul(K['u'], .05), edge=ease(K['u'], .94, 1.), wear=mul(gi['Edge wear'], .8, ease(K['u'], .55, 1.)), grime=dirt((mul(K['v'], LEN), K['u'], 0.), 25., .4), tone=q.rnd(36)); frill = join(q, frill, *[row(top, fuv, lambda t, r=r: xyz((r + .027) / .027 * .55, add(.004, mul(t, .992)), 0.), FRILL_OUT, 700, lift=.0046) for r in (R1, R2)]); made = frill
    if name == 'Horn':
        # ---- the horn: a neck wrapped in leather, and a flat cap sewn round its edge
        A = Vector((.16, 0, 1)).normalized(); base = Vector((.178, 0, .128 + DROP)); XA = Vector((0, 1, 0)).cross(A); HH = gi['Horn height']
        def spin(x, y, along, axis=A, side=XA, start=None): o = base if start is None else start; return q.vm('ADD', o if not isinstance(o, Vector) else tuple(o), q.vm('ADD', q.vm('ADD', q.vm('SCALE', tuple(side), scale=x), q.vm('SCALE', (0., 1., 0.), scale=y)), q.vm('SCALE', tuple(axis), scale=along)))
        n = q.N('GeometryNodeMeshCylinder'); n.inputs['Radius'].default_value = 1.; n.inputs['Depth'].default_value = 1.; q.L(pick(lvl, 96., 28., 10.), n.inputs['Vertices']); q.L(pick(lvl, 40., 12., 4.), n.inputs['Side Segments']); geo, C = q.keep(n.outputs[0], dict(x=here[0], y=here[1], h=add(here[2], .5))); h = mul(C['h'], HH); flare = mul(.003, ease(C['h'], .80, 1.)); nx = mul(C['x'], add(.038, mul(-.018, ease(h, 0., .05)), flare)); CA = Vector((-.34, 0, 1)).normalized(); under = add(HH, -.004, mul(nx, -XA.dot(CA) / A.dot(CA))); neck = q.move(geo, spin(nx, mul(C['y'], add(.036, mul(-.017, ease(h, 0., .05)), flare)), q.sw(ease(C['h'], .6, 1.), h, under))); neck = dress(neck, 'Smooth leather', mul(m('ARCTAN2', C['y'], C['x']), .025), add(h, 2.), wear=mul(gi['Edge wear'], .4), grime=mul(gi['Dirt'], .6), tone=q.rnd(37))
        ci = q.N('GeometryNodeCurvePrimitiveCircle'); q.L(pick(lvl, 96., 28., 10.), ci.inputs['Resolution']); pr = q.N('GeometryNodeCurvePrimitiveCircle'); q.L(pick(lvl, 14., 6., 4.), pr.inputs['Resolution']); f = q.N('GeometryNodeSplineParameter').outputs['Factor']; c1, C1 = q.keep(ci.outputs[0], dict(f=mul(f, math.tau))); c2, C2 = q.keep(pr.outputs[0], dict(f=mul(f, math.tau))); wraps = []
        for z in range(5):
            cm = q.N('GeometryNodeCurveToMesh'); q.L(c1, cm.inputs[0]); q.L(c2, cm.inputs[1]); a_, b_ = C1['f'], C2['f']; out = mul(cos(b_), .0024); t = mul(cos(a_), 1.); x, y = mul(cos(a_), add(.0210, out)), mul(sin(a_), add(.0200, out)); wr = q.move(cm.outputs[0], spin(x, y, add(mul(HH, .49 + z * .092), mul(sin(b_), .0040), mul(.0036, cos(a_))))); wr = q.flip(wr) if WRAP_FLIP else wr; wraps.append(dress(wr, 'Smooth leather', mul(a_, .021), add(mul(b_, .004), z * .1 + 3), wear=mul(gi['Edge wear'], .6), edge=.15, grime=mul(gi['Dirt'], .5), tone=q.rnd(40 + z)))
        CX = Vector((0, 1, 0)).cross(CA); start = q.vm('ADD', tuple(base), q.vm('SCALE', tuple(A), scale=add(HH, .001))); PR = [0., .2, .4, .6, .8, .95, 1., 1.008, .975, .75, .4, 0.]; PH = [.0060, .0061, .0062, .0062, .0060, .0050, .0022, -.0008, -.0034, -.0052, -.0100, -.0110]
        geo, C = ball(pick(lvl, 128., 40., 14.), pick(lvl, 66., 22., 11.)); d, a_ = C['d'], mul(C['turn'], math.tau); rr = curve(d, PR); x, y = mul(cos(a_), rr, .056), mul(sin(a_), rr, .051); cap = q.move(geo, spin(x, y, add(curve(d, PH), mul(mess, noise((x, y, 0.), 40., 2., 87.), .0004, close)), CA, CX, start)); cap = dress(cap, 'Smooth leather', add(x, 4.), add(y, mul(q.gt(d, .6), .2)), edge=mul(q.gauss(div(sub(d, .62), .08)), .6), wear=mul(gi['Edge wear'], cl(add(mul(q.gauss(div(sub(d, .5), .12)), .8), .25))), grime=mul(gi['Dirt'], .5), tone=q.rnd(38))
        top, u, v = grid(24, 121); a_ = mul(v, math.tau); d = mul(u, .55); rr = curve(d, PR); top = q.move(top, spin(mul(cos(a_), rr, .056), mul(sin(a_), rr, .051), curve(d, PH), CA, CX, start)); top, C = q.hold(top, P=xyz(u, v, 0.)); horn = join(q, neck, *wraps, cap, row(top, C['P'], lambda t: xyz(.80, cl(t, .0005, .9995), 0.), 1., 121)); made = horn
    # ---- everything that lies on the horse
    depth = lambda a: q.sw(q.gt(a, .2), a, add(.2, mul(sub(a, .2), div(sub(gi['Skirt depth'], .2), .12)))); reach = lambda a: add(.2, mul(sub(a, .2), mul(gi['Fender length'], 2.))); wav = lambda x, a, sd, o, amt: mul(mess, noise((x, a, sd * 3.), 7., 2., o), amt)
    if name == 'Fleece': made = pair(lambda sd: sheet(FLEECE, sd, lambda x, a: .012, 'Fleece', .64, .315, 9., (), 5., thick=.0125, deep=depth, layers=(6., 4., 3.), plain=.001))
    if name == 'Skirts': made = join(q, pair(lambda sd: sheet(SKIRT, sd, lambda x, a: add(.0255, mul(ease(a, .2, .33), add(.002, wav(x, a, sd, 91., .005)))), 'Tooled leather', .655, .325, 9., (.010, .016), 7., deep=depth, plain=.021)), pair(lambda sd: sheet(JOCKEY, sd, lambda x, a: add(.0325, mul(ease(a, .12, .25), add(.001, wav(x, a, sd, 93., .003)))), 'Tooled leather', .35, .26, 8., (.009,), 9., deep=depth)))
    if name == 'Fenders': made = pair(lambda sd: sheet(FENDER, sd, lambda x, a: add(.050, mul(-.030, ease(a, .30, .62)), mul(ease(a, .25, .4), add(.002, wav(x, a, sd, 95., .007)))), 'Smooth leather', .20, .52, 14., (.008, .0125), 11., deep=reach))
    if name == 'Flaps': made = pair(lambda sd: sheet(FLAP, sd, lambda x, a: add(.047, mul(.009, ease(a, .16, .21))), 'Tooled leather', .25, .24, 5.5, (.009,), 13., bow=.018, over=guide_()))
    q.finish(made, q.gt(T, 0.), 1.1); return g


def build():
    g, I, S = group('Western saddle')
    parts = S(None, 'Part', 'Menu', tip='All of it, or one part, so that each can be its own object')
    settings(I, S)
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); level = q.choose('Detail', ('Hero', 'Standard', 'Background')); which = q.choose('Part', PARTS); made = []
    for i, name in enumerate(PARTS[1:]):
        n = q.N('GeometryNodeGroup'); n.node_tree = part(name); [q.L(q.gi[s.name], s) for s in n.inputs if s.name not in ('Geometry', 'Level')]; q.L(level, n.inputs['Level']); made.append(swap(q, q.m('GREATER_THAN', q.add(q.lt(which, .5), q.m('COMPARE', which, i + 1., .1)), .5), None, n.outputs[0]))
    q.L(join(q, *made), q.N('NodeGroupOutput').inputs[0]); menu.default_value = 'Hero'; parts.default_value = 'Whole'; return g

PARTS = ('Whole', 'Seat', 'Thigh rolls', 'Frill', 'Horn', 'Flaps', 'Skirts', 'Fenders', 'Fleece')
FRONT_OUT, FRILL_OUT, WRAP_FLIP = 1., -1., True   # which way those surfaces face
