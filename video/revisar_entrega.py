"""
Comprueba el MP4 de un corto ya entregado (no la composición): formato, sonoridad, pico real, silencios, el bucle (el último fotograma frente al
primero y el volumen de los dos extremos) y una hoja con 40 fotogramas para mirarlo entero.

  python3 video/revisar_entrega.py entrega.mp4 [--hoja hoja.jpg] [--lufs -14]

Avisa de lo que se sale: el pico por encima de −1 dBTP, más de 1 LU del volumen pedido, silencios de más de 0,25 s, o un bucle que salta. En el
bucle cuenta la mediana de la diferencia entre fotogramas: si solo cambia el texto (una pregunta al final y el gancho al principio), no se mueve.
Si se mueve, dice cuántos píxeles se ha corrido el encuadre: con 0, la cámara empalma y lo que cambia es la escena (una lámpara que se enciende).

Y si asoma el fondo negro por un borde (una escena que tiembla o una cámara sin margen): unos píxeles, durante décimas, que ni el check ni la hoja enseñan.

También dice los tramos muy oscuros (menos de 32 de 255 de media y nada que destaque): en el monitor se ven y en un móvil a medio brillo, no.
"""
import argparse
import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw

COLUMNAS, FILAS, ANCHO, ALTO = 10, 4, 216, 384


def ffmpeg(*a, bruto=False):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', *a], capture_output=True)
    return r.stdout if bruto else r.stderr.decode('utf-8', 'ignore')


