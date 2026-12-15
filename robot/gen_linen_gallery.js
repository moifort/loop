// Run with Bun in a folder containing three@0.180.0 after gen_linen.py.
// bun /path/to/gen_linen_gallery.js GALLERY_DIR CACHE_DIR

import { mkdtemp, rm } from "node:fs/promises";
import { join } from "node:path";

function gallery(THREE, OrbitControls, GLTFLoader, RoomEnvironment) {
	const el = (id) => document.getElementById(id);
	const nav = Array.from(document.querySelectorAll("#thumbs button"));
	const buttons = Array.from(document.querySelectorAll("#modes button"));
	let current = 0,
		mode = 0,
		renderer,
		controls,
		camera,
		scene;
	const models = [];
	const redraw = () => renderer.render(scene, camera);
	const view = el("model");
	const frame = el("frame");
	const photo = el("photo");
	function select(i) {
		current = (i + nav.length) % nav.length;
		const active = nav[current];
		nav.forEach((b, j) => {
			b.setAttribute("aria-pressed", j === current);
		});
		photo.src = active.firstElementChild.src;
		photo.alt = active.title;
		el("name").textContent = active.title;
		el("index").textContent = `${String(current + 1).padStart(2, "0")}  /  08`;
		el("save").download = `Loop-D60-${active.dataset.file}.png`;
		el("save").href = photo.src;
	}
	function fit() {
		if (!renderer || !mode || !view.clientWidth) return;
		const aspect = view.clientWidth / view.clientHeight;
		const rest = mode === 2;
		const height = rest
			? Math.max(0.87, 0.86 / aspect)
			: Math.max(1.47, 1.08 / aspect);
		camera.top = height / 2;
		camera.bottom = -height / 2;
		camera.right = (height * aspect) / 2;
		camera.left = -camera.right;
		camera.zoom = 1;
		camera.updateProjectionMatrix();
		controls.target.set(rest ? 0 : -0.068, rest ? 0.347 : 0.614, 0);
		camera.position
			.copy(controls.target)
			.add(new THREE.Vector3(rest ? 1.26 : -1.12, 0.51, 3));
		renderer.setSize(view.clientWidth, view.clientHeight);
		controls.update();
		redraw();
	}
	function initialize() {
		scene = new THREE.Scene();
		camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.01, 30);
		renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
		view.append(renderer.domElement);
		renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
		renderer.toneMapping = THREE.ACESFilmicToneMapping;
		renderer.toneMappingExposure = 0.92;
		const pmrem = new THREE.PMREMGenerator(renderer);
		const room = new RoomEnvironment();
		scene.environment = pmrem.fromScene(room, 0.05).texture;
		scene.environmentIntensity = 0.58;
		pmrem.dispose();
		room.dispose();
		const sun = new THREE.DirectionalLight(0xffefd9, 2.1);
		sun.position.set(-4, 5, 2);
		const edge = new THREE.DirectionalLight(0xfff6eb, 2.8);
		edge.position.set(1.3, 1.5, -1.3);
		scene.add(sun, edge);
		const tex = document.createElement("canvas");
		tex.width = tex.height = 256;
		const ctx = tex.getContext("2d");
		const gr = ctx.createRadialGradient(128, 128, 0, 128, 128, 128);
		gr.addColorStop(0, "rgba(49,31,15,.46)");
		gr.addColorStop(0.52, "rgba(49,31,15,.21)");
		gr.addColorStop(1, "rgba(49,31,15,0)");
		ctx.fillStyle = gr;
		ctx.fillRect(0, 0, 256, 256);
		const shadow = new THREE.Mesh(
			new THREE.PlaneGeometry(0.94, 0.44),
			new THREE.MeshBasicMaterial({
				map: new THREE.CanvasTexture(tex),
				transparent: true,
				depthWrite: false,
			}),
		);
		shadow.rotation.x = -Math.PI / 2;
		scene.add(shadow);
		controls = new OrbitControls(camera, renderer.domElement);
		controls.maxPolarAngle = Math.PI * 0.499;
		controls.minZoom = 0.65;
		controls.maxZoom = 6;
		controls.zoomToCursor = true;
		controls.addEventListener("change", redraw);
		renderer.domElement.ondblclick = fit;
		new ResizeObserver(fit).observe(view);
	}
	function weave(mat) {
		mat.roughness = 0.86;
		mat.onBeforeCompile = (shader) => {
			shader.vertexShader =
				"varying vec3 threadPos;\n" +
				shader.vertexShader.replace(
					"#include <begin_vertex>",
					"#include <begin_vertex>\nthreadPos=position;",
				);
			shader.fragmentShader =
				"varying vec3 threadPos;\n" +
				shader.fragmentShader.replace(
					"#include <color_fragment>",
					`#include <color_fragment>
         vec2 st = vec2(threadPos.x+threadPos.z,threadPos.y+threadPos.z*0.35)*865.;
         vec2 freq = max(fwidth(st),vec2(.0001));
         vec2 thread = cos(st*6.28318)*clamp(1.3-freq,0.,1.);
         float fibre = fract(sin(dot(floor(st*1.6),vec2(12.9898,78.233)))*43758.5453);
         diffuseColor.rgb *= 0.96 + .064*(thread.x+thread.y) + .13*(fibre-.5);
       `,
				);
		};
	}
	async function toggle(i) {
		mode = i;
		buttons.forEach((b, j) => {
			b.setAttribute("aria-pressed", j === i);
		});
		view.hidden = el("tools").hidden = !i;
		photo.hidden = el("strip").hidden = el("save").hidden = Boolean(i);
		el("message").hidden = true;
		if (!i) return;
		try {
			if (!renderer) initialize();
			if (!models[i]) {
				const bytes = Uint8Array.from(
					atob(el(i === 1 ? "wave" : "rest").textContent),
					(s) => s.charCodeAt(0),
				);
				models[i] = new GLTFLoader().parseAsync(bytes.buffer, "").then((g) => {
					const obj = g.scene;
					obj.traverse((n) => {
						if (n.isMesh && n.material.name.startsWith("Lin"))
							weave(n.material);
					});
					obj.visible = false;
					scene.add(obj);
					return obj;
				});
			}
			const loaded = await Promise.all(models);
			if (mode !== i) return;
			loaded.forEach((obj, j) => {
				if (obj) obj.visible = i === j;
			});
			fit();
		} catch (error) {
			console.error(error);
			el("message").textContent =
				"La vue 3D requiert WebGL 2. Les rendus restent disponibles dans la galerie.";
			el("message").hidden = false;
		}
	}
	nav.forEach((b, i) => {
		b.onclick = () => select(i);
	});
	buttons.forEach((b, i) => {
		b.onclick = () => toggle(i);
	});
	el("next").onclick = () => select(current + 1);
	el("prev").onclick = () => select(current - 1);
	el("home").onclick = fit;
	function expand() {
		document.body.classList.toggle("large");
		el("expand").setAttribute(
			"aria-pressed",
			document.body.classList.contains("large"),
		);
	}
	el("expand").onclick = expand;
	photo.ondblclick = expand;
	window.addEventListener("keydown", (e) => {
		if (e.key === "Escape" && document.body.classList.contains("large"))
			expand();
		if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
			const step = e.key === "ArrowRight" ? 1 : -1;
			if (mode) toggle(3 - mode);
			else select(current + step);
		}
	});
	let down;
	frame.addEventListener(
		"touchstart",
		(e) => {
			down = e.touches.length === 1 ? e.touches[0].clientX : null;
		},
		{ passive: true },
	);
	frame.addEventListener("touchend", (e) => {
		const distance = down - e.changedTouches[0].clientX;
		if (!mode && down !== null && Math.abs(distance) > 45)
			select(current + Math.sign(distance));
		down = null;
	});
	select(0);
}

