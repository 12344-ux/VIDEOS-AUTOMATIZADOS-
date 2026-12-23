"""
Un latido de corazón que se oye en un móvil. Los de BigSoundBank son subgrave puro (81–100 % de la energía bajo 150 Hz) y en un teléfono
no suenan; este se sintetiza: dos golpes («lub» y, 0,27 s después, «dub») que caen de tono, con la resonancia del pecho (hacia los 300 Hz,
lo que se oye en el móvil) y un roce corto entre 250 y 900 Hz. Siempre sale igual.

  python3 audio/latido.py salidas/supervivencia/cortos/sfx/latido.wav

En un montaje: sonido('latido', w('Por fin', mas=-0.5), vol=0.2, dur=0.5, fo=0.12)
"""
import os
import sys
import wave

import numpy as np

FS = 48000


def golpe(f0, f1, cae, roce, pecho, rng):
    """Un golpe: una sinusoide que baja de f0 a f1 Hz y se apaga en `cae` segundos, más un roce de ruido filtrado."""
    t = np.arange(int(FS * 0.30)) / FS
    fase = 2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t / 0.035)) / FS
    x = 0.42 * np.tanh(2.2 * np.sin(fase) * np.exp(-t / cae)) * np.minimum(1, t / 0.004)
    x += 0.95 * np.sin(2 * np.pi * np.cumsum(pecho * (1 + 0.35 * np.exp(-t / 0.02))) / FS) * np.exp(-t / 0.034) * np.minimum(1, t / 0.003)
    espectro = np.fft.rfft(rng.standard_normal(len(t)))
    hz = np.fft.rfftfreq(len(t), 1 / FS)
    espectro *= np.exp(-((np.log2(np.maximum(hz, 1) / 470)) / 0.85) ** 2)
    ruido = np.fft.irfft(espectro, len(t))
    ruido *= np.exp(-t / 0.018) * np.minimum(1, t / 0.002) / np.abs(ruido).max()
    x = x + roce * ruido
    return x * np.minimum(1, (t[-1] - t) / 0.05)


def main():
    salida = sys.argv[1] if len(sys.argv) > 1 else 'latido.wav'
    rng = np.random.default_rng(7)
    x = np.zeros(int(FS * 0.80))
    for cuando, g, amp in ((0.02, golpe(168, 78, 0.060, 0.40, 262, rng), 1.0), (0.29, golpe(196, 96, 0.045, 0.34, 318, rng), 0.72)):
        i = int(FS * cuando)
        x[i:i + len(g)] += amp * g
    x = x / np.abs(x).max() * 0.89
    esp = np.abs(np.fft.rfft(x)) ** 2
    hz = np.fft.rfftfreq(len(x), 1 / FS)
    os.makedirs(os.path.dirname(os.path.abspath(salida)), exist_ok=True)
    with wave.open(salida, 'wb') as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(FS)
        w.writeframes(np.repeat((x * 32767).astype('<i2')[:, None], 2, 1).tobytes())
    print(f'{salida}: {100 * esp[hz < 150].sum() / esp.sum():.0f} % de la energía bajo 150 Hz')


if __name__ == '__main__':
    main()
