"""
Para mirar un corto mientras se monta, antes de renderizar (el MP4 ya entregado lo mira video/revisar_entrega.py):

  python3 canales/revisar-corto.py supervivencia cortos/30-treadwell escenas

  escenas                         cada escena con su segundo, lo que dura, su imagen y cuándo cae cada ancla (y las que caen fuera)
  palabra PALABRA…                en qué segundo suena cada aparición de una palabra (para elegir el n de w())
  rotulos                         hasta dónde llega cada rótulo, medido con su fuente: avisa del que se sale por la derecha
                                  (las clases de supervivencia/marca/marca.css y las plantillas de cortos/comun/)
  planchas HOJA.png [NOMBRE…]     las planchas de FLUX en una hoja; sin nombres, todas las que haya
  mira 3.2,8.5,40 HOJA.png [COL]  monta, pone imágenes provisionales donde falten y saca esos fotogramas en una hoja (1 min)
  check [1/2]                     el check de HyperFrames al final de cada escena, en unas líneas (1 min; 1/2 y 2/2, por mitades)
  cortes MP4 HOJA.png             el fotograma de antes y los dos de después de cada corte de un MP4
  ficha                           lo que YouTube rechaza de PUBLICACION.md: un título de más de 100 letras, una descripción de más de 5.000 o con < >

Una imagen provisional es la plancha sin ampliar o, si no ha llegado, su nombre sobre gris. Quedan apuntadas en proyecto/provisionales.txt:
montar.py las quita al volver a montar, y canales/entregar-corto.sh no renderiza si queda alguna.
"""
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, 'canales', 'businessformen', 'kit'))
import montar  # noqa: E402

LETRA = ImageFont.load_default(16)
TAMANOS = dict(diario=54, golpe=128, grande=300, sello=120, etiqueta=52, cifra=230)


def anclas(x):
    """Los ["palabra", n, desfase, "fin"] de los parámetros de una escena, a la profundidad que estén."""
    if isinstance(x, (list, tuple)) and 2 <= len(x) <= 4 and isinstance(x[0], str) and type(x[1]) is int:
        yield x
    elif isinstance(x, (dict, list, tuple)):
        for y in (x.values() if isinstance(x, dict) else x):
            yield from anclas(y)


def escenas(v):
    m = v.mapa()
    for e in v.escenas:
        p, l = e['p'], []
        for a in anclas(p):
            t = m.get(montar.limpia(a[0]), [])
            l.append(f'{a[0]} {t[a[1] - 1][1 if len(a) > 3 else 0] + (a[2] if len(a) > 2 else 0):.2f}' if len(t) >= a[1] else f'¡{a[0]} no está!')
        print(f"{e['id']:5s}{e['desde']:7.2f} +{e['hasta'] - e['desde']:.2f}  {e['plantilla']:8s}{p.get('foto') or p.get('clip') or p.get('fondo') or '':15s}{' · '.join(l)}")
    for x in v.fuera + [f'«{k}» sale {len(t)} veces' for k, t in v.repetidas.items()]:
        print('aviso:', x)
    print(f'{len(v.escenas)} escenas, {v.dur:.2f} s')


def palabra(v, *ps):
    for p in ps:
        print(p, ' · '.join(f'{i + 1}: {a:.2f}–{b:.2f}' for i, (a, b) in enumerate(v.mapa().get(montar.limpia(p), []))) or 'no está')


def rotulos(v, limite=1005):
    fuente = {n: ImageFont.truetype(glob.glob(os.path.join(montar.FUENTES, n + '*'))[0], 100) for n in ('barlowcond-800', 'specialelite')}

    def mide(texto, clase, x, tam, donde):
        s = re.sub('<[^>]+>', '', texto)
        a = (fuente['specialelite'].getlength(s) if clase == 'diario' else fuente['barlowcond-800'].getlength(s.upper())) * tam / 100
        a += 0.03 * tam * len(s) if clase in ('etiqueta', 'diario') else 0
        a += dict(sello=0.32 * tam, etiqueta=0.6 * tam + 6).get(clase, 0)          # la caja, con su filete
        print(f"{donde:5s}{s:30s}{tam:4d} px  {x:4d} → {x + a:5.0f}{'   ¡SE SALE!' if x + a > limite else ''}")

    for e in v.escenas:
        c = e['p'].get('conf', {})
        for r in c.get('textos', []):
            clase = r.get('clase', 'diario')
            for s in r['html'].split('<br>'):
                mide(s, clase, r.get('x', 80), r.get('tam', TAMANOS.get(clase, 76)), e['id'])
        if e['plantilla'] == 'gancho':
            t = c.get('tam', 300)
            for s, clase, tam in [(s, 'golpe', round(t * 0.56) if '<small>' in s else t) for s in c['cifra'].split('<br>')] + [(c['linea'], 'sello', c.get('tam_linea', 92))]:
                mide(s, clase, 80, tam, e['id'])
        if e['plantilla'] == 'ficha':
            for s, clase, tam in [(c['linea'], 'diario', 62)] + [(s, 'golpe', c.get('tam', 128)) for s in c['tapada'].split('<br>')]:
                mide(s, clase, 124, tam, e['id'])


