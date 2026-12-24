"""
Un estudio pequeño para componer la música de un corto con numpy, sin MusicGen y sin descargar nada: una caja de música, cuerdas y un coro que tararea, con su sala.
Nació en el corto 48 (musica.py) y lo usa también el 49. La melodía que se ponga tiene que ser de dominio público o propia.

  import os, sys
  sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'comun'))
  from sintesis import Estudio
  E = Estudio(94.6, semilla=1914)                      # segundos: 2 más que el corto
  E.pua(0.5, 'G4', 0.6, pan=0.1, octava=1)             # cuándo, qué nota, cómo de fuerte
  E.cuerdas(0, 2.1, ('A3', 'C4', 'E4', 'A4'), 0.9)     # de cuándo a cuándo y el acorde
  E.canta(4.0, [('G3', 0.9), ('A3', 0.3)], 7, 0.45)    # las notas ligadas, cuántos hombres y dónde están
  E.escribe(carpeta, puerta=[(60.1, 1), (60.4, 0.05), …])   # crudo.wav y lecho.wav, a −16 LUFS; la puerta calla la música donde haga falta
"""
import os
import subprocess
import wave

import numpy as np

SR = 48000
SEMI = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)


def hz(nota):
    """«G4», «Ab3», «F#5» → Hz."""
    s = SEMI[nota[0]] + nota.count('b') * -1 + nota.count('#')
    return 440 * 2 ** ((s + 12 * (int(nota[-1]) + 1) - 69) / 12)


FORM_F = np.array([0, 150, 260, 340, 430, 560, 700, 820, 980, 1300, 1900, 2350, 2700, 3400, 5000], float)
FORM_A = np.array([0.5, 0.8, 1.0, 1.0, 0.72, 0.34, 0.40, 0.33, 0.13, 0.045, 0.02, 0.040, 0.026, 0.006, 0.0], float)


