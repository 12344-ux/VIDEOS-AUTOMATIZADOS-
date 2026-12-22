"""
Cambia las pausas de una narración ya generada, sin volver a generar la voz ni a alinearla: mete (o quita) silencio al final de un
segmento, corre los tiempos de las palabras y deja la pausa nueva escrita en el guion. Sirve para darle silencio a un golpe
(un efecto a menos de 0,4 s de una palabra tiene que sonar bajo: audio/revisar_mezcla.py).

  python3 voz/pausas.py recursos/voz.json salidas/…/voz/voz.wav "con su esposa"=1.15 "mismo hueco"=1.25
  python3 voz/pausas.py recursos/voz.json salidas/…/voz/voz.wav            (sin cambios: lista los segmentos y sus pausas)

Cada cambio es «final del segmento»=segundos: las últimas palabras del segmento, sin el signo final. Al acabar, volver a montar.
"""
import json
import re
import sys
import wave


def ceros(datos, ancho, a, b):
    """El centro del tramo de ceros más largo entre las muestras a y b (ahí se corta o se añade), y su largo."""
    mejor, ini = (0, (a + b) // 2), None
    for i in range(a, b + 1):
        if i < b and not any(datos[i * ancho:(i + 1) * ancho]):
            ini = i if ini is None else ini
        elif ini is not None:
            mejor, ini = max(mejor, (i - ini, (ini + i) // 2)), None
    return mejor[1], mejor[0]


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


main()