def hoja(imagenes, ruta, col, ancho):
    """[(nombre, imagen), …] en una hoja, con su nombre encima."""
    alto = round(ancho * imagenes[0][1].height / imagenes[0][1].width)
    s = Image.new('RGB', (col * (ancho + 6), -(-len(imagenes) // col) * (alto + 24)), (22, 22, 22))
    d = ImageDraw.Draw(s)
    for i, (n, im) in enumerate(imagenes):
        x, y = i % col * (ancho + 6), i // col * (alto + 24)
        s.paste(im.convert('RGB').resize((ancho, alto), Image.LANCZOS), (x, y + 22))
        d.text((x + 4, y + 2), n, fill=(255, 200, 120), font=LETRA)
    s.save(ruta)
    print(ruta, s.size)


def planchas(v, ruta, *nombres):
    d = os.path.join(v.trabajo, 'img')
    nombres = nombres or [p['nombre'] for p in json.load(open(os.path.join(v.dir, 'recursos', 'imagenes.json')))['planchas']
                          if os.path.exists(os.path.join(d, p['nombre'] + '.png'))]
    hoja([(n, Image.open(os.path.join(d, n + '.png'))) for n in nombres], ruta, min(len(nombres), 5), 400 if len(nombres) < 11 else 300)


def monta(v):
    """Monta y, donde falte una imagen, pone una provisional en proyecto/assets/img/ (nunca en salidas/: taparía la ampliación de la buena)."""
    avisos = montar.escribir(v)
    falta = [n for a in avisos if a.startswith('faltan im') for n in a.split(': ')[1].split(', ')]
    recursos, d = json.load(open(os.path.join(v.dir, 'recursos', 'imagenes.json'))), os.path.join(v.dir, 'proyecto', 'assets', 'img')
    cercas = {c['nombre']: c for c in recursos.get('cercas', [])}

    def plancha(n):
        for x in ('.jpg', '.png'):
            r = os.path.join(v.trabajo, 'img', n + x)
            if os.path.exists(r):
                return Image.open(r).convert('RGB').resize((v.ancho, v.alto), Image.LANCZOS)
        im = Image.new('RGB', (v.ancho, v.alto), (62, 66, 72))
        ImageDraw.Draw(im).text((v.ancho / 2, v.alto / 2), n, font=ImageFont.load_default(90), fill=(120, 125, 130), anchor='mm')
        return im

    for f in falta:
        n, x = os.path.splitext(f)
        if x == '.mp4':
            print('falta el vídeo', f)
            continue
        c = cercas.get(n)
        im = plancha(c['de'] if c else n)
        if c:
            k = 1 - 1 / c['zoom']
            a, b = c['ox'] * k * v.ancho, c['oy'] * k * v.alto
            im = im.crop((round(a), round(b), round(a + v.ancho / c['zoom']), round(b + v.alto / c['zoom']))).resize((v.ancho, v.alto), Image.LANCZOS)
        im.save(os.path.join(d, f), quality=90)
    if falta:
        open(os.path.join(v.dir, 'proyecto', 'provisionales.txt'), 'w').write('\n'.join(falta) + '\n')
    for a in avisos:
        print('aviso:' if not a.startswith('faltan im') else 'provisionales:', a.split(': ')[1] if a.startswith('faltan im') else a)


def hf(v, *args):
    return subprocess.run([os.path.join(REPO, 'video', 'hf.sh'), *args], cwd=os.path.join(v.dir, 'proyecto'), capture_output=True, text=True)


def mira(v, tiempos, ruta, col=6):
    monta(v)
    with tempfile.TemporaryDirectory() as t:
        r = hf(v, 'snapshot', '--no-end', '--at', tiempos, '-o', t)
        fs = sorted(glob.glob(os.path.join(t, 'frame-*.png')))
        if not fs:
            sys.exit((r.stdout + r.stderr)[-1500:])
        hoja([(re.sub(r'frame-\d+-at-|\.png', '', os.path.basename(f)), Image.open(f)) for f in fs], ruta, min(int(col), len(fs)), 270)


def check(v, parte='1/1'):
    """Cada escena, 0,2 s antes de que acabe, con todos sus rótulos puestos: el check de serie mira 9 momentos y, en un corto de 40 escenas, no ve
    los rótulos que se salen de la pantalla (los da como «info») ni los que se enciman."""
    i, n = map(int, parte.split('/'))
    ts = [f"{e['hasta'] - 0.2:.2f}" for e in v.escenas]
    s = hf(v, 'check', '--json', '--at', ','.join(ts[(i - 1) * len(ts) // n:i * len(ts) // n])).stdout
    j, vistos = json.loads(s[s.index('{'):]), set()
    print('sin errores' if j.get('ok') else 'CON ERRORES')

    def busca(o):
        if isinstance(o, dict) and ('severity' in o or 'code' in o):
            k, donde, texto = o.get('code'), str(o.get('selector') or ''), str(o.get('text') or '')
            # Una foto o un plano en 3D que se acerca se sale del cuadro a propósito, y el lienzo de la nieve también.
            if k == 'canvas_content_at_edge' or 'img' in donde or 'maqueta' in donde or k == 'container_overflow' and not texto:
                return
            if (k, donde, texto) not in vistos:
                vistos.add((k, donde, texto))
                fuera = ', '.join(f'{lado} {px:.0f} px' for lado, px in (o.get('overflow') or {}).items() if px)
                print(f"{o.get('severity')} {k} {o.get('time') or 0:.2f} {donde[-40:]} «{texto[:40]}» {fuera or str(o.get('message', ''))[:200]}")
        elif isinstance(o, (dict, list)):
            for x in (o.values() if isinstance(o, dict) else o):
                busca(x)
    busca(j)


def cortes(v, mp4, ruta):
    """Un salto, un negro o el fotograma de otra escena se ven aquí y no en una hoja de fotogramas sueltos."""
    n = [round(e['desde'] * 30) for e in v.escenas[1:]]
    q = sorted({k for a in n for k in (a - 1, a, a + 1)})
    an, al = 170, round(170 * v.alto / v.ancho)
    crudo = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp4, '-vf', "select='" + '+'.join(f'eq(n\\,{k})' for k in q) + f"',scale={an}:{al}",
                            '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    f = {k: Image.frombytes('RGB', (an, al), crudo[i * an * al * 3:(i + 1) * an * al * 3]) for i, k in enumerate(q)}
    tiras = []
    for e, a in zip(v.escenas[1:], n):
        t = Image.new('RGB', (3 * an, al))
        for i in range(3):
            t.paste(f[a - 1 + i], (i * an, 0))
        tiras.append((f"{e['id']}  {e['desde']:.2f} s", t))
    hoja(tiras, ruta, 7, 3 * an)


def ficha(v):
    t = open(os.path.join(v.dir, 'PUBLICACION.md')).read()
    titulo = re.sub(r'\s+', ' ', re.search(r'- Shorts: \*\*(.+?)\*\*', t, re.S)[1])
    texto = re.search(r'```\n(.+?)```', t, re.S)[1]
    print(f"título: {len(titulo)} de 100{'   ¡LARGO!' if len(titulo) > 100 else ''} · {titulo}")
    print(f"descripción: {len(texto)} de 5.000{'   ¡LARGA!' if len(texto) > 5000 else ''}{'   ¡LLEVA < o >!' if re.search('[<>]', texto) else ''}")


if __name__ == '__main__':
    ORDENES = (escenas, palabra, rotulos, planchas, mira, check, cortes, ficha)
    if len(sys.argv) < 4 or sys.argv[3] not in [f.__name__ for f in ORDENES]:
        sys.exit(__doc__)
    montar.configurar(os.path.join(REPO, 'canales', sys.argv[1]))
    globals()[sys.argv[3]](montar.cargar(sys.argv[2]), *sys.argv[4:])
