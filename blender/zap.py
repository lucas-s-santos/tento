"""
Gera o zap (4 de paus) em 3D: carta preta com relevo dourado.

Rodar na raiz do projeto:
  "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" --background --python blender/zap.py -- preview.png

Saidas:
  public/models/zap.glb  -> modelo que o site carrega (three.js)
  blender/zap.blend      -> cena para abrir e mexer no Blender
  preview.png            -> imagem de teste (argumento depois do --)
"""
import bpy, bmesh, math, os, sys
from mathutils import Matrix

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLENDER_DIR = os.path.dirname(bpy.app.binary_path)
FONTE = "C:/Windows/Fonts/georgiab.ttf"

# Medidas (carta real 63 x 88 mm, aqui em escala x10)
W, H, T = 0.63, 0.88, 0.008   # largura, altura, espessura
R = 0.045                     # raio do canto
ALT = 0.0014                  # altura do relevo dourado


def material(nome, cor, metal=0.0, rug=0.5):
    m = bpy.data.materials.new(nome)
    if m.node_tree is None:
        m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs["Base Color"].default_value = (*cor, 1)
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rug
    return m


def retangulo_arredondado(w, h, r, seg=10):
    pts = []
    cantos = [(w/2 - r, h/2 - r, 0), (-w/2 + r, h/2 - r, 90),
              (-w/2 + r, -h/2 + r, 180), (w/2 - r, -h/2 + r, 270)]
    for cx, cy, a0 in cantos:
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def circulo(cx, cy, r, seg=32):
    return [(cx + r * math.cos(2 * math.pi * i / seg),
             cy + r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]


def prisma(bm, pts, z0, alt, mat_cima=0, mat_baixo=0, mat_lado=0):
    """Extruda um poligono 2D (pontos no sentido anti-horario)."""
    baixo = [bm.verts.new((x, y, z0)) for x, y in pts]
    cima = [bm.verts.new((x, y, z0 + alt)) for x, y in pts]
    bm.faces.new(cima).material_index = mat_cima
    bm.faces.new(list(reversed(baixo))).material_index = mat_baixo
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((baixo[i], baixo[j], cima[j], cima[i])).material_index = mat_lado


def anel(bm, w, h, r, larg, z0, alt):
    """Moldura fina (retangulo arredondado vazado)."""
    fora = retangulo_arredondado(w, h, r)
    dentro = retangulo_arredondado(w - 2 * larg, h - 2 * larg, max(r - larg, 0.001))
    vf = [bm.verts.new((x, y, z0 + alt)) for x, y in fora]
    vd = [bm.verts.new((x, y, z0 + alt)) for x, y in dentro]
    bf = [bm.verts.new((x, y, z0)) for x, y in fora]
    bd = [bm.verts.new((x, y, z0)) for x, y in dentro]
    n = len(fora)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vf[i], vf[j], vd[j], vd[i]))   # topo
        bm.faces.new((bf[i], bf[j], vf[j], vf[i]))   # lado de fora
        bm.faces.new((vd[i], vd[j], bd[j], bd[i]))   # lado de dentro


def paus(bm, x, y, altura, girar=False):
    """Naipe de paus: tres bolas + miolo + haste. Desenhado com altura ~4 e escalado."""
    s = altura / 4.05
    sinal = -1 if girar else 1
    formas = [circulo(0, 1.05, 1.0), circulo(-1.05, -0.35, 1.0),
              circulo(1.05, -0.35, 1.0), circulo(0, 0.1, 0.7),
              [(0, 0.2), (-0.62, -2.0), (0.62, -2.0)]]
    for forma in formas:
        pts = [(x + sinal * px * s, y + sinal * py * s) for px, py in forma]
        prisma(bm, pts, T, ALT)


def texto(bm, corpo, x, y, tamanho, girar=False):
    cu = bpy.data.curves.new("txt", 'FONT')
    cu.body = corpo
    cu.font = bpy.data.fonts.load(FONTE)
    cu.size = tamanho
    cu.extrude = ALT / 2
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    ob = bpy.data.objects.new("txt", cu)
    bpy.context.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    giro = Matrix.Rotation(math.pi if girar else 0, 4, 'Z')
    me.transform(Matrix.Translation((x, y, T + ALT / 2)) @ giro)
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def novo_objeto(nome, bm, materiais):
    me = bpy.data.meshes.new(nome)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for m in materiais:
        me.materials.append(m)
    ob = bpy.data.objects.new(nome, me)
    bpy.context.collection.objects.link(ob)
    return ob


def chanfro(ob, largura, segmentos=2):
    mod = ob.modifiers.new("chanfro", 'BEVEL')
    mod.width = largura
    mod.segments = segmentos
    mod.limit_method = 'ANGLE'


# ---------------------------------------------------------------- cena limpa
bpy.ops.wm.read_factory_settings(use_empty=True)
cena = bpy.context.scene

preto = material("verniz_preto", (0.008, 0.008, 0.010), 0.0, 0.18)
ouro = material("ouro", (1.0, 0.70, 0.28), 1.0, 0.25)
verso = material("verso_vinho", (0.12, 0.004, 0.012), 0.0, 0.5)

# ---------------------------------------------------------------- carta
bm = bmesh.new()
prisma(bm, retangulo_arredondado(W, H, R), 0, T, mat_cima=0, mat_baixo=2, mat_lado=1)
carta = novo_objeto("zap", bm, [preto, ouro, verso])
chanfro(carta, 0.0015)

