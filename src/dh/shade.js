// The rider's own shadow on the road: one small picture of depth, seen from the sun.
import * as THREE from 'three';
import { U } from './glsl.js';
export function createShade(r, size = 1024) {
  const t = new THREE.WebGLRenderTarget(size, size, { depthBuffer: true, generateMipmaps: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); t.depthTexture = new THREE.DepthTexture(size, size, THREE.UnsignedIntType); t.depthTexture.compareFunction = THREE.LessEqualCompare; t.depthTexture.magFilter = t.depthTexture.minFilter = THREE.LinearFilter;
  const R = 1.75, c = new THREE.OrthographicCamera(-R, R, R, -R, 1, 30), f = new THREE.Vector3(); r.initRenderTarget(t); r.setRenderTarget(t); r.clear(); r.setRenderTarget(null); U.uShade.value = t.depthTexture;
  return { M: U.uShadeM.value, size,
    draw(scene, x, y, z) { const d = U.uSun.value; f.set(x, y + .7, z); U.uShadeAt.value.set(x, y + .7, z, 25); c.position.copy(f).addScaledVector(d, 14); c.up.set(0, 1, 0); c.lookAt(f); c.updateMatrixWorld(); c.updateProjectionMatrix(); U.uShadeM.value.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); U.uShadeOn.value = 0; r.setRenderTarget(t); r.clear(); r.render(scene, c); r.setRenderTarget(null); U.uShadeOn.value = 1; },
    off() { U.uShadeOn.value = 0; } };
}
