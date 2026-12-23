# Architectural Repo Map (AST Skeletons)
// Implementation bodies collapsed to conserve context. Full files remain on disk.

--- index.html ---
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>VoxelStudio - AI-Powered Procedural 3D World Forge</title>
    <link rel="stylesheet" href="css/style.css">
    <link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>🧊</text></svg>">
</head>
<body>
    <div class="studio-layout">
        <!-- Top Navigation Header -->
        <header class="studio-header">
            <div class="brand-group">
                <span class="brand-icon">🧊</span>
                <div class="brand-text">
                    <div class="brand-row">
                        <h1 class="brand-title">VoxelStudio</h1>
                        <span class="version-tag">3D WORLD FORGE</span>
                    </div>

// ... [151 lines collapsed] ...

    <!-- Scripts -->
    <script src="js/three.min.js"></script>
    <script src="js/OrbitControls.js"></script>
    <script src="js/recipes.js"></script>
    <script src="js/engine.js"></script>
    <script src="js/ai-generator.js"></script>
    <script src="js/app.js"></script>
</body>
</html>

--- server.py ---
"""
VoxelStudio v2 - Real-Time 3D Voxel / Lego-Style Machinima Studio.

Features:
- 5 procedural voxel worlds + LLM-spawned custom 3D voxel props/sets.
- Pixel-art / Lego block textures, Action VFX (qi_burst, sparks, electricity, dust, explosion),
  head-tracking, dynamic dog leash, and expressive audio-reactive Lego faces.
- Full Book Chapter -> Multi-Scene 3D Episode adapter (WYSIWYG zero-narrator or sparse comedy narrator).
- Auto-ducked background music beds (reusing StoryStudio's stereo music library).
- Real-time 720p 30fps H.264 MP4 recording via FFmpeg.

Python stdlib only. Port: 5300.
"""

import hashlib
import json
import mimetypes
import os
import re
import shutil

// ... [682 lines collapsed] ...


def main():
    srv = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"[voxelstudio] v2 listening on http://127.0.0.1:{PORT}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()

--- css\style.css ---
/* style.css - VoxelStudio Stylesheet */
:root {
    --bg-base: #060913;
    --bg-surface: #0c1222;
    --bg-card: rgba(18, 26, 47, 0.85);
    --border-color: rgba(56, 189, 248, 0.16);
    --border-glow: rgba(56, 189, 248, 0.4);
    --accent-cyan: #38bdf8;
    --accent-amber: #fbbf24;
    --accent-emerald: #34d399;
    --accent-purple: #c084fc;
    --accent-rose: #f43f5e;
    --text-main: #f8fafc;
    --text-muted: #94a3b8;
    --font-stack: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}

* {
    box-sizing: border-box;
    margin: 0;

// ... [588 lines collapsed] ...

    white-space: nowrap;
    transition: all 0.2s ease;
}

.quick-chip:hover {
    border-color: var(--accent-cyan);
    color: var(--accent-cyan);
    background: rgba(56, 189, 248, 0.08);
}

--- js\ai-generator.js ---
class VoxelAIGenerator { ... }
  constructor(engine) { ... }
  initEngineSelector() { ... }
const payload = { ... }
  extractRecipeJson(text) { ... }

--- js\app.js ---
const toolButtons = { ... }
const setTool = (toolName) => { ... }
function downloadFile(content, fileName, contentType) { ... }

--- js\engine.js ---
const BLOCK_TYPES = { ... }
class VoxelEngine { ... }
  constructor(containerId) { ... }
  initThree() { ... }
  initMaterials() { ... }
  initCursor() { ... }
  loadRecipe(recipe) { ... }
  setVoxel(x, y, z, type) { ... }
  rebuildInstancedMeshes() { ... }
const grouped = {}; { ... }
  setSliceLimit(yLimit) { ... }
  toggleLighting() { ... }
  toggleTurntable() { ... }
  setCameraView(view) { ... }
  setupEventListeners() { ... }
  onMouseMove(e) { ... }
  onMouseClick(e) { ... }
  exportJson() { ... }
  exportObj() { ... }
  updateStats() { ... }
  onWindowResize() { ... }
  startLoop() { ... }
