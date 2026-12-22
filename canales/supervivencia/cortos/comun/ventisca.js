      // Ventisca (comun/ventisca.js): copos que cruzan la pantalla con el viento, en función del tiempo (salen igual en cada render).
      // o: n (copos), vx y vy (px/s del copo más cercano), alfa; t0: el tiempo en que está como en el fotograma 0 (para el bucle).
      const ventisca = (o, t0 = 0) => {
        const c = document.createElement("canvas"), g = c.getContext("2d"), N = o.n || 150, vx = o.vx || 760, vy = o.vy || 210;
        c.width = 1080; c.height = 1920; c.className = "capa ventisca"; RAIZ.querySelector(o.tras || ".velo").before(c);
        const R = (i, k) => { const s = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return s - Math.floor(s); }, m = (a, b) => ((a % b) + b) % b;
        g.lineCap = "round"; g.strokeStyle = "#eef3f8";
        alBuscar((t) => {
          const s = t - t0;
          g.clearRect(0, 0, 1080, 1920);
          for (let i = 0; i < N; i++) {
            const z = 0.3 + 0.7 * R(i, 1) ** 2.2, a = vx * z, b = vy * z * (0.6 + 0.8 * R(i, 4));
            const x = m(R(i, 2) * 1300 + a * s, 1300) - 110, y = m(R(i, 3) * 2100 + b * s + 26 * Math.sin(s * (1 + R(i, 5)) + i), 2100) - 90;
            g.globalAlpha = (o.alfa || 0.75) * (0.2 + 0.7 * z); g.lineWidth = 1.2 + 4.2 * z * z;
            g.beginPath(); g.moveTo(x, y); g.lineTo(x - a * 0.014, y - b * 0.014); g.stroke();
          }
        });
      };
