"""
Transcribe a ciegas lo que se oye de una narración, frase a frase (wav2vec2 en español, el modelo del alineador, que no conoce el guion), y
lo compara con el texto: una frase que la máquina no entiende es una que alguien puede no entender en un móvil. Así se cazaron «Caza. Lee.»
(se oía «casa» y «ley») en el corto 25 de supervivencia, antes de gastar una hora en sus imágenes.

  ~/herramientas-videos/fastsdcpu/env/bin/python voz/oir.py salidas/supervivencia/cortos/25-mccandless/voz [--todo]
  … voz/oir.py salidas/…/voz --sonido entrega.mp4 --desfase 0.1     la mezcla final, con la música y los efectos encima

La carpeta es la de narrar.py (voz.wav y voz.json). --desfase: cuándo empieza la voz en ese vídeo (voz0 en montaje.py). Salen las frases con
menos de 0,93 de parecido (--umbral) o, con --todo, todas. Los nombres extranjeros escritos como suenan salen siempre: basta con leerlos.
"""
import argparse
import difflib
import json
import os
import re
import subprocess
import sys
import unicodedata

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alinear  # noqa: E402

HILOS = 4


def llano(s):
    """Solo las letras, sin tildes: «km» y «kilómetros» no cuentan como un error de oído."""
    s = re.sub(r'\bkm\b', 'kilometros', s.lower())
    return re.sub(r'[^a-z]', '', unicodedata.normalize('NFD', s))


def main():
    p = argparse.ArgumentParser(description='Transcribe a ciegas una narración y la compara con su guion.')
    p.add_argument('carpeta', help='la de narrar.py, con voz.wav y voz.json')
    p.add_argument('--sonido', help='otro audio o vídeo con esa voz (la mezcla final)')
    p.add_argument('--desfase', type=float, default=0.0, help='segundo en que empieza la voz en --sonido')
    p.add_argument('--umbral', type=float, default=0.93)
    p.add_argument('--todo', action='store_true')
    a = p.parse_args()

    import torch
    from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
    from transformers.utils import logging
    logging.disable_progress_bar()
    torch.set_num_threads(HILOS)
    crudo = subprocess.run(['ffmpeg', '-v', 'error', '-i', a.sonido or os.path.join(a.carpeta, 'voz.wav'), '-vn', '-ac', '1', '-ar', '16000',
                            '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(crudo, np.float32)
    proc = Wav2Vec2Processor.from_pretrained(alinear.MODELO)
    modelo = Wav2Vec2ForCTC.from_pretrained(alinear.MODELO).eval()
    notas = []
    for i, f in enumerate(json.load(open(os.path.join(a.carpeta, 'voz.json')))['frases'], 1):
        ini, fin = f['palabras'][0]['inicio'] + a.desfase - 0.12, f['palabras'][-1]['fin'] + a.desfase + 0.12
        with torch.no_grad():
            ids = modelo(proc(x[max(0, int(ini * 16000)):int(fin * 16000)], sampling_rate=16000,
                              return_tensors='pt').input_values).logits.argmax(-1)
        dice, oye = ' '.join(q['texto'] for q in f['palabras']), proc.batch_decode(ids)[0]
        notas.append(difflib.SequenceMatcher(None, llano(dice), llano(oye)).ratio())
        if a.todo or notas[-1] < a.umbral:
            print(f'{i:3d}  {notas[-1]:.2f}  {dice}\n           oye: {oye}')
    malas = sum(n < a.umbral for n in notas)
    print(f'{len(notas)} frases: parecido medio {np.mean(notas):.2f}, el peor {min(notas):.2f}; {malas} por debajo de {a.umbral:g}')


if __name__ == '__main__':
    main()