const animate = () => { ... }

--- js\OrbitControls.js ---
const _changeEvent = { ... }
const _startEvent = { ... }
const _endEvent = { ... }
class OrbitControls extends THREE.EventDispatcher { ... }
  constructor( object, domElement ) { ... }
const STATE = { ... }
function getAutoRotationAngle() { ... }
function getZoomScale() { ... }
function rotateLeft( angle ) { ... }
function rotateUp( angle ) { ... }
function dollyOut( dollyScale ) { ... }
function dollyIn( dollyScale ) { ... }
function handleMouseDownRotate( event ) { ... }
function handleMouseDownDolly( event ) { ... }
function handleMouseDownPan( event ) { ... }
function handleMouseMoveRotate( event ) { ... }
function handleMouseMoveDolly( event ) { ... }
function handleMouseMovePan( event ) { ... }
function handleMouseUp( ) { // no-op { ... }
function handleMouseWheel( event ) { ... }
function handleKeyDown( event ) { ... }
function handleTouchStartRotate( event ) { ... }
function handleTouchStartPan( event ) { ... }
function handleTouchStartDolly( event ) { ... }
function handleTouchStartDollyPan( event ) { ... }
function handleTouchStartDollyRotate( event ) { ... }
function handleTouchMoveRotate( event ) { ... }
function handleTouchMovePan( event ) { ... }
function handleTouchMoveDolly( event ) { ... }
function handleTouchMoveDollyPan( event ) { ... }
function handleTouchMoveDollyRotate( event ) { ... }
function handleTouchEnd( ) { // no-op { ... }
function onPointerDown( event ) { ... }
function onPointerMove( event ) { ... }
function onPointerUp( event ) { ... }
function onMouseDown( event ) { ... }
function onMouseMove( event ) { ... }
function onMouseUp( event ) { ... }
function onMouseWheel( event ) { ... }
function onKeyDown( event ) { ... }
function onTouchStart( event ) { ... }
function onTouchMove( event ) { ... }
function onTouchEnd( event ) { ... }
function onContextMenu( event ) { ... }
class MapControls extends OrbitControls { ... }
  constructor( object, domElement ) { ... }

--- js\recipes.js ---
const VoxelRecipes = { ... }
function compileVoxelRecipe(recipe, gridW = 32, gridH = 24, gridD = 32) { ... }
const grid = {}; { ... }
const setBlock = (x, y, z, block) => { ... }

--- static\index.html ---
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>VoxelStudio v2 — 3D Blocky Machinima</title>
<style>
  :root {
    --bg: #0b0d15; --panel: #141726; --panel2: #1c2035; --border: #2a304d;
    --ink: #eef1fa; --dim: #8c95b8; --accent: #38bdf8; --accent2: #a78bfa;
    --ok: #34d399; --err: #f87171;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { height: 100%; background: var(--bg); color: var(--ink);
    font-family: "Segoe UI", system-ui, sans-serif; overflow: hidden; }

  .app { display: grid; grid-template-columns: 1fr 400px; grid-template-rows: 54px 1fr; height: 100vh; }
  header {
    grid-column: 1 / -1; display: flex; align-items: center; justify-content: space-between;
    padding: 0 18px; background: var(--panel); border-bottom: 1px solid var(--border); gap: 10px;

// ... [2612 lines collapsed] ...

  } catch (e) {}
  await refreshObjects();
  await refreshSavedEpisodes();
  await refreshSeriesList();
  loadEpisode(DEMOS.seagull_ep);
})();
</script>
</body>
</html>

--- static\lib\kits.js ---
export function makePart(p) { ... }
export function buildFromParts(parts = []) { ... }
export const BUILTIN_KITS = { ... }
  starship(opts = {}) { ... }
  cargo_hauler(opts = {}) { ... }
  space_station(opts = {}) { ... }
  fighter_jet(opts = {}) { ... }
  car(opts = {}) { ... }
  battleship(opts = {}) { ... }
  flying_sword(opts = {}) { ... }
  pagoda(opts = {}) { ... }
export function buildKitObject(spec, customLibrary = {}) { ... }