class Estudio:
    def __init__(self, dur, semilla=48):
        self.dur, self.n, self.azar = dur, int(SR * dur), np.random.default_rng(semilla)
        self.caja, self.cuerda, self.coro = (np.zeros((self.n, 2)) for _ in range(3))

    def suma(self, pista, t, x, pan=0.0):
        i = int(t * SR)
        if i >= self.n or i < 0:
            return
        x = x[:self.n - i]
        a = (pan + 1) * np.pi / 4
        pista[i:i + len(x), 0] += x * np.cos(a) * 1.414
        pista[i:i + len(x), 1] += x * np.sin(a) * 1.414

    # ---- La caja de música: una lengüeta de metal, con su golpe y dos afinaciones muy juntas. ----
    def pua(self, t, nota, vol=1.0, pan=0.0, octava=0):
        f = hz(nota) * 2 ** octava
        d = 0.95 * (700 / f) ** 0.55
        s = np.arange(int(min(3.2, d * 5) * SR)) / SR
        x = np.exp(-s / d) * (np.sin(2 * np.pi * f * s) + 0.55 * np.sin(2 * np.pi * f * 1.0022 * s + 0.4))
        x += 0.30 * np.exp(-s / (d * 0.40)) * np.sin(2 * np.pi * 2.003 * f * s)
        x += 0.16 * np.exp(-s / (d * 0.13)) * np.sin(2 * np.pi * min(6.27 * f, 14000) * s)
        x += 0.10 * np.exp(-s / 0.006) * self.azar.standard_normal(len(s))
        self.suma(self.caja, t, x * np.minimum(1, s / 0.0015) * vol, pan)

    # ---- Las cuerdas: sierras blandas, varias por nota y con su vibrato, que entran despacio. ----
    def cuerdas(self, t0, t1, notas, vol=1.0, sube=0.7, baja=0.9, brillo=1500):
        s = np.arange(int((t1 - t0 + baja) * SR)) / SR
        env = np.minimum(1, s / sube) ** 1.4 * np.clip((t1 - t0 + baja - s) / baja, 0, 1) ** 1.2
        for j, nota in enumerate(notas):
            f = hz(nota)
            for k in range(3):
                fk, ph = f * 2 ** ((k - 1) * 6.5 / 1200), self.azar.uniform(0, 6.28)
                fase = 2 * np.pi * fk * s + 0.0045 * fk / 5.1 * np.sin(2 * np.pi * (4.7 + 0.3 * k + 0.1 * j) * s + ph) + ph
                x = np.zeros_like(s)
                for h in range(1, int(3200 / f) + 1):
                    x += np.sin(h * fase) / h / (1 + (h * f / brillo) ** 2)
                self.suma(self.cuerda, t0, x * env * vol * 0.16, (k - 1) * 0.7 + 0.1 * (j - 1))

    # ---- El coro: hombres que tararean («u» cerrada), cada uno con su afinación, su vibrato y su retraso. ----
    def canta(self, t0, notas, voces, pan, vol=1.0, tercera=False):
        """notas: [(nota, segundos)…], ligadas; una sola curva de tono por hombre."""
        total = sum(d for _, d in notas)
        s = np.arange(int((total + 0.6) * SR)) / SR
        for v in range(voces):
            ret, des = self.azar.uniform(0, 0.055), self.azar.normal(0, 7) / 1200
            f, e, t = np.zeros_like(s), np.zeros_like(s), 0.0
            for nota, d in notas:
                a, b = int(max(0, t + ret) * SR), int(min(total + 0.6, t + d + ret + (0.6 if t + d >= total - 1e-6 else 0)) * SR)
                f[a:b] = hz(nota)
                m = b - a
                q = np.arange(m) / SR
                e[a:b] = np.minimum(1, 0.35 + q / 0.11) * np.minimum(1, np.maximum(0, (m / SR - q)) / (0.5 if b >= len(s) - 1 else 0.05)) ** 0.6 * (0.86 + 0.14 * np.sin(np.pi * np.minimum(1, q / max(d, 0.1))))
                t += d
            f[f == 0] = hz(notas[0][0])
            g = np.exp(-np.arange(int(0.10 * SR)) / (0.028 * SR))   # el portamento
            f = np.convolve(f, g / g.sum())[:len(s)]
            f[:len(g)] = np.where(f[:len(g)] < 60, hz(notas[0][0]), f[:len(g)])
            f *= 2 ** des * (1 + 0.0055 * np.sin(2 * np.pi * self.azar.uniform(4.6, 5.6) * s + self.azar.uniform(0, 6.28)) * np.minimum(1, s / 0.5) + 0.0016 * np.interp(s, np.linspace(0, total + 1, 60), self.azar.standard_normal(60)))
            fase, x = 2 * np.pi * np.cumsum(f) / SR, np.zeros_like(s)
            for h in range(1, 13):
                x += np.sin(h * fase + self.azar.uniform(0, 6.28)) * np.interp(h * f, FORM_F, FORM_A) / h ** 0.35
            aire = np.convolve(self.azar.standard_normal(len(s)), np.ones(24) / 24)[:len(s)] * 0.05
            self.suma(self.coro, t0, (x + aire) * e * vol * 0.20, np.clip(pan + self.azar.uniform(-0.35, 0.35), -1, 1))

    # ---- La sala: una cola de 2,4 s, y fuera los graves (en un móvil no suenan). ----
    def sala(self, x, seg, humedad, brillo):
        n = int(seg * 1.6 * SR)
        s = np.arange(n) / SR
        y = np.zeros_like(x)
        for c in range(2):
            r = self.azar.standard_normal(n) * np.exp(-s * 6.9 / seg) * np.minimum(1, s / 0.012)
            R = np.fft.rfft(r, self.n + n)
            fr = np.fft.rfftfreq(self.n + n, 1 / SR)
            R /= np.sqrt(np.sum(r ** 2)) * (1 + (fr / brillo) ** 2) * (1 + (220 / np.maximum(fr, 1)) ** 4)
            y[:, c] = np.fft.irfft(np.fft.rfft(x[:, c], self.n + n) * R, self.n + n)[:self.n]
        return x + y * humedad

    @staticmethod
    def corta(x, alto):
        F, f = np.fft.rfft(x, axis=0), np.fft.rfftfreq(len(x), 1 / SR)
        return np.fft.irfft(F * (1 / np.sqrt(1 + (alto / np.maximum(f, 1e-3)) ** 8))[:, None], len(x), axis=0)

    def escribe(self, carpeta, puerta=(), pesos=(0.62, 0.62, 0.95), alto=165, lufs=-16):
        """Mezcla con su sala, sin los graves que un móvil no da (alto, en Hz); puerta: [(segundo, cuánto)…] en línea recta entre uno y otro."""
        m = self.sala(self.caja, 1.7, 0.34, 5200) * pesos[0] + self.sala(self.cuerda, 2.4, 0.55, 2600) * pesos[1] + self.sala(self.coro, 2.8, 1.05, 3000) * pesos[2]
        m = self.corta(m, alto)
        p = [(0, 1), *puerta, (self.dur - 0.02, 1), (self.dur, 0)]
        m *= np.interp(np.arange(self.n) / SR, [a for a, _ in p], [b for _, b in p])[:, None]
        m /= np.abs(m).max() / 0.7
        os.makedirs(carpeta, exist_ok=True)
        self.guarda(os.path.join(carpeta, 'crudo.wav'), m)
        r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', os.path.join(carpeta, 'crudo.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
        mide = float(r.rsplit('I:', 1)[1].split('LUFS')[0])
        y = np.tanh(m * 10 ** ((lufs - mide) / 20) * 0.9) / 0.9   # a −16 LUFS, y los picos de la caja, redondeados
        self.guarda(os.path.join(carpeta, 'lecho.wav'), y)
        print(f'lecho.wav: {self.dur:.1f} s, de {mide:.1f} a {lufs} LUFS, pico {np.abs(y).max():.2f}')

    @staticmethod
    def guarda(ruta, x):
        with wave.open(ruta, 'wb') as w:
            w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR)
            w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