# relevo dourado: 4 naipes, indices nos cantos e moldura
bm = bmesh.new()
for px, py in [(-0.14, 0.2), (0.14, 0.2)]:
    paus(bm, px, py, 0.13)
for px, py in [(-0.14, -0.2), (0.14, -0.2)]:
    paus(bm, px, py, 0.13, girar=True)
cx, cy = -W / 2 + 0.058, H / 2 - 0.07
texto(bm, "4", cx, cy, 0.1)
paus(bm, cx, cy - 0.075, 0.05)
texto(bm, "4", -cx, -cy, 0.1, girar=True)
paus(bm, -cx, -cy + 0.075, 0.05, girar=True)
anel(bm, W - 0.17, H - 0.17, 0.03, 0.004, T, ALT)
relevo = novo_objeto("zap_relevo", bm, [ouro])
relevo.parent = carta
chanfro(relevo, 0.0004, 1)

# ---------------------------------------------------------------- exportar para o site
# Draco comprime a malha; o site precisa do decodificador em public/draco/
os.makedirs(os.path.join(RAIZ, "public", "models"), exist_ok=True)
bpy.ops.object.select_all(action='DESELECT')
carta.select_set(True)
relevo.select_set(True)
bpy.ops.export_scene.gltf(
    filepath=os.path.join(RAIZ, "public", "models", "zap.glb"),
    export_format='GLB', use_selection=True, export_apply=True,
    export_draco_mesh_compression_enable=True)

# ---------------------------------------------------------------- cena de apresentacao
# mesa de feltro verde
bm = bmesh.new()
prisma(bm, [(-4, -4), (4, -4), (4, 4), (-4, 4)], -0.01, 0.01)
feltro = material("feltro", (0.004, 0.03, 0.015), 0.0, 1.0)
mesa = novo_objeto("mesa", bm, [feltro])

# outra carta virada para baixo, embaixo do zap
outra = bpy.data.objects.new("carta_virada", carta.data)
cena.collection.objects.link(outra)
outra.rotation_euler = (0, math.pi, math.radians(28))
outra.location = (-0.3, 0.28, T)
chanfro(outra, 0.0015)

carta.location = (0.04, -0.02, T + 0.0005)
carta.rotation_euler = (0, 0, math.radians(-10))

# mundo: reflexos de um HDRI do proprio Blender, mas fundo escuro para a camera
mundo = bpy.data.worlds.new("mundo")
cena.world = mundo
if mundo.node_tree is None:
    mundo.use_nodes = True
nt = mundo.node_tree
nt.nodes.clear()
hdri = nt.nodes.new('ShaderNodeTexEnvironment')
hdri.image = bpy.data.images.load(os.path.join(
    BLENDER_DIR, "5.2", "datafiles", "studiolights", "world", "interior.exr"))
fundo_hdri = nt.nodes.new('ShaderNodeBackground')
fundo_hdri.inputs["Strength"].default_value = 0.12
fundo_escuro = nt.nodes.new('ShaderNodeBackground')
fundo_escuro.inputs["Color"].default_value = (0.002, 0.002, 0.002, 1)
caminho = nt.nodes.new('ShaderNodeLightPath')
mix = nt.nodes.new('ShaderNodeMixShader')
saida = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(hdri.outputs["Color"], fundo_hdri.inputs["Color"])
nt.links.new(caminho.outputs["Is Camera Ray"], mix.inputs["Fac"])
nt.links.new(fundo_hdri.outputs["Background"], mix.inputs[1])
nt.links.new(fundo_escuro.outputs["Background"], mix.inputs[2])
nt.links.new(mix.outputs["Shader"], saida.inputs["Surface"])

alvo = bpy.data.objects.new("alvo", None)
cena.collection.objects.link(alvo)


def mirar(ob):
    c = ob.constraints.new('TRACK_TO')
    c.target = alvo
    c.track_axis = 'TRACK_NEGATIVE_Z'
    c.up_axis = 'UP_Y'


# lampada de boteco em cima da mesa
lamp = bpy.data.lights.new("lampada", 'SPOT')
lamp.energy = 180
lamp.color = (1.0, 0.74, 0.45)
lamp.spot_size = math.radians(45)
lamp.spot_blend = 0.8
lamp.shadow_soft_size = 0.06
ob = bpy.data.objects.new("lampada", lamp)
ob.location = (0.1, 0.15, 1.4)
cena.collection.objects.link(ob)
mirar(ob)

# luz de recorte atras, fria, para brilhar a borda dourada
contra = bpy.data.lights.new("contraluz", 'AREA')
contra.energy = 40
contra.color = (0.55, 0.7, 1.0)
contra.size = 0.5
ob = bpy.data.objects.new("contraluz", contra)
ob.location = (-0.5, 2.0, 0.9)
cena.collection.objects.link(ob)
mirar(ob)

cam_dados = bpy.data.cameras.new("camera")
cam_dados.lens = 50
cam_dados.dof.use_dof = True
cam_dados.dof.focus_object = carta
cam_dados.dof.aperture_fstop = 2.0
cam = bpy.data.objects.new("camera", cam_dados)
cam.location = (0.12, -1.3, 0.85)
cena.collection.objects.link(cam)
mirar(cam)
cena.camera = cam

for motor in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try:
        cena.render.engine = motor
        break
    except TypeError:
        pass
try:
    cena.eevee.use_raytracing = True
except AttributeError:
    pass
cena.render.resolution_x = 1080
cena.render.resolution_y = 1350

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(RAIZ, "blender", "zap.blend"))

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if args:
    cena.render.filepath = args[0]
    bpy.ops.render.render(write_still=True)
