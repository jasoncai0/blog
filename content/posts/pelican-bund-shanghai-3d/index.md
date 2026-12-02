---
title: "鹈鹕骑行上海外滩（3D 运镜版）：原生 WebGL 与五机位导演系统"
date: 2026-12-02T12:45:00+08:00
summary: "使用 Google Gemini 4 Carbon（Medium 档位 / Medium 思考深度）生成的上海外滩鹈鹕骑行 3D 运镜版，基于零依赖原生 WebGL 构建西侧万国建筑群与东侧陆家嘴双侧三维场景、双侧二连杆逆运动学与五机位平滑运镜。"
description: "鹈鹕测试（Pelican Benchmark）上海外滩 3D 多机位运镜版实测：Gemini 4 Carbon（Medium 思考深度）评测参数、原生 WebGL 渲染管线与三维运动学拆解。"
tags:
  - pelican-test
  - evaluation
  - codegen
  - game-dev
---

这篇是前文 [2D Canvas 版外滩鹈鹕骑行](/posts/pelican-bund-shanghai.html) 的三维运镜升级实测，由 Google Gemini 4 Carbon 在 Medium 档位与 Medium 思考深度下生成。整套画面基于原生 WebGL1 手写着色器与程序化三维网格构建，不引入 Three.js 等外部图形库；摄像机支持五机位自动导演切换与鼠标自由 360° 环绕，同时把浦西万国建筑群与浦东陆家嘴天际线放进同一个右手三维坐标系。

## 在线 3D 演示与机位切换

