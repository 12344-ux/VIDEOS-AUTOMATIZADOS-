"""
Los sonidos propios del corto 32, en salidas/supervivencia/cortos/32-pantoja/sfx/.

Los aullidos son de lobos salvajes de verdad, grabados en Yellowstone: fonoteca del Servicio de Parques Nacionales de EE. UU. (dominio público;
crédito: NPS y MSU Acoustic Atlas / Jennifer Jerrett), https://www.nps.gov/yell/learn/photosmultimedia/sounds-wolves.htm
El gruñido no: es un gato (BigSoundBank 1887, CC0), un 24 % más grave y lento. En ninguna fonoteca de las que llegan había un lobo gruñendo.

  python3 canales/supervivencia/cortos/32-pantoja/sonidos.py
"""
import os
import subprocess
import sys
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(AQUI, '..', '..', '..', '..')
SFX = os.path.abspath(os.path.join(REPO, 'salidas', 'supervivencia', 'cortos', '32-pantoja', 'sfx'))
COMUN = os.path.abspath(os.path.join(REPO, 'salidas', 'supervivencia', 'cortos', 'sfx'))
NPS = 'https://www.nps.gov/nps-audiovideo/legacy/mp3/imr/avElement/{}.mp3'
# nombre: (grabación, inicio, fin). Un filtro quita el viento de debajo de los 180 Hz: los lobos aúllan entre 250 y 1.100.
AULLIDOS = {'aullido_uno': ('yell-YELLWolvesDec252013', 0.55, 6.6), 'aullido_dos': ('yell-YELLWolvesDec252013', 16.35, 23.6),
            'manada': ('yell-YELLWolves20160111T20ms2', 64.0, 72.0)}


def ffmpeg(*a):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)


def main():
    os.makedirs(SFX, exist_ok=True)
    for nombre, (graba, ini, fin) in AULLIDOS.items():
        mp3 = os.path.join(SFX, graba + '.mp3')
        if not os.path.exists(mp3):
            urllib.request.urlretrieve(NPS.format(graba), mp3)
        ffmpeg('-ss', str(ini), '-t', str(fin - ini), '-i', mp3, '-af',
               f'highpass=f=180:p=2,highpass=f=180:p=2,lowpass=f=6000,loudnorm=I=-20:TP=-3,afade=t=in:d=0.12,afade=t=out:st={fin - ini - 0.6}:d=0.6',
               '-ar', '48000', '-ac', '2', os.path.join(SFX, nombre + '.wav'))
        print(nombre + '.wav')
    gato = os.path.join(COMUN, '1887.wav')
    if not os.path.exists(gato):
        subprocess.run([sys.executable, os.path.join(REPO, 'audio', 'efectos.py'), 'bajar', '1887', '-d', COMUN], check=True)
    ffmpeg('-i', gato, '-af', 'aresample=48000,asetrate=36500,aresample=48000,highpass=f=70,afade=t=in:d=0.05', '-ac', '2', os.path.join(SFX, 'grunido.wav'))
    print('grunido.wav')


if __name__ == '__main__':
    main()