const dest = process.argv[2],
	cache = process.argv[3];
const work = await mkdtemp(join(process.cwd(), ".linen-"));
const read64 = async (path) =>
	Buffer.from(await Bun.file(path).arrayBuffer()).toString("base64");
const shots = [
	["Salon", "Dans le salon"],
	["Face", "La courbe du S"],
	["Accueil", "De trois quarts"],
	["Geste", "Le bras"],
	["Pince", "La pince"],
	["Texture", "Le lin et le passepoil"],
	["Repos", "Au repos"],
	["Ensemble", "Les deux silhouettes"],
];
try {
	const entry = join(work, "viewer.js");
	await Bun.write(
		entry,
		`
 import * as THREE from 'three';
 import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
 import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
 import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
 (${gallery.toString()})(THREE,OrbitControls,GLTFLoader,RoomEnvironment);
 `,
	);
	const bundle = await Bun.build({
		entrypoints: [entry],
		minify: true,
		target: "browser",
		format: "iife",
	});
	if (!bundle.success) throw new AggregateError(bundle.logs);
	const js = await bundle.outputs[0].text();
	const photos = await Promise.all(
		shots.map(
			async ([file, title]) =>
				`<button title="${title}" aria-label="${title}" data-file="${file}"><img alt="" src="data:image/png;base64,${await read64(join(dest, `${file}.png`))}"></button>`,
		),
	);
	const icon = (path) =>
		`<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${path}"/></svg>`;
	const html = `<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Loop D60 — Lin naturel</title>
<link rel="icon" href="data:image/svg+xml;base64,${await read64(join(import.meta.dir, "../assets/loop-icon.svg"))}">
<style>
*{box-sizing:border-box}body{margin:0;background:#f8f7f4;color:#292821;font:14px -apple-system,BlinkMacSystemFont,"Helvetica Neue",Arial,sans-serif}
[hidden]{display:none!important}main{width:min(calc(100% - 70px),1610px,calc((100dvh - 180px)*1.7778));min-width:min(100%,760px);margin:auto}
header,footer,nav,.row,.end,.id{display:flex;align-items:center}header,footer{justify-content:space-between;gap:14px}header{height:83px}
h1{font-size:23px;margin:0;font-weight:600;letter-spacing:-1.2px}h1 span{font-weight:400;color:#757067;margin-left:4px}
.row{gap:9px;min-width:165px}.end{gap:12px;justify-content:flex-end;color:#686259;font-size:13px;min-width:165px}.chip{width:18px;height:18px;border-radius:50%;background:repeating-linear-gradient(45deg,#d9cdb9,#b2a288 1px,#ded4bf 2px);border:1px solid #bca88f;box-shadow:6px 0 #a85131;margin-right:4px}
nav{background:#eae8e2;border-radius:99px;padding:4px;gap:2px}
button,a{font:inherit;color:inherit;cursor:pointer;background:none;border:none;padding:0;display:inline-flex;align-items:center;justify-content:center;text-decoration:none}
button:focus-visible,a:focus-visible{outline:2px solid #b95e40;outline-offset:3px}
nav button{font-size:13px;letter-spacing:-.15px;font-weight:500;gap:6px;border-radius:99px;padding:9px 16px;white-space:nowrap;color:#635f55}
nav button[aria-pressed=true]{background:white;color:#292821;box-shadow:0 2px 6px #44321c15}
nav svg{width:15px;height:15px}
#frame{position:relative;background:radial-gradient(ellipse at 42% 42%,#faf8f3 5%,#dfdbd3);aspect-ratio:16/9;border-radius:21px;overflow:hidden}
#photo,#model{width:100%;height:100%;position:absolute;inset:0;object-fit:contain;display:block}
#photo{user-select:none;touch-action:pan-y pinch-zoom}
canvas{display:block;cursor:grab}canvas:active{cursor:grabbing}
.toggles{display:flex;gap:7px;position:absolute;top:17px;right:17px}
.circle{width:37px;height:37px;border-radius:50%;background:#fffD;backdrop-filter:blur(16px);transition:background .15s,transform .15s}
.circle:hover,#thumbs button:hover{transform:translateY(-1px);background:white}
#expand[aria-pressed=true]{background:#2c2a26;color:white}
footer{height:96px}.caption{min-width:154px;display:grid;gap:6px}.caption small{font-size:10px;font-weight:600;letter-spacing:1.55px;color:#8f7764}.caption b{font-size:15px;letter-spacing:-.3px;font-weight:500}
#thumbs{display:flex;gap:9px;justify-content:center}#thumbs button{width:clamp(48px,5.2vw,77px);height:46px;border-radius:8px;overflow:hidden;transition:transform .14s;background:#e8e4de}
#thumbs button[aria-pressed=true]{outline:1.8px solid #924729;outline-offset:3px}#thumbs img{width:100%;height:100%;object-fit:cover}#thumbs button:nth-child(2) img,#thumbs button:nth-child(3) img{object-fit:contain}
.arrows{min-width:154px;display:flex;gap:9px;justify-content:flex-end}.arrows button,#home{background:transparent;border:1px solid #d5d0c8}
#tools{height:78px;display:flex;align-items:center;justify-content:center;gap:18px;font-size:13px;color:#635f55}
#message{position:absolute;top:50%;width:100%;text-align:center}
body.large main{width:100%;max-width:none}body.large #frame{border-radius:0;height:100dvh;aspect-ratio:auto}
.large header,.large footer,.large #tools{display:none!important}
@media(max-width:1000px){main{min-width:0;width:calc(100% - 28px)}.arrows{min-width:0}.caption{min-width:118px}#thumbs button{width:48px;height:38px}}
@media(max-width:750px){main{width:calc(100% - 24px)}header{display:grid;grid-template-columns:1fr 1fr;height:auto;padding:20px 3px 14px;gap:18px}nav{grid-column:span 2;grid-row:2;justify-self:center}nav button{padding:9px 13px}.row,.end{min-width:0}#frame{border-radius:14px}#frame:has(#model:not([hidden])){aspect-ratio:4/5}
#frame:has(#photo[src]:not([hidden])){aspect-ratio:auto;background:none}
#photo{position:relative;height:auto;max-height:62dvh;object-fit:contain;border-radius:14px}
.large #photo{height:100%;max-height:100dvh}.toggles{top:9px;right:9px;gap:5px}.circle{width:32px;height:32px}
#strip{display:grid;height:auto;grid-template-columns:1fr auto;padding:20px 2px}#thumbs{grid-row:2;grid-column:span 2;gap:7px;display:grid;grid-template-columns:repeat(8,1fr);margin-top:5px}#thumbs button{width:100%;height:auto;aspect-ratio:1;border-radius:6px}.caption{gap:3px}#tools{font-size:12px;text-align:center;gap:8px}#home{flex-shrink:0}}
</style></head>
<body><main><header><div class="row"><h1>Loop <span>D60</span></h1></div>
<nav id="modes" aria-label="Mode d’affichage"><button aria-pressed="true">Galerie</button>
<button>${icon("M12 2 3 7v10l9 5 9-5V7L12 2M3 7l9 5 9-5m-9 5v10")}Déployé</button><button>${icon("M12 2 3 7v10l9 5 9-5V7L12 2M3 7l9 5 9-5m-9 5v10")}Replié</button></nav>
<div class="end"><i class="chip"></i>Lin naturel</div></header>
<div id="frame"><img id="photo" alt="" draggable="false"><div id="model" hidden></div><div id="message" hidden></div>
<div class="toggles"><a id="save" class="circle" title="Enregistrer le rendu" aria-label="Enregistrer le rendu">${icon("M12 4v11m-5-5 5 5 5-5M4 16v4h16v-4")}</a><button class="circle" aria-pressed="false" id="expand" title="Agrandir ou réduire" aria-label="Agrandir ou réduire">${icon("M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5")}</button></div></div>
<footer id="strip"><div class="caption" aria-live="polite"><small id="index"></small><b id="name"></b></div>
<div id="thumbs">${photos.join("")}</div>
<div class="arrows"><button class="circle" id="prev" aria-label="Précédent">${icon("M15 6l-6 6 6 6")}</button><button class="circle" id="next" aria-label="Suivant">${icon("M9 6l6 6-6 6")}</button></div></footer>
<div id="tools" hidden>Glisser pour tourner · Pincer ou utiliser la molette pour zoomer<button class="circle" id="home" aria-label="Recentrer" title="Recentrer">${icon("M4 4v6h6M4 10a8 8 0 1 1 1 7")}</button></div>
</main>
<script type="application/octet-stream" id="wave">${await read64(join(cache, "wave.glb"))}</script>
<script type="application/octet-stream" id="rest">${await read64(join(cache, "rest.glb"))}</script>
<!-- ${await Bun.file("node_modules/three/LICENSE").text()} -->
<script>${js.replaceAll("</script", "<\\/script")}</script></body></html>`;
	await Bun.write(join(dest, "Loop-D60.html"), html);
} finally {
	await rm(work, { recursive: true, force: true });
}