def corrido(a, b):
    """Cuántos píxeles se corre el encuadre de un fotograma al otro: correlación de fase en seis trozos por debajo del titular (la mediana)."""
    H, W = a.shape[:2]
    largo = []
    for y in (0.36, 0.68):
        for x in (0.02, 0.34, 0.66):
            p, q = (np.asarray(m[int(H * y):int(H * y) + H * 3 // 10, int(W * x):int(W * x) + W // 3].mean(2), np.float32) for m in (a, b))
            v = np.outer(np.hanning(p.shape[0]), np.hanning(p.shape[1]))
            f = np.fft.rfft2((p - p.mean()) * v) * np.conj(np.fft.rfft2((q - q.mean()) * v))
            r = np.fft.irfft2(f / (np.abs(f) + 1e-6), p.shape)
            d = [k - n if k > n // 2 else k for k, n in zip(np.unravel_index(r.argmax(), r.shape), r.shape)]
            largo.append(float(np.hypot(*d)))
    return float(np.median(largo))


def oscuros(mp4):
    """Los tramos en que la imagen es casi negra, como [(desde, hasta, media)], mirando dos fotogramas por segundo."""
    b = ffmpeg('-i', mp4, '-an', '-vf', 'fps=2,scale=108:192:flags=area', '-f', 'rawvideo', '-pix_fmt', 'gray', '-', bruto=True)
    q = np.frombuffer(b, np.uint8).reshape(-1, 108 * 192).astype(float)
    tramos = []
    for i, (m, p) in enumerate(zip(q.mean(1), np.percentile(q, 90, axis=1))):
        if m < 32 and p < 60:
            if tramos and tramos[-1][1] == i / 2:
                tramos[-1] = (tramos[-1][0], i / 2 + .5, min(tramos[-1][2], m))
            else:
                tramos.append((i / 2, i / 2 + .5, m))
    return tramos


def bordes(mp4, n=40):
    """Los tramos en que asoma el fondo liso y negro por un borde, como [desde, hasta, píxeles, lado], mirando todos los fotogramas."""
    tira = ('[0]crop={n}:ih:0:0,scale={n}:48:flags=area[a];[1]crop={n}:ih:iw-{n}:0,hflip,scale={n}:48:flags=area[b];'
            '[2]crop=iw:{n}:0:0,scale=48:{n}:flags=area,transpose=0[c];[3]crop=iw:{n}:0:ih-{n},vflip,scale=48:{n}:flags=area,transpose=0[d]').format(n=n)
    b = ffmpeg('-i', mp4, '-an', '-filter_complex', '[0:v]format=gray,split=4[0][1][2][3];' + tira + ';[a][b][c][d]hstack=4', '-f', 'rawvideo', '-pix_fmt', 'gray', '-', bruto=True)
    q = np.frombuffer(b, np.uint8).reshape(-1, 48, 4, n).astype(np.float32)
    media, liso, tramos = q.mean(1), q.std(1), []
    for i in range(len(q)):
        for j, lado in enumerate(('izquierda', 'derecha', 'arriba', 'abajo')):
            m = media[i, j]
            fuera = (m >= 15) | (liso[i, j] >= 3)
            px = int(fuera.argmax()) if fuera.any() else n
            # El salto, a lo largo de casi todo el borde: un dibujo suelto sobre un fondo oscuro (una regla junto al filo) no cuenta.
            if 3 <= px < n - 8 and m[px + 4:px + 9].mean() > m[:px].mean() + 14 and (q[i, :, j, px + 4:px + 9].mean(1) > m[:px].mean() + 7).mean() > 0.75:
                t = next((t for t in tramos[::-1] if t[3] == lado and i / 30 - t[1] < 0.2), None)
                if t:
                    t[1], t[2], t[4] = i / 30, max(t[2], px), t[4] + 1
                else:
                    tramos.append([i / 30, i / 30, px, lado, 1])
    return [t for t in tramos if t[4] > 1]


def main():
    p = argparse.ArgumentParser(description='Comprueba el MP4 entregado de un corto.')
    p.add_argument('mp4')
    p.add_argument('--hoja', help='dónde guardar la hoja de fotogramas')
    p.add_argument('--lufs', type=float, default=-14.0)
    a = p.parse_args()
    d = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', a.mp4],
                                  capture_output=True, text=True, check=True).stdout)
    v, s = (next(x for x in d['streams'] if x['codec_type'] == t) for t in ('video', 'audio'))
    dur, W, H = float(d['format']['duration']), v['width'], v['height']
    avisos = []

    def foto(*desde):
        """El último fotograma que sale leyendo desde ahí (con -frames:v 1, el primero)."""
        b = ffmpeg(*desde, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-', bruto=True)
        return np.frombuffer(b[-W * H * 3:], np.uint8).reshape(H, W, 3)

    def en(t):
        return foto('-ss', f'{t:.3f}', '-i', a.mp4, '-frames:v', '1')

    with ThreadPoolExecutor(4) as ex:
        negro, asoma = ex.submit(oscuros, a.mp4), ex.submit(bordes, a.mp4)
        ebu = ex.submit(ffmpeg, '-i', a.mp4, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-')
        mudo = ex.submit(ffmpeg, '-i', a.mp4, '-vn', '-af', 'silencedetect=noise=-50dB:d=0.25', '-f', 'null', '-')
        primero, ultimo = ex.submit(en, 0.0), ex.submit(foto, '-sseof', '-0.2', '-i', a.mp4)
        onda = ex.submit(ffmpeg, '-i', a.mp4, '-vn', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-', bruto=True)
        cuadros = list(ex.map(en, [dur * (i + .5) / (COLUMNAS * FILAS) for i in range(COLUMNAS * FILAS)])) if a.hoja else []
    print(f"{W} × {H} · {v['codec_name']} {v['pix_fmt']} · {v['r_frame_rate']} fps · {v.get('nb_frames')} fotogramas · {s['codec_name']} "
          f"{s['sample_rate']} Hz · {dur:.2f} s · {int(d['format']['size']) / 1e6:.0f} MB")
    resumen = ebu.result()[ebu.result().rindex('Summary'):]
    lufs, lra, pico = (float(re.search(q, resumen).group(1)) for q in (r'I:\s+(-?[\d.]+) LUFS', r'LRA:\s+([\d.]+)', r'Peak:\s+(-?[\d.]+)'))
    print(f'Sonido: {lufs} LUFS · LRA {lra} · pico real {pico} dBTP')
    if abs(lufs - a.lufs) > 1:
        avisos.append(f'el volumen queda a {lufs - a.lufs:+.1f} LU de lo pedido ({a.lufs:g})')
    if pico > -1:
        avisos.append(f'el pico real llega a {pico} dBTP (entregar con PICO=-2)')
    huecos = re.findall(r'silence_start: (-?[\d.]+)', mudo.result())
    if huecos:
        avisos.append('silencios de más de 0,25 s en ' + ', '.join(f'{float(h):.1f} s' for h in huecos))
    dif = np.abs(primero.result().astype(int) - ultimo.result())
    x = np.frombuffer(onda.result(), np.float32)
    ini, fin = (20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-9) for y in (x[:72000], x[-72000:]))
    print(f'Bucle: del último fotograma al primero, {dif.mean():.1f} de 255 de media y {np.median(dif):.0f} de mediana · '
          f'primer 1,5 s, {ini:.1f} dB; último, {fin:.1f} dB')
    if np.median(dif) > 6:
        px = corrido(ultimo.result(), primero.result())
        if px <= 1.5:
            print('Bucle: el encuadre es el mismo; cambia la escena. Mirar que sea a propósito.')
        else:
            avisos.append(f'el último fotograma no es el primero: el bucle salta (el encuadre se corre unos {px:.0f} px)')
    if fin > ini + 1:
        avisos.append(f'el final suena {fin - ini:.1f} dB por encima del principio (entregar con BUCLE=1)')
    if asoma.result():
        avisos.append('asoma el fondo negro por un borde: ' + ', '.join(f'{d:.2f}–{h:.2f} s ({px} px, {lado})' for d, h, px, lado, _ in asoma.result()))
    if negro.result():
        print('Muy oscuro (mirarlo en pequeño y ver que sea a propósito): ' + ', '.join(f'{d:.1f}–{h:.1f} s ({m:.0f})' for d, h, m in negro.result()))
    if cuadros:
        hoja = Image.new('RGB', (ANCHO * COLUMNAS, (ALTO + 18) * FILAS), 'black')
        g = ImageDraw.Draw(hoja)
        for i, q in enumerate(cuadros):
            X, Y = (i % COLUMNAS) * ANCHO, (i // COLUMNAS) * (ALTO + 18)
            hoja.paste(Image.fromarray(q).resize((ANCHO, ALTO), Image.LANCZOS), (X, Y + 18))
            g.text((X + 4, Y + 3), f'{dur * (i + .5) / (COLUMNAS * FILAS):.1f} s', fill='white')
        hoja.save(a.hoja, quality=88)
        print('Hoja:', a.hoja)
    print('\n'.join(f'AVISO: {q}' for q in avisos) or 'Sin avisos.')


if __name__ == '__main__':
    main()
