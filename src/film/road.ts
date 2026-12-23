// The road going by. A photo of the real background, truck removed, blurred
// along the direction of travel, then streamed through the same perspective
// the photo was taken from. One small WebGL2 shader, no library.

export type Road = {
  /** texture in /film/ */ tex: string;
  /** where the road meets the horizon in the photo, in photo pixels */ vp: [number, number];
  /** rows the texture covers, measured at the middle of the photo */ v0: number; rows: number;
  /** one repeat, in photo pixels */ period: number;
  /** where the road surface starts, same measure as v0 */ edge: number;
};

export const ROADS = {
  day: { tex: 'road-day.webp', vp: [3137, 600], v0: -1300, rows: 1940, period: 3624, edge: 192 },
  dig: { tex: 'road-dig.webp', vp: [20000, 655], v0: -760, rows: 1320, period: 3204, edge: 128 },
  night: { tex: 'road-night.webp', vp: [2350, 440], v0: -900, rows: 1540, period: 4360, edge: 58 },
} satisfies Record<string, Road>;

export type RoadName = keyof typeof ROADS;
/** Where a photo sits on the canvas: left, top, scale (CSS pixels). */
export type Place = [number, number, number];

const VERT = `#version 300 es
in vec2 a; void main(){ gl_Position = vec4(a, 0., 1.); }`;

const FRAG = `#version 300 es
precision highp float;
uniform vec2 size; uniform float dpr, split, t;
uniform vec3 pa, pb; uniform vec4 ra, rb; uniform vec4 sa, sb;
uniform sampler2D ta, tb; out vec4 o;
// place: left, top, scale · r: vp.x, vp.y, v0, rows · s: period, edge, phase, 0
vec3 road(sampler2D tex, vec2 px, vec3 place, vec4 r, vec4 s){
  vec2 ph = (px - place.xy) / place.z;
  float P0 = r.x - 800., p = max(r.x - ph.x, 60.);
  float U = P0 * P0 / p, V = (ph.y - r.y) * P0 / p;
  float ground = smoothstep(s.y, s.y + 3., V);
  float u = (U * mix(1., 1.7, ground) + s.z * mix(1., 2.3, ground)) / s.x;
  return texture(tex, vec2(u, clamp((V - r.z) / r.w, .001, .999))).rgb;
}
void main(){
  vec2 px = vec2(gl_FragCoord.x, size.y - gl_FragCoord.y) / dpr;
  vec3 c = px.x < split ? road(tb, px, pb, rb, sb) : road(ta, px, pa, ra, sa);
  float n = fract(sin(dot(gl_FragCoord.xy + t, vec2(12.9898, 78.233))) * 43758.5453);
  o = vec4(c + (n - .5) * .035, 1.);
}`;

export class RoadCanvas {
  private gl: WebGL2RenderingContext;
  private u: Record<string, WebGLUniformLocation | null> = {};
  private textures = new Map<RoadName, WebGLTexture>();
  private phase = new Map<RoadName, number>();
  private dpr = 1;

  static create(canvas: HTMLCanvasElement) {
    try {
      const gl = canvas.getContext('webgl2', { alpha: false, antialias: false, depth: false, powerPreference: 'low-power' });
      return gl ? new RoadCanvas(canvas, gl) : null;
    } catch {
      return null;
    }
  }

  private constructor(private canvas: HTMLCanvasElement, gl: WebGL2RenderingContext) {
    this.gl = gl;
    const program = gl.createProgram()!;
    for (const [type, src] of [[gl.VERTEX_SHADER, VERT], [gl.FRAGMENT_SHADER, FRAG]] as const) {
      const shader = gl.createShader(type)!;
      gl.shaderSource(shader, src);
      gl.compileShader(shader);
      gl.attachShader(program, shader);
    }
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error('road shader');
    gl.useProgram(program);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);
    gl.bindAttribLocation(program, 0, 'a');
    gl.vertexAttribPointer(gl.getAttribLocation(program, 'a'), 2, gl.FLOAT, false, 0, 0);
    for (const n of ['size', 'dpr', 'split', 't', 'pa', 'pb', 'ra', 'rb', 'sa', 'sb', 'ta', 'tb']) this.u[n] = gl.getUniformLocation(program, n);
    gl.uniform1i(this.u.ta, 0);
    gl.uniform1i(this.u.tb, 1);
  }

  async load(name: RoadName) {
    if (this.textures.has(name)) return;
    const img = new Image();
    img.src = `/film/${ROADS[name].tex}`;
    await img.decode();
    const { gl } = this;
    const tex = gl.createTexture()!;
    gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    this.textures.set(name, tex);
    this.phase.set(name, 300); // matches the still that was on screen first
  }

  has(name: RoadName) {
    return this.textures.has(name);
  }

  resize(w: number, h: number) {
    // The picture is mostly blur, so one sample per CSS pixel is plenty.
    this.dpr = Math.min(window.devicePixelRatio || 1, 1.25);
    this.canvas.width = Math.round(w * this.dpr);
    this.canvas.height = Math.round(h * this.dpr);
    this.gl.viewport(0, 0, this.canvas.width, this.canvas.height);
  }

  /** `back` fills the frame; `front` fills everything left of `split`. */
  draw(back: [RoadName, Place], front: [RoadName, Place] | null, split: number, distance: number, time: number) {
    const { gl, u } = this;
    const pair = [back, front && this.has(front[0]) ? front : back] as const;
    for (const name of new Set(pair.map((p) => p[0]))) this.phase.set(name, ((this.phase.get(name) ?? 0) - distance) % (ROADS[name].period * 1000));
    pair.forEach(([name, place], i) => {
      const r: Road = ROADS[name];
      const k = i ? 'b' : 'a';
      gl.activeTexture(i ? gl.TEXTURE1 : gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, this.textures.get(name) ?? null);
      gl.uniform3f(u[`p${k}`], ...place);
      gl.uniform4f(u[`r${k}`], r.vp[0], r.vp[1], r.v0, r.rows);
      gl.uniform4f(u[`s${k}`], r.period, r.edge, (this.phase.get(name) ?? 0) - (r.vp[0] - 800) ** 2 / r.vp[0], 0);
    });
    gl.uniform2f(u.size, this.canvas.width, this.canvas.height);
    gl.uniform1f(u.dpr, this.dpr);
    gl.uniform1f(u.split, front ? split : -1);
    gl.uniform1f(u.t, time % 61);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
}
