"""
Cambia las pausas de una narración ya generada, sin volver a generar la voz ni a alinearla: mete (o quita) silencio al final de un
segmento, corre los tiempos de las palabras y deja la pausa nueva escrita en el guion. Sirve para darle silencio a un golpe
(un efecto a menos de 0,4 s de una palabra tiene que sonar bajo: audio/revisar_mezcla.py).

  python3 voz/pausas.py recursos/voz.json salidas/…/voz/voz.wav "con su esposa"=1.15 "mismo hueco"=1.25
  python3 voz/pausas.py recursos/voz.json salidas/…/voz/voz.wav "fusil"+0.5
  python3 voz/pausas.py recursos/voz.json salidas/…/voz/voz.wav            (sin cambios: lista los segmentos y sus pausas)

Dos clases de cambio, y al acabar, volver a montar:
  «final del segmento»=segundos   la pausa de después: las últimas palabras del segmento, sin el signo final
  «palabras»+segundos             silencio de más detrás de una o varias palabras, dentro de su segmento («Onoda descarga el fusil… y llora»):
                                  alarga la pausa que la voz ya hace ahí, y la frase no pierde la entonación. Queda en el guion como "respiro".
"""
import json
import re
import sys
import wave

import numpy as np

SIMPLE = lambda s: re.sub(r'\W', '', s.lower())


def ceros(datos, ancho, a, b):
    """El centro del tramo de ceros más largo entre las muestras a y b (ahí se corta o se añade), y su largo."""
    mejor, ini = (0, (a + b) // 2), None
    for i in range(a, b + 1):
        if i < b and not any(datos[i * ancho:(i + 1) * ancho]):
            ini = i if ini is None else ini
        elif ini is not None:
            mejor, ini = max(mejor, (i - ini, (ini + i) // 2)), None
    return mejor[1], mejor[0]


def donde(palabras, texto):
    """Dónde acaba cada aparición de «texto» (una o varias palabras) en la lista."""
    q, l = [SIMPLE(x) for x in texto.split()], [SIMPLE(x) for x in palabras]
    return [i + len(q) - 1 for i in range(len(l) - len(q) + 1) if l[i:i + len(q)] == q]


def respiro(pista, sr, frases, segmento, texto, extra):
    """La pista con «extra» segundos de silencio detrás de esas palabras del segmento, donde menos suena la pausa. Corre los tiempos."""
    ps = [p for f in frases if f['segmento'] == segmento for p in f['palabras']]
    k = donde([p['texto'] for p in ps], texto)[0]
    n, a, b = int(0.01 * sr), int(ps[k]['fin'] * sr), int(ps[k + 1]['inicio'] * sr)
    c = min(range(a, max(a + 1, b - n), n // 2), key=lambda x: np.abs(pista[x:x + n].astype(float)).mean()) + n // 2
    baja = np.linspace(1, 0, n // 2)                                              # 5 ms a cada lado, para que no chasquee
    antes, despues = pista[c - n // 2:c] * baja, pista[c:c + n // 2] * baja[::-1]
    for f in frases:
        for x in [f] + f['palabras']:
            for q in ('inicio', 'fin'):
                if x[q] >= c / sr:
                    x[q] = round(x[q] + extra, 3)
    return np.concatenate([pista[:c - n // 2], antes.astype(pista.dtype), np.zeros(int(extra * sr), pista.dtype), despues.astype(pista.dtype), pista[c + n // 2:]])


def respirar(wav, frases, segmentos):
    """Aplica a un WAV todos los «respiro» del guion. Devuelve sus muestras, o None si no hay ninguno (lo usa narrar.py)."""
    if not any(s.get('respiro') for s in segmentos):
        return None
    with wave.open(wav) as w:
        par, pista = w.getparams(), np.frombuffer(w.readframes(w.getnframes()), '<i2')
    for i, s in enumerate(segmentos):
        for texto, extra in s.get('respiro', []):
            pista = respiro(pista, par.framerate, frases, i, texto, extra)
    with wave.open(wav, 'wb') as w:
        w.setparams(par)
        w.writeframes(pista.tobytes())
    return len(pista)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    guion, wav = sys.argv[1:3]
    meta = wav[:-4] + '.json'
    segmentos, voz = json.load(open(guion)), json.load(open(meta))
    with wave.open(wav) as w:
        par, datos = w.getparams(), w.readframes(w.getnframes())
    ancho, sr = par.nchannels * par.sampwidth, par.framerate
    limpio = lambda t: re.sub(r'[\s.,:;?!¿¡«»"]+$', '', t)
    for cambio in sys.argv[3:]:
        m = re.fullmatch(r'(.+)\+([\d.]+)', cambio)
        if m:
            k = [i for i, s in enumerate(segmentos) for _ in donde(s['texto'].split(), m[1])]
            if len(k) != 1:
                sys.exit(f'«{m[1]}» sale {len(k)} veces en el guion: hacen falta palabras que salgan una')
            segmentos[k[0]].setdefault('respiro', []).append([m[1], float(m[2])])
            datos = respiro(np.frombuffer(datos, '<i2'), sr, voz['frases'], k[0], m[1], float(m[2])).tobytes()
            print(f'+{float(m[2]):.2f} s tras «{m[1]}»')
            continue
        final, seg = cambio.rsplit('=', 1)
        k = [i for i, s in enumerate(segmentos) if limpio(s['texto']).endswith(limpio(final))]
        if len(k) != 1:
            sys.exit(f'«{final}» acaba {len(k)} segmentos: hace falta uno')
        k, nueva = k[0], float(seg)
        falta = round((nueva - segmentos[k].get('pausa', 0.6)) * sr)
        ultima = [f for f in voz['frases'] if f['segmento'] == k][-1]
        sig = [f for f in voz['frases'] if f['segmento'] == k + 1]
        a, b = round(ultima['fin'] * sr), round(sig[0]['inicio'] * sr) if sig else len(datos) // ancho
        corte, hueco = ceros(datos, ancho, a, b)
        if falta < 0 and hueco < -falta:
            sys.exit(f'«{final}»: solo hay {hueco / sr:.2f} s de silencio que quitar')
        if falta >= 0:
            datos = datos[:corte * ancho] + bytes(falta * ancho) + datos[corte * ancho:]
        else:
            datos = datos[:(corte + falta // 2) * ancho] + datos[(corte + falta // 2 - falta) * ancho:]
        for f in voz['frases']:
            if f['segmento'] > k:
                for x in [f] + f['palabras']:
                    x['inicio'], x['fin'] = round(x['inicio'] + falta / sr, 3), round(x['fin'] + falta / sr, 3)
        segmentos[k]['pausa'] = nueva
        print(f'{falta / sr:+.2f} s tras «…{limpio(final)}»')
    voz['duracion'] = round(len(datos) / ancho / sr, 3)
    if sys.argv[3:]:
        with wave.open(wav, 'wb') as w:
            w.setparams(par)
            w.writeframes(datos)
        json.dump(voz, open(meta, 'w'), ensure_ascii=False, indent=1)
        open(guion, 'w').write('[\n' + ',\n'.join(' ' + json.dumps(s, ensure_ascii=False) for s in segmentos) + '\n]\n')   # un segmento por línea
    else:
        for s in segmentos:
            print(f"{s.get('pausa', 0.6):5.2f}  …{s['texto'][-60:]}")
    print(f"{voz['duracion']:.2f} s")


if __name__ == '__main__':
    main()
