// One small offscreen renderer for one-off pictures of tiles (tilePicture.ts), with a bright studio for reflections,
// as for a jewellery shot. It is released when pictures stop being asked for.

import * as THREE from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';

let renderer: THREE.WebGLRenderer | null = null;
let env: THREE.Texture | null = null;
let idle = 0;

function release() {
  env?.dispose();
  env = null;
  renderer?.dispose();
  renderer?.forceContextLoss();
  renderer = null;
}

export function previewRenderer() {
  clearTimeout(idle);
  idle = window.setTimeout(release, 1500);
  if (!renderer) {
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false, preserveDrawingBuffer: true });
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.05;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    const pmrem = new THREE.PMREMGenerator(renderer);
    const room = new RoomEnvironment();
    env = pmrem.fromScene(room, 0.03).texture;
    room.dispose();
    pmrem.dispose();
  }
  return { renderer, env };
}
