"""
Un efecto compuesto con sonidos reales de BigSoundBank (CC0): cada capa es un trozo de un WAV, más grave o más agudo, con su volumen y sus fundidos. Lo usan los
sonidos.py de los cortos 40 y 41 (una tapa de metal que se cierra con un destello; un techo de avión que se arranca).

  capa(ruta, desde, dura, en=0.0, tono=1.0, vol=1.0, fi=0.002, fo=0.1, alto=0, bajo=0)   tono 0.5: una octava más grave (y dura el doble)
  golpe(en, f0, f1, dura, vol)                                                          un golpe sordo (seno que cae de f0 a f1 Hz): el peso que no trae la grabación
  escribe(ruta, capas, dura, pico=0.8)                                                  los suma y los deja a ese pico
"""
import wave

import numpy as np

SR = 48000


def lee(ruta):
    with wave.open(ruta) as w:
        sr, n, ch, b = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
        x = np.frombuffer(w.readframes(n), '<i2' if b == 2 else '<i4').reshape(-1, ch).astype(np.float64) / (32768 if b == 2 else 2 ** 31)
    x = np.repeat(x, 2, 1) if ch == 1 else x[:, :2]
    if sr != SR:
        t = np.arange(int(len(x) * SR / sr)) * sr / SR
        x = np.stack([np.interp(t, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
    return x


def filtra(x, alto=0, bajo=0):
    """Quita lo que queda por debajo de «alto» y por encima de «bajo» (Hz), con un corte suave."""
    F, f = np.fft.rfft(x, axis=0), np.fft.rfftfreq(len(x), 1 / SR)
    g = np.ones_like(f)
    if alto:
        g *= 1 / np.sqrt(1 + (alto / np.maximum(f, 1e-3)) ** 6)
    if bajo:
        g *= 1 / np.sqrt(1 + (f / bajo) ** 6)
    return np.fft.irfft(F * g[:, None], len(x), axis=0)


def capa(ruta, desde, dura, en=0.0, tono=1.0, vol=1.0, fi=0.002, fo=0.1, alto=0, bajo=0):
    x = lee(ruta)[int(desde * SR):int((desde + dura * tono) * SR)]
    t = np.arange(int(len(x) / tono)) * tono
    x = np.stack([np.interp(t, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
    if alto or bajo:
        x = filtra(x, alto, bajo)
    x /= np.abs(x).max() + 1e-9
    a, b = max(1, int(fi * SR)), max(1, int(fo * SR))
    x[:a] *= np.linspace(0, 1, a)[:, None]
    x[-b:] *= (np.linspace(1, 0, b) ** 2)[:, None]
    return en, x * vol


def golpe(en, f0, f1, dura, vol):
    t = np.arange(int(dura * SR)) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 18)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5.5 / dura) * np.minimum(1, t / 0.003)
    return en, np.stack([x, x], 1) * vol


def escribe(ruta, capas, dura, pico=0.8):
    y = np.zeros((int(dura * SR), 2))
    for en, x in capas:
        i = int(en * SR)
        n = min(len(x), len(y) - i)
        y[i:i + n] += x[:n]
    y *= pico / np.abs(y).max()
    with wave.open(ruta, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((y * 32767).astype('<i2').tobytes())
    m = SR // 10
    print(ruta.split('/')[-1], f'{dura:.1f} s · dB cada 0,1 s:', ' '.join('%d' % (20 * np.log10(np.sqrt((y[i:i + m] ** 2).mean()) + 1e-6)) for i in range(0, len(y) - m + 1, m)))