默认开启「导演运镜」，每 6.5 秒在五个机位之间做平滑插值过渡。也可以手动锁定单机位、切换「黄昏 / 夜景 / 午后」光照、拖动滑块改配速，或在画布上按住拖拽自由环绕、滚轮缩放、点击触发 3D 声波车铃。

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
      height: 400px;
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
      background: rgba(12, 16, 26, 0.52);
      color: rgba(255, 255, 255, 0.92);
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
      background: rgba(12, 16, 26, 0.42);
      color: rgba(255, 255, 255, 0.84);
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
      <button type="button" class="p3d-btn p3d-cam" data-cam="low" data-active="false">低角追轮</button>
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
    <canvas id="p3d-stage" class="p3d-canvas" aria-label="3D 鹈鹕骑行上海外滩多机位动画"></canvas>
    <div id="p3d-hud" class="p3d-hud">REC ● 导演运镜 · 01 侧跟陆家嘴 (32mm)</div>
    <div class="p3d-hint">拖拽画面自由 3D 环绕 · 滚轮缩放 · 点击按铃</div>
  </div>

  <div class="p3d-foot">
    <span>鹈鹕测试 3D 版 · Gemini 4 Carbon (Medium 档位 / Medium 思考深度) · 原生 WebGL</span>
    <span id="p3d-telemetry" class="p3d-mono">踏频 62 RPM · 西侧万国建筑群 ↔ 东侧黄浦江与陆家嘴</span>
  </div>

  <script>
    (() => {
      const canvas = document.getElementById('p3d-stage');
      if (!canvas) return;
      const gl = canvas.getContext('webgl', { antialias: true, alpha: false, powerPreference: 'high-performance' });
      if (!gl) return;

      const M4 = {
        create() {
          const m = new Float32Array(16);
          m[0] = m[5] = m[10] = m[15] = 1;
          return m;
        },
        mul(out, a, b) {
          const a00=a[0],a01=a[1],a02=a[2],a03=a[3], a10=a[4],a11=a[5],a12=a[6],a13=a[7],
                a20=a[8],a21=a[9],a22=a[10],a23=a[11], a30=a[12],a31=a[13],a32=a[14],a33=a[15];
          for (let c = 0; c < 4; c++) {
            const b0=b[c*4], b1=b[c*4+1], b2=b[c*4+2], b3=b[c*4+3];
            out[c*4]   = a00*b0 + a10*b1 + a20*b2 + a30*b3;
            out[c*4+1] = a01*b0 + a11*b1 + a21*b2 + a31*b3;
            out[c*4+2] = a02*b0 + a12*b1 + a22*b2 + a32*b3;
            out[c*4+3] = a03*b0 + a13*b1 + a23*b2 + a33*b3;
          }
          return out;
        },
        perspective(out, fovy, aspect, near, far) {
          const f = 1.0 / Math.tan(fovy * 0.5), nf = 1.0 / (near - far);
          out.fill(0);
          out[0] = f / aspect; out[5] = f;
          out[10] = (far + near) * nf; out[11] = -1;
          out[14] = 2 * far * near * nf;
          return out;
        },
        lookAt(out, ex, ey, ez, tx, ty, tz, ux, uy, uz) {
          let zx = ex - tx, zy = ey - ty, zz = ez - tz;
          let len = Math.hypot(zx, zy, zz) || 1;
          zx /= len; zy /= len; zz /= len;
          let xx = uy * zz - uz * zy, xy = uz * zx - ux * zz, xz = ux * zy - uy * zx;
          len = Math.hypot(xx, xy, xz) || 1;
          xx /= len; xy /= len; xz /= len;
          const yx = zy * xz - zz * xy, yy = zz * xx - zx * xz, yz = zx * xy - zy * xx;
          out[0]=xx; out[1]=yx; out[2]=zx; out[3]=0;
          out[4]=xy; out[5]=yy; out[6]=zy; out[7]=0;
          out[8]=xz; out[9]=yz; out[10]=zz; out[11]=0;
          out[12]=-(xx*ex + xy*ey + xz*ez);
          out[13]=-(yx*ex + yy*ey + yz*ez);
          out[14]=-(zx*ex + zy*ey + zz*ez);
          out[15]=1;
          return out;
        },
        fromTRS(out, tx, ty, tz, rx, ry, rz, sx, sy, sz) {
          const cx=Math.cos(rx), sxn=Math.sin(rx), cy=Math.cos(ry), syn=Math.sin(ry), cz=Math.cos(rz), szn=Math.sin(rz);
          const r00 = cy*cz + syn*sxn*szn, r01 = cx*szn, r02 = -syn*cz + cy*sxn*szn;
          const r10 = -cy*szn + syn*sxn*cz, r11 = cx*cz, r12 = syn*szn + cy*sxn*cz;
          const r20 = syn*cx,               r21 = -sxn,  r22 = cy*cx;
          out[0]=r00*sx; out[1]=r01*sx; out[2]=r02*sx; out[3]=0;
          out[4]=r10*sy; out[5]=r11*sy; out[6]=r12*sy; out[7]=0;
          out[8]=r20*sz; out[9]=r21*sz; out[10]=r22*sz; out[11]=0;
          out[12]=tx;    out[13]=ty;    out[14]=tz;    out[15]=1;
          return out;
        },
        normalMat3(out, m) {
          const a00=m[0],a01=m[1],a02=m[2], a10=m[4],a11=m[5],a12=m[6], a20=m[8],a21=m[9],a22=m[10];
          const b01 = a22*a11 - a12*a21, b11 = -a22*a10 + a12*a20, b21 = a21*a10 - a11*a20;
          let det = a00*b01 + a01*b11 + a02*b21;
          det = det ? 1.0 / det : 1.0;
          out[0] = b01*det; out[1] = (-a22*a01 + a02*a21)*det; out[2] = (a12*a01 - a02*a11)*det;
          out[3] = b11*det; out[4] = (a22*a00 - a02*a20)*det;  out[5] = (-a12*a00 + a02*a10)*det;
          out[6] = b21*det; out[7] = (-a21*a00 + a01*a20)*det; out[8] = (a11*a00 - a01*a10)*det;
          return out;
        },
        transformPoint(m, x, y, z) {
          return [
            m[0]*x + m[4]*y + m[8]*z + m[12],
            m[1]*x + m[5]*y + m[9]*z + m[13],
            m[2]*x + m[6]*y + m[10]*z + m[14]
          ];
        },
        transformDir(n3, x, y, z) {
          const nx = n3[0]*x + n3[3]*y + n3[6]*z;
          const ny = n3[1]*x + n3[4]*y + n3[7]*z;
          const nz = n3[2]*x + n3[5]*y + n3[8]*z;
          const l = Math.hypot(nx, ny, nz) || 1;
          return [nx/l, ny/l, nz/l];
        }
      };

      const VS_SRC = `
        attribute vec3 aPos;
        attribute vec3 aNorm;
        attribute vec3 aColor;
        attribute float aEmissive;
        attribute vec2 aUV;

        uniform mat4 uVP;
        uniform mat4 uModel;
        uniform mat3 uNormMat;

        varying vec3 vWorldPos;
        varying vec3 vNorm;
        varying vec3 vColor;
        varying float vEmissive;
        varying vec2 vUV;

        void main() {
          vec4 wp = uModel * vec4(aPos, 1.0);
          vWorldPos = wp.xyz;
          vNorm = normalize(uNormMat * aNorm);
          vColor = aColor;
          vEmissive = aEmissive;
          vUV = aUV;
          gl_Position = uVP * wp;
        }
      `;

      const FS_SRC = `
        precision mediump float;

        varying vec3 vWorldPos;
        varying vec3 vNorm;
        varying vec3 vColor;
        varying float vEmissive;
        varying vec2 vUV;

        uniform vec3 uSunDir;
        uniform vec3 uSunColor;
        uniform vec3 uSkyAmb;
        uniform vec3 uGroundAmb;
        uniform vec3 uCamPos;
        uniform vec3 uFogColor;
        uniform float uFogNear;
        uniform float uFogFar;
        uniform float uSpec;
        uniform float uEmissiveGain;
        uniform float uUseTex;
        uniform vec4 uTint;
        uniform sampler2D uTex;

        void main() {
          if (uUseTex < -0.5) {
            float h = clamp(normalize(vWorldPos - uCamPos).y * 2.2, 0.0, 1.0);
            gl_FragColor = vec4(mix(uFogColor, uTint.rgb, pow(h, 0.62)), 1.0);
            return;
          }
          vec3 baseCol = vColor * uTint.rgb;
          if (uUseTex > 0.5) {
            vec4 texel = texture2D(uTex, vUV);
            baseCol *= texel.rgb;
          }

          vec3 N = normalize(vNorm);
          float ndl = max(dot(N, uSunDir), 0.0);
          float wrap = max((dot(N, uSunDir) + 0.25) / 1.25, 0.0);
          vec3 hemi = mix(uGroundAmb, uSkyAmb, N.y * 0.5 + 0.5);

          vec3 V = normalize(uCamPos - vWorldPos);
          vec3 H = normalize(uSunDir + V);
          float spec = pow(max(dot(N, H), 0.0), 28.0) * uSpec * (0.35 + 0.65 * ndl);

          vec3 lit = baseCol * (hemi + uSunColor * wrap) + vec3(spec);
          float em = clamp(vEmissive * uEmissiveGain, 0.0, 1.35);
          vec3 col = mix(lit, baseCol * (1.0 + 0.28 * em), clamp(em, 0.0, 1.0));

          float dist = length(vWorldPos - uCamPos);
          float fogF = clamp((dist - uFogNear) / (uFogFar - uFogNear), 0.0, 1.0);
          col = mix(col, uFogColor, fogF * fogF * 0.88);

          gl_FragColor = vec4(col, uTint.a);
        }
      `;

      function compileShader(type, src) {
        const s = gl.createShader(type);
        gl.shaderSource(s, src);
        gl.compileShader(s);
        return s;
      }
      const prog = gl.createProgram();
      gl.attachShader(prog, compileShader(gl.VERTEX_SHADER, VS_SRC));
      gl.attachShader(prog, compileShader(gl.FRAGMENT_SHADER, FS_SRC));
      gl.linkProgram(prog);
      gl.useProgram(prog);

      const LOC = {
        aPos: gl.getAttribLocation(prog, 'aPos'),
        aNorm: gl.getAttribLocation(prog, 'aNorm'),
        aColor: gl.getAttribLocation(prog, 'aColor'),
        aEmissive: gl.getAttribLocation(prog, 'aEmissive'),
        aUV: gl.getAttribLocation(prog, 'aUV'),
        uVP: gl.getUniformLocation(prog, 'uVP'),
        uModel: gl.getUniformLocation(prog, 'uModel'),
        uNormMat: gl.getUniformLocation(prog, 'uNormMat'),
        uSunDir: gl.getUniformLocation(prog, 'uSunDir'),
        uSunColor: gl.getUniformLocation(prog, 'uSunColor'),
        uSkyAmb: gl.getUniformLocation(prog, 'uSkyAmb'),
        uGroundAmb: gl.getUniformLocation(prog, 'uGroundAmb'),
        uCamPos: gl.getUniformLocation(prog, 'uCamPos'),
        uFogColor: gl.getUniformLocation(prog, 'uFogColor'),
        uFogNear: gl.getUniformLocation(prog, 'uFogNear'),
        uFogFar: gl.getUniformLocation(prog, 'uFogFar'),
        uSpec: gl.getUniformLocation(prog, 'uSpec'),
        uEmissiveGain: gl.getUniformLocation(prog, 'uEmissiveGain'),
        uUseTex: gl.getUniformLocation(prog, 'uUseTex'),
        uTint: gl.getUniformLocation(prog, 'uTint'),
        uTex: gl.getUniformLocation(prog, 'uTex')
      };

      const FLOATS_PER_VERT = 12;
      const BYTE_STRIDE = FLOATS_PER_VERT * 4;

      class MeshBuilder {
        constructor() { this.data = []; }
        pushV(px, py, pz, nx, ny, nz, col, em = 0, u = 0, v = 0, mat = null, n3 = null) {
          if (mat) {
            [px, py, pz] = M4.transformPoint(mat, px, py, pz);
            [nx, ny, nz] = M4.transformDir(n3, nx, ny, nz);
          }
          this.data.push(px, py, pz, nx, ny, nz, col[0], col[1], col[2], em, u, v);
        }
        pushTri(p0, p1, p2, n0, n1, n2, col, em = 0, uv0 = [0,0], uv1 = [0,0], uv2 = [0,0], mat = null) {
          const n3 = mat ? M4.normalMat3(new Float32Array(9), mat) : null;
          this.pushV(p0[0],p0[1],p0[2], n0[0],n0[1],n0[2], col, em, uv0[0],uv0[1], mat, n3);
          this.pushV(p1[0],p1[1],p1[2], n1[0],n1[1],n1[2], col, em, uv1[0],uv1[1], mat, n3);
          this.pushV(p2[0],p2[1],p2[2], n2[0],n2[1],n2[2], col, em, uv2[0],uv2[1], mat, n3);
        }
        pushQuad(p0, p1, p2, p3, n, col, em = 0, mat = null, uvs = null) {
          const u0 = uvs ? uvs[0] : [0,1], u1 = uvs ? uvs[1] : [1,1], u2 = uvs ? uvs[2] : [1,0], u3 = uvs ? uvs[3] : [0,0];
          this.pushTri(p0, p1, p2, n, n, n, col, em, u0, u1, u2, mat);
          this.pushTri(p0, p2, p3, n, n, n, col, em, u0, u2, u3, mat);
        }
        addBox(w, h, d, col, em = 0, mat = null) {
          const x = w*0.5, y = h*0.5, z = d*0.5;
          this.pushQuad([-x,-y, z],[ x,-y, z],[ x, y, z],[-x, y, z],[ 0, 0, 1], col, em, mat);
          this.pushQuad([ x,-y,-z],[-x,-y,-z],[-x, y,-z],[ x, y,-z],[ 0, 0,-1], col, em, mat);
          this.pushQuad([ x,-y, z],[ x,-y,-z],[ x, y,-z],[ x, y, z],[ 1, 0, 0], col, em, mat);
          this.pushQuad([-x,-y,-z],[-x,-y, z],[-x, y, z],[-x, y,-z],[-1, 0, 0], col, em, mat);
          this.pushQuad([-x, y, z],[ x, y, z],[ x, y,-z],[-x, y,-z],[ 0, 1, 0], col, em, mat);
          this.pushQuad([-x,-y,-z],[ x,-y,-z],[ x,-y, z],[-x,-y, z],[ 0,-1, 0], col, em, mat);
        }
        addTexturedQuad(w, h, col, em = 0, mat = null) {
          const x = w*0.5, y = h*0.5;
          this.pushQuad([-x,-y,0],[x,-y,0],[x,y,0],[-x,y,0],[0,0,1], col, em, mat,
            [[0,1],[1,1],[1,0],[0,0]]);
        }
        addCylinder(rTop, rBot, h, segs, col, em = 0, mat = null, caps = true) {
          const y0 = -h*0.5, y1 = h*0.5;
          const slope = (rBot - rTop) / (h || 1);
          for (let i = 0; i < segs; i++) {
            const a0 = (i / segs) * Math.PI * 2, a1 = ((i + 1) / segs) * Math.PI * 2;
            const c0 = Math.cos(a0), s0 = Math.sin(a0), c1 = Math.cos(a1), s1 = Math.sin(a1);
            const n0 = [c0, slope, s0], n1 = [c1, slope, s1];
            const p00 = [c0*rBot, y0, s0*rBot], p10 = [c1*rBot, y0, s1*rBot];
            const p11 = [c1*rTop, y1, s1*rTop], p01 = [c0*rTop, y1, s0*rTop];
            this.pushTri(p00, p11, p10, n0, n1, n1, col, em, [0,0],[0,0],[0,0], mat);
            this.pushTri(p00, p01, p11, n0, n0, n1, col, em, [0,0],[0,0],[0,0], mat);
            if (caps && rTop > 0.001) {
              this.pushTri([0,y1,0], p01, p11, [0,1,0],[0,1,0],[0,1,0], col, em, [0,0],[0,0],[0,0], mat);
            }
            if (caps && rBot > 0.001) {
              this.pushTri([0,y0,0], p10, p00, [0,-1,0],[0,-1,0],[0,-1,0], col, em, [0,0],[0,0],[0,0], mat);
            }
          }
        }
        addTube(p0, p1, r0, r1, segs, col, em = 0, caps = true) {
          const dx = p1[0]-p0[0], dy = p1[1]-p0[1], dz = p1[2]-p0[2];
          const len = Math.hypot(dx, dy, dz);
          if (len < 1e-4) return;
          const ux = dx/len, uy = dy/len, uz = dz/len;
          let ax = Math.abs(uy) < 0.9 ? 0 : 1, ay = Math.abs(uy) < 0.9 ? 1 : 0, az = 0;
          let bx = uy*az - uz*ay, by = uz*ax - ux*az, bz = ux*ay - uy*ax;
          const bl = Math.hypot(bx, by, bz) || 1;
          bx /= bl; by /= bl; bz /= bl;
          const cx = uy*bz - uz*by, cy = uz*bx - ux*bz, cz = ux*by - uy*bx;
          const m = M4.create();
          m[0]=bx; m[1]=by; m[2]=bz;
          m[4]=ux; m[5]=uy; m[6]=uz;
          m[8]=cx; m[9]=cy; m[10]=cz;
          m[12]=(p0[0]+p1[0])*0.5; m[13]=(p0[1]+p1[1])*0.5; m[14]=(p0[2]+p1[2])*0.5;
          this.addCylinder(r1, r0, len, segs, col, em, m, caps);
        }
        addSphere(rx, ry, rz, latS, lonS, col, em = 0, mat = null) {
          for (let i = 0; i < latS; i++) {
            const t0 = (i / latS) * Math.PI, t1 = ((i + 1) / latS) * Math.PI;
            const y0 = Math.cos(t0), r0 = Math.sin(t0), y1 = Math.cos(t1), r1 = Math.sin(t1);
            for (let j = 0; j < lonS; j++) {
              const p0 = (j / lonS) * Math.PI * 2, p1 = ((j + 1) / lonS) * Math.PI * 2;
              const v00 = [r0*Math.cos(p0)*rx, y0*ry, r0*Math.sin(p0)*rz];
              const v10 = [r0*Math.cos(p1)*rx, y0*ry, r0*Math.sin(p1)*rz];
              const v11 = [r1*Math.cos(p1)*rx, y1*ry, r1*Math.sin(p1)*rz];
              const v01 = [r1*Math.cos(p0)*rx, y1*ry, r1*Math.sin(p0)*rz];
              const n00 = [v00[0]/(rx*rx), v00[1]/(ry*ry), v00[2]/(rz*rz)];
              const n10 = [v10[0]/(rx*rx), v10[1]/(ry*ry), v10[2]/(rz*rz)];
              const n11 = [v11[0]/(rx*rx), v11[1]/(ry*ry), v11[2]/(rz*rz)];
              const n01 = [v01[0]/(rx*rx), v01[1]/(ry*ry), v01[2]/(rz*rz)];
              this.pushTri(v00, v01, v11, n00, n01, n11, col, em, [0,0],[0,0],[0,0], mat);
              this.pushTri(v00, v11, v10, n00, n11, n10, col, em, [0,0],[0,0],[0,0], mat);
            }
          }
        }
        addWheelTorus(R, r, majS, minS, aStart, aEnd, col, em = 0, mat = null) {
          for (let i = 0; i < majS; i++) {
            const u0 = aStart + (i / majS) * (aEnd - aStart);
            const u1 = aStart + ((i + 1) / majS) * (aEnd - aStart);
            const cy0 = Math.cos(u0), cz0 = Math.sin(u0), cy1 = Math.cos(u1), cz1 = Math.sin(u1);
            for (let j = 0; j < minS; j++) {
              const v0 = (j / minS) * Math.PI * 2, v1 = ((j + 1) / minS) * Math.PI * 2;
              const px0 = Math.sin(v0)*r, pr0 = R + Math.cos(v0)*r;
              const px1 = Math.sin(v1)*r, pr1 = R + Math.cos(v1)*r;
              const p00 = [px0, cy0*pr0, cz0*pr0], p10 = [px0, cy1*pr0, cz1*pr0];
              const p11 = [px1, cy1*pr1, cz1*pr1], p01 = [px1, cy0*pr1, cz0*pr1];
              const n00 = [Math.sin(v0), cy0*Math.cos(v0), cz0*Math.cos(v0)];
              const n10 = [Math.sin(v0), cy1*Math.cos(v0), cz1*Math.cos(v0)];
              const n11 = [Math.sin(v1), cy1*Math.cos(v1), cz1*Math.cos(v1)];
              const n01 = [Math.sin(v1), cy0*Math.cos(v1), cz0*Math.cos(v1)];
              this.pushTri(p00, p10, p11, n00, n10, n11, col, em, [0,0],[0,0],[0,0], mat);
              this.pushTri(p00, p11, p01, n00, n11, n01, col, em, [0,0],[0,0],[0,0], mat);
            }
          }
        }
        build(usage = gl.STATIC_DRAW) {
          const arr = new Float32Array(this.data);
          const buf = gl.createBuffer();
          gl.bindBuffer(gl.ARRAY_BUFFER, buf);
          gl.bufferData(gl.ARRAY_BUFFER, arr, usage);
          return { buf, count: arr.length / FLOATS_PER_VERT };
        }
      }

      const tmpM = M4.create();
      const tmpN = new Float32Array(9);
      const idM = M4.create();
      function T(x, y, z, rx=0, ry=0, rz=0, sx=1, sy=1, sz=1) {
        return M4.fromTRS(M4.create(), x, y, z, rx, ry, rz, sx, sy, sz);
      }
      function rgb(r, g, b) { return [r/255, g/255, b/255]; }

      function drawMesh(mesh, modelMat, spec = 0.15, tint = [1,1,1,1], useTex = 0, texObj = null) {
        gl.bindBuffer(gl.ARRAY_BUFFER, mesh.buf);
        gl.enableVertexAttribArray(LOC.aPos);
        gl.vertexAttribPointer(LOC.aPos, 3, gl.FLOAT, false, BYTE_STRIDE, 0);
        gl.enableVertexAttribArray(LOC.aNorm);
        gl.vertexAttribPointer(LOC.aNorm, 3, gl.FLOAT, false, BYTE_STRIDE, 12);
        gl.enableVertexAttribArray(LOC.aColor);
        gl.vertexAttribPointer(LOC.aColor, 3, gl.FLOAT, false, BYTE_STRIDE, 24);
        gl.enableVertexAttribArray(LOC.aEmissive);
        gl.vertexAttribPointer(LOC.aEmissive, 1, gl.FLOAT, false, BYTE_STRIDE, 36);
        gl.enableVertexAttribArray(LOC.aUV);
        gl.vertexAttribPointer(LOC.aUV, 2, gl.FLOAT, false, BYTE_STRIDE, 40);

        M4.normalMat3(tmpN, modelMat);
        gl.uniformMatrix4fv(LOC.uModel, false, modelMat);
        gl.uniformMatrix3fv(LOC.uNormMat, false, tmpN);
        gl.uniform1f(LOC.uSpec, spec);
        gl.uniform1f(LOC.uUseTex, useTex);
        gl.uniform4fv(LOC.uTint, tint);
        if (useTex > 0.5 && texObj) {
          gl.activeTexture(gl.TEXTURE0);
          gl.bindTexture(gl.TEXTURE_2D, texObj);
          gl.uniform1i(LOC.uTex, 0);
        }
        gl.drawArrays(gl.TRIANGLES, 0, mesh.count);
      }

      function makeTexture(w, h, drawFn) {
        const c = document.createElement('canvas');
        c.width = w; c.height = h;
        const cx = c.getContext('2d');
        drawFn(cx, w, h);
        const tex = gl.createTexture();
        gl.bindTexture(gl.TEXTURE_2D, tex);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c);
        gl.generateMipmap(gl.TEXTURE_2D);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
        return tex;
      }

      const signTex = makeTexture(256, 128, (cx, w, h) => {
        cx.fillStyle = '#f4f6fa';
        cx.fillRect(0, 0, w, 30);
        cx.fillStyle = '#1f8a5b';
        cx.fillRect(10, 8, 54, 14);
        cx.fillStyle = '#c93b2b';
        cx.fillRect(w - 64, 8, 54, 14);
        cx.fillStyle = '#263040';
        cx.font = 'bold 14px sans-serif';
        cx.textAlign = 'center';
        cx.fillText('北 N          南 S', w / 2, 20);

        cx.fillStyle = '#1650a2';
        cx.fillRect(0, 30, w, h - 30);
        cx.strokeStyle = 'rgba(255,255,255,0.75)';
        cx.lineWidth = 3;
        cx.strokeRect(6, 36, w - 12, h - 42);

        cx.fillStyle = '#ffffff';
        cx.font = 'bold 38px "PingFang SC", "Microsoft YaHei", sans-serif';
        cx.fillText('中山东一路', w / 2, 82);
        cx.font = 'bold 18px sans-serif';
        cx.fillText('ZHONGSHAN E. 1ST RD', w / 2, 110);
      });

      const clockTex = makeTexture(128, 128, (cx, w, h) => {
        cx.fillStyle = '#3a342c';
        cx.fillRect(0, 0, w, h);
        cx.fillStyle = '#ffebb3';
        cx.beginPath(); cx.arc(64, 64, 52, 0, Math.PI * 2); cx.fill();
        cx.strokeStyle = '#4a3520';
        cx.lineWidth = 5;
        cx.stroke();
        for (let i = 0; i < 12; i++) {
          const a = (i / 12) * Math.PI * 2;
          cx.beginPath();
          cx.moveTo(64 + Math.cos(a)*40, 64 + Math.sin(a)*40);
          cx.lineTo(64 + Math.cos(a)*48, 64 + Math.sin(a)*48);
          cx.stroke();
        }
        cx.lineWidth = 5;
        cx.beginPath(); cx.moveTo(64, 64); cx.lineTo(64, 34); cx.stroke();
        cx.lineWidth = 4;
        cx.beginPath(); cx.moveTo(64, 64); cx.lineTo(88, 72); cx.stroke();
      });

      const TILE_LEN = 40.0;
      const roadTileMesh = (() => {
        const mb = new MeshBuilder();
        mb.addBox(9.8, 0.28, TILE_LEN, rgb(148, 144, 138), 0, T(-9.1, 0.14, 0));
        mb.addBox(8.7, 0.12, TILE_LEN, rgb(54, 58, 66), 0, T(0.15, -0.06, 0));
        mb.addBox(2.9, 0.02, TILE_LEN, rgb(64, 82, 92), 0, T(2.65, 0.01, 0));
        mb.addBox(0.10, 0.025, TILE_LEN, rgb(230, 234, 240), 0.12, T(1.15, 0.015, 0));
        for (let z = -18; z <= 18; z += 5.0) {
          mb.addBox(0.12, 0.025, 2.4, rgb(235, 238, 242), 0.12, T(-1.5, 0.015, z));
        }

        mb.addBox(3.7, 0.95, TILE_LEN, rgb(156, 150, 140), 0, T(6.35, 0.475, 0));
        mb.addBox(0.28, 0.14, TILE_LEN, rgb(186, 180, 170), 0, T(7.9, 1.38, 0));
        for (let z = -19; z <= 19; z += 2.0) {
          mb.addBox(0.22, 0.42, 0.22, rgb(172, 166, 156), 0, T(7.9, 1.15, z));
        }

        for (const lz of [-13.5, 6.5]) {
          const lx = 4.75;
          mb.addCylinder(0.16, 0.22, 0.7, 8, rgb(34, 40, 48), 0, T(lx, 1.25, lz));
          mb.addCylinder(0.065, 0.09, 3.4, 8, rgb(38, 44, 52), 0, T(lx, 3.2, lz));
          mb.addTube([lx - 0.58, 4.65, lz], [lx + 0.58, 4.65, lz], 0.035, 0.035, 6, rgb(38, 44, 52), 0);
          mb.addSphere(0.20, 0.22, 0.20, 8, 10, rgb(255, 236, 180), 1.0, T(lx - 0.58, 4.86, lz));
          mb.addSphere(0.20, 0.22, 0.20, 8, 10, rgb(255, 236, 180), 1.0, T(lx + 0.58, 4.86, lz));
        }

        for (const tz of [-15, -3, 9]) {
          mb.addCylinder(0.14, 0.19, 2.8, 7, rgb(96, 84, 72), 0, T(-5.2, 1.5, tz));
          mb.addSphere(1.35, 1.15, 1.35, 7, 9, rgb(76, 112, 74), 0, T(-5.2, 3.4, tz));
          mb.addSphere(0.95, 0.85, 0.95, 6, 8, rgb(92, 128, 82), 0, T(-4.5, 3.8, tz + 0.6));
        }

        mb.addCylinder(0.045, 0.05, 2.9, 8, rgb(72, 80, 92), 0, T(4.45, 1.45, -3.5));
        mb.addBox(1.38, 0.70, 0.06, rgb(235, 240, 246), 0, T(4.45, 2.75, -3.5));

        const bx = -12.5;
        mb.addBox(9.0, 14.5, 10.5, rgb(182, 170, 152), 0, T(bx, 7.25, -13.0));
        mb.addBox(9.4, 0.5, 10.9, rgb(156, 144, 128), 0, T(bx, 3.6, -13.0));
        mb.addBox(9.4, 0.5, 10.9, rgb(156, 144, 128), 0, T(bx, 11.8, -13.0));
        mb.addBox(4.8, 3.6, 4.8, rgb(188, 176, 158), 0, T(bx + 1.8, 16.2, -13.0));
        mb.addCylinder(0.05, 3.3, 4.2, 4, rgb(42, 132, 108), 0.12, T(bx + 1.8, 20.1, -13.0, 0, Math.PI*0.25, 0));

        mb.addBox(9.2, 13.0, 11.2, rgb(172, 164, 150), 0, T(bx, 6.5, 0.0));
        for (let cz = -3.6; cz <= 3.6; cz += 1.8) {
          mb.addCylinder(0.24, 0.26, 5.2, 8, rgb(196, 188, 174), 0, T(bx + 4.75, 2.7, cz));
        }
        mb.addBox(4.2, 8.5, 4.2, rgb(184, 174, 158), 0, T(bx + 2.0, 17.2, 0.0));
        mb.addBox(3.0, 2.2, 3.0, rgb(164, 152, 136), 0, T(bx + 2.0, 22.4, 0.0));
        mb.addSphere(1.3, 1.4, 1.3, 8, 10, rgb(58, 124, 106), 0, T(bx + 2.0, 24.0, 0.0));

        mb.addBox(9.4, 12.2, 11.5, rgb(178, 170, 156), 0, T(bx, 6.1, 13.2));
        mb.addBox(9.8, 0.55, 11.9, rgb(152, 142, 126), 0, T(bx, 10.2, 13.2));
        mb.addCylinder(3.2, 3.4, 2.0, 12, rgb(168, 158, 144), 0, T(bx + 1.4, 13.2, 13.2));
        mb.addSphere(3.0, 2.5, 3.0, 10, 14, rgb(92, 104, 112), 0, T(bx + 1.4, 14.3, 13.2));

        const winCol = rgb(255, 214, 136);
        for (const bzBase of [-13.0, 0.0, 13.2]) {
          for (let wy = 4.8; wy <= 10.8; wy += 2.0) {
            for (let wz = bzBase - 4.0; wz <= bzBase + 4.0; wz += 1.6) {
              mb.addBox(0.12, 1.05, 0.68, winCol, 0.95, T(bx + 4.65, wy, wz));
            }
          }
        }
        return mb.build();
      })();

      const signPlaqueMesh = (() => {
        const mb = new MeshBuilder();
        mb.addTexturedQuad(1.32, 0.64, [1,1,1], 0.35, T(0, 0, 0.036));
        mb.addTexturedQuad(1.32, 0.64, [1,1,1], 0.35, T(0, 0, -0.036, 0, Math.PI, 0));
        return mb.build();
      })();

      const clockFaceMesh = (() => {
        const mb = new MeshBuilder();
        mb.addTexturedQuad(2.2, 2.2, [1,1,1], 0.95, T(2.14, 0, 0, 0, Math.PI*0.5, 0));
        mb.addTexturedQuad(2.2, 2.2, [1,1,1], 0.95, T(0, 0, 2.14));
        mb.addTexturedQuad(2.2, 2.2, [1,1,1], 0.95, T(0, 0, -2.14, 0, Math.PI, 0));
        return mb.build();
      })();

      const lujiazuiMesh = (() => {
        const mb = new MeshBuilder();
        const baseCol = rgb(52, 66, 92);
        const steelCol = rgb(138, 152, 174);

        mb.addBox(34, 1.6, 220, rgb(44, 52, 68), 0, T(118, 0.8, 5));

        const px = 108, pz = -34;
        for (let i = 0; i < 3; i++) {
          const a = (i / 3) * Math.PI * 2 + 0.4;
          mb.addTube([px + Math.cos(a)*11.5, 0, pz + Math.sin(a)*11.5], [px + Math.cos(a)*2.6, 17, pz + Math.sin(a)*2.6], 1.05, 0.75, 8, steelCol, 0);
          mb.addCylinder(0.65, 0.65, 28, 8, steelCol, 0, T(px + Math.cos(a)*2.3, 30, pz + Math.sin(a)*2.3));
        }
        mb.addCylinder(1.2, 1.5, 56, 10, steelCol, 0, T(px, 28, pz));
        mb.addCylinder(0.18, 0.65, 18, 8, rgb(210, 225, 245), 0.5, T(px, 64, pz));
        mb.addSphere(5.8, 5.8, 5.8, 14, 18, rgb(242, 88, 164), 0.95, T(px, 18.5, pz));
        mb.addSphere(4.1, 4.1, 4.1, 12, 16, rgb(244, 102, 174), 0.95, T(px, 42.5, pz));
        mb.addSphere(2.0, 2.2, 2.0, 10, 12, rgb(120, 232, 255), 1.0, T(px, 54.0, pz));
        mb.addSphere(0.65, 0.65, 0.65, 6, 8, rgb(255, 72, 92), 1.0, T(px, 73.2, pz));

        const jx = 116, jz = 4;
        const jmTiers = [
          [11.0, 0, 16], [9.4, 16, 28], [8.0, 28, 38],
          [6.6, 38, 46], [5.2, 46, 52], [3.6, 52, 57]
        ];
        for (const [tw, y0, y1] of jmTiers) {
          mb.addBox(tw, y1 - y0, tw, rgb(74, 92, 118), 0, T(jx, (y0 + y1)*0.5, jz));
          mb.addBox(tw + 0.35, 0.45, tw + 0.35, rgb(255, 208, 116), 0.95, T(jx, y1, jz));
        }
        mb.addCylinder(0.15, 2.2, 8.5, 4, rgb(255, 224, 145), 0.95, T(jx, 61.2, jz, 0, Math.PI*0.25, 0));

        const sx = 122, sz = 25, sFloors = 20, sTotalH = 82;
        for (let i = 0; i < sFloors; i++) {
          const f0 = i / sFloors, f1 = (i + 1) / sFloors;
          const hSeg = sTotalH / sFloors;
          const yMid = (f0 + f1) * 0.5 * sTotalH;
          const rScale = 1.0 - f0 * 0.42;
          const twist = f0 * (Math.PI * 2 / 3);
          mb.addCylinder(8.4 * (1 - f1*0.42), 8.4 * rScale, hSeg + 0.08, 7, rgb(64, 108, 146), 0.08, T(sx, yMid, sz, 0, twist, 0), i === sFloors - 1);
          const ledA = twist * 2.2;
          mb.addBox(0.9, hSeg * 0.85, 0.9, rgb(104, 224, 255), 1.0,
            T(sx + Math.cos(ledA)*7.8*rScale, yMid, sz + Math.sin(ledA)*7.8*rScale, 0, -ledA, 0));
        }

        const wx = 118, wz = 47;
        mb.addBox(10.5, 56, 10.5, rgb(62, 94, 134), 0.06, T(wx, 28, wz));
        mb.addBox(10.2, 11, 2.3, rgb(68, 104, 148), 0.1, T(wx, 61.5, wz - 4.0));
        mb.addBox(10.2, 11, 2.3, rgb(68, 104, 148), 0.1, T(wx, 61.5, wz + 4.0));
        mb.addBox(10.2, 2.8, 10.4, rgb(82, 126, 172), 0.2, T(wx, 68.4, wz));
        mb.addBox(10.5, 0.55, 6.2, rgb(125, 228, 255), 1.0, T(wx, 66.8, wz));
        mb.addBox(10.5, 0.55, 6.2, rgb(125, 228, 255), 1.0, T(wx, 56.2, wz));
        mb.addBox(10.5, 10.8, 0.5, rgb(125, 228, 255), 1.0, T(wx, 61.5, wz - 2.85));
        mb.addBox(10.5, 10.8, 0.5, rgb(125, 228, 255), 1.0, T(wx, 61.5, wz + 2.85));

        const cluster = [
          [114, -76, 11, 32], [126, -62, 13, 42], [112, -50, 10, 28],
          [128, -18, 12, 38], [112, -12, 9, 26],  [132, 12, 12, 44],
          [130, 36, 11, 36],  [112, 64, 11, 34],  [126, 78, 13, 40],
          [116, 92, 10, 29]
        ];
        for (const [cx, cz, cw, ch] of cluster) {
          mb.addBox(cw, ch, cw, baseCol, 0, T(cx, ch*0.5, cz));
          for (let wy = 5; wy < ch - 2; wy += 4.5) {
            mb.addBox(cw + 0.25, 0.75, cw * 0.78, rgb(255, 222, 152), 0.85, T(cx, wy, cz));
          }
        }
        return mb.build();
      })();

      const riverMesh = (() => {
        const mb = new MeshBuilder();
        mb.addBox(115, 0.2, 340, rgb(24, 48, 82), 0.04, T(65, -0.35, 0));
        return mb.build();
      })();

      const cruiseShipMesh = (() => {
        const mb = new MeshBuilder();
        mb.addCylinder(2.1, 1.7, 15.0, 8, rgb(36, 46, 66), 0, T(0, 0.25, 0, Math.PI*0.5, 0, 0, 1.0, 1.0, 0.34));
        mb.addBox(3.3, 1.3, 10.5, rgb(236, 240, 246), 0.1, T(0, 1.15, -0.3));
        mb.addBox(2.5, 1.05, 6.8, rgb(242, 245, 250), 0.1, T(0, 2.25, -0.5));
        mb.addBox(3.45, 0.50, 9.2, rgb(255, 214, 112), 1.0, T(0, 1.2, -0.3));
        mb.addBox(2.65, 0.42, 5.6, rgb(255, 214, 112), 1.0, T(0, 2.25, -0.5));
        mb.addBox(3.6, 0.12, 12.2, rgb(255, 186, 82), 1.0, T(0, 0.58, 0));
        mb.addBox(2.4, 0.05, 9.5, rgb(210, 232, 250), 0.35, T(0, -0.18, -11.5));
        return mb.build();
      })();

      const WHEEL_R = 0.42;

      const wheelMesh = (() => {
        const mb = new MeshBuilder();
        mb.addWheelTorus(WHEEL_R - 0.035, 0.036, 24, 10, 0, Math.PI * 2, rgb(30, 34, 42), 0);
        mb.addWheelTorus(WHEEL_R - 0.068, 0.016, 24, 8, 0, Math.PI * 2, rgb(214, 202, 178), 0);
        mb.addWheelTorus(WHEEL_R - 0.082, 0.018, 24, 8, 0, Math.PI * 2, rgb(210, 218, 228), 0);
        mb.addTube([-0.06, 0, 0], [0.06, 0, 0], 0.035, 0.035, 8, rgb(190, 198, 210), 0);
        for (let i = 0; i < 12; i++) {
          const a = (i / 12) * Math.PI * 2;
          const xOff = (i % 2 === 0) ? 0.035 : -0.035;
          mb.addTube([xOff, 0, 0], [0, Math.cos(a)*(WHEEL_R - 0.085), Math.sin(a)*(WHEEL_R - 0.085)], 0.006, 0.006, 4, rgb(215, 222, 232), 0, false);
        }
        mb.addBox(0.025, 0.045, 0.075, rgb(255, 152, 36), 0.7, T(0, (WHEEL_R - 0.16)*0.7, (WHEEL_R - 0.16)*0.7));
        return mb.build();
      })();

      const bikeFrameMesh = (() => {
        const mb = new MeshBuilder();
        const R = WHEEL_R;
        const emerald = rgb(28, 124, 110);
        const darkEmerald = rgb(20, 94, 84);
        const chrome = rgb(212, 220, 230);

        const rearL = [0.065, R, -0.62], rearR = [-0.065, R, -0.62];
        const frontL = [0.065, R, 0.68], frontR = [-0.065, R, 0.68];
        const bb = [0, R - 0.05, -0.10];
        const seatCluster = [0, R + 0.36, -0.28];
        const headBot = [0, R + 0.28, 0.48];
        const headTop = [0, R + 0.48, 0.43];
        const forkCrown = [0, R + 0.18, 0.52];

        mb.addTube(rearL, [0.04, bb[1], bb[2]], 0.016, 0.018, 6, emerald, 0);
        mb.addTube(rearR, [-0.04, bb[1], bb[2]], 0.016, 0.018, 6, emerald, 0);
        mb.addTube(rearL, [0.025, seatCluster[1], seatCluster[2]], 0.014, 0.015, 6, emerald, 0);
        mb.addTube(rearR, [-0.025, seatCluster[1], seatCluster[2]], 0.014, 0.015, 6, emerald, 0);

        mb.addTube(bb, seatCluster, 0.022, 0.022, 8, emerald, 0);
        mb.addTube(bb, headBot, 0.024, 0.022, 8, emerald, 0);
        mb.addTube(seatCluster, headTop, 0.020, 0.020, 8, emerald, 0);
        mb.addTube(headBot, headTop, 0.025, 0.025, 8, emerald, 0);

        mb.addTube(headBot, forkCrown, 0.022, 0.022, 7, emerald, 0);
        mb.addTube([0.045, forkCrown[1], forkCrown[2]], frontL, 0.017, 0.013, 6, emerald, 0);
        mb.addTube([-0.045, forkCrown[1], forkCrown[2]], frontR, 0.017, 0.013, 6, emerald, 0);

        mb.addWheelTorus(R + 0.032, 0.024, 14, 6, -Math.PI*0.72, Math.PI*0.18, darkEmerald, 0, T(0, R, -0.62));
        mb.addWheelTorus(R + 0.032, 0.024, 12, 6, -Math.PI*0.58, Math.PI*0.08, darkEmerald, 0, T(0, R, 0.68));

        mb.addSphere(0.032, 0.032, 0.038, 6, 8, rgb(255, 52, 68), 1.0, T(0, R + 0.28, -0.96));

        mb.addCylinder(0.11, 0.11, 0.014, 14, chrome, 0, T(-0.065, bb[1], bb[2], 0, 0, Math.PI*0.5));
        mb.addCylinder(0.055, 0.055, 0.016, 10, chrome, 0, T(-0.065, R, -0.62, 0, 0, Math.PI*0.5));
        mb.addTube([-0.065, R + 0.052, -0.62], [-0.065, bb[1] + 0.105, bb[2]], 0.008, 0.008, 4, rgb(64, 70, 80), 0);
        mb.addTube([-0.065, R - 0.052, -0.62], [-0.065, bb[1] - 0.105, bb[2]], 0.008, 0.008, 4, rgb(64, 70, 80), 0);

        mb.addTube(seatCluster, [0, R + 0.48, -0.31], 0.016, 0.016, 7, chrome, 0);
        mb.addSphere(0.11, 0.045, 0.16, 8, 10, rgb(112, 66, 38), 0, T(0, R + 0.49, -0.32));

        const stemTop = [0, R + 0.64, 0.40];
        mb.addTube(headTop, stemTop, 0.017, 0.017, 7, chrome, 0);
        mb.addTube(stemTop, [0.22, R + 0.65, 0.34], 0.014, 0.014, 6, chrome, 0);
        mb.addTube([0.22, R + 0.65, 0.34], [0.28, R + 0.63, 0.22], 0.019, 0.019, 6, rgb(58, 42, 34), 0);
        mb.addTube(stemTop, [-0.22, R + 0.65, 0.34], 0.014, 0.014, 6, chrome, 0);
        mb.addTube([-0.22, R + 0.65, 0.34], [-0.28, R + 0.63, 0.22], 0.019, 0.019, 6, rgb(58, 42, 34), 0);
        mb.addSphere(0.036, 0.032, 0.036, 8, 10, rgb(246, 202, 72), 0.25, T(-0.14, R + 0.68, 0.36));

        mb.addCylinder(0.042, 0.032, 0.09, 8, chrome, 0, T(0, R + 0.46, 0.52, Math.PI*0.5, 0, 0));
        mb.addSphere(0.038, 0.038, 0.02, 6, 8, rgb(255, 244, 188), 1.0, T(0, R + 0.46, 0.565));

        const bx = 0, by = R + 0.52, bz = 0.58;
        mb.addCylinder(0.19, 0.14, 0.24, 8, rgb(196, 142, 82), 0, T(bx, by, bz, 0, Math.PI*0.125, 0));
        mb.addBox(0.30, 0.03, 0.26, rgb(142, 94, 46), 0, T(bx, by + 0.11, bz));
        mb.addTube([0.08, by - 0.11, bz], frontL, 0.008, 0.008, 4, chrome, 0);
        mb.addTube([-0.08, by - 0.11, bz], frontR, 0.008, 0.008, 4, chrome, 0);
        mb.addCylinder(0.052, 0.038, 0.15, 10, rgb(245, 240, 230), 0, T(-0.06, by + 0.13, bz + 0.02));
        mb.addCylinder(0.049, 0.044, 0.06, 10, rgb(198, 118, 68), 0, T(-0.06, by + 0.12, bz + 0.02));
        mb.addCylinder(0.056, 0.056, 0.022, 10, rgb(42, 38, 36), 0, T(-0.06, by + 0.21, bz + 0.02));
        mb.addBox(0.11, 0.17, 0.09, rgb(214, 164, 106), 0, T(0.06, by + 0.13, bz - 0.01, 0, 0.2, -0.06));
        mb.addBox(0.112, 0.035, 0.092, rgb(182, 132, 76), 0, T(0.06, by + 0.20, bz - 0.01, 0, 0.2, -0.06));

        return mb.build();
      })();

      const pelicanBodyMesh = (() => {
        const mb = new MeshBuilder();
        mb.addSphere(0.22, 0.20, 0.31, 12, 16, rgb(250, 251, 254), 0.22, T(0, 0, 0, 0.24, 0, 0));
        mb.addCylinder(0.02, 0.13, 0.22, 6, rgb(232, 237, 244), 0.18, T(0, 0.05, -0.33, -1.25, 0, 0));
        mb.addWheelTorus(0.105, 0.032, 12, 8, 0, Math.PI * 2, rgb(224, 58, 74), 0.18, T(0, 0.18, 0.18, 0, 0, Math.PI*0.5));
        return mb.build();
      })();

      const pelicanHeadMesh = (() => {
        const mb = new MeshBuilder();
        const white = rgb(252, 253, 255);
        mb.addSphere(0.115, 0.108, 0.13, 10, 14, white, 0.22);
        mb.addCylinder(0.008, 0.032, 0.12, 5, white, 0.20, T(0, 0.08, -0.12, -1.1, 0, 0));
        mb.addCylinder(0.008, 0.026, 0.10, 5, white, 0.20, T(0, 0.05, -0.13, -1.3, 0, 0));
        for (const s of [-1, 1]) {
          mb.addSphere(0.018, 0.028, 0.028, 6, 8, rgb(255, 214, 102), 0.35, T(s * 0.098, 0.025, 0.045));
          mb.addSphere(0.014, 0.018, 0.018, 6, 8, rgb(24, 30, 38), 0, T(s * 0.108, 0.025, 0.050));
        }
        mb.addCylinder(0.018, 0.052, 0.44, 8, rgb(248, 196, 108), 0.18, T(0, 0.005, 0.29, Math.PI*0.48, 0, 0));
        mb.addSphere(0.022, 0.028, 0.025, 6, 8, rgb(236, 138, 54), 0.18, T(0, -0.02, 0.50));
        mb.addSphere(0.058, 0.085, 0.21, 10, 12, rgb(246, 138, 40), 0.20, T(0, -0.065, 0.25, 0.16, 0, 0));
        return mb.build();
      })();

      const unitTubeMesh = (() => {
        const mb = new MeshBuilder();
        mb.addCylinder(1, 1, 1, 8, [1,1,1], 0);
        return mb.build();
      })();
      const unitSphereMesh = (() => {
        const mb = new MeshBuilder();
        mb.addSphere(1, 1, 1, 8, 10, [1,1,1], 0);
        return mb.build();
      })();
      const webbedFootMesh = (() => {
        const mb = new MeshBuilder();
        mb.addBox(0.09, 0.024, 0.14, rgb(242, 138, 42), 0, T(0, 0.012, 0.02));
        mb.addBox(0.11, 0.018, 0.05, rgb(40, 46, 54), 0, T(0, -0.012, 0));
        return mb.build();
      })();
      const bellWaveMesh = (() => {
        const mb = new MeshBuilder();
        mb.addWheelTorus(1.0, 0.04, 20, 6, 0, Math.PI * 2, rgb(255, 226, 112), 1.0, T(0, 0, 0, 0, 0, Math.PI*0.5));
        return mb.build();
      })();

      function drawBone(p0, p1, r, colorTint, spec = 0.1) {
        const dx = p1[0]-p0[0], dy = p1[1]-p0[1], dz = p1[2]-p0[2];
        const len = Math.hypot(dx, dy, dz);
        if (len < 1e-4) return;
        const ux = dx/len, uy = dy/len, uz = dz/len;
        let ax = Math.abs(uy) < 0.9 ? 0 : 1, ay = Math.abs(uy) < 0.9 ? 1 : 0, az = 0;
        let bx = uy*az - uz*ay, by = uz*ax - ux*az, bz = ux*ay - uy*ax;
        const bl = Math.hypot(bx, by, bz) || 1;
        bx /= bl; by /= bl; bz /= bl;
        const cx = uy*bz - uz*by, cy = uz*bx - ux*bz, cz = ux*by - uy*bx;
        tmpM[0]=bx*r; tmpM[1]=by*r; tmpM[2]=bz*r; tmpM[3]=0;
        tmpM[4]=ux*len; tmpM[5]=uy*len; tmpM[6]=uz*len; tmpM[7]=0;
        tmpM[8]=cx*r; tmpM[9]=cy*r; tmpM[10]=cz*r; tmpM[11]=0;
        tmpM[12]=(p0[0]+p1[0])*0.5; tmpM[13]=(p0[1]+p1[1])*0.5; tmpM[14]=(p0[2]+p1[2])*0.5; tmpM[15]=1;
        drawMesh(unitTubeMesh, tmpM, spec, colorTint);
      }

      const BIKE_X = 2.65;

      const state = {
        paused: false,
        speedMul: 1.0,
        targetMode: 'twilight',
        modeBlend: { twilight: 1, night: 0, day: 0 },
        camMode: 'director',
        distance: 0,
        time: 0,
        bellTimer: 0,
        boat1Z: -35,
        boat2Z: 45,
        dragging: false,
        dragMoved: false,
        lastX: 0,
        lastY: 0,
        userYaw: 0,
        userPitch: 0,
        userZoom: 1.0,
        camEye: [BIKE_X - 5.2, 1.52, -1.4],
        camTarget: [BIKE_X + 18.0, 5.2, 1.6],
        camFov: 49 * Math.PI / 180
      };

      const ENV = {
        day: {
          sky: [0.46, 0.72, 0.94],
          fog: [0.74, 0.86, 0.96],
          sunDir: [-0.45, 0.76, -0.46],
          sunCol: [0.98, 0.95, 0.88],
          skyAmb: [0.52, 0.62, 0.76],
          gndAmb: [0.32, 0.30, 0.28],
          emissive: 0.08
        },
        twilight: {
          sky: [0.14, 0.16, 0.36],
          fog: [0.64, 0.38, 0.42],
          sunDir: [-0.48, 0.38, 0.45],
          sunCol: [0.96, 0.64, 0.44],
          skyAmb: [0.38, 0.38, 0.58],
          gndAmb: [0.24, 0.20, 0.26],
          emissive: 0.92
        },
        night: {
          sky: [0.04, 0.07, 0.15],
          fog: [0.08, 0.12, 0.24],
          sunDir: [0.40, 0.68, -0.35],
          sunCol: [0.26, 0.34, 0.54],
          skyAmb: [0.14, 0.18, 0.32],
          gndAmb: [0.08, 0.09, 0.14],
          emissive: 1.15
        }
      };

      function blendVec3(key) {
        const w = state.modeBlend;
        return [
          ENV.day[key][0]*w.day + ENV.twilight[key][0]*w.twilight + ENV.night[key][0]*w.night,
          ENV.day[key][1]*w.day + ENV.twilight[key][1]*w.twilight + ENV.night[key][1]*w.night,
          ENV.day[key][2]*w.day + ENV.twilight[key][2]*w.twilight + ENV.night[key][2]*w.night
        ];
      }

      const SHOTS = {
        bund: {
          label: '01 侧跟陆家嘴 (32mm)',
          eval(t) {
            const sway = Math.sin(t * 0.45);
            return {
              eye: [BIKE_X - 5.2, 1.52 + sway * 0.18, -1.4 + sway * 1.3],
              target: [BIKE_X + 18.0, 5.2, 1.6 + sway * 0.7],
              fov: 49
            };
          }
        },
        low: {
          label: '02 低角追轮推进 (24mm)',
          eval(t) {
            const push = Math.sin(t * 0.7) * 0.35;
            return {
              eye: [BIKE_X - 1.55, 0.46, -1.75 + push],
              target: [BIKE_X + 2.4, 1.35, 3.2],
              fov: 56
            };
          }
        },
        reverse: {
          label: '03 反打外滩万国建筑 (35mm)',
          eval(t) {
            const arc = Math.sin(t * 0.5) * 0.7;
            return {
              eye: [BIKE_X + 1.72, 1.42, 3.7 + arc],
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
              eye: [BIKE_X + 9.2, 5.6 + sweep * 0.9, -6.2 + sweep * 2.4],
              target: [BIKE_X + 1.8, 1.85, 2.6],
              fov: 50
            };
          }
        },
        pov: {
          label: '05 骑行跟肩主观镜 (28mm)',
          eval(t) {
            const bob = Math.sin(t * 6.0) * 0.025;
            return {
              eye: [BIKE_X - 0.52, 1.72 + bob, -1.15],
              target: [BIKE_X + 3.2, 1.65, 9.5],
              fov: 52
            };
          }
        }
      };

      const DIRECTOR_SEQ = ['bund', 'low', 'reverse', 'drone', 'pov'];
      const SHOT_DURATION = 6.5;

      function smoothstep(x) { return x * x * (3 - 2 * x); }

      function computeDesiredCamera(t) {
        let shotObj, badgeText;
        if (state.camMode === 'director') {
          const cycle = t / SHOT_DURATION;
          const idx = Math.floor(cycle) % DIRECTOR_SEQ.length;
          const nextIdx = (idx + 1) % DIRECTOR_SEQ.length;
          const frac = cycle - Math.floor(cycle);
          const a = SHOTS[DIRECTOR_SEQ[idx]].eval(t);
          const blendStart = (SHOT_DURATION - 1.8) / SHOT_DURATION;
          if (frac > blendStart) {
            const k = smoothstep((frac - blendStart) / (1 - blendStart));
            const b = SHOTS[DIRECTOR_SEQ[nextIdx]].eval(t);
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
          shotObj = s.eval(t);
          badgeText = `CAM ● 固定机位 · ${s.label}`;
        }

        if (Math.abs(state.userYaw) > 0.001 || Math.abs(state.userPitch) > 0.001 || Math.abs(state.userZoom - 1) > 0.001) {
          const px = BIKE_X, py = 1.05, pz = 0;
          const dx = (shotObj.eye[0] - px) * state.userZoom;
          const dy = (shotObj.eye[1] - py) * state.userZoom;
          const dz = (shotObj.eye[2] - pz) * state.userZoom;
          const cy = Math.cos(state.userYaw), sy = Math.sin(state.userYaw);
          const rx = dx * cy + dz * sy;
          const rz = -dx * sy + dz * cy;
          const rHoriz = Math.hypot(rx, rz);
          const basePitch = Math.atan2(dy, rHoriz);
          const newPitch = Math.max(-0.08, Math.min(1.15, basePitch + state.userPitch));
          const rad = Math.hypot(rHoriz, dy);
          const scaleH = (Math.cos(newPitch) * rad) / (rHoriz || 1);
          shotObj = {
            eye: [px + rx * scaleH, Math.max(0.28, py + Math.sin(newPitch) * rad), pz + rz * scaleH],
            target: [px + (shotObj.target[0] - px)*0.35, 1.25, (shotObj.target[2] - pz)*0.35],
            fov: shotObj.fov
          };
          badgeText += ' · 手动环绕偏移';
        }
        return { ...shotObj, badgeText };
      }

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

      function triggerBell() {
        state.bellTimer = 0.85;
        playBellSound();
      }

      const hudBadge = document.getElementById('p3d-hud');
      const speedSlider = document.getElementById('p3d-speed');
      const speedLabel = document.getElementById('p3d-speed-label');
      const telemetry = document.getElementById('p3d-telemetry');
      const btnPause = document.getElementById('p3d-pause');

      document.querySelectorAll('.p3d-cam').forEach(btn => {
        btn.addEventListener('click', () => {
          state.camMode = btn.dataset.cam;
          state.userYaw = 0; state.userPitch = 0; state.userZoom = 1.0;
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
          ? '已暂停 · 拖拽画面仍可 360° 环绕观察 3D 模型'
          : `踏频 ${rpm} RPM · 西侧万国建筑群 ↔ 东侧黄浦江与陆家嘴`;
      }

      speedSlider.addEventListener('input', () => {
        state.speedMul = parseFloat(speedSlider.value);
        updateReadout();
      });
      btnPause.addEventListener('click', () => {
        state.paused = !state.paused;
        btnPause.textContent = state.paused ? '继续' : '暂停';
        updateReadout();
      });
      document.getElementById('p3d-bell').addEventListener('click', triggerBell);

      canvas.addEventListener('pointerdown', e => {
        state.dragging = true;
        state.dragMoved = false;
        state.lastX = e.clientX;
        state.lastY = e.clientY;
        canvas.setPointerCapture(e.pointerId);
      });
      canvas.addEventListener('pointermove', e => {
        if (!state.dragging) return;
        const dx = e.clientX - state.lastX, dy = e.clientY - state.lastY;
        if (Math.hypot(dx, dy) > 3) state.dragMoved = true;
        state.lastX = e.clientX; state.lastY = e.clientY;
        state.userYaw -= dx * 0.0075;
        state.userPitch += dy * 0.0055;
      });
      canvas.addEventListener('pointerup', () => {
        if (state.dragging && !state.dragMoved) triggerBell();
        state.dragging = false;
      });
      canvas.addEventListener('wheel', e => {
        e.preventDefault();
        state.userZoom = Math.max(0.55, Math.min(2.0, state.userZoom + e.deltaY * 0.001));
      }, { passive: false });

      let aspect = 2.0;
      function resize() {
        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        const rect = canvas.getBoundingClientRect();
        const w = Math.max(320, Math.floor(rect.width || 720));
        const h = Math.max(240, Math.floor(rect.height || 400));
        canvas.width = w * dpr;
        canvas.height = h * dpr;
        aspect = w / h;
        gl.viewport(0, 0, canvas.width, canvas.height);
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

      const projM = M4.create();
      const viewM = M4.create();
      const vpM = M4.create();
      const modM = M4.create();

      function update(dt) {
        const lr = Math.min(1, dt * 4.0);
        ['day', 'twilight', 'night'].forEach(m => {
          state.modeBlend[m] += ((state.targetMode === m ? 1 : 0) - state.modeBlend[m]) * lr;
        });

        const desired = computeDesiredCamera(state.time);
        const camLerp = Math.min(1, dt * 6.5);
        for (let i = 0; i < 3; i++) {
          state.camEye[i] += (desired.eye[i] - state.camEye[i]) * camLerp;
          state.camTarget[i] += (desired.target[i] - state.camTarget[i]) * camLerp;
        }
        state.camFov += ((desired.fov * Math.PI / 180) - state.camFov) * camLerp;
        if (hudBadge.textContent !== desired.badgeText) hudBadge.textContent = desired.badgeText;

        if (state.paused) return;

        state.time += dt;
        const speed = 5.2 * state.speedMul;
        state.distance += speed * dt;

        state.boat1Z += 1.4 * dt;
        if (state.boat1Z > 110) state.boat1Z = -110;
        state.boat2Z -= 1.8 * dt;
        if (state.boat2Z < -110) state.boat2Z = 110;

        if (state.bellTimer > 0) state.bellTimer = Math.max(0, state.bellTimer - dt);
      }

      function render() {
        const sky = blendVec3('sky');
        const fog = blendVec3('fog');
        const sunDir = blendVec3('sunDir');
        const sLen = Math.hypot(sunDir[0], sunDir[1], sunDir[2]) || 1;
        const sunCol = blendVec3('sunCol');
        const skyAmb = blendVec3('skyAmb');
        const gndAmb = blendVec3('gndAmb');
        const emGain = ENV.day.emissive * state.modeBlend.day +
                       ENV.twilight.emissive * state.modeBlend.twilight +
                       ENV.night.emissive * state.modeBlend.night;

        gl.clearColor(sky[0], sky[1], sky[2], 1.0);
        gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
        gl.enable(gl.DEPTH_TEST);
        gl.depthFunc(gl.LEQUAL);

        M4.perspective(projM, state.camFov, aspect, 0.15, 320.0);
        M4.lookAt(viewM,
          state.camEye[0], state.camEye[1], state.camEye[2],
          state.camTarget[0], state.camTarget[1], state.camTarget[2],
          0, 1, 0
        );
        M4.mul(vpM, projM, viewM);

        gl.uniformMatrix4fv(LOC.uVP, false, vpM);
        gl.uniform3f(LOC.uSunDir, sunDir[0]/sLen, sunDir[1]/sLen, sunDir[2]/sLen);
        gl.uniform3fv(LOC.uSunColor, sunCol);
        gl.uniform3fv(LOC.uSkyAmb, skyAmb);
        gl.uniform3fv(LOC.uGroundAmb, gndAmb);
        gl.uniform3fv(LOC.uCamPos, state.camEye);
        gl.uniform3fv(LOC.uFogColor, fog);
        gl.uniform1f(LOC.uFogNear, 42.0);
        gl.uniform1f(LOC.uFogFar, 235.0);
        gl.uniform1f(LOC.uEmissiveGain, emGain);

        gl.depthMask(false);
        M4.fromTRS(modM, state.camEye[0], state.camEye[1], state.camEye[2], 0, 0, 0, 285, 285, 285);
        drawMesh(unitSphereMesh, modM, 0.0, [sky[0], sky[1], sky[2], 1.0], -1.0);
        gl.depthMask(true);

        const zScroll = state.distance % TILE_LEN;
        for (let k = -3; k <= 3; k++) {
          const tz = k * TILE_LEN - zScroll;
          M4.fromTRS(modM, 0, 0, tz, 0, 0, 0, 1, 1, 1);
          drawMesh(roadTileMesh, modM, 0.12);

          M4.fromTRS(modM, 4.45, 2.75, tz - 3.5, 0, 0, 0, 1, 1, 1);
          drawMesh(signPlaqueMesh, modM, 0.1, [1,1,1,1], 1, signTex);

          M4.fromTRS(modM, -10.5, 18.2, tz, 0, 0, 0, 1, 1, 1);
          drawMesh(clockFaceMesh, modM, 0.1, [1,1,1,1], 1, clockTex);
        }

        drawMesh(riverMesh, idM, 0.65);

        const skyDrift = -((state.distance * 0.08) % 180) + 25;
        for (const offset of [-180, 0, 180]) {
          M4.fromTRS(modM, 0, 0, skyDrift + offset, 0, 0, 0, 1, 1, 1);
          drawMesh(lujiazuiMesh, modM, 0.35);
        }

        M4.fromTRS(modM, 34, 0, state.boat1Z - (state.distance * 0.15) % 160 + 40, 0, 0, 0, 1, 1, 1);
        drawMesh(cruiseShipMesh, modM, 0.25);
        M4.fromTRS(modM, 62, 0, state.boat2Z, 0, Math.PI, 0, 0.85, 0.85, 0.85);
        drawMesh(cruiseShipMesh, modM, 0.25);

        const wheelAngle = state.distance / WHEEL_R;
        const crankAngle = wheelAngle / 2.15;
        const bob = Math.sin(crankAngle * 2) * 0.018;

        M4.fromTRS(modM, BIKE_X, 0.008, 0.03, 0, 0, 0, 0.26, 0.005, 0.98);
        drawMesh(unitSphereMesh, modM, 0.0, [0.06, 0.07, 0.10, 1]);

        M4.fromTRS(modM, BIKE_X, 0, 0, 0, 0, 0, 1, 1, 1);
        drawMesh(bikeFrameMesh, modM, 0.45);

        M4.fromTRS(modM, BIKE_X, WHEEL_R, -0.62, wheelAngle, 0, 0, 1, 1, 1);
        drawMesh(wheelMesh, modM, 0.4);
        M4.fromTRS(modM, BIKE_X, WHEEL_R, 0.68, wheelAngle, 0, 0, 1, 1, 1);
        drawMesh(wheelMesh, modM, 0.4);

        const bbY = WHEEL_R - 0.05, bbZ = -0.10, crankR = 0.18;
        const chromeCol = [0.83, 0.86, 0.90, 1];
        const legOrange = [0.94, 0.54, 0.18, 1];

        drawBone([BIKE_X - 0.13, bbY, bbZ], [BIKE_X + 0.13, bbY, bbZ], 0.014, chromeCol, 0.5);

        const hipBaseY = WHEEL_R + 0.48 + bob * 0.8;
        const hipBaseZ = -0.30;

        [[-1, 0], [1, Math.PI]].forEach(([side, phase]) => {
          const a = crankAngle + phase;
          const px = BIKE_X + side * 0.13;
          const py = bbY + Math.cos(a) * crankR;
          const pz = bbZ + Math.sin(a) * crankR;

          drawBone([BIKE_X + side * 0.08, bbY, bbZ], [px, py, pz], 0.014, chromeCol, 0.5);

          M4.fromTRS(modM, px, py + 0.015, pz, 0, 0, 0, 1, 1, 1);
          drawMesh(webbedFootMesh, modM, 0.15);

          const hx = BIKE_X + side * 0.105;
          const [ky, kz] = solveIKSagittal(hipBaseY, hipBaseZ, py + 0.025, pz, 0.41, 0.42);
          const kx = BIKE_X + side * 0.125;
          drawBone([hx, hipBaseY, hipBaseZ], [kx, ky, kz], 0.032, legOrange, 0.15);
          drawBone([kx, ky, kz], [px, py + 0.025, pz], 0.026, legOrange, 0.15);
          M4.fromTRS(modM, kx, ky, kz, 0, 0, 0, 0.031, 0.031, 0.031);
          drawMesh(unitSphereMesh, modM, 0.15, legOrange);
        });

        const torsoY = WHEEL_R + 0.64 + bob;
        const torsoZ = -0.22;
        M4.fromTRS(modM, BIKE_X, torsoY, torsoZ, 0, 0, Math.sin(crankAngle) * 0.03, 1, 1, 1);
        drawMesh(pelicanBodyMesh, modM, 0.12);

        const nod = state.bellTimer > 0 ? Math.sin(state.bellTimer * 20) * 0.06 : 0;
        const neckPts = [
          [BIKE_X, torsoY + 0.14, torsoZ + 0.18],
          [BIKE_X, torsoY + 0.28, torsoZ + 0.25],
          [BIKE_X, torsoY + 0.43, torsoZ + 0.20],
          [BIKE_X, torsoY + 0.57 + bob * 0.6, torsoZ + 0.24 + nod]
        ];
        const whitePlumage = [0.98, 0.99, 1.0, 1];
        for (let i = 0; i < neckPts.length - 1; i++) {
          const r = 0.072 - i * 0.008;
          drawBone(neckPts[i], neckPts[i + 1], r, whitePlumage, 0.1);
          M4.fromTRS(modM, neckPts[i+1][0], neckPts[i+1][1], neckPts[i+1][2], 0, 0, 0, r, r, r);
          drawMesh(unitSphereMesh, modM, 0.1, whitePlumage);
        }

        const headPos = neckPts[neckPts.length - 1];
        M4.fromTRS(modM, headPos[0], headPos[1] + 0.03, headPos[2] + 0.02, 0.08 + nod * 1.5, Math.sin(state.time * 1.3) * 0.06, 0, 1, 1, 1);
        drawMesh(pelicanHeadMesh, modM, 0.18);

        [-1, 1].forEach(side => {
          const sh = [BIKE_X + side * 0.18, torsoY + 0.08, torsoZ + 0.08];
          const el = [BIKE_X + side * 0.30, torsoY - 0.02 + bob * 0.4, torsoZ + 0.24];
          const gr = [BIKE_X + side * 0.25, WHEEL_R + 0.64, 0.25];
          drawBone(sh, el, 0.052, whitePlumage, 0.1);
          drawBone(el, gr, 0.038, whitePlumage, 0.1);
          M4.fromTRS(modM, el[0], el[1], el[2], 0, 0, 0, 0.048, 0.048, 0.065);
          drawMesh(unitSphereMesh, modM, 0.1, whitePlumage);
        });

        const scarfCol = [0.86, 0.22, 0.28, 1];
        const goldCol = [0.96, 0.78, 0.32, 1];
        let prevS = [BIKE_X - 0.05, torsoY + 0.19, torsoZ + 0.14];
        const waveAmp = 0.025 + state.speedMul * 0.028;
        for (let i = 1; i <= 6; i++) {
          const phase = state.time * (8 + state.speedMul * 4) - i * 0.85;
          const nextS = [
            prevS[0] + Math.cos(phase * 0.7) * waveAmp * 0.6,
            prevS[1] + 0.005 + Math.sin(phase) * waveAmp,
            prevS[2] - 0.105
          ];
          drawBone(prevS, nextS, 0.026 - i * 0.002, i === 6 ? goldCol : scarfCol, 0.2);
          prevS = nextS;
        }

        if (state.bellTimer > 0) {
          const p = 1 - state.bellTimer / 0.85;
          const rScale = 0.08 + p * 0.65;
          M4.fromTRS(modM, BIKE_X - 0.14, WHEEL_R + 0.72 + p * 0.25, 0.36, 0, 0, 0, rScale, rScale, rScale);
          drawMesh(bellWaveMesh, modM, 0.3);
        }
      }

      let lastTs = performance.now();
      function frame(ts) {
        const dt = Math.min(0.05, Math.max(0, (ts - lastTs) / 1000));
        lastTs = ts;
        update(dt);
        render();
        requestAnimationFrame(frame);
      }

      updateReadout();
      requestAnimationFrame(frame);
    })();
  </script>
</div>

## 评测参数与生成记录

相比横版 2D 视差版本，3D 运镜版要求模型在零第三方图形库条件下手写透视矩阵、半球光照着色器、硬件深度缓冲与程序化网格生成，并保证摄像机切到反打或航拍机位时两侧建筑与骑行骨骼仍然闭合。本次实测参数如下：

| 参数项 | 配置与实测记录 |
|---|---|
| 评测基准 | 鹈鹕测试（Pelican Benchmark）上海外滩 3D 多机位运镜版（原生 WebGL1） |
| 对照前作 | [2D Canvas 视差版（Gemini 4 Neon · Medium）](/posts/pelican-bund-shanghai.html) |
| 生成模型 | Google Gemini 4 Carbon（Gemini 4 系列 Tier S+ 超前沿推理模型） |
| 模型档位（Mode / Tier） | Medium |
| 思考深度（Thinking Depth） | Medium（中等思考深度，1M 原生上下文窗口） |
| 运行宿主（Harness） | Google Antigravity（Agentic 模式，启用无头 Chromium WebGL 截图巡检） |
| 原始提示词（Prompt） | `改成一版有3D效果且有运镜的版本，然后发布成独立的博客中。` |
| 渲染与依赖规格 | 单文件原生 WebGL1 GLSL 着色器 + 离屏 Canvas 2 的幂次贴图 + Web Audio API，零外部依赖 |

1. **视觉闭环自检抓出了天际线裁切与灯柱遮挡。** 首版 WebGL 跑通零报错后，通过无头浏览器截取多机位实拍帧检查，发现侧跟镜头仰角偏低裁掉了上海中心塔冠、反打镜头机位落在路灯外侧偶发遮挡，同轮内微调了视场角与横向机位坐标消除遮挡。
2. **单着色器加离屏贴图兼顾性能与上海文字细节。** 全部建筑、车架、羽毛与球面天空盒共用同一套 12 浮点数步长的顶点缓冲与统一着色器，而「中山东一路」蓝底白字路牌和海关大楼钟面由离屏 2D Canvas 生成 `256x128` 与 `128x128` Mipmap 贴图贴入三维空间。

## 双侧外滩三维空间与程序化建模

一旦引入 360° 环绕运镜，单侧背景板就会穿帮。场景按真实上海外滩方位放入右手坐标系（`-Z` 为北、`+Z` 为南、`+X` 为东侧黄浦江与陆家嘴、`-X` 为西侧万国建筑博览群，鹈鹕沿 `+Z` 非机动车道自北向南骑行）：

1. **东侧（+X）构建浦东陆家嘴四大地标三维体块。** 从北到南依次建立东方明珠三脚斜撑与双球太空舱、金茂大厦六级退台塔身、上海中心大厦逐层旋转 120° 的螺旋棱柱，以及环球金融中心顶部真实镂空的梯形风洞。
2. **西侧（-X）补齐外滩万国建筑群立面。** 反打镜头与江面航拍镜头下可以看到西侧连续推进的和平饭店墨绿铜质金字塔顶、海关大楼四面发光钟楼、汇丰大楼古典穹顶，以及人行道上的悬铃木与双头铸铁路灯。
3. **车架与道具全部改为双侧对称三维结构。** 前叉、后上叉、后下叉与弯把按真实横向跨度建模，五通中轴向左右两侧伸出相位差 180° 的曲柄与脚踏，车头藤编车筐内置三维咖啡杯与生煎纸袋。

## 五机位导演运镜与三维双侧逆运动学

导演模式在五个预设机位（侧跟陆家嘴、低角追轮、反打万国建筑、黄浦江摇臂航拍、骑行跟肩）之间按 `smoothstep` 权重平滑插值眼点、注视点与焦距视场角，并在保持角色局部 `Z = 0` 的前提下反向滚动地面分块以消除长距离浮点抖动：

```text
wheelAngle = distance / WHEEL_R                       # 绕 +X 轴旋转使轮顶朝 +Z 滚动
crankAngle = wheelAngle / 2.15                        # 2.15:1 齿比锁定五通曲柄角
pedalR = (BIKE_X - 0.13, bbY + cos(a)*r, bbZ + sin(a)*r)
pedalL = (BIKE_X + 0.13, bbY + cos(a+pi)*r, bbZ + sin(a+pi)*r)
knee   = solveIKSagittal(hipYZ, pedalYZ, 0.41, 0.42)  # 矢状面二连杆逆解，膝盖朝 +Z 前屈
cam    = mix(shotA(t), shotB(t), smoothstep(u))       # 镜头切换前 1.8 秒平滑过渡
```

这组约束让左右脚掌在横向间隔 0.26 米的双侧脚踏上交替踩踏，无论切到贴地 24mm 广角追轮还是高空摇臂俯拍，轮辐角速度、链盘相位与路面标线退行速度始终严格吻合。
