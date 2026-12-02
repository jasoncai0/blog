---
title: "鹈鹕骑行上海外滩（Three.js 高模运镜版）：37.7 万面 PBR 与五机位导演系统"
date: 2026-12-02T13:10:00+08:00
summary: "使用 Google Gemini 4 Carbon（Medium 档位 / Medium 思考深度）基于 Three.js r170 构建的 377,004 三角面上海外滩鹈鹕骑行 3D 运镜版，集成 PBR 清漆材质、IBL 环境反射、2048px 实时软阴影、UnrealBloom 霓虹辉光与五机位平滑运镜。"
description: "鹈鹕测试（Pelican Benchmark）上海外滩 Three.js 高模 PBR 运镜版实测：37.7 万三角面、36 辐 3X 交叉编轮、52 节动态链条与双侧外滩建模拆解。"
tags:
  - pelican-test
  - evaluation
  - codegen
  - game-dev
---

这篇是 [2D Canvas 视差版外滩鹈鹕骑行](/posts/pelican-bund-shanghai.html) 的高面数三维升级实测，由 Google Gemini 4 Carbon 在 Medium 档位与 Medium 思考深度下基于 Three.js r170 构建。整套场景共 377,004 个三角面，启用 PBR 清漆材质、IBL 环境光反射、2048x2048 实时软阴影与 `UnrealBloomPass` 辉光后处理，支持五机位导演平滑运镜与 `OrbitControls` 360° 阻尼微距检视。

## 在线 3D 演示与机位切换

默认开启「导演运镜」，每 6.5 秒在五个机位间平滑过渡。可随时切换「微距追轮」「反打万国建筑」等固定机位，切换「黄昏 / 夜景 / 午后」光照，或在画面上按住拖拽自由环绕、滚轮放大微距查看 36 根交叉轮辐、52 节传动链条与双弹簧皮座，点击画布触发车铃。

