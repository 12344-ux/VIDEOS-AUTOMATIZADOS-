      // Lo que va encima de un plano de la maqueta en 3D (video/maqueta), pegado a ella. La plantilla lleva un <svg class="mapa">, las clases
      // sitio, bloque-g, cifra, linea y maquina, y recibe «clip» y «puntos» (dónde cae cada punto con nombre en cada cuadro del MP4).
      const P = {{p:puntos}}, MODO = "{{p:clip}}", svg = $("svg.mapa");
      const donde = (n, t) => {   // dónde está el punto n en el segundo t (30 cuadros por segundo, interpolado)
        if (!P[n]) throw new Error(`maqueta: el montaje no pasa el punto «${n}» al plano «${MODO}»`);   // sin él se cae todo el dibujo
        const l = P[n], i = Math.min(l.length - 1.001, Math.max(0, t * 30)), j = Math.floor(i), k = i - j;
        return [0, 1].map((q) => l[j][q] * (1 - k) + l[j + 1][q] * k);
      };
      const pon = (html) => { const d = document.createElement("div"); d.innerHTML = html.trim(); const el = d.firstChild; RAIZ.appendChild(el); return el; };
      const dibuja = (nombre, clase, attrs = {}) => {
        const el = document.createElementNS("http://www.w3.org/2000/svg", nombre);
        el.setAttribute("class", clase); Object.entries(attrs).forEach(([k, v]) => el.setAttribute(k, v)); el.style.visibility = "hidden"; svg.appendChild(el); return el;
      };
      // Un rótulo que va con su punto, a dx, dy de él (con «derecha», medido desde su borde derecho).
      const sitio = (n, clase, h, dx, dy, derecha) => {
        const s = pon('<div class="sitio"></div>'), e = document.createElement("div");
        alBuscar((t) => { const [x, y] = donde(n, t); s.style.transform = `translate(${x}px, ${y}px)`; });
        e.className = clase; e.innerHTML = h; e.style.top = dy + "px"; e.style[derecha ? "right" : "left"] = dx + "px"; s.appendChild(e); return e;
      };
      const sigue = (c, n) => { alBuscar((x) => { const [a, b] = donde(n, x); c.setAttribute("cx", a); c.setAttribute("cy", b); }); return c; };   // un círculo SVG
      const teclea = (el, txt, t, d) => { el.textContent = ""; alBuscar((x) => { el.textContent = txt.slice(0, Math.round(txt.length * Math.min(1, Math.max(0, (x - t) / d)))); }); };
      const letrero = (y, cifra, tam, linea) => pon(`<div class="bloque-g" style="top:${y}px"><div class="cifra num" style="font-size:${tam}px;line-height:${linea ? 0.84 : 0.98}">${cifra}</div>` +
        (linea ? `<div class="linea"><span>${linea}</span></div>` : "") + "</div>");
