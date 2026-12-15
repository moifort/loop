// Run after gen_frame.py in a folder with three@0.180.0 installed.
// bun /path/to/gen_frame_viewer.js OUTPUT

import { mkdtemp, rm } from "node:fs/promises";
import { join } from "node:path";

function viewer(THREE, OrbitControls, GLTFLoader, RoomEnvironment) {
	const get = (id) => document.getElementById(id);
	const scene = new THREE.Scene();
	const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.01, 20);
	const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
	const canvas = renderer.domElement;
	get("stage").append(canvas);
	renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
	renderer.toneMapping = THREE.ACESFilmicToneMapping;
	renderer.toneMappingExposure = 1.03;
	const pmrem = new THREE.PMREMGenerator(renderer);
	const room = new RoomEnvironment();
	scene.environment = pmrem.fromScene(room, 0.04).texture;
	scene.environmentIntensity = 0.83;
	room.dispose();
	pmrem.dispose();
	const key = new THREE.DirectionalLight(0xfff3e5, 2.2);
	key.position.set(-2, 4, 3);
	const rim = new THREE.DirectionalLight(0xc9e1ff, 2.4);
	rim.position.set(1, 2, -3);
	scene.add(key, rim);
	const controls = new OrbitControls(camera, canvas);
	controls.minZoom = 0.32;
	controls.maxZoom = 10;
	controls.zoomToCursor = true;
	const draw = () => renderer.render(scene, camera);
	controls.addEventListener("change", draw);
	const presets = [
		[180, 0, 10, -70, -30, 29],
		[0, 0, -80, -175, -180, 8],
		[0, 0, -66, -120, -113, 10],
		[180, 0, 0, 0, 0, 8],
	];
	const labels = ["Bascule", "Rotation", "Épaule", "Coude", "Poignet", "Pouce"];
	const ranges = [
		[0, 270],
		[-180, 180],
		[-180, 180],
		[-180, 180],
		[-180, 180],
		[0, 65],
	];
	const deg = Math.PI / 180;
	const angles = [...presets[0]];
	const inputs = [];
	const outputs = [];
	let robot;
	let mode = 0;
	let aspect = 1;
	function fit() {
		const bounds = new THREE.Box3().setFromObject(robot, true);
		const middle = bounds.getCenter(new THREE.Vector3());
		const size = bounds.getSize(new THREE.Vector3());
		controls.target.copy(middle);
		const az = [26, 0, 90][mode] * deg;
		const el = (mode === 0 ? 13 : 0) * deg;
		camera.position
			.copy(middle)
			.addScaledVector(
				new THREE.Vector3(
					Math.sin(az) * Math.cos(el),
					Math.sin(el),
					Math.cos(az) * Math.cos(el),
				),
				4,
			);
		camera.zoom =
			1.59 /
			Math.max(
				size.y,
				(mode === 2 ? size.z : size.x + size.z * 0.25) / aspect,
				0.83,
			);
		camera.updateProjectionMatrix();
		controls.update();
		draw();
	}
	function resize() {
		const { clientWidth: w, clientHeight: h } = get("stage");
		aspect = w / h;
		renderer.setSize(w, h);
		camera.left = -aspect;
		camera.right = aspect;
		if (robot) fit();
	}
	new ResizeObserver(resize).observe(get("stage"));
	function update(preset) {
		angles.forEach((v, i) => {
			const node = robot.getObjectByName(`J${i + 1}`);
			node.rotation.set(
				i === 0 ? (v - 180) * deg : 0,
				i === 1 ? v * deg : 0,
				i > 1 ? v * deg : 0,
			);
			inputs[i].value = v;
			outputs[i].value = `${v}°`;
		});
		document.querySelectorAll("#poses button").forEach((b, i) => {
			b.setAttribute("aria-pressed", i === preset);
		});
		const jointPosition = (n) =>
			robot.getObjectByName(n).getWorldPosition(new THREE.Vector3());
		const distance = jointPosition("J3").distanceTo(jointPosition("J5"));
		get("note").textContent =
			distance < 0.1
				? "Chevauchement de l’épaule et du poignet dans le repli du plan."
				: preset === 2
					? "Variante proposée pour séparer les segments du bras."
					: "Réglage libre des angles. Les collisions ne sont pas toutes détectées.";
		get("note").classList.toggle("warn", distance < 0.1);
		draw();
	}
	function choose(i) {
		angles.splice(0, 6, ...presets[i]);
		update(i);
		fit();
	}
	const bytes = Uint8Array.from(atob(get("model").textContent), (c) =>
		c.charCodeAt(0),
	);
	new GLTFLoader().parse(
		bytes.buffer,
		"",
		(gltf) => {
			robot = gltf.scene;
			scene.add(robot);
			labels.forEach((name, i) => {
				const label = document.createElement("label");
				label.innerHTML =
					"<b>J" +
					(i + 1) +
					"</b><span>" +
					name +
					'</span><output></output><input type="range" min="' +
					ranges[i][0] +
					'" max="' +
					ranges[i][1] +
					'">';
				inputs[i] = label.querySelector("input");
				outputs[i] = label.querySelector("output");
				inputs[i].setAttribute("aria-label", name);
				inputs[i].oninput = () => {
					angles[i] = Number(inputs[i].value);
					update(-1);
				};
				get("axes").append(label);
			});
			document.querySelectorAll("#poses button").forEach((b, i) => {
				b.onclick = () => choose(i);
			});
			document.querySelectorAll("#views button").forEach((b, i) => {
				b.onclick = () => {
					mode = i;
					fit();
				};
			});
			get("power").onchange = (e) => {
				robot.getObjectByName("Power").visible = e.target.checked;
				draw();
			};
			get("reset").onclick = () => {
				mode = 0;
				choose(0);
			};
			resize();
			choose(0);
			get("loading").hidden = true;
		},
		() => {
			get("loading").textContent = "Impossible de charger le modèle 3D.";
		},
	);
}