<div class="p3d-embed" translate="no">
  <style>
    .p3d-embed {
      margin: 20px 0 28px;
      padding: 14px 16px 12px;
      background: var(--paper-2, #ececec);
      border: 1px solid var(--rule, rgba(45, 49, 66, 0.12));
      border-radius: 10px;
    }
    .p3d-bar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding-bottom: 10px;
      margin-bottom: 12px;
      border-bottom: 1px solid var(--rule, rgba(45, 49, 66, 0.12));
      font-size: 12px;
      line-height: 1.4;
    }
    .p3d-group {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 5px;
    }
    .p3d-btn {
      appearance: none;
      border: 1px solid var(--rule, rgba(45, 49, 66, 0.18));
      background: var(--paper, #f5f5f5);
      color: var(--ink, #2d3142);
      border-radius: 6px;
      padding: 4px 8px;
      font: inherit;
      font-size: 12px;
      cursor: pointer;
      transition: background 0.15s ease, color 0.15s ease, border-color 0.15s ease;
    }
    .p3d-btn:hover {
      border-color: var(--accent, #bf4520);
      color: var(--accent, #bf4520);
    }
    .p3d-btn[data-active="true"] {
      background: var(--accent, #bf4520);
      border-color: var(--accent, #bf4520);
      color: #ffffff;
    }
    .p3d-speed {
      display: inline-flex;
      align-items: center;
      gap: 5px;
      color: var(--muted, #4f5d75);
    }
    .p3d-speed input[type="range"] {
      width: 72px;
      accent-color: var(--accent, #bf4520);
      cursor: pointer;
    }
    .p3d-mono {
      font-family: var(--mono, ui-monospace, monospace);
      font-variant-numeric: tabular-nums;
      color: var(--ink, #2d3142);
    }
    .p3d-stage-wrap {
      position: relative;
      width: 100%;
    }
    .p3d-canvas {
      display: block;
      width: 100%;
      height: 410px;
      border-radius: 8px;
      cursor: grab;
      user-select: none;
      touch-action: none;
      -webkit-tap-highlight-color: transparent;
    }
    .p3d-canvas:active {
      cursor: grabbing;
    }
    .p3d-hud {
      pointer-events: none;
      position: absolute;
      left: 12px;
      top: 10px;
      padding: 4px 10px;
      border-radius: 5px;
      background: rgba(12, 16, 26, 0.54);
      color: rgba(255, 255, 255, 0.94);
      font-family: var(--mono, ui-monospace, monospace);
      font-size: 11.5px;
      backdrop-filter: blur(4px);
    }
    .p3d-poly {
      pointer-events: none;
      position: absolute;
      right: 12px;
      top: 10px;
      padding: 4px 9px;
      border-radius: 5px;
      background: rgba(12, 16, 26, 0.48);
      color: #6ee7b7;
      font-family: var(--mono, ui-monospace, monospace);
      font-size: 11.5px;
      backdrop-filter: blur(4px);
    }
    .p3d-hint {
      pointer-events: none;
      position: absolute;
      right: 12px;
      bottom: 10px;
      padding: 3px 8px;
      border-radius: 5px;
      background: rgba(12, 16, 26, 0.44);
      color: rgba(255, 255, 255, 0.86);
      font-size: 11.5px;
    }
    .p3d-foot {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      margin-top: 8px;
      font-size: 12px;
      color: var(--muted, #4f5d75);
    }
  </style>

  <div class="p3d-bar">
    <div class="p3d-group">
      <button type="button" class="p3d-btn p3d-cam" data-cam="director" data-active="true">导演运镜</button>
      <button type="button" class="p3d-btn p3d-cam" data-cam="bund" data-active="false">侧跟陆家嘴</button>
      <button type="button" class="p3d-btn p3d-cam" data-cam="low" data-active="false">微距追轮</button>
      <button type="button" class="p3d-btn p3d-cam" data-cam="reverse" data-active="false">反打万国建筑</button>
      <button type="button" class="p3d-btn p3d-cam" data-cam="drone" data-active="false">江面航拍</button>
      <button type="button" class="p3d-btn p3d-cam" data-cam="pov" data-active="false">骑行跟肩</button>
    </div>
    <div class="p3d-group">
      <button type="button" class="p3d-btn p3d-mode" data-mode="twilight" data-active="true">黄昏</button>
      <button type="button" class="p3d-btn p3d-mode" data-mode="night" data-active="false">夜景</button>
      <button type="button" class="p3d-btn p3d-mode" data-mode="day" data-active="false">午后</button>
      <label class="p3d-speed">
        <input id="p3d-speed" type="range" min="0.4" max="2.2" step="0.1" value="1.0" />
        <span id="p3d-speed-label" class="p3d-mono" style="min-width:46px;">18km/h</span>
      </label>
      <button type="button" id="p3d-bell" class="p3d-btn" title="点击画面也可以按铃">按铃</button>
      <button type="button" id="p3d-pause" class="p3d-btn">暂停</button>
    </div>
  </div>

  <div class="p3d-stage-wrap">
    <canvas id="p3d-stage" class="p3d-canvas" aria-label="Three.js 高面数 PBR 鹈鹕骑行上海外滩动画"></canvas>
    <div id="p3d-hud" class="p3d-hud">REC ● 导演运镜 · 01 侧跟陆家嘴 (32mm)</div>
    <div id="p3d-poly" class="p3d-poly">Three.js PBR + Bloom 初始化…</div>
    <div class="p3d-hint">拖拽 360° 阻尼环绕 · 滚轮微距缩放 · 点击按铃</div>
  </div>

  <div class="p3d-foot">
    <span>鹈鹕测试 3D 高模版 · Gemini 4 Carbon (Medium 档位 / Medium 思考深度) · Three.js r170 PBR + Bloom</span>
    <span id="p3d-telemetry" class="p3d-mono">踏频 62 RPM · 36 辐 3X 编轮 + 52 节动态链条 + 实时软阴影</span>
  </div>

  <script src="/vendor/three-r170-bloom.min.js"></script>
  <script>
    (() => {
      if (!window.THREE) return;
      const THREE = window.THREE;
      const canvas = document.getElementById('p3d-stage');
      if (!canvas) return;

      const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
      renderer.toneMapping = THREE.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.12;
      renderer.shadowMap.enabled = true;
      renderer.shadowMap.type = THREE.PCFSoftShadowMap;

      const scene = new THREE.Scene();
      scene.fog = new THREE.FogExp2(0x7c4c58, 0.0058);

      const pmrem = new THREE.PMREMGenerator(renderer);
      scene.environment = pmrem.fromScene(new THREE.RoomEnvironment(), 0.04).texture;
      scene.environmentIntensity = 0.55;

      const camera = new THREE.PerspectiveCamera(46, 2.0, 0.12, 380);
      const controls = new THREE.OrbitControls(camera, canvas);
      controls.enableDamping = true;
      controls.dampingFactor = 0.07;
      controls.enablePan = false;
      controls.minDistance = 0.9;
      controls.maxDistance = 32.0;
      controls.maxPolarAngle = Math.PI * 0.495;
      controls.enabled = true;

      const composer = new THREE.EffectComposer(renderer);
      const renderPass = new THREE.RenderPass(scene, camera);
      const bloomPass = new THREE.UnrealBloomPass(new THREE.Vector2(800, 410), 0.36, 0.58, 0.86);
      const outputPass = new THREE.OutputPass();
      composer.addPass(renderPass);
      composer.addPass(bloomPass);
      composer.addPass(outputPass);

      const _quat = new THREE.Quaternion();
      const _euler = new THREE.Euler();
      const _pos = new THREE.Vector3();
      const _scl = new THREE.Vector3();

      function trs(x=0, y=0, z=0, rx=0, ry=0, rz=0, sx=1, sy=1, sz=1) {
        _euler.set(rx, ry, rz);
        _quat.setFromEuler(_euler);
        _pos.set(x, y, z);
        _scl.set(sx, sy, sz);
        return new THREE.Matrix4().compose(_pos, _quat, _scl);
      }

      function tubeBetween(p0, p1, rBot, rTop, radialSegs = 14) {
        const v0 = new THREE.Vector3(...p0), v1 = new THREE.Vector3(...p1);
        const dir = new THREE.Vector3().subVectors(v1, v0);
        const len = dir.length();
        const geo = new THREE.CylinderGeometry(rTop, rBot, len, radialSegs, 1, false);
        const mid = new THREE.Vector3().addVectors(v0, v1).multiplyScalar(0.5);
        const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize());
        geo.applyMatrix4(new THREE.Matrix4().compose(mid, q, new THREE.Vector3(1, 1, 1)));
        return geo;
      }

      class BatchCollector {
        constructor() { this.buckets = new Map(); }
        add(geo, mat, matrix = null) {
          const g = geo.index ? geo.toNonIndexed() : geo.clone();
          if (matrix) g.applyMatrix4(matrix);
          if (!g.attributes.normal) g.computeVertexNormals();
          if (!this.buckets.has(mat)) this.buckets.set(mat, []);
          this.buckets.get(mat).push(g);
        }
        buildGroup(castShadow = true, receiveShadow = true) {
          const group = new THREE.Group();
          for (const [mat, list] of this.buckets.entries()) {
            let totalVerts = 0;
            for (const g of list) totalVerts += g.attributes.position.count;
            const posArr = new Float32Array(totalVerts * 3);
            const normArr = new Float32Array(totalVerts * 3);
            let offset = 0;
            for (const g of list) {
              posArr.set(g.attributes.position.array, offset);
              normArr.set(g.attributes.normal.array, offset);
              offset += g.attributes.position.count * 3;
              g.dispose();
            }
            const merged = new THREE.BufferGeometry();
            merged.setAttribute('position', new THREE.BufferAttribute(posArr, 3));
            merged.setAttribute('normal', new THREE.BufferAttribute(normArr, 3));
            const mesh = new THREE.Mesh(merged, mat);
            mesh.castShadow = castShadow && !mat.emissiveIntensity;
            mesh.receiveShadow = receiveShadow;
            group.add(mesh);
          }
          return group;
        }
      }

      const MAT = {
        emeraldEnamel: new THREE.MeshPhysicalMaterial({
          color: 0x136e62, roughness: 0.22, metalness: 0.18, clearcoat: 1.0, clearcoatRoughness: 0.08
        }),
        darkEmerald: new THREE.MeshPhysicalMaterial({
          color: 0x0d4f46, roughness: 0.28, metalness: 0.15, clearcoat: 0.85
        }),
        lugGold: new THREE.MeshStandardMaterial({ color: 0xe0b65a, roughness: 0.22, metalness: 0.88 }),
        chrome: new THREE.MeshStandardMaterial({ color: 0xe8eef5, roughness: 0.12, metalness: 0.94 }),
        darkSteel: new THREE.MeshStandardMaterial({ color: 0x383e48, roughness: 0.38, metalness: 0.78 }),
        rubber: new THREE.MeshStandardMaterial({ color: 0x1b1e24, roughness: 0.85, metalness: 0.04 }),
        creamTire: new THREE.MeshStandardMaterial({ color: 0xdcceB4, roughness: 0.65, metalness: 0.05 }),
        leather: new THREE.MeshPhysicalMaterial({ color: 0x6e3d20, roughness: 0.42, metalness: 0.05, clearcoat: 0.25 }),
        rattan: new THREE.MeshStandardMaterial({ color: 0xc58e50, roughness: 0.68, metalness: 0.04 }),
        rattanDark: new THREE.MeshStandardMaterial({ color: 0x8e5d2b, roughness: 0.72, metalness: 0.04 }),
        coffeeCup: new THREE.MeshStandardMaterial({ color: 0xf5f0e6, roughness: 0.45 }),
        coffeeSleeve: new THREE.MeshStandardMaterial({ color: 0xc27242, roughness: 0.75 }),
        kraftBag: new THREE.MeshStandardMaterial({ color: 0xd6a468, roughness: 0.78 }),
        pelicanWhite: new THREE.MeshPhysicalMaterial({
          color: 0xf8fafd, roughness: 0.46, metalness: 0.02, sheen: 0.65, sheenRoughness: 0.45, sheenColor: new THREE.Color(0xffffff)
        }),
        pelicanCream: new THREE.MeshPhysicalMaterial({
          color: 0xe8edf5, roughness: 0.48, sheen: 0.5, sheenColor: new THREE.Color(0xfff8ee)
        }),
        wingTipDark: new THREE.MeshStandardMaterial({ color: 0x3c4656, roughness: 0.52 }),
        beakUpper: new THREE.MeshPhysicalMaterial({ color: 0xf4b960, roughness: 0.32, clearcoat: 0.45 }),
        beakHook: new THREE.MeshPhysicalMaterial({ color: 0xe66e28, roughness: 0.28, clearcoat: 0.55 }),
        pouchOrange: new THREE.MeshPhysicalMaterial({
          color: 0xf28222, roughness: 0.38, sheen: 0.45, sheenColor: new THREE.Color(0xffb266)
        }),
        legOrange: new THREE.MeshStandardMaterial({ color: 0xee8424, roughness: 0.42 }),
        webOrange: new THREE.MeshStandardMaterial({ color: 0xf6983c, roughness: 0.46, side: THREE.DoubleSide }),
        eyeRing: new THREE.MeshStandardMaterial({ color: 0xffcf58, roughness: 0.35 }),
        eyeCornea: new THREE.MeshPhysicalMaterial({ color: 0x11161d, roughness: 0.04, clearcoat: 1.0 }),
        scarfRed: new THREE.MeshPhysicalMaterial({
          color: 0xd82e42, roughness: 0.36, sheen: 0.8, sheenColor: new THREE.Color(0xff7a8a), side: THREE.DoubleSide
        }),
        headlampGlow: new THREE.MeshStandardMaterial({ color: 0xfff6cc, emissive: 0xffe898, emissiveIntensity: 2.2 }),
        taillightGlow: new THREE.MeshStandardMaterial({ color: 0xff3248, emissive: 0xff2238, emissiveIntensity: 2.0 }),
        amberReflector: new THREE.MeshStandardMaterial({ color: 0xff9820, emissive: 0xff7b10, emissiveIntensity: 0.9, roughness: 0.2 }),

        asphalt: new THREE.MeshStandardMaterial({ color: 0x2c3038, roughness: 0.86, metalness: 0.06 }),
        bikeLane: new THREE.MeshStandardMaterial({ color: 0x2e4250, roughness: 0.78, metalness: 0.06 }),
        roadLine: new THREE.MeshStandardMaterial({ color: 0xeef2f7, roughness: 0.5 }),
        sidewalk: new THREE.MeshStandardMaterial({ color: 0x9c968c, roughness: 0.76 }),
        granite: new THREE.MeshStandardMaterial({ color: 0xb2a89a, roughness: 0.68 }),
        stoneBase: new THREE.MeshStandardMaterial({ color: 0xa49886, roughness: 0.72 }),
        stoneMain: new THREE.MeshStandardMaterial({ color: 0xc2b5a0, roughness: 0.64 }),
        stoneTrim: new THREE.MeshStandardMaterial({ color: 0xd6cab6, roughness: 0.56 }),
        copperPatina: new THREE.MeshStandardMaterial({ color: 0x2b856c, roughness: 0.42, metalness: 0.35 }),
        castIron: new THREE.MeshStandardMaterial({ color: 0x20262e, roughness: 0.42, metalness: 0.68 }),
        bark: new THREE.MeshStandardMaterial({ color: 0x5c4d3e, roughness: 0.88 }),
        foliage: new THREE.MeshStandardMaterial({ color: 0x4b7348, roughness: 0.76 }),
        foliageLit: new THREE.MeshStandardMaterial({ color: 0x628c56, roughness: 0.74 }),
        lampGlobe: new THREE.MeshStandardMaterial({ color: 0xfff4d2, emissive: 0xffcf76, emissiveIntensity: 1.85, roughness: 0.2 }),
        heritageWin: new THREE.MeshStandardMaterial({ color: 0xffe09c, emissive: 0xffbd59, emissiveIntensity: 1.35, roughness: 0.25 }),
        winFrame: new THREE.MeshStandardMaterial({ color: 0x524a42, roughness: 0.65 }),

        pudongBase: new THREE.MeshStandardMaterial({ color: 0x2c3a54, roughness: 0.32, metalness: 0.62 }),
        pudongSteel: new THREE.MeshStandardMaterial({ color: 0x9aa8bc, roughness: 0.28, metalness: 0.78 }),
        glassTower: new THREE.MeshPhysicalMaterial({ color: 0x3b6894, roughness: 0.14, metalness: 0.72, clearcoat: 0.8 }),
        pearlPink: new THREE.MeshStandardMaterial({ color: 0xff5ca8, emissive: 0xf43b94, emissiveIntensity: 1.65, roughness: 0.22 }),
        cyanNeon: new THREE.MeshStandardMaterial({ color: 0x7ae8ff, emissive: 0x38d2ff, emissiveIntensity: 1.85 }),
        goldNeon: new THREE.MeshStandardMaterial({ color: 0xffda78, emissive: 0xffb838, emissiveIntensity: 1.55 }),
        officeWin: new THREE.MeshStandardMaterial({ color: 0xffe4a8, emissive: 0xffc668, emissiveIntensity: 1.15 }),
        beaconRed: new THREE.MeshStandardMaterial({ color: 0xff4458, emissive: 0xff1e38, emissiveIntensity: 2.5 })
      };

      function makeCanvasTex(w, h, fn) {
        const c = document.createElement('canvas');
        c.width = w; c.height = h;
        fn(c.getContext('2d'), w, h);
        const t = new THREE.CanvasTexture(c);
        t.colorSpace = THREE.SRGBColorSpace;
        t.anisotropy = 4;
        return t;
      }

      const signTexture = makeCanvasTex(512, 256, (cx, w, h) => {
        cx.fillStyle = '#f4f6fa'; cx.fillRect(0, 0, w, 60);
        cx.fillStyle = '#1f8a5b'; cx.fillRect(18, 16, 108, 28);
        cx.fillStyle = '#c93b2b'; cx.fillRect(w - 126, 16, 108, 28);
        cx.fillStyle = '#ffffff'; cx.font = 'bold 20px sans-serif'; cx.textAlign = 'center';
        cx.fillText('北 N', 72, 37); cx.fillText('南 S', w - 72, 37);
        cx.fillStyle = '#263040'; cx.font = 'bold 22px "PingFang SC", sans-serif';
        cx.fillText('外滩 BUND', w / 2, 38);
        cx.fillStyle = '#1650a2'; cx.fillRect(0, 60, w, h - 60);
        cx.strokeStyle = 'rgba(255,255,255,0.85)'; cx.lineWidth = 5;
        cx.strokeRect(12, 72, w - 24, h - 84);
        cx.fillStyle = '#ffffff'; cx.font = 'bold 74px "PingFang SC", "Microsoft YaHei", sans-serif';
        cx.fillText('中山东一路', w / 2, 164);
        cx.font = 'bold 32px sans-serif';
        cx.fillText('ZHONGSHAN E. 1ST RD', w / 2, 218);
      });

      const clockTexture = makeCanvasTex(256, 256, (cx, w, h) => {
        cx.fillStyle = '#322b24'; cx.fillRect(0, 0, w, h);
        cx.fillStyle = '#fff0bd'; cx.beginPath(); cx.arc(128, 128, 108, 0, Math.PI * 2); cx.fill();
        cx.strokeStyle = '#4a3520'; cx.lineWidth = 9; cx.stroke();
        for (let i = 0; i < 12; i++) {
          const a = (i / 12) * Math.PI * 2;
          cx.lineWidth = (i % 3 === 0) ? 8 : 4;
          cx.beginPath();
          cx.moveTo(128 + Math.cos(a)*76, 128 + Math.sin(a)*76);
          cx.lineTo(128 + Math.cos(a)*98, 128 + Math.sin(a)*98);
          cx.stroke();
        }
        cx.lineWidth = 9; cx.beginPath(); cx.moveTo(128, 128); cx.lineTo(128, 60); cx.stroke();
        cx.lineWidth = 7; cx.beginPath(); cx.moveTo(128, 128); cx.lineTo(178, 144); cx.stroke();
      });

      const signFaceMat = new THREE.MeshStandardMaterial({ map: signTexture, roughness: 0.35 });
      const clockFaceMat = new THREE.MeshStandardMaterial({ map: clockTexture, emissive: 0xffe49c, emissiveMap: clockTexture, emissiveIntensity: 1.25 });

      const skyUniforms = {
        uTopColor: { value: new THREE.Color(0x16204c) },
        uMidColor: { value: new THREE.Color(0x4c386e) },
        uBotColor: { value: new THREE.Color(0xe67c58) }
      };
      const skyDome = new THREE.Mesh(
        new THREE.SphereGeometry(320, 32, 24),
        new THREE.ShaderMaterial({
          side: THREE.BackSide,
          depthWrite: false,
          uniforms: skyUniforms,
          vertexShader: `
            varying vec3 vDir;
            void main() {
              vDir = normalize(position);
              gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
            }
          `,
          fragmentShader: `
            uniform vec3 uTopColor;
            uniform vec3 uMidColor;
            uniform vec3 uBotColor;
            varying vec3 vDir;
            void main() {
              float h = clamp(vDir.y * 2.2, 0.0, 1.0);
              vec3 c = h < 0.38
                ? mix(uBotColor, uMidColor, h / 0.38)
                : mix(uMidColor, uTopColor, (h - 0.38) / 0.62);
              gl_FragColor = vec4(c, 1.0);
            }
          `
        })
      );
      scene.add(skyDome);

      const hemiLight = new THREE.HemisphereLight(0x8892d6, 0x3b2e3a, 1.05);
      scene.add(hemiLight);

      const dirLight = new THREE.DirectionalLight(0xffb480, 2.2);
      dirLight.position.set(-18, 22, 16);
      dirLight.castShadow = true;
      dirLight.shadow.mapSize.set(2048, 2048);
      dirLight.shadow.camera.near = 2;
      dirLight.shadow.camera.far = 75;
      const sc = 16;
      dirLight.shadow.camera.left = -sc; dirLight.shadow.camera.right = sc;
      dirLight.shadow.camera.top = sc;  dirLight.shadow.camera.bottom = -sc;
      dirLight.shadow.bias = -0.0005;
      scene.add(dirLight);

      const TILE_LEN = 40.0;

      function createBundTilePrototype() {
        const bc = new BatchCollector();
        const box = (w,h,d) => new THREE.BoxGeometry(w,h,d);
        const cyl = (rt,rb,h,s=16) => new THREE.CylinderGeometry(rt,rb,h,s);
        const sph = (r,ws=18,hs=14) => new THREE.SphereGeometry(r,ws,hs);

        bc.add(box(9.8, 0.28, TILE_LEN), MAT.sidewalk, trs(-9.1, 0.14, 0));
        bc.add(box(0.30, 0.32, TILE_LEN), MAT.granite, trs(-4.25, 0.16, 0));
        bc.add(box(8.8, 0.12, TILE_LEN), MAT.asphalt, trs(0.15, -0.06, 0));
        bc.add(box(2.9, 0.02, TILE_LEN), MAT.bikeLane, trs(2.65, 0.01, 0));
        bc.add(box(0.11, 0.024, TILE_LEN), MAT.roadLine, trs(1.15, 0.014, 0));
        for (let z = -18; z <= 18; z += 5.0) {
          bc.add(box(0.12, 0.024, 2.4), MAT.roadLine, trs(-1.5, 0.014, z));
        }

        bc.add(box(3.7, 0.95, TILE_LEN), MAT.granite, trs(6.35, 0.475, 0));
        bc.add(box(0.36, 0.12, TILE_LEN), MAT.stoneTrim, trs(7.9, 1.44, 0));
        bc.add(box(0.32, 0.10, TILE_LEN), MAT.stoneBase, trs(7.9, 0.98, 0));
        const balusterLathe = new THREE.LatheGeometry([
          new THREE.Vector2(0.068, 0.00), new THREE.Vector2(0.042, 0.06),
          new THREE.Vector2(0.078, 0.16), new THREE.Vector2(0.046, 0.28),
          new THREE.Vector2(0.064, 0.38)
        ], 14);
        for (let z = -19.2; z <= 19.2; z += 0.8) {
          if (Math.abs(z % 4.0) < 0.05) {
            bc.add(box(0.34, 0.54, 0.34), MAT.stoneTrim, trs(7.9, 1.20, z));
            bc.add(sph(0.14, 14, 10), MAT.stoneTrim, trs(7.9, 1.55, z));
          } else {
            bc.add(balusterLathe, MAT.stoneMain, trs(7.9, 1.02, z));
          }
        }

        for (const lz of [-13.5, 6.5]) {
          const lx = 4.75;
          bc.add(cyl(0.20, 0.28, 0.55, 16), MAT.castIron, trs(lx, 1.18, lz));
          bc.add(cyl(0.13, 0.19, 0.45, 16), MAT.castIron, trs(lx, 1.65, lz));
          bc.add(cyl(0.062, 0.098, 3.15, 16), MAT.castIron, trs(lx, 3.38, lz));
          for (const s of [-1, 1]) {
            const curve = new THREE.CatmullRomCurve3([
              new THREE.Vector3(lx, 4.35, lz),
              new THREE.Vector3(lx + s*0.24, 4.54, lz),
              new THREE.Vector3(lx + s*0.48, 4.62, lz),
              new THREE.Vector3(lx + s*0.64, 4.76, lz)
            ]);
            bc.add(new THREE.TubeGeometry(curve, 16, 0.028, 10, false), MAT.castIron);
            bc.add(cyl(0.09, 0.05, 0.10, 14), MAT.castIron, trs(lx + s*0.64, 4.80, lz));
            bc.add(sph(0.22, 24, 18), MAT.lampGlobe, trs(lx + s*0.64, 5.00, lz, 0,0,0, 1, 1.15, 1));
          }
          bc.add(sph(0.11, 14, 12), MAT.castIron, trs(lx, 5.02, lz, 0,0,0, 1, 1.4, 1));
        }

        for (const tz of [-15, -3, 9]) {
          const trunkC = new THREE.CatmullRomCurve3([
            new THREE.Vector3(-5.2, 0.28, tz), new THREE.Vector3(-5.23, 1.4, tz+0.05), new THREE.Vector3(-5.15, 2.55, tz-0.04)
          ]);
          bc.add(new THREE.TubeGeometry(trunkC, 12, 0.16, 12, false), MAT.bark);
          bc.add(tubeBetween([-5.15, 2.3, tz], [-4.55, 3.18, tz+0.42], 0.085, 0.05, 10), MAT.bark);
          bc.add(tubeBetween([-5.15, 2.3, tz], [-5.68, 3.25, tz-0.38], 0.085, 0.05, 10), MAT.bark);
          bc.add(sph(1.30, 20, 16), MAT.foliage, trs(-5.25, 3.45, tz, 0,0,0, 1, 0.82, 1));
          bc.add(sph(0.98, 18, 14), MAT.foliageLit, trs(-4.45, 3.58, tz + 0.55, 0,0,0, 1, 0.85, 1));
          bc.add(sph(0.94, 18, 14), MAT.foliage, trs(-5.75, 3.68, tz - 0.48, 0,0,0, 1, 0.85, 1));
          bc.add(sph(0.88, 18, 14), MAT.foliageLit, trs(-5.05, 4.18, tz + 0.12, 0,0,0, 1, 0.84, 1));
        }

        bc.add(cyl(0.048, 0.055, 2.95, 14), MAT.darkSteel, trs(4.45, 1.47, -3.5));
        bc.add(sph(0.075, 12, 10), MAT.chrome, trs(4.45, 3.16, -3.5));
        bc.add(box(1.38, 0.70, 0.06), MAT.roadLine, trs(4.45, 2.75, -3.5));

        const bx = -12.5;
        function addNeoclassicalFacade(zCenter, widthZ, floorsY) {
          bc.add(box(9.5, 3.8, widthZ + 0.3), MAT.stoneBase, trs(bx, 1.9, zCenter));
          for (let az = zCenter - widthZ*0.36; az <= zCenter + widthZ*0.37; az += 2.2) {
            bc.add(box(0.36, 2.1, 1.16), MAT.winFrame, trs(bx + 4.65, 1.25, az));
            bc.add(cyl(0.58, 0.58, 0.36, 20), MAT.winFrame, trs(bx + 4.65, 2.30, az, 0, 0, Math.PI*0.5));
            bc.add(box(0.42, 0.28, 0.24), MAT.stoneTrim, trs(bx + 4.68, 2.92, az));
          }
          for (const wy of floorsY) {
            for (let wz = zCenter - widthZ*0.38; wz <= zCenter + widthZ*0.39; wz += 1.55) {
              bc.add(box(0.28, 1.34, 0.90), MAT.winFrame, trs(bx + 4.58, wy, wz));
              bc.add(box(0.16, 1.12, 0.68), MAT.heritageWin, trs(bx + 4.66, wy, wz));
              bc.add(box(0.40, 0.14, 1.00), MAT.stoneTrim, trs(bx + 4.62, wy - 0.68, wz));
            }
          }
        }

        bc.add(box(9.0, 14.8, 10.6), MAT.stoneMain, trs(bx, 7.4, -13.0));
        addNeoclassicalFacade(-13.0, 10.6, [5.0, 7.2, 9.4, 11.6]);
        bc.add(box(9.7, 0.55, 11.1), MAT.stoneTrim, trs(bx, 3.85, -13.0));
        bc.add(box(9.8, 0.65, 11.2), MAT.stoneTrim, trs(bx, 13.2, -13.0));
        bc.add(box(5.2, 3.8, 5.2), MAT.stoneMain, trs(bx + 1.8, 16.4, -13.0));
        bc.add(cyl(0.06, 3.6, 4.6, 8), MAT.copperPatina, trs(bx + 1.8, 20.5, -13.0, 0, Math.PI/8, 0));
        bc.add(cyl(0.03, 0.08, 1.9, 10), MAT.lugGold, trs(bx + 1.8, 23.5, -13.0));

        bc.add(box(9.2, 13.4, 11.2), MAT.stoneMain, trs(bx, 6.7, 0.0));
        addNeoclassicalFacade(0.0, 11.2, [5.0, 7.3, 9.6, 11.6]);
        for (let cz = -3.6; cz <= 3.6; cz += 1.8) {
          bc.add(cyl(0.24, 0.28, 5.4, 20), MAT.stoneTrim, trs(bx + 4.88, 3.1, cz));
          bc.add(box(0.70, 0.34, 0.70), MAT.stoneTrim, trs(bx + 4.88, 5.85, cz));
        }
        bc.add(box(9.8, 0.6, 11.6), MAT.stoneTrim, trs(bx, 13.1, 0.0));
        bc.add(box(4.3, 8.6, 4.3), MAT.stoneMain, trs(bx + 2.0, 17.4, 0.0));
        for (const sx of [-2.05, 2.05]) for (const sz of [-2.05, 2.05]) {
          bc.add(cyl(0.26, 0.28, 8.8, 12), MAT.stoneTrim, trs(bx + 2.0 + sx, 17.4, sz));
        }
        bc.add(box(3.1, 2.3, 3.1), MAT.stoneBase, trs(bx + 2.0, 22.6, 0.0));
        bc.add(sph(1.45, 22, 18), MAT.copperPatina, trs(bx + 2.0, 24.2, 0.0));

        bc.add(box(9.4, 12.6, 11.5), MAT.stoneMain, trs(bx, 6.3, 13.2));
        addNeoclassicalFacade(13.2, 11.5, [5.0, 7.3, 9.6]);
        bc.add(box(10.0, 0.65, 12.0), MAT.stoneTrim, trs(bx, 11.2, 13.2));
        bc.add(cyl(3.35, 3.55, 2.2, 28), MAT.stoneTrim, trs(bx + 1.4, 13.5, 13.2));
        for (let k = 0; k < 14; k++) {
          const a = (k / 14) * Math.PI * 2;
          bc.add(cyl(0.12, 0.14, 2.1, 10), MAT.stoneBase, trs(bx + 1.4 + Math.cos(a)*3.5, 13.5, 13.2 + Math.sin(a)*3.5));
        }
        bc.add(sph(3.25, 32, 22), MAT.copperPatina, trs(bx + 1.4, 14.6, 13.2, 0,0,0, 1, 0.85, 1));
        bc.add(cyl(0.55, 0.65, 1.3, 16), MAT.stoneTrim, trs(bx + 1.4, 17.6, 13.2));
        bc.add(sph(0.60, 16, 14), MAT.copperPatina, trs(bx + 1.4, 18.35, 13.2));

        const group = bc.buildGroup(true, true);

        const signQ = new THREE.PlaneGeometry(1.32, 0.64);
        const sFront = new THREE.Mesh(signQ, signFaceMat); sFront.position.set(4.45, 2.75, -3.464);
        const sBack = new THREE.Mesh(signQ, signFaceMat); sBack.position.set(4.45, 2.75, -3.536); sBack.rotation.y = Math.PI;
        group.add(sFront, sBack);

        const clkQ = new THREE.PlaneGeometry(2.25, 2.25);
        const cEast = new THREE.Mesh(clkQ, clockFaceMat); cEast.position.set(-8.32, 18.2, 0); cEast.rotation.y = Math.PI * 0.5;
        const cSouth = new THREE.Mesh(clkQ, clockFaceMat); cSouth.position.set(-10.5, 18.2, 2.18);
        const cNorth = new THREE.Mesh(clkQ, clockFaceMat); cNorth.position.set(-10.5, 18.2, -2.18); cNorth.rotation.y = Math.PI;
        group.add(cEast, cSouth, cNorth);

        return group;
      }

      const bundTiles = [];
      const protoTile = createBundTilePrototype();
      for (let k = -3; k <= 3; k++) {
        const inst = k === -3 ? protoTile : protoTile.clone();
        scene.add(inst);
        bundTiles.push(inst);
      }

      function createLujiazuiCluster() {
        const bc = new BatchCollector();
        const box = (w,h,d) => new THREE.BoxGeometry(w,h,d);
        const cyl = (rt,rb,h,s=20) => new THREE.CylinderGeometry(rt,rb,h,s);
        const sph = (r,ws=36,hs=28) => new THREE.SphereGeometry(r,ws,hs);

        bc.add(box(36, 1.8, 224), MAT.pudongBase, trs(118, 0.9, 5));

        const px = 108, pz = -34;
        for (let i = 0; i < 3; i++) {
          const a = (i / 3) * Math.PI * 2 + 0.4;
          bc.add(tubeBetween([px + Math.cos(a)*11.8, 0, pz + Math.sin(a)*11.8], [px + Math.cos(a)*2.6, 17.5, pz + Math.sin(a)*2.6], 1.1, 0.78, 18), MAT.pudongSteel);
          bc.add(cyl(0.66, 0.66, 28, 18), MAT.pudongSteel, trs(px + Math.cos(a)*2.35, 30.5, pz + Math.sin(a)*2.35));
        }
        for (const ringY of [26, 31, 36]) {
          bc.add(new THREE.TorusGeometry(2.45, 0.28, 12, 28), MAT.pudongSteel, trs(px, ringY, pz, Math.PI*0.5, 0, 0));
        }
        bc.add(cyl(1.25, 1.55, 56, 24), MAT.pudongSteel, trs(px, 28, pz));
        bc.add(cyl(0.16, 0.68, 19, 18), MAT.cyanNeon, trs(px, 64.5, pz));
        bc.add(sph(5.9, 40, 32), MAT.pearlPink, trs(px, 18.5, pz));
        bc.add(new THREE.TorusGeometry(6.02, 0.22, 12, 36), MAT.goldNeon, trs(px, 18.5, pz, Math.PI*0.5, 0, 0));
        bc.add(sph(4.2, 36, 28), MAT.pearlPink, trs(px, 42.5, pz));
        bc.add(new THREE.TorusGeometry(4.32, 0.18, 12, 32), MAT.goldNeon, trs(px, 42.5, pz, Math.PI*0.5, 0, 0));
        bc.add(sph(2.15, 28, 22), MAT.cyanNeon, trs(px, 54.2, pz));
        bc.add(sph(0.72, 16, 14), MAT.beaconRed, trs(px, 74.0, pz));

        const jx = 116, jz = 4;
        const jmTiers = [
          [6.4, 0, 15], [5.7, 15, 26], [5.0, 26, 35], [4.4, 35, 43],
          [3.8, 43, 49], [3.2, 49, 54], [2.5, 54, 58], [1.8, 58, 61]
        ];
        for (const [tr, y0, y1] of jmTiers) {
          bc.add(cyl(tr*0.96, tr, y1 - y0, 8), MAT.glassTower, trs(jx, (y0 + y1)*0.5, jz, 0, Math.PI/8, 0));
          bc.add(box(tr*1.55, y1 - y0 - 0.3, tr*0.85), MAT.pudongSteel, trs(jx, (y0 + y1)*0.5, jz));
          bc.add(box(tr*0.85, y1 - y0 - 0.3, tr*1.55), MAT.pudongSteel, trs(jx, (y0 + y1)*0.5, jz));
          bc.add(cyl(tr*1.04, tr*1.04, 0.42, 8), MAT.goldNeon, trs(jx, y1, jz, 0, Math.PI/8, 0));
        }
        bc.add(cyl(0.12, 1.4, 7.5, 12), MAT.goldNeon, trs(jx, 64.7, jz));

        const sx = 122, sz = 25, sRings = 64, sSegs = 36, sTotalH = 83;
        const stPos = [], stIdx = [];
        for (let i = 0; i <= sRings; i++) {
          const f = i / sRings, y = f * sTotalH, scale = 1.0 - f * 0.44, twist = f * (Math.PI * 2 / 3);
          for (let j = 0; j < sSegs; j++) {
            const a = (j / sSegs) * Math.PI * 2;
            const r = 8.3 * scale * (1.0 + 0.14 * Math.cos(3 * a));
            const wa = a + twist;
            stPos.push(sx + Math.cos(wa) * r, y, sz + Math.sin(wa) * r);
          }
        }
        for (let i = 0; i < sRings; i++) {
          for (let j = 0; j < sSegs; j++) {
            const j1 = (j + 1) % sSegs;
            const a = i*sSegs + j, b = i*sSegs + j1, c = (i+1)*sSegs + j1, d = (i+1)*sSegs + j;
            stIdx.push(a, c, d, a, b, c);
          }
        }
        const stGeo = new THREE.BufferGeometry();
        stGeo.setAttribute('position', new THREE.Float32BufferAttribute(stPos, 3));
        stGeo.setIndex(stIdx);
        stGeo.computeVertexNormals();
        bc.add(stGeo, MAT.glassTower);

        for (let rib = 0; rib < 3; rib++) {
          const pts = [];
          for (let i = 0; i <= 40; i++) {
            const f = i / 40, y = f * sTotalH, scale = 1.0 - f * 0.44;
            const a = (rib * Math.PI * 2 / 3);
            const r = 8.42 * scale * (1.0 + 0.14 * Math.cos(3 * a));
            const wa = a + f * (Math.PI * 2 / 3);
            pts.push(new THREE.Vector3(sx + Math.cos(wa)*r, y, sz + Math.sin(wa)*r));
          }
          bc.add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 48, 0.24, 8, false), MAT.cyanNeon);
        }

        const wx = 118, wz = 47;
        for (let i = 0; i < 28; i++) {
          const f0 = i / 28, f1 = (i + 1) / 28, y0 = f0 * 56, y1 = f1 * 56;
          bc.add(box(10.8*(1 - f0*0.38), (y1 - y0) + 0.05, 10.8*(1 - f0*0.06)), MAT.glassTower, trs(wx, (y0+y1)*0.5, wz));
        }
        bc.add(box(6.7, 11.2, 2.35), MAT.glassTower, trs(wx, 61.6, wz - 3.95));
        bc.add(box(6.7, 11.2, 2.35), MAT.glassTower, trs(wx, 61.6, wz + 3.95));
        bc.add(box(6.6, 2.9, 10.2), MAT.glassTower, trs(wx, 68.5, wz));
        bc.add(box(6.9, 0.58, 6.1), MAT.cyanNeon, trs(wx, 66.9, wz));
        bc.add(box(6.9, 0.58, 6.1), MAT.cyanNeon, trs(wx, 56.2, wz));
        bc.add(box(6.9, 10.9, 0.52), MAT.cyanNeon, trs(wx, 61.6, wz - 2.82));
        bc.add(box(6.9, 10.9, 0.52), MAT.cyanNeon, trs(wx, 61.6, wz + 2.82));

        const cluster = [
          [114, -76, 11, 32], [126, -62, 13, 42], [112, -50, 10, 28],
          [128, -18, 12, 38], [112, -12, 9, 26],  [132, 12, 12, 44],
          [130, 36, 11, 36],  [112, 64, 11, 34],  [126, 78, 13, 40],
          [116, 92, 10, 29]
        ];
        for (const [cx, cz, cw, ch] of cluster) {
          bc.add(box(cw, ch, cw), MAT.pudongBase, trs(cx, ch*0.5, cz));
          for (let wy = 4.5; wy < ch - 2; wy += 3.8) {
            bc.add(box(cw + 0.25, 0.65, cw * 0.80), MAT.officeWin, trs(cx, wy, cz));
          }
        }
        return bc.buildGroup(false, false);
      }

      const lujiazuiGroups = [];
      const protoLujiazui = createLujiazuiCluster();
      for (let i = 0; i < 3; i++) {
        const g = i === 0 ? protoLujiazui : protoLujiazui.clone();
        scene.add(g);
        lujiazuiGroups.push(g);
      }

      const riverGeo = new THREE.PlaneGeometry(112, 320, 120, 140);
      riverGeo.rotateX(-Math.PI * 0.5);
      const waterUniforms = { uTime: { value: 0 } };
      const riverMat = new THREE.MeshStandardMaterial({
        color: 0x0d2648, roughness: 0.34, metalness: 0.38, envMapIntensity: 0.12
      });
      riverMat.onBeforeCompile = shader => {
        shader.uniforms.uTime = waterUniforms.uTime;
        shader.vertexShader = 'uniform float uTime;\n' + shader.vertexShader.replace(
          '#include <beginnormal_vertex>',
          `#include <beginnormal_vertex>
           float wx = position.x, wz = position.z;
           float d1 = 0.55*0.07*cos(wx*0.55 + wz*0.38 + uTime*2.2);
           float d2 = -0.32*0.05*sin(wx*0.32 - wz*0.64 + uTime*1.7);
           objectNormal = normalize(vec3(-(d1+d2), 1.0, -(0.38*0.07*cos(wx*0.55 + wz*0.38 + uTime*2.2) + 0.64*0.05*sin(wx*0.32 - wz*0.64 + uTime*1.7))));`
        ).replace(
          '#include <begin_vertex>',
          `#include <begin_vertex>
           transformed.y += sin(position.x*0.55 + position.z*0.38 + uTime*2.2)*0.07 + cos(position.x*0.32 - position.z*0.64 + uTime*1.7)*0.05;`
        );
      };
      const riverMesh = new THREE.Mesh(riverGeo, riverMat);
      riverMesh.position.set(63, -0.22, 0);
      riverMesh.receiveShadow = true;
      scene.add(riverMesh);

      function createCruiseShip() {
        const bc = new BatchCollector();
        bc.add(new THREE.CylinderGeometry(2.1, 1.7, 15.6, 24), MAT.pudongBase, trs(0, 0.25, 0, Math.PI*0.5, 0, 0, 1, 1, 0.34));
        bc.add(new THREE.BoxGeometry(3.35, 1.25, 10.8), MAT.roadLine, trs(0, 1.12, -0.3));
        bc.add(new THREE.BoxGeometry(2.65, 1.05, 7.2), MAT.roadLine, trs(0, 2.22, -0.5));
        bc.add(new THREE.BoxGeometry(1.85, 0.65, 2.6), MAT.roadLine, trs(0, 3.05, 1.1));
        bc.add(new THREE.CylinderGeometry(0.05, 0.08, 1.8, 12), MAT.chrome, trs(0, 4.1, 0.6));
        bc.add(new THREE.BoxGeometry(3.48, 0.52, 9.4), MAT.goldNeon, trs(0, 1.18, -0.3));
        bc.add(new THREE.BoxGeometry(2.78, 0.44, 5.9), MAT.goldNeon, trs(0, 2.24, -0.5));
        bc.add(new THREE.BoxGeometry(3.65, 0.12, 12.6), MAT.pearlPink, trs(0, 0.58, 0));
        return bc.buildGroup(false, false);
      }
      const ship1 = createCruiseShip();
      const ship2 = createCruiseShip(); ship2.scale.setScalar(0.85); ship2.rotation.y = Math.PI;
      scene.add(ship1, ship2);

      const BIKE_X = 2.65;
      const WHEEL_R = 0.42;

      const heroRoot = new THREE.Group();
      heroRoot.position.set(BIKE_X, 0, 0);
      scene.add(heroRoot);

      const bikeSpot = new THREE.SpotLight(0xfff0b8, 3.5, 16, Math.PI * 0.22, 0.55, 1.2);
      bikeSpot.position.set(0, WHEEL_R + 0.46, 0.58);
      bikeSpot.target.position.set(0, 0.0, 5.8);
      heroRoot.add(bikeSpot, bikeSpot.target);

      function createHighPolyWheel() {
        const bc = new BatchCollector();
        const R = WHEEL_R;
        const yzRot = trs(0, 0, 0, 0, Math.PI * 0.5, 0);
        bc.add(new THREE.TorusGeometry(R - 0.034, 0.035, 24, 88), MAT.rubber, yzRot);
        bc.add(new THREE.TorusGeometry(R - 0.066, 0.014, 18, 88), MAT.creamTire, yzRot);
        bc.add(new THREE.TorusGeometry(R - 0.081, 0.017, 20, 88), MAT.chrome, yzRot);
        bc.add(tubeBetween([-0.064, 0, 0], [0.064, 0, 0], 0.022, 0.022, 20), MAT.chrome);
        bc.add(new THREE.CylinderGeometry(0.045, 0.045, 0.010, 28), MAT.chrome, trs(-0.036, 0, 0, 0, 0, Math.PI*0.5));
        bc.add(new THREE.CylinderGeometry(0.045, 0.045, 0.010, 28), MAT.chrome, trs(0.036, 0, 0, 0, 0, Math.PI*0.5));
        const nSpokes = 36;
        for (let i = 0; i < nSpokes; i++) {
          const rimA = (i / nSpokes) * Math.PI * 2;
          const flangeX = (i % 2 === 0) ? 0.036 : -0.036;
          const hubA = rimA + ((i % 4 < 2) ? 1.08 : -1.08);
          const pHub = [flangeX, Math.cos(hubA)*0.039, Math.sin(hubA)*0.039];
          const pRim = [0, Math.cos(rimA)*(R - 0.084), Math.sin(rimA)*(R - 0.084)];
          const pNip = [0, Math.cos(rimA)*(R - 0.104), Math.sin(rimA)*(R - 0.104)];
          bc.add(tubeBetween(pHub, pRim, 0.0038, 0.0038, 8), MAT.chrome);
          bc.add(tubeBetween(pNip, pRim, 0.0065, 0.0065, 8), MAT.lugGold);
        }
        bc.add(tubeBetween([0, -(R - 0.082), 0], [0, -(R - 0.130), 0], 0.006, 0.005, 10), MAT.lugGold);
        bc.add(new THREE.BoxGeometry(0.022, 0.044, 0.082), MAT.amberReflector, trs(0, (R - 0.165)*0.7, (R - 0.165)*0.7));
        return bc.buildGroup(true, true);
      }

      const rearWheel = createHighPolyWheel(); rearWheel.position.set(0, WHEEL_R, -0.62);
      const frontWheel = createHighPolyWheel(); frontWheel.position.set(0, WHEEL_R, 0.68);
      heroRoot.add(rearWheel, frontWheel);

      const bikeFrameGroup = (() => {
        const bc = new BatchCollector();
        const R = WHEEL_R;
        const rearL = [0.065, R, -0.62], rearR = [-0.065, R, -0.62];
        const frontL = [0.065, R, 0.68], frontR = [-0.065, R, 0.68];
        const bb = [0, R - 0.05, -0.10];
        const seatCluster = [0, R + 0.36, -0.28];
        const headBot = [0, R + 0.28, 0.48];
        const headTop = [0, R + 0.48, 0.43];

        bc.add(tubeBetween(rearL, [0.042, bb[1], bb[2]], 0.014, 0.017, 16), MAT.emeraldEnamel);
        bc.add(tubeBetween(rearR, [-0.042, bb[1], bb[2]], 0.014, 0.017, 16), MAT.emeraldEnamel);
        bc.add(tubeBetween(rearL, [0.026, seatCluster[1], seatCluster[2]], 0.012, 0.014, 16), MAT.emeraldEnamel);
        bc.add(tubeBetween(rearR, [-0.026, seatCluster[1], seatCluster[2]], 0.012, 0.014, 16), MAT.emeraldEnamel);

        bc.add(tubeBetween(bb, seatCluster, 0.021, 0.021, 20), MAT.emeraldEnamel);
        bc.add(tubeBetween(bb, headBot, 0.023, 0.021, 20), MAT.emeraldEnamel);
        bc.add(tubeBetween(seatCluster, headTop, 0.019, 0.019, 20), MAT.emeraldEnamel);
        bc.add(tubeBetween(headBot, headTop, 0.025, 0.025, 20), MAT.emeraldEnamel);

        bc.add(new THREE.SphereGeometry(0.028, 18, 14), MAT.lugGold, trs(...seatCluster));
        bc.add(new THREE.CylinderGeometry(0.030, 0.030, 0.032, 20), MAT.chrome, trs(headTop[0], headTop[1]+0.01, headTop[2], -0.24, 0, 0));
        bc.add(new THREE.CylinderGeometry(0.030, 0.030, 0.032, 20), MAT.chrome, trs(headBot[0], headBot[1]-0.01, headBot[2], -0.24, 0, 0));
        bc.add(tubeBetween([-0.056, bb[1], bb[2]], [0.056, bb[1], bb[2]], 0.029, 0.029, 20), MAT.emeraldEnamel);

        for (const s of [-1, 1]) {
          const fc = new THREE.CatmullRomCurve3([
            new THREE.Vector3(s*0.042, R+0.21, 0.50), new THREE.Vector3(s*0.054, R+0.12, 0.55),
            new THREE.Vector3(s*0.062, R+0.04, 0.62), new THREE.Vector3(s*0.065, R, 0.68)
          ]);
          bc.add(new THREE.TubeGeometry(fc, 20, 0.015, 14, false), MAT.emeraldEnamel);
        }
        bc.add(new THREE.BoxGeometry(0.11, 0.036, 0.044), MAT.chrome, trs(0, R + 0.22, 0.50));

        bc.add(new THREE.TorusGeometry(R + 0.030, 0.024, 14, 48, Math.PI * 0.95), MAT.darkEmerald, trs(0, R, -0.62, 0, Math.PI*0.5, Math.PI*0.32));
        bc.add(new THREE.TorusGeometry(R + 0.030, 0.024, 14, 42, Math.PI * 0.72), MAT.darkEmerald, trs(0, R, 0.68, 0, Math.PI*0.5, Math.PI*0.42));
        for (const s of [-1, 1]) {
          bc.add(tubeBetween([s*0.062, R, -0.62], [s*0.026, R + 0.22, -1.00], 0.0045, 0.0045, 8), MAT.chrome);
          bc.add(tubeBetween([s*0.062, R, 0.68], [s*0.026, R + 0.16, 0.28], 0.0045, 0.0045, 8), MAT.chrome);
        }
        bc.add(new THREE.SphereGeometry(0.032, 16, 14), MAT.taillightGlow, trs(0, R + 0.26, -0.98));

        bc.add(new THREE.TorusGeometry(0.105, 0.008, 12, 40), MAT.chrome, trs(-0.065, bb[1], bb[2], 0, Math.PI*0.5, 0));
        for (let k = 0; k < 5; k++) {
          const a = (k / 5) * Math.PI * 2;
          bc.add(tubeBetween([-0.065, bb[1], bb[2]], [-0.065, bb[1] + Math.cos(a)*0.102, bb[2] + Math.sin(a)*0.102], 0.008, 0.006, 8), MAT.chrome);
        }
        bc.add(new THREE.CylinderGeometry(0.052, 0.052, 0.018, 24), MAT.chrome, trs(-0.065, R, -0.62, 0, 0, Math.PI*0.5));
        bc.add(new THREE.TorusGeometry(0.120, 0.014, 12, 28, Math.PI), MAT.emeraldEnamel, trs(-0.074, bb[1], bb[2], 0, Math.PI*0.5, 0));
        bc.add(tubeBetween([-0.074, bb[1] + 0.120, bb[2]], [-0.074, R + 0.072, -0.58], 0.013, 0.009, 10), MAT.emeraldEnamel);

        bc.add(tubeBetween(seatCluster, [0, R + 0.47, -0.31], 0.015, 0.015, 16), MAT.chrome);
        for (const s of [-0.055, 0.055]) {
          const helixPts = [];
          for (let h = 0; h <= 32; h++) {
            const u = h / 32, ang = u * Math.PI * 8;
            helixPts.push(new THREE.Vector3(s + Math.cos(ang)*0.018, R + 0.435 + u*0.048, -0.38 + Math.sin(ang)*0.018));
          }
          bc.add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(helixPts), 40, 0.0042, 8, false), MAT.chrome);
          bc.add(tubeBetween([s, R + 0.44, -0.38], [0, R + 0.465, -0.21], 0.005, 0.005, 8), MAT.chrome);
        }
        const sadShape = new THREE.Shape();
        sadShape.moveTo(0, -0.14);
        sadShape.bezierCurveTo(0.12, -0.14, 0.13, -0.04, 0.055, 0.05);
        sadShape.bezierCurveTo(0.032, 0.11, 0.025, 0.15, 0, 0.15);
        sadShape.bezierCurveTo(-0.025, 0.15, -0.032, 0.11, -0.055, 0.05);
        sadShape.bezierCurveTo(-0.13, -0.04, -0.12, -0.14, 0, -0.14);
        const sadGeo = new THREE.ExtrudeGeometry(sadShape, { depth: 0.022, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.012, bevelSegments: 6, curveSegments: 20 });
        bc.add(sadGeo, MAT.leather, trs(0, R + 0.50, -0.30, Math.PI*0.52, 0, 0));

        const stemTop = [0, R + 0.64, 0.40];
        bc.add(tubeBetween(headTop, stemTop, 0.016, 0.016, 16), MAT.chrome);
        bc.add(tubeBetween(stemTop, [0, R + 0.65, 0.44], 0.017, 0.016, 14), MAT.chrome);
        for (const s of [-1, 1]) {
          const barC = new THREE.CatmullRomCurve3([
            new THREE.Vector3(0, R+0.65, 0.43), new THREE.Vector3(s*0.12, R+0.655, 0.41),
            new THREE.Vector3(s*0.22, R+0.65, 0.35), new THREE.Vector3(s*0.27, R+0.635, 0.22)
          ]);
          bc.add(new THREE.TubeGeometry(barC, 24, 0.013, 14, false), MAT.chrome);
          bc.add(tubeBetween([s*0.235, R+0.645, 0.31], [s*0.275, R+0.633, 0.20], 0.019, 0.019, 16), MAT.leather);
          bc.add(tubeBetween([s*0.225, R+0.638, 0.33], [s*0.215, R+0.610, 0.39], 0.006, 0.004, 8), MAT.chrome);
          const cabC = new THREE.CatmullRomCurve3([
            new THREE.Vector3(s*0.215, R+0.622, 0.37), new THREE.Vector3(s*0.12, R+0.55, 0.51),
            new THREE.Vector3(s*0.03, R+0.38, 0.52), new THREE.Vector3(0, R+0.24, 0.50)
          ]);
          bc.add(new THREE.TubeGeometry(cabC, 20, 0.0042, 8, false), MAT.rubber);
        }
        bc.add(new THREE.SphereGeometry(0.036, 20, 16), MAT.lugGold, trs(-0.14, R + 0.68, 0.39, 0,0,0, 1, 0.82, 1));
        bc.add(new THREE.CylinderGeometry(0.044, 0.028, 0.10, 22), MAT.chrome, trs(0, R + 0.46, 0.52, Math.PI*0.5, 0, 0));
        bc.add(new THREE.SphereGeometry(0.040, 18, 16), MAT.headlampGlow, trs(0, R + 0.46, 0.57, 0,0,0, 1, 1, 0.5));

        const bx = 0, by = R + 0.52, bz = 0.58;
        bc.add(new THREE.BoxGeometry(0.28, 0.02, 0.22), MAT.rattanDark, trs(bx, by - 0.11, bz));
        for (let hIdx = 0; hIdx <= 7; hIdx++) {
          const f = hIdx / 7, hy = by - 0.11 + f * 0.23, rx = 0.13 + f * 0.036, rz = 0.10 + f * 0.028;
          const pts = [];
          for (let k = 0; k <= 24; k++) {
            const a = (k / 24) * Math.PI * 2, ca = Math.cos(a), sa = Math.sin(a);
            pts.push(new THREE.Vector3(
              bx + Math.sign(ca)*Math.pow(Math.abs(ca), 0.65)*rx,
              hy,
              bz + Math.sign(sa)*Math.pow(Math.abs(sa), 0.65)*rz
            ));
          }
          bc.add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts, true), 36, hIdx === 7 ? 0.013 : 0.008, 8, true), hIdx === 7 ? MAT.rattanDark : MAT.rattan);
        }
        for (let k = 0; k < 18; k++) {
          const a = (k / 18) * Math.PI * 2, ca = Math.cos(a), sa = Math.sin(a);
          const x0 = Math.sign(ca)*Math.pow(Math.abs(ca), 0.65)*0.13, z0 = Math.sign(sa)*Math.pow(Math.abs(sa), 0.65)*0.10;
          const x1 = Math.sign(ca)*Math.pow(Math.abs(ca), 0.65)*0.166, z1 = Math.sign(sa)*Math.pow(Math.abs(sa), 0.65)*0.128;
          bc.add(tubeBetween([bx+x0, by-0.11, bz+z0], [bx+x1, by+0.12, bz+z1], 0.006, 0.006, 8), MAT.rattanDark);
        }
        bc.add(tubeBetween([0.08, by - 0.11, bz], frontL, 0.007, 0.007, 10), MAT.chrome);
        bc.add(tubeBetween([-0.08, by - 0.11, bz], frontR, 0.007, 0.007, 10), MAT.chrome);

        bc.add(new THREE.CylinderGeometry(0.052, 0.038, 0.15, 24), MAT.coffeeCup, trs(-0.06, by + 0.12, bz + 0.02));
        bc.add(new THREE.CylinderGeometry(0.049, 0.044, 0.062, 24), MAT.coffeeSleeve, trs(-0.06, by + 0.115, bz + 0.02));
        bc.add(new THREE.CylinderGeometry(0.057, 0.055, 0.022, 24), MAT.rubber, trs(-0.06, by + 0.202, bz + 0.02));
        bc.add(new THREE.BoxGeometry(0.11, 0.16, 0.09), MAT.kraftBag, trs(0.06, by + 0.12, bz - 0.01, 0, 0.22, -0.06));
        bc.add(new THREE.BoxGeometry(0.114, 0.032, 0.094), MAT.rattan, trs(0.06, by + 0.19, bz - 0.01, 0, 0.22, -0.06));

        return bc.buildGroup(true, true);
      })();
      heroRoot.add(bikeFrameGroup);

      const CHAIN_COUNT = 52;
      const chainLinkMesh = new THREE.InstancedMesh(
        new THREE.BoxGeometry(0.012, 0.013, 0.018),
        MAT.darkSteel,
        CHAIN_COUNT
      );
      heroRoot.add(chainLinkMesh);

      function updateChainInstances(crankAngle) {
        const zRear = -0.62, yRear = WHEEL_R, rRear = 0.052;
        const zFront = -0.10, yFront = WHEEL_R - 0.05, rFront = 0.105;
        const phaseShift = (crankAngle * rFront) / 1.38;
        for (let i = 0; i < CHAIN_COUNT; i++) {
          const u = ((i / CHAIN_COUNT) + phaseShift) % 1.0;
          let y, z, pitch;
          if (u < 0.36) {
            const k = u / 0.36;
            y = (yRear + rRear) * (1 - k) + (yFront + rFront) * k;
            z = zRear * (1 - k) + zFront * k;
            pitch = -Math.atan2((yFront + rFront) - (yRear + rRear), zFront - zRear);
          } else if (u < 0.56) {
            const a = ((u - 0.36) / 0.20) * Math.PI;
            y = yFront + Math.cos(a) * rFront;
            z = zFront + Math.sin(a) * rFront;
            pitch = a;
          } else if (u < 0.92) {
            const k = (u - 0.56) / 0.36;
            y = (yFront - rFront) * (1 - k) + (yRear - rRear) * k;
            z = zFront * (1 - k) + zRear * k;
            pitch = Math.PI - Math.atan2((yRear - rRear) - (yFront - rFront), zRear - zFront);
          } else {
            const a = Math.PI + ((u - 0.92) / 0.08) * Math.PI;
            y = yRear + Math.cos(a) * rRear;
            z = zRear + Math.sin(a) * rRear;
            pitch = a;
          }
          chainLinkMesh.setMatrixAt(i, trs(-0.065, y, z, pitch, 0, 0));
        }
        chainLinkMesh.instanceMatrix.needsUpdate = true;
      }

      function makeFeatherGeo(len, width) {
        const sh = new THREE.Shape();
        sh.moveTo(0, 0);
        sh.bezierCurveTo(width, len * 0.28, width * 0.85, len * 0.78, 0, len);
        sh.bezierCurveTo(-width * 0.85, len * 0.78, -width, len * 0.28, 0, 0);
        const g = new THREE.ExtrudeGeometry(sh, {
          depth: 0.005, bevelEnabled: true, bevelThickness: 0.004, bevelSize: 0.004, bevelSegments: 3, curveSegments: 14
        });
        g.rotateX(-Math.PI * 0.5);
        return g;
      }

      const pelicanTorsoGroup = (() => {
        const bc = new BatchCollector();
        const lathePts = [];
        for (let i = 0; i <= 24; i++) {
          const u = i / 24;
          const z = -0.36 + u * 0.66;
          const r = Math.sin(Math.pow(u, 0.72) * Math.PI) * 0.225;
          lathePts.push(new THREE.Vector2(Math.max(0.004, r), z));
        }
        const torsoLathe = new THREE.LatheGeometry(lathePts, 44);
        torsoLathe.rotateX(Math.PI * 0.5);
        torsoLathe.scale(0.98, 0.90, 1.0);
        torsoLathe.rotateX(0.22);
        bc.add(torsoLathe, MAT.pelicanWhite);

        const covGeo = makeFeatherGeo(0.18, 0.042);
        for (const s of [-1, 1]) {
          for (let k = 0; k < 5; k++) {
            bc.add(covGeo, MAT.pelicanCream, trs(s*(0.065 + k*0.024), 0.165 - k*0.018, 0.06 - k*0.045, 0.18, s*0.14, -s*0.32));
          }
        }

        const tailBlade = makeFeatherGeo(0.22, 0.036);
        for (let t = -4; t <= 4; t++) {
          bc.add(tailBlade, Math.abs(t) >= 3 ? MAT.wingTipDark : MAT.pelicanCream,
            trs(t * 0.018, 0.02, -0.25, 0.34, t * 0.11, 0));
        }

        bc.add(new THREE.TorusGeometry(0.106, 0.032, 18, 36), MAT.scarfRed, trs(0, 0.185, 0.185, Math.PI*0.5, 0, 0));
        bc.add(new THREE.SphereGeometry(0.042, 18, 16), MAT.scarfRed, trs(-0.068, 0.185, 0.12));
        return bc.buildGroup(true, true);
      })();
      heroRoot.add(pelicanTorsoGroup);

      const pelicanHeadGroup = (() => {
        const bc = new BatchCollector();
        bc.add(new THREE.SphereGeometry(0.116, 36, 28), MAT.pelicanWhite, trs(0, 0, 0, 0,0,0, 1.0, 0.95, 1.15));
        bc.add(new THREE.SphereGeometry(0.090, 24, 20), MAT.pelicanWhite, trs(0, -0.015, 0.068));

        const plumeBlade = makeFeatherGeo(0.14, 0.018);
        for (let i = -3; i <= 3; i++) {
          bc.add(plumeBlade, MAT.pelicanWhite, trs(i*0.013, 0.068, -0.07, 0.42 - Math.abs(i)*0.04, i*0.08, 0));
        }
        for (let i = -2; i <= 1; i++) {
          bc.add(plumeBlade, MAT.pelicanCream, trs((i+0.5)*0.015, 0.042, -0.085, 0.22, (i+0.5)*0.07, 0));
        }

        for (const s of [-1, 1]) {
          bc.add(new THREE.SphereGeometry(0.033, 20, 16), MAT.eyeRing, trs(s * 0.096, 0.026, 0.046, 0,0,0, 0.48, 1.0, 1.05));
          bc.add(new THREE.SphereGeometry(0.022, 20, 16), MAT.eyeCornea, trs(s * 0.106, 0.026, 0.050, 0,0,0, 0.65, 1.0, 1.0));
        }

        const billCurve = new THREE.CatmullRomCurve3([
          new THREE.Vector3(0, 0.018, 0.07), new THREE.Vector3(0, 0.013, 0.22),
          new THREE.Vector3(0, 0.008, 0.38), new THREE.Vector3(0, 0.002, 0.49),
          new THREE.Vector3(0, -0.022, 0.53)
        ]);
        const billGeo = new THREE.TubeGeometry(billCurve, 32, 0.036, 20, false);
        const bPos = billGeo.attributes.position;
        for (let i = 0; i < bPos.count; i++) {
          const z = bPos.getZ(i);
          const f = Math.max(0, Math.min(1, (z - 0.07) / 0.46));
          const tapX = 1.35 * (1 - f * 0.72);
          const tapY = 0.55 * (1 - f * 0.52);
          bPos.setX(i, bPos.getX(i) * tapX);
          bPos.setY(i, (bPos.getY(i) - 0.01) * tapY + 0.01);
        }
        billGeo.computeVertexNormals();
        bc.add(billGeo, MAT.beakUpper);
        bc.add(new THREE.SphereGeometry(0.022, 16, 14), MAT.beakHook, trs(0, -0.026, 0.528, 0.4, 0, 0, 0.75, 1.25, 0.9));

        const pouchCurve = new THREE.CatmullRomCurve3([
          new THREE.Vector3(0, -0.022, 0.07), new THREE.Vector3(0, -0.076, 0.18),
          new THREE.Vector3(0, -0.092, 0.29), new THREE.Vector3(0, -0.058, 0.40),
          new THREE.Vector3(0, -0.006, 0.49)
        ]);
        const pouchGeo = new THREE.TubeGeometry(pouchCurve, 32, 0.068, 24, false);
        const pPos = pouchGeo.attributes.position;
        for (let i = 0; i < pPos.count; i++) {
          const z = pPos.getZ(i);
          const f = Math.max(0, Math.min(1, (z - 0.07) / 0.42));
          const env = Math.sin(Math.pow(f, 0.78) * Math.PI);
          pPos.setX(i, pPos.getX(i) * (0.28 + 0.65 * env));
          if (pPos.getY(i) > 0.004) pPos.setY(i, 0.004);
        }
        pouchGeo.computeVertexNormals();
        bc.add(pouchGeo, MAT.pouchOrange);

        return bc.buildGroup(true, true);
      })();
      heroRoot.add(pelicanHeadGroup);

      function createFeatheredWing(side) {
        const bc = new BatchCollector();
        const armCurve = new THREE.CatmullRomCurve3([
          new THREE.Vector3(0, 0, 0),
          new THREE.Vector3(side * 0.10, -0.065, 0.13),
          new THREE.Vector3(side * 0.095, -0.045, 0.25),
          new THREE.Vector3(side * 0.075, -0.015, 0.35)
        ]);
        const armGeo = new THREE.TubeGeometry(armCurve, 24, 0.052, 18, false);
        armGeo.scale(0.88, 1.05, 1.0);
        bc.add(armGeo, MAT.pelicanWhite);

        const primaryGeo = makeFeatherGeo(0.21, 0.028);
        const secondaryGeo = makeFeatherGeo(0.17, 0.032);
        for (let f = 0; f < 12; f++) {
          const u = f / 11;
          const pt = armCurve.getPoint(0.12 + u * 0.84);
          const isPrimary = f >= 7;
          bc.add(
            isPrimary ? primaryGeo : secondaryGeo,
            isPrimary ? MAT.wingTipDark : (f % 2 === 0 ? MAT.pelicanWhite : MAT.pelicanCream),
            trs(pt.x + side * 0.012, pt.y - 0.015, pt.z - 0.01, -0.22 + u * 0.12, side * (0.08 - u * 0.14), -side * 0.25)
          );
        }
        return bc.buildGroup(true, true);
      }
      const leftWing = createFeatheredWing(1);
      const rightWing = createFeatheredWing(-1);
      heroRoot.add(leftWing, rightWing);

      const dynNeckMesh = new THREE.Mesh(new THREE.BufferGeometry(), MAT.pelicanWhite);
      dynNeckMesh.castShadow = true; dynNeckMesh.receiveShadow = true;
      heroRoot.add(dynNeckMesh);

      const SCARF_SEGS = 28;
      const scarfGeo = new THREE.PlaneGeometry(0.085, 0.76, 4, SCARF_SEGS);
      scarfGeo.rotateX(-Math.PI * 0.5);
      const scarfBasePos = scarfGeo.attributes.position.array.slice();
      const scarfMesh = new THREE.Mesh(scarfGeo, MAT.scarfRed);
      scarfMesh.castShadow = true;
      heroRoot.add(scarfMesh);

      function createPedalAndWebbedFoot() {
        const bc = new BatchCollector();
        bc.add(new THREE.SphereGeometry(0.026, 16, 14), MAT.legOrange, trs(0, 0.022, -0.02));
        const toeAngles = [-0.36, -0.10, 0.14, 0.36];
        const tips = [];
        for (let i = 0; i < 4; i++) {
          const a = toeAngles[i], len = (i === 1 || i === 2) ? 0.135 : 0.112;
          const tip = [Math.sin(a)*len, 0.008, -0.01 + Math.cos(a)*len];
          tips.push(tip);
          const tc = new THREE.CatmullRomCurve3([
            new THREE.Vector3(0, 0.018, -0.015),
            new THREE.Vector3(tip[0]*0.55, 0.013, -0.01 + (tip[2]+0.01)*0.55),
            new THREE.Vector3(...tip)
          ]);
          bc.add(new THREE.TubeGeometry(tc, 12, 0.010, 10, false), MAT.legOrange);
          bc.add(new THREE.ConeGeometry(0.005, 0.018, 10), MAT.darkSteel, trs(tip[0], 0.006, tip[2]+0.008, Math.PI*0.55, a, 0));
        }
        for (let i = 0; i < 3; i++) {
          const wShape = new THREE.Shape();
          wShape.moveTo(0, 0.01);
          wShape.lineTo(tips[i][0]*0.92, -tips[i][2]*0.92);
          wShape.lineTo(tips[i+1][0]*0.92, -tips[i+1][2]*0.92);
          wShape.closePath();
          const wg = new THREE.ShapeGeometry(wShape);
          wg.rotateX(-Math.PI * 0.5);
          wg.translate(0, 0.010, 0);
          bc.add(wg, MAT.webOrange);
        }
        bc.add(new THREE.BoxGeometry(0.116, 0.018, 0.014), MAT.chrome, trs(0, -0.008, 0.036));
        bc.add(new THREE.BoxGeometry(0.116, 0.018, 0.014), MAT.chrome, trs(0, -0.008, -0.036));
        bc.add(new THREE.BoxGeometry(0.014, 0.018, 0.086), MAT.chrome, trs(-0.054, -0.008, 0));
        bc.add(new THREE.BoxGeometry(0.014, 0.018, 0.086), MAT.chrome, trs(0.054, -0.008, 0));
        bc.add(tubeBetween([-0.06, -0.008, 0], [0.06, -0.008, 0], 0.008, 0.008, 12), MAT.chrome);
        bc.add(new THREE.BoxGeometry(0.068, 0.010, 0.006), MAT.amberReflector, trs(0, -0.008, 0.044));
        bc.add(new THREE.BoxGeometry(0.068, 0.010, 0.006), MAT.amberReflector, trs(0, -0.008, -0.044));
        return bc.buildGroup(true, true);
      }

      const spindleMesh = new THREE.Mesh(tubeBetween([-0.13, WHEEL_R - 0.05, -0.10], [0.13, WHEEL_R - 0.05, -0.10], 0.013, 0.013, 16), MAT.chrome);
      heroRoot.add(spindleMesh);

      const unitLimbGeo = new THREE.CylinderGeometry(1, 1, 1, 20);
      function makeLimbRig(side) {
        const crank = new THREE.Mesh(unitLimbGeo, MAT.chrome); crank.castShadow = true;
        const thighTop = new THREE.Mesh(unitLimbGeo, MAT.pelicanWhite); thighTop.castShadow = true;
        const thighBot = new THREE.Mesh(unitLimbGeo, MAT.legOrange); thighBot.castShadow = true;
        const shin = new THREE.Mesh(unitLimbGeo, MAT.legOrange); shin.castShadow = true;
        const knee = new THREE.Mesh(new THREE.SphereGeometry(0.031, 18, 14), MAT.legOrange); knee.castShadow = true;
        const foot = createPedalAndWebbedFoot();
        heroRoot.add(crank, thighTop, thighBot, shin, knee, foot);
        return { side, crank, thighTop, thighBot, shin, knee, foot };
      }
      const rigs = [makeLimbRig(-1), makeLimbRig(1)];

      function orientCylinder(mesh, p0, p1, radius) {
        const v0 = _pos.set(...p0), v1 = new THREE.Vector3(...p1);
        const dir = new THREE.Vector3().subVectors(v1, v0);
        const len = dir.length();
        mesh.position.addVectors(v0, v1).multiplyScalar(0.5);
        mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize());
        mesh.scale.set(radius, len, radius);
      }

      const bellRing = new THREE.Mesh(
        new THREE.TorusGeometry(1.0, 0.032, 14, 48),
        new THREE.MeshStandardMaterial({ color: 0xffe478, emissive: 0xffcf48, emissiveIntensity: 2.2 })
      );
      bellRing.rotation.x = Math.PI * 0.5;
      bellRing.visible = false;
      heroRoot.add(bellRing);

      const state = {
        paused: false,
        speedMul: 1.0,
        targetMode: 'twilight',
        modeBlend: { twilight: 1, night: 0, day: 0 },
        camMode: 'director',
        userInteracting: false,
        userHoldTimer: 0,
        distance: 0,
        time: 0,
        bellTimer: 0,
        boat1Z: -35,
        boat2Z: 45
      };

      const PAL = {
        day: {
          top: new THREE.Color(0x3a7bd5), mid: new THREE.Color(0x8ec5fc), bot: new THREE.Color(0xdbeeff),
          fog: new THREE.Color(0xc8e2f8),
          sunPos: new THREE.Vector3(-20, 32, -16), sunCol: new THREE.Color(0xfff8ea), sunInt: 2.8,
          hemiSky: new THREE.Color(0x9ecbff), hemiGnd: new THREE.Color(0x6e655c), hemiInt: 1.25,
          envInt: 0.85, bloom: 0.12, spotInt: 0.0, winEm: 0.05
        },
        twilight: {
          top: new THREE.Color(0x121b42), mid: new THREE.Color(0x52386e), bot: new THREE.Color(0xe87c56),
          fog: new THREE.Color(0x7c4a56),
          sunPos: new THREE.Vector3(-22, 15, 18), sunCol: new THREE.Color(0xff9e64), sunInt: 2.35,
          hemiSky: new THREE.Color(0x7c84d8), hemiGnd: new THREE.Color(0x3d2e3c), hemiInt: 1.10,
          envInt: 0.58, bloom: 0.36, spotInt: 3.2, winEm: 1.25
        },
        night: {
          top: new THREE.Color(0x050918), mid: new THREE.Color(0x0f1c3d), bot: new THREE.Color(0x1f315c),
          fog: new THREE.Color(0x101a34),
          sunPos: new THREE.Vector3(16, 28, -14), sunCol: new THREE.Color(0x6888c8), sunInt: 0.85,
          hemiSky: new THREE.Color(0x34497a), hemiGnd: new THREE.Color(0x161926), hemiInt: 0.75,
          envInt: 0.36, bloom: 0.52, spotInt: 5.5, winEm: 1.65
        }
      };

      const SHOTS = {
        bund: {
          label: '01 侧跟陆家嘴 (32mm)',
          eval(t) {
            const sway = Math.sin(t * 0.45);
            return {
              eye: [BIKE_X - 5.0, 1.50 + sway * 0.18, -1.3 + sway * 1.2],
              target: [BIKE_X + 18.0, 5.2, 1.6 + sway * 0.7],
              fov: 48
            };
          }
        },
        low: {
          label: '02 微距追轮推进 (28mm)',
          eval(t) {
            const push = Math.sin(t * 0.7) * 0.26;
            return {
              eye: [BIKE_X - 1.58, 0.56, -1.55 + push],
              target: [BIKE_X + 1.8, 1.26, 2.2],
              fov: 52
            };
          }
        },
        reverse: {
          label: '03 反打外滩万国建筑 (35mm)',
          eval(t) {
            const arc = Math.sin(t * 0.5) * 0.7;
            return {
              eye: [BIKE_X + 1.72, 1.42, 3.6 + arc],
              target: [BIKE_X - 5.5, 2.55, -2.2],
              fov: 50
            };
          }
        },
        drone: {
          label: '04 黄浦江摇臂航拍 (32mm)',
          eval(t) {
            const sweep = Math.sin(t * 0.38);
            return {
              eye: [BIKE_X + 10.5, 5.8 + sweep * 0.9, -7.2 + sweep * 2.4],
              target: [BIKE_X + 7.5, 2.6, 6.0],
              fov: 52
            };
          }
        },
        pov: {
          label: '05 骑行跟肩主观镜 (28mm)',
          eval(t) {
            const bob = Math.sin(t * 6.0) * 0.022;
            return {
              eye: [BIKE_X - 0.52, 1.72 + bob, -1.12],
              target: [BIKE_X + 3.2, 1.65, 9.5],
              fov: 52
            };
          }
        }
      };

      const DIRECTOR_SEQ = ['bund', 'low', 'reverse', 'drone', 'pov'];
      const SHOT_DURATION = 6.5;
      function smoothstep(x) { return x * x * (3 - 2 * x); }

      camera.position.set(BIKE_X - 5.0, 1.50, -1.3);
      controls.target.set(BIKE_X, 1.05, 0.1);

      let downPt = [0, 0];
      canvas.addEventListener('pointerdown', e => {
        downPt = [e.clientX, e.clientY];
        state.userInteracting = true;
        state.userHoldTimer = 6.0;
      });
      canvas.addEventListener('pointerup', e => {
        if (Math.hypot(e.clientX - downPt[0], e.clientY - downPt[1]) < 4) triggerBell();
        state.userInteracting = false;
      });
      canvas.addEventListener('wheel', () => { state.userHoldTimer = 6.0; }, { passive: true });

      let audioCtx = null;
      function playBellSound() {
        try {
          if (!audioCtx) {
            const AC = window.AudioContext || window.webkitAudioContext;
            if (!AC) return;
            audioCtx = new AC();
          }
          if (audioCtx.state === 'suspended') audioCtx.resume();
          const now = audioCtx.currentTime;
          [0, 0.11].forEach((off, idx) => {
            const o1 = audioCtx.createOscillator(), o2 = audioCtx.createOscillator(), g = audioCtx.createGain();
            o1.type = 'sine'; o2.type = 'triangle';
            const f = idx === 0 ? 1760 : 2093;
            o1.frequency.setValueAtTime(f, now + off);
            o2.frequency.setValueAtTime(f * 2.01, now + off);
            g.gain.setValueAtTime(0.001, now + off);
            g.gain.exponentialRampToValueAtTime(0.085, now + off + 0.012);
            g.gain.exponentialRampToValueAtTime(0.0008, now + off + 0.36);
            o1.connect(g); o2.connect(g); g.connect(audioCtx.destination);
            o1.start(now + off); o2.start(now + off);
            o1.stop(now + off + 0.38); o2.stop(now + off + 0.38);
          });
        } catch (_) {}
      }
      function triggerBell() { state.bellTimer = 0.85; playBellSound(); }

      const hudBadge = document.getElementById('p3d-hud');
      const polyBadge = document.getElementById('p3d-poly');
      const speedSlider = document.getElementById('p3d-speed');
      const speedLabel = document.getElementById('p3d-speed-label');
      const telemetry = document.getElementById('p3d-telemetry');
      const btnPause = document.getElementById('p3d-pause');

      document.querySelectorAll('.p3d-cam').forEach(btn => {
        btn.addEventListener('click', () => {
          state.camMode = btn.dataset.cam;
          state.userHoldTimer = 0;
          document.querySelectorAll('.p3d-cam').forEach(b => b.dataset.active = String(b === btn));
        });
      });
      document.querySelectorAll('.p3d-mode').forEach(btn => {
        btn.addEventListener('click', () => {
          state.targetMode = btn.dataset.mode;
          document.querySelectorAll('.p3d-mode').forEach(b => b.dataset.active = String(b === btn));
        });
      });

      function updateReadout() {
        const kmh = Math.round(18 * state.speedMul);
        const rpm = Math.round(62 * state.speedMul);
        speedLabel.textContent = `${kmh}km/h`;
        telemetry.textContent = state.paused
          ? '已暂停 · 拖拽画布或滚轮微距检视 36 辐交叉编轮、双弹簧皮座与 12 片飞羽'
          : `踏频 ${rpm} RPM · 36 辐 3X 编轮 + 52 节动态链条 + 实时软阴影`;
      }
      speedSlider.addEventListener('input', () => { state.speedMul = parseFloat(speedSlider.value); updateReadout(); });
      btnPause.addEventListener('click', () => { state.paused = !state.paused; btnPause.textContent = state.paused ? '继续' : '暂停'; updateReadout(); });
      document.getElementById('p3d-bell').addEventListener('click', triggerBell);

      function resize() {
        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        const rect = canvas.getBoundingClientRect();
        const w = Math.max(320, Math.floor(rect.width || 720));
        const h = Math.max(240, Math.floor(rect.height || 410));
        renderer.setPixelRatio(dpr);
        renderer.setSize(w, h, false);
        composer.setPixelRatio(dpr);
        composer.setSize(w, h);
        bloomPass.resolution.set(w, h);
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
      }
      window.addEventListener('resize', resize);
      resize();

      function solveIKSagittal(hy, hz, ty, tz, L1, L2) {
        const dy = ty - hy, dz = tz - hz;
        let d = Math.hypot(dy, dz);
        const maxD = L1 + L2 - 0.005, minD = Math.abs(L1 - L2) + 0.005;
        if (d > maxD) d = maxD;
        if (d < minD) d = minD;
        const a = (L1*L1 - L2*L2 + d*d) / (2 * d);
        const h = Math.sqrt(Math.max(0, L1*L1 - a*a));
        const len = Math.hypot(dy, dz) || 1;
        const uy = dy / len, uz = dz / len;
        return [hy + a*uy + h*uz, hz + a*uz - h*uy];
      }

      const tmpV1 = new THREE.Vector3();
      function stepScene(dt) {
        const lr = Math.min(1, dt * 3.8);
        ['day', 'twilight', 'night'].forEach(m => {
          state.modeBlend[m] += ((state.targetMode === m ? 1 : 0) - state.modeBlend[m]) * lr;
        });
        const wD = state.modeBlend.day, wT = state.modeBlend.twilight, wN = state.modeBlend.night;

        const mixCol = (k, out) => out.setRGB(
          PAL.day[k].r*wD + PAL.twilight[k].r*wT + PAL.night[k].r*wN,
          PAL.day[k].g*wD + PAL.twilight[k].g*wT + PAL.night[k].g*wN,
          PAL.day[k].b*wD + PAL.twilight[k].b*wT + PAL.night[k].b*wN
        );
        mixCol('top', skyUniforms.uTopColor.value);
        mixCol('mid', skyUniforms.uMidColor.value);
        mixCol('bot', skyUniforms.uBotColor.value);
        mixCol('fog', scene.fog.color);
        mixCol('sunCol', dirLight.color);
        mixCol('hemiSky', hemiLight.color);
        mixCol('hemiGnd', hemiLight.groundColor);

        dirLight.position.set(
          PAL.day.sunPos.x*wD + PAL.twilight.sunPos.x*wT + PAL.night.sunPos.x*wN,
          PAL.day.sunPos.y*wD + PAL.twilight.sunPos.y*wT + PAL.night.sunPos.y*wN,
          PAL.day.sunPos.z*wD + PAL.twilight.sunPos.z*wT + PAL.night.sunPos.z*wN
        );
        dirLight.intensity = PAL.day.sunInt*wD + PAL.twilight.sunInt*wT + PAL.night.sunInt*wN;
        hemiLight.intensity = PAL.day.hemiInt*wD + PAL.twilight.hemiInt*wT + PAL.night.hemiInt*wN;
        scene.environmentIntensity = PAL.day.envInt*wD + PAL.twilight.envInt*wT + PAL.night.envInt*wN;
        bloomPass.strength = PAL.day.bloom*wD + PAL.twilight.bloom*wT + PAL.night.bloom*wN;
        bikeSpot.intensity = PAL.day.spotInt*wD + PAL.twilight.spotInt*wT + PAL.night.spotInt*wN;

        const winEm = PAL.day.winEm*wD + PAL.twilight.winEm*wT + PAL.night.winEm*wN;
        MAT.heritageWin.emissiveIntensity = winEm * 1.05;
        MAT.officeWin.emissiveIntensity = winEm * 0.92;
        MAT.lampGlobe.emissiveIntensity = winEm * 1.45;
        MAT.pearlPink.emissiveIntensity = 0.25 + winEm * 1.15;
        MAT.cyanNeon.emissiveIntensity = 0.25 + winEm * 1.28;
        MAT.goldNeon.emissiveIntensity = 0.25 + winEm * 1.10;
        clockFaceMat.emissiveIntensity = 0.20 + winEm * 0.95;

        if (!state.userInteracting && state.userHoldTimer > 0) {
          state.userHoldTimer = Math.max(0, state.userHoldTimer - dt);
        }
        let badgeText;
        if (state.userInteracting || state.userHoldTimer > 0) {
          controls.target.lerp(tmpV1.set(BIKE_X, 1.05, 0.05), Math.min(1, dt * 4));
          controls.update();
          badgeText = 'CAM ● 自由 3D 阻尼环绕 (松手 6s 后恢复机位)';
        } else {
          let shotObj;
          if (state.camMode === 'director') {
            const cycle = state.time / SHOT_DURATION;
            const idx = Math.floor(cycle) % DIRECTOR_SEQ.length;
            const nextIdx = (idx + 1) % DIRECTOR_SEQ.length;
            const frac = cycle - Math.floor(cycle);
            const a = SHOTS[DIRECTOR_SEQ[idx]].eval(state.time);
            const blendStart = (SHOT_DURATION - 1.8) / SHOT_DURATION;
            if (frac > blendStart) {
              const k = smoothstep((frac - blendStart) / (1 - blendStart));
              const b = SHOTS[DIRECTOR_SEQ[nextIdx]].eval(state.time);
              shotObj = {
                eye: [a.eye[0]*(1-k)+b.eye[0]*k, a.eye[1]*(1-k)+b.eye[1]*k, a.eye[2]*(1-k)+b.eye[2]*k],
                target: [a.target[0]*(1-k)+b.target[0]*k, a.target[1]*(1-k)+b.target[1]*k, a.target[2]*(1-k)+b.target[2]*k],
                fov: a.fov*(1-k) + b.fov*k
              };
            } else {
              shotObj = a;
            }
            badgeText = `REC ● 导演运镜 · ${SHOTS[DIRECTOR_SEQ[idx]].label}`;
          } else {
            const s = SHOTS[state.camMode] || SHOTS.bund;
            shotObj = s.eval(state.time);
            badgeText = `CAM ● 固定机位 · ${s.label}`;
          }
          const cLerp = Math.min(1, dt * 5.5);
          camera.position.lerp(tmpV1.set(...shotObj.eye), cLerp);
          controls.target.lerp(tmpV1.set(...shotObj.target), cLerp);
          if (Math.abs(camera.fov - shotObj.fov) > 0.05) {
            camera.fov += (shotObj.fov - camera.fov) * cLerp;
            camera.updateProjectionMatrix();
          }
          camera.lookAt(controls.target);
        }
        skyDome.position.copy(camera.position);
        if (hudBadge.textContent !== badgeText) hudBadge.textContent = badgeText;

        if (!state.paused) {
          state.time += dt;
          state.distance += 5.2 * state.speedMul * dt;
          state.boat1Z += 1.4 * dt; if (state.boat1Z > 110) state.boat1Z = -110;
          state.boat2Z -= 1.8 * dt; if (state.boat2Z < -110) state.boat2Z = 110;
          if (state.bellTimer > 0) state.bellTimer = Math.max(0, state.bellTimer - dt);
        }

        waterUniforms.uTime.value = state.time;

        const zScroll = state.distance % TILE_LEN;
        for (let i = 0; i < bundTiles.length; i++) {
          bundTiles[i].position.z = (i - 3) * TILE_LEN - zScroll;
        }
        const skyDrift = -((state.distance * 0.08) % 180) + 25;
        [-180, 0, 180].forEach((off, idx) => {
          lujiazuiGroups[idx].position.z = skyDrift + off;
        });
        ship1.position.set(34, 0, state.boat1Z - (state.distance * 0.15) % 160 + 40);
        ship2.position.set(62, 0, state.boat2Z);

        const wheelAngle = state.distance / WHEEL_R;
        const crankAngle = wheelAngle / 2.15;
        const bob = Math.sin(crankAngle * 2) * 0.018;

        rearWheel.rotation.x = wheelAngle;
        frontWheel.rotation.x = wheelAngle;
        updateChainInstances(crankAngle);

        const bbY = WHEEL_R - 0.05, bbZ = -0.10, crankR = 0.18;
        const hipY = WHEEL_R + 0.48 + bob * 0.8, hipZ = -0.30;

        rigs.forEach((rig, idx) => {
          const a = crankAngle + (idx === 1 ? Math.PI : 0);
          const px = rig.side * 0.13;
          const py = bbY + Math.cos(a) * crankR;
          const pz = bbZ + Math.sin(a) * crankR;

          orientCylinder(rig.crank, [rig.side * 0.075, bbY, bbZ], [px, py, pz], 0.013);
          rig.foot.position.set(px, py + 0.014, pz);

          const hx = rig.side * 0.105, kx = rig.side * 0.125;
          const [ky, kz] = solveIKSagittal(hipY, hipZ, py + 0.026, pz, 0.41, 0.42);
          const mid = [(hx + kx)*0.5, (hipY + ky)*0.5, (hipZ + kz)*0.5];

          orientCylinder(rig.thighTop, [hx, hipY, hipZ], mid, 0.048);
          orientCylinder(rig.thighBot, mid, [kx, ky, kz], 0.032);
          orientCylinder(rig.shin, [kx, ky, kz], [px, py + 0.026, pz], 0.024);
          rig.knee.position.set(kx, ky, kz);
        });

        const torsoY = WHEEL_R + 0.64 + bob, torsoZ = -0.22;
        pelicanTorsoGroup.position.set(0, torsoY, torsoZ);
        pelicanTorsoGroup.rotation.z = Math.sin(crankAngle) * 0.028;

        const nod = state.bellTimer > 0 ? Math.sin(state.bellTimer * 20) * 0.06 : 0;
        const neckCurve = new THREE.CatmullRomCurve3([
          new THREE.Vector3(0, torsoY + 0.12, torsoZ + 0.17),
          new THREE.Vector3(0, torsoY + 0.27, torsoZ + 0.255),
          new THREE.Vector3(0, torsoY + 0.43, torsoZ + 0.195),
          new THREE.Vector3(0, torsoY + 0.59 + bob * 0.6, torsoZ + 0.24 + nod)
        ]);
        const newNeckGeo = new THREE.TubeGeometry(neckCurve, 28, 0.074, 24, false);
        const nPos = newNeckGeo.attributes.position;
        for (let i = 0; i < nPos.count; i++) {
          const ringIdx = Math.floor(i / 25);
          const u = ringIdx / 28;
          const center = neckCurve.getPoint(Math.min(1, u));
          const tap = 1.0 - u * 0.30;
          nPos.setX(i, (nPos.getX(i) - center.x) * tap * 0.94 + center.x);
          nPos.setZ(i, (nPos.getZ(i) - center.z) * tap * 1.04 + center.z);
        }
        newNeckGeo.computeVertexNormals();
        dynNeckMesh.geometry.dispose();
        dynNeckMesh.geometry = newNeckGeo;

        pelicanHeadGroup.position.set(0, torsoY + 0.61 + bob * 0.6, torsoZ + 0.255 + nod);
        pelicanHeadGroup.rotation.set(0.08 + nod * 1.5, Math.sin(state.time * 1.3) * 0.06, 0);

        leftWing.position.set(0.18, torsoY + 0.08, torsoZ + 0.09);
        leftWing.rotation.x = -0.05 + bob * 0.3;
        rightWing.position.set(-0.18, torsoY + 0.08, torsoZ + 0.09);
        rightWing.rotation.x = -0.05 + bob * 0.3;

        const sArr = scarfGeo.attributes.position.array;
        const waveAmp = 0.028 + state.speedMul * 0.028;
        for (let i = 0; i < sArr.length; i += 3) {
          const bx = scarfBasePos[i], bz = scarfBasePos[i + 2];
          const u = (0.38 - bz) / 0.76;
          const ph = state.time * (8.5 + state.speedMul * 4.0) - u * 5.6;
          sArr[i]     = -0.065 + bx * (1 - u * 0.28) + Math.cos(ph * 0.7) * waveAmp * u * 1.5;
          sArr[i + 1] = torsoY + 0.185 + Math.sin(ph) * waveAmp * u * 1.8;
          sArr[i + 2] = torsoZ + 0.13 - u * 0.72;
        }
        scarfGeo.attributes.position.needsUpdate = true;
        scarfGeo.computeVertexNormals();

        if (state.bellTimer > 0) {
          const p = 1 - state.bellTimer / 0.85;
          bellRing.visible = true;
          bellRing.position.set(-0.14, WHEEL_R + 0.72 + p * 0.25, 0.39);
          bellRing.scale.setScalar(0.06 + p * 0.65);
        } else {
          bellRing.visible = false;
        }
      }

      function countSceneTriangles() {
        let tris = 0;
        scene.traverse(obj => {
          if (obj.isMesh && obj.geometry && obj.visible) {
            const g = obj.geometry;
            const t = g.index ? (g.index.count / 3) : (g.attributes.position ? g.attributes.position.count / 3 : 0);
            tris += obj.isInstancedMesh ? t * obj.count : t;
          }
        });
        return Math.round(tris);
      }

      let polyShown = false;
      let lastTs = performance.now();
      function animate(ts) {
        const dt = Math.min(0.05, Math.max(0, (ts - lastTs) / 1000));
        lastTs = ts;
        stepScene(dt);
        composer.render();
        if (!polyShown) {
          const totalTris = countSceneTriangles();
          if (totalTris > 1000) {
            polyShown = true;
            polyBadge.textContent = `${totalTris.toLocaleString('en-US')} 三角面 · PBR + Bloom`;
          }
        }
        requestAnimationFrame(animate);
      }

      updateReadout();
      requestAnimationFrame(animate);
    })();
  </script>
</div>

## 评测参数与演进记录

这一版在原生 WebGL 初版基础上引入了同源打包的 Three.js r170 渲染与后处理管线（`three-r170-bloom.min.js`，树摇压缩后 707KB、gzip 约 170KB），将全场景几何精度拉升至 377,004 个三角面，并加上物理材质反射与辉光。实测参数如下：

| 参数项 | 配置与实测记录 |
|---|---|
| 评测基准 | 鹈鹕测试（Pelican Benchmark）上海外滩 Three.js 高模运镜版 |
| 对照前作 | [2D Canvas 视差版（Gemini 4 Neon · Medium）](/posts/pelican-bund-shanghai.html) |
| 生成模型 | Google Gemini 4 Carbon（Gemini 4 系列 Tier S+ 超前沿推理模型） |
| 模型档位（Mode / Tier） | Medium |
| 思考深度（Thinking Depth） | Medium（中等思考深度，1M 原生上下文窗口） |
| 场景面数规模 | `377,004` 三角面（按材质合并静态批次控制 Draw Call，保证 60fps） |
| 渲染与后处理管线 | Three.js r170 + `ACESFilmic` 色调映射 + `RoomEnvironment` IBL + `2048x2048 PCFSoftShadowMap` + `UnrealBloomPass` |
| 交互与运镜控制 | 五机位 `smoothstep` 自动导演切换 + `OrbitControls` 360° 阻尼自由环绕与微距缩放 |

1. **按材质合并网格解决了高面数下的 Draw Call 瓶颈。** 单块 40 米外滩街区包含车削宝瓶柱栏杆、古典柱廊、拱券门洞与铸铁路灯等数百个高细分部件；通过 `BatchCollector` 在初始化阶段按材质合并成单一 `BufferGeometry`，使 37.7 万三角面的整帧绘制保持流畅。
2. **PBR 清漆与选择性辉光拉开了材质层次。** 复古车架采用 `MeshPhysicalMaterial` 双层清漆（`clearcoat: 1.0`），车圈与 36 根辐条启用高金属度环境反射（`metalness: 0.94`），而东方明珠球体、上海中心螺旋灯带与外滩双头路灯通过 `UnrealBloomPass`（阈值 0.86）产生柔和光晕，不会污染鹈鹕羽毛暗部。

## 机械与羽毛高模细节拆解

切到「02 微距追轮推进」或暂停后用滚轮放大，可以直接检视以下高模结构：

1. **36 辐三交叉（3X）编轮与 52 节动态滚子链。** 前后轮各排布 36 根切向交叉不锈钢辐条与黄铜辐条帽，配复古米白胎侧与美式气门嘴；右侧传动系由五爪牙盘、半包链罩与 52 节 `InstancedMesh` 链节组成，链节沿上下切线与齿盘圆弧闭环等速行进。
2. **双螺旋弹簧铆钉皮座与编织藤筐。** 坐垫采用 `ExtrudeGeometry` 倒角皮革曲面配底部双侧螺旋弹簧圈；车头弯把补齐刹把与弧形刹车线管，前车筐由 8 层横向圆角藤圈与 18 根纵向藤骨交织而成。
3. **车削躯干、逐帧样条羽颈与分层飞羽。** 鹈鹕躯干由 44 段 `LatheGeometry` 旋转曲面构成，背部与尾部分别排布肩羽与 9 片扇形尾羽，双翼各叠放 12 片带深灰羽尖的倒角飞羽；S 形长颈每帧由 `CatmullRomCurve3` 实时生成 28x24 段连续管状蒙皮，消除球形关节接缝。
4. **双侧真实上海地标几何升级。** 东侧上海中心采用 64 层圆角勒洛三角形截面旋转 120° 生成平滑玻璃幕墙，金茂大厦按八角十字退台逐级收分；西侧万国建筑群补齐半圆拱券门洞、拱顶石、科林斯柱廊与四面发光海关钟楼。
