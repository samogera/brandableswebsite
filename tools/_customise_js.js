class Component extends DCLogic {
  constructor(p) { super(p); this.state = { prod: 'polo', cat: 'All', logo: '', ar: 1, x: 0.63, y: 0.36, w: 0.15, rot: 0, blend: true, method: 'Embroidery', spot: 'left', err: '', note: '' }; }
  P() {
    const E = 'Embroidery', S = 'Screen printing', D = 'DTF printing', L = 'Laser engraving';
    const P = [
      ['chef', 'Chef uniforms', 'Apparel', '0eeaa5d44961ffe81645c6514abd56d3', [E, S, D]],
      ['clean', 'Cleaning uniforms', 'Apparel', '900682e031b9ffbaaba7161e427eeeaf', [E, S, D]],
      ['suit', 'Suits', 'Apparel', '49242acb1d1bf195b3f554e489bc851c', [E]],
      ['hoodie', 'Hoodies and jumpers', 'Apparel', '47744706fe1cb9b641f4af4043849c79', [E, S, D]],
      ['umbrella', 'Umbrellas', 'Merchandise', '9849e2f4f1726531035a5e73aab3fd97', [S, D]],
      ['cap', 'Caps', 'Merchandise', 'cec31e7fd6a04c1f683d0413bc52ba00', [E, S, D]],
      ['khaki', 'Khaki bags', 'Bags', '29f3fdf5600632d7e0fb95c6112ce42c', [E, S, D]],
      ['backpack', 'Backpacks', 'Bags', '772d469cfb425d64af31423c21264757', [E, S, D]],
      ['book', 'Books', 'Stationery', 'b2e26ac06052a884a2186b408e89e251', [S]],
      ['dpen', 'Desktop pens', 'Stationery', '6b59e35c2c2e43870ef48a25bf0f9898', [L]],
      ['grocery', 'Grocery bags', 'Bags', 'b516a2a7239a77775f3bb871560e5d0c', [S]],
      ['polo', 'Polo T-shirts', 'Apparel', '3245c51a3a19f6648df6b765888a5405', [E, S, D]],
      ['vneck', 'V-neck T-shirts', 'Apparel', 'c1779de5de8834ac725e019e50d2cffc', [E, S, D]],
      ['round', 'Round-neck T-shirts', 'Apparel', 'b3e7722358c7d36e14e15a0b8d2c563a', [E, S, D]],
      ['shirt', 'Shirts and blouses', 'Apparel', 'a03e9c0b0408fd3dec7d445eb02d159c', [E, D]],
      ['tote', 'Tote bags', 'Bags', '94a912467e3e117d74d828f417a88173', [S, D]],
      ['sling', 'Sling bags', 'Bags', '02696893341d32cc1499ace3156b09b6', [E, S, D]],
      ['diary', 'Branded diaries', 'Stationery', '3acef458416ff4e2d71f791b2284fd1e', [L, S]],
      ['notebook', 'Notebooks', 'Stationery', 'dde564d08f0e1b14bfa55143bb7294f9', [L, S]],
      ['pen', 'Pens', 'Stationery', '4bc687a2f6abe671ec5aa875518dfb3f', [L, S]],
      ['tracksuit', 'Tracksuits', 'Apparel', '4360240def8c28bbca6a6179c3a66d41', [E, S, D]],
      ['hoodie2', 'Hoodies', 'Apparel', '9fee8d1dfdf81924a20dbd1a34324a09', [E, S, D]],
      ['gloves', 'Gloves', 'Apparel', '86199b11082b86e9b9d90c7539a353dd', [E, D]],
      ['beanie', 'Beanies', 'Merchandise', '594fd57850b5d6b6ede41bf1a6e42ce2', [E]],
      ['bottle', 'Water bottles', 'Merchandise', '5b1d401a7f369fb6f7c02e6699ee55a3', [L, S]],
      ['waistbag', 'Waist bags', 'Bags', 'c9e9150584623153a6fe7b8ec5b22c3f', [E, S, D]],
      ['boxfile', 'Box files', 'Stationery', 'b5c990cf9d594bf378564fe4c84f8081', [S]],
      ['scarf', 'Scarves', 'Apparel', '6aab83bff99712ba1b08ef3ce7ccb5c8', [E]],
      ['shorts', 'Shorts', 'Apparel', 'efb69267d6520197e7b8ddc6ac97d9f0', [E, S, D]],
      ['socks', 'Socks', 'Apparel', '463471355798eb044ecb7117131f0c61', [E, D]],
      ['shoes', 'Shoes', 'Apparel', '3c21ecac3dd60ae985c2f004b5f86227', [E, D]],
      ['laptopbag', 'Laptop bags', 'Bags', 'f8e6139c66e704942b2563bc765f9201', [E, S, D]],
      ['clipboard', 'Clipboards', 'Stationery', '36dc20e20284a7a1fc106b3929d1082d', [S, L]],
      ['keychain', 'Keychains', 'Merchandise', '5dff1447b41d9a0628022183ecc7cbed', [L]],
      ['curtain', 'Curtains', 'Merchandise', '6c2fed2676d758354494222a7e193a4f', [S, D]],
      ['watch', 'Watches', 'Electronics', '6113fdab53e66c02280510788806dc1c', [L]],
      ['controllers', 'Gaming controllers', 'Electronics', '6ce6b8e085de247886b23e4c4d0e0c6d', [D, L]],
      ['pccase', 'PC cases', 'Electronics', '4934d70c061d54564e908e852fdcb603', [L, S]],
      ['jacket', 'Jackets', 'Apparel', '673270eef90e5eab4a8351ee0f5274a2', [E, S, D]],
      ['slippers', 'Slippers', 'Apparel', 'fc4b7d062a459365ecacf79395d189ba', [E, D]],
      ['pencil', 'Pencils', 'Stationery', '9e815442099b1e94406689326cf3df38', [S, L]],
      ['mug', 'Coffee mugs', 'Merchandise', 'f23a5bce32e323825c3b12a513554b72', [S, L]],
      ['sunglasses', 'Sunglasses', 'Merchandise', 'cf50953f59bdc67e74cea0d2c0fb4250', [S, L]],
      ['earbudcase', 'Earbud cases', 'Electronics', 'ef5bc1e7ee1077ce0603b0fa795ddced', [D, L]],
      ['tabletcase', 'Tablet cases', 'Electronics', 'f64b281a80d9604f49eecd2c9577ed59', [D, L]],
      ['bandana', 'Bandanas', 'Apparel', '3f3bf7dba5b2fbead5003af9417f67ef', [S, D]],
      ['suitcase', 'Suitcases', 'Bags', 'dcfe4030ce74dbb5ceb450814c4114dd', [S, D, L]],
      ['wallet', 'Wallets', 'Merchandise', 'b777cad38a8dd0ebd5ab8ffe942d2d68', [L, E]],
      ['speaker', 'Speakers', 'Electronics', 'd7f9292d44d338a10a86d214c6525a40', [L, S]],
      ['phone', 'Phone cases', 'Electronics', '063d4e019c2e8fbfe85dbe86d64f00c0', [L, D]]
    return P;
  }
  spots(p) {
    return p && p[2] === 'Apparel'
      ? [['left', 'Left chest', 0.63, 0.36, 0.15], ['centre', 'Centre chest', 0.5, 0.42, 0.32], ['right', 'Right chest', 0.37, 0.36, 0.15]]
      : [['centre', 'Centre', 0.5, 0.5, 0.32], ['small', 'Small', 0.5, 0.5, 0.18], ['large', 'Large', 0.5, 0.5, 0.52]];
  }
  pickProd(k) {
    const p = this.P().find((x) => x[0] === k); if (!p) return;
    const s = this.spots(p)[0];
    this.setState({ prod: k, method: p[4][0], spot: s[0], x: s[2], y: s[3], w: s[4], rot: 0, note: '' });
  }
  componentDidMount() {
    try { const k = new URLSearchParams(window.location.search).get('item'); if (k) this.pickProd(k); } catch (e) {}
    const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
    let drag = null;
    document.addEventListener('pointerdown', (e) => {
      const logo = e.target.closest && e.target.closest('#czLogo'); const stage = document.getElementById('czStage');
      if (!logo || !stage) return;
      e.preventDefault();
      drag = { mode: e.target.classList.contains('cz-h') ? 'size' : 'move', r: stage.getBoundingClientRect(), sx: e.clientX, sy: e.clientY, x0: this.state.x, y0: this.state.y };
      try { logo.focus({ preventScroll: true }); } catch (er) {}
    });
    document.addEventListener('pointermove', (e) => {
      if (!drag) return;
      const r = drag.r;
      if (drag.mode === 'move') {
        this.setState({ x: clamp(drag.x0 + (e.clientX - drag.sx) / r.width, 0, 1), y: clamp(drag.y0 + (e.clientY - drag.sy) / r.height, 0, 1), spot: '' });
      } else {
        const cx = r.left + this.state.x * r.width, cy = r.top + this.state.y * r.height, ar = this.state.ar || 1;
        const d = Math.hypot(e.clientX - cx, e.clientY - cy);
        this.setState({ w: clamp((2 * d / Math.sqrt(1 + 1 / (ar * ar))) / r.width, 0.05, 0.85), spot: '' });
      }
    });
    const end = () => { drag = null; };
    document.addEventListener('pointerup', end); document.addEventListener('pointercancel', end);
    document.addEventListener('keydown', (e) => {
      if (!document.activeElement || document.activeElement.id !== 'czLogo') return;
      const step = e.shiftKey ? 0.05 : 0.01, k = e.key;
      const mv = { ArrowLeft: [-step, 0], ArrowRight: [step, 0], ArrowUp: [0, -step], ArrowDown: [0, step] }[k];
      if (!mv) return;
      e.preventDefault();
      this.setState({ x: clamp(this.state.x + mv[0], 0, 1), y: clamp(this.state.y + mv[1], 0, 1), spot: '' });
    });
  }
  current() { const P = this.P(); return P.find((x) => x[0] === this.state.prod) || P[0]; }
  message() {
    const p = this.current(), st = this.state;
    const where = { left: 'on the left chest', right: 'on the right chest', centre: p[2] === 'Apparel' ? 'on the centre chest' : 'in the centre', small: 'small, in the centre', large: 'large, in the centre' }[st.spot] || 'where shown in the mockup';
    return 'Hi Brandables, I made a mockup on your website: ' + p[1] + ', ' + st.method.toLowerCase() + ', logo ' + where + '. Please send me a quote.';
  }
  makeMockup(cb) {
    const st = this.state, p = this.current();
    if (!st.logo) { this.setState({ err: 'Upload your logo first.' }); return; }
    const S = 1200, F = 96, cv = document.createElement('canvas'); cv.width = S; cv.height = S + F;
    const ctx = cv.getContext('2d');
    const load = (src) => new Promise((ok, no) => { const im = new Image(); im.onload = () => ok(im); im.onerror = no; im.src = src; });
    Promise.all([load(document.querySelector('.cz-prod').currentSrc || document.querySelector('.cz-prod').src), load(st.logo)]).then(([pi, li]) => {
      ctx.fillStyle = '#FFFFFF'; ctx.fillRect(0, 0, S, S);
      ctx.drawImage(pi, 0, 0, S, S);
      ctx.save(); ctx.translate(st.x * S, st.y * S); ctx.rotate(st.rot * Math.PI / 180);
      ctx.globalCompositeOperation = st.blend ? 'multiply' : 'source-over';
      const lw = st.w * S, lh = lw / (st.ar || 1);
      ctx.drawImage(li, -lw / 2, -lh / 2, lw, lh); ctx.restore();
      ctx.fillStyle = '#0B1654'; ctx.fillRect(0, S, S, F);
      ctx.fillStyle = '#FFFFFF'; ctx.font = '500 32px Outfit, system-ui, sans-serif'; ctx.textBaseline = 'middle';
      ctx.fillText(p[1] + '  ·  ' + st.method, 44, S + F / 2);
      ctx.textAlign = 'right'; ctx.fillStyle = '#C6CBE6'; ctx.font = '400 28px Outfit, system-ui, sans-serif';
      ctx.fillText('Mockup · brandables.africa', S - 44, S + F / 2);
      cv.toBlob((b) => cb(b), 'image/png');
    }).catch(() => this.setState({ err: 'We could not create the mockup. Please try another image.' }));
  }
  saveFile(blob) {
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'brandables-mockup-' + this.state.prod + '.png';
    document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  }
  renderVals() {
    const st = this.state, P = this.P(), p = this.current(), hasLogo = !!st.logo;
    const on = 'border:0;background:#0B1654;color:#FFFFFF', off = 'border:1px solid #E1E2EA;background:#FFFFFF;color:#0B1654';
    const cats = ['All', 'Apparel', 'Bags', 'Merchandise', 'Stationery', 'Electronics'];
    return {
      prodImg: '/_blob/' + p[3], prodAlt: 'Preview of ' + p[1].toLowerCase(), prodName: p[1],
      hasLogo, noLogo: !hasLogo, logo: st.logo,
      logoStyle: 'left:' + (st.x * 100).toFixed(2) + '%;top:' + (st.y * 100).toFixed(2) + '%;width:' + (st.w * 100).toFixed(2) + '%;transform:translate(-50%,-50%) rotate(' + st.rot + 'deg);mix-blend-mode:' + (st.blend ? 'multiply' : 'normal'),
      hint: hasLogo ? 'Drag the logo to move it. Pull the red dot to resize.' : 'Choose a product, then upload your logo to see it in place.',
      upLabel: hasLogo ? 'Replace logo' : 'Upload logo',
      hasErr: !!st.err, err: st.err, hasNote: !!st.note, note: st.note,
      onFile: (e) => {
        const f = e.target.files && e.target.files[0]; if (!f) return;
        if (!/^image\//.test(f.type)) { this.setState({ err: 'Please choose an image file: PNG, JPG or SVG.' }); return; }
        if (f.size > 10 * 1024 * 1024) { this.setState({ err: 'That file is over 10 MB. Please use a smaller version of your logo.' }); return; }
        const rd = new FileReader();
        rd.onload = () => { const url = rd.result, im = new Image(); im.onload = () => this.setState({ logo: url, ar: (im.naturalWidth || 1) / (im.naturalHeight || 1) || 1, err: '', note: '' }); im.onerror = () => this.setState({ err: 'We could not read that image. Try a PNG or JPG.' }); im.src = url; };
        rd.readAsDataURL(f);
        try { e.target.value = ''; } catch (er) {}
      },
      removeLogo: () => this.setState({ logo: '', err: '', note: '' }),
      blendOn: st.blend ? 'true' : 'false',
      swStyle: 'background:' + (st.blend ? '#0B1654' : '#D7D9E3'),
      knobStyle: 'position:absolute;top:3px;left:' + (st.blend ? 21 : 3) + 'px;width:20px;height:20px;border-radius:10px;background:#FFFFFF;transition:left .2s',
      toggleBlend: () => this.setState({ blend: !st.blend }),
      cats: cats.map((c) => ({ label: c, on: st.cat === c ? 'true' : 'false', style: st.cat === c ? on : off, pick: () => this.setState({ cat: c }) })),
      prods: P.filter((x) => st.cat === 'All' || x[2] === st.cat).map((x) => ({ name: x[1], img: '/_blob/' + x[3], on: x[0] === p[0] ? 'true' : 'false', style: x[0] === p[0] ? 'border:2px solid #0B1654' : 'border:1px solid #E6E7EE', pick: () => this.pickProd(x[0]) })),
      spots: this.spots(p).map((s) => ({ label: s[1], on: st.spot === s[0] ? 'true' : 'false', style: st.spot === s[0] ? on : off, pick: () => this.setState({ spot: s[0], x: s[2], y: s[3], w: s[4] }) })),
      wPct: String(Math.round(st.w * 100)), rot: String(st.rot),
      setW: (e) => this.setState({ w: (+e.target.value || 15) / 100, spot: '' }),
      setRot: (e) => this.setState({ rot: +e.target.value || 0 }),
      methods: p[4].map((m) => ({ label: m, on: st.method === m ? 'true' : 'false', style: st.method === m ? on : off, pick: () => this.setState({ method: m }) })),
      actStyle: hasLogo ? '' : 'opacity:.5',
      download: () => this.makeMockup((b) => { this.saveFile(b); this.setState({ note: 'Mockup saved to your downloads.', err: '' }); }),
      sendWa: () => {
        if (!st.logo) { this.setState({ err: 'Upload your logo first.' }); return; }
        const url = 'https://wa.me/254737949493?text=' + encodeURIComponent(this.message() + ' I am attaching the mockup.');
        const win = window.open('', '_blank');
        this.makeMockup((b) => {
          this.saveFile(b);
          this.setState({ note: 'Mockup saved. Attach it in the WhatsApp chat that just opened.', err: '' });
          if (win) win.location.href = url; else window.location.href = url;
        });
      },
      toQuote: () => { try { window.sessionStorage.setItem('brandables-start', 'custom:' + p[1] + ' with my logo, ' + st.method.toLowerCase()); } catch (e) {} }
    };
  }
}