const output = process.argv[2];
const fdm = process.argv[3] === "--fdm";
const work = await mkdtemp(join(process.cwd(), ".d60-"));
try {
	const entry = join(work, "view.js");
	await Bun.write(
		entry,
		`
    import * as THREE from 'three';
    import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
    import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
    import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
    (${viewer.toString()})(THREE,OrbitControls,GLTFLoader,RoomEnvironment);
  `,
	);
	const result = await Bun.build({
		entrypoints: [entry],
		minify: true,
		target: "browser",
		format: "iife",
	});
	if (!result.success) throw new AggregateError(result.logs);
	const code = await result.outputs[0].text();
	const model = Buffer.from(
		await Bun.file(
			join(output, fdm ? "D60-FDM.glb" : "D60-Travail.glb"),
		).arrayBuffer(),
	).toString("base64");
	const license = await Bun.file("node_modules/three/LICENSE").text();
	await Bun.write(
		join(output, fdm ? "D60-FDM.html" : "D60.html"),
		`<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loop D60 · Ossature</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#242b2c;font:14px -apple-system,BlinkMacSystemFont,Arial,sans-serif;background:#f8f8f5}
main{display:grid;grid-template-columns:1fr 292px;min-height:100dvh}#stage{height:100dvh;min-width:0;position:sticky;top:0;overflow:hidden;background:radial-gradient(ellipse at 42% 42%,#fafaf8,#d9dfe1)}
canvas{cursor:grab;display:block}canvas:active{cursor:grabbing}nav{display:flex;gap:4px;position:absolute;bottom:16px;left:50%;transform:translateX(-50%);white-space:nowrap}button{font:inherit;font-weight:500;cursor:pointer;background:#fff;border:1px solid #d5dad9;border-radius:8px;color:inherit;padding:9px 13px}button:hover{border-color:#a34b29}button[aria-pressed=true]{background:#263030;color:white;border-color:#263030}
aside{padding:26px 22px;align-self:center}h1{font-size:26px;letter-spacing:-1px;margin:6px 0 18px;font-weight:600}small,b{font:600 11px ui-monospace,monospace;color:#9a4324;letter-spacing:1px}
#poses{display:grid;grid-template-columns:1fr 1fr;gap:6px}#poses button{padding:10px 0;font-size:13px}
#axes{border-block:1px solid #dfe1de;padding-block:16px 3px;margin:19px 0 13px}#axes label{display:grid;grid-template-columns:29px 1fr 46px;align-items:center;margin-bottom:12px}output{text-align:right;font:13px ui-monospace,monospace}
input{accent-color:#b7532d}input[type=range]{grid-column:1/-1;width:100%;margin:6px 0 0;height:15px}
p{font-size:12px;color:#586164;line-height:1.45;margin:13px 0 0}.warn{color:#a63e1b}#reset{border:0;padding:0;background:none;color:#9a4324;margin-top:16px}
#loading{position:absolute;top:45%;width:100%;text-align:center}
@media(max-width:670px){main{display:block}#stage{height:56dvh;z-index:1}aside{padding:18px}#poses{display:flex;flex-wrap:wrap}#poses button{flex:1;padding:9px;white-space:nowrap}#axes{display:grid;grid-template-columns:1fr 1fr;gap:6px 24px}nav{bottom:6px}nav button{padding:6px 12px}h1{font-size:22px;margin-bottom:12px}}
</style></head>
<body><main><div id="stage"><div id="loading">Chargement du modèle…</div><nav id="views"><button>Perspective</button><button>Face</button><button>Profil</button></nav></div>
<aside><small>LOOP &nbsp; / &nbsp; Ø 600 MM</small><h1>Ossature D60${fdm ? " · FDM" : ""}</h1>
<div id="poses"><button>Travail</button><button>Repli du plan</button><button>Variante</button><button>Bras à plat</button></div>
<div id="axes"></div><label><input id="power" type="checkbox" checked> Batterie et électronique</label>
<p id="note"></p><p>Glissez pour tourner, pincez ou utilisez la molette pour zoomer. Clic droit pour déplacer la vue.</p><button id="reset">Réinitialiser la pose et la vue</button>
</aside></main><!-- ${license} --><script type="application/octet-stream" id="model">${model}</script>
<script>try{${code.replaceAll("</script", "<\\/script")}}catch(error){document.getElementById('loading').textContent="Activez WebGL 2 ou ouvrez le fichier GLB.";console.error(error)}</script></body></html>`,
	);
} finally {
	await rm(work, { recursive: true, force: true });
}
