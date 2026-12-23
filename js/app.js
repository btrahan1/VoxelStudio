/**
 * app.js - VoxelStudio Main Application Controller
 */

document.addEventListener('DOMContentLoaded', () => {
    // 1. Initialize 3D Voxel Engine
    const engine = new VoxelEngine('canvas3d');

    // 2. Initialize AI Generator
    const aiGen = new VoxelAIGenerator(engine);

    // 3. Populate Block Palette
    const paletteGrid = document.getElementById('paletteGrid');
    for (const [key, config] of Object.entries(BLOCK_TYPES)) {
        const item = document.createElement('div');
        item.className = `palette-item ${key === engine.activeBlockType ? 'active' : ''}`;
        item.dataset.type = key;

        const swatch = document.createElement('div');
        swatch.className = 'palette-swatch';
        swatch.style.backgroundColor = config.color;
        if (config.emissive) {
            swatch.style.boxShadow = `0 0 6px ${config.emissive}`;
        }

        const label = document.createElement('span');
        label.innerText = config.name;

        item.appendChild(swatch);
        item.appendChild(label);

        item.addEventListener('click', () => {
            paletteGrid.querySelectorAll('.palette-item').forEach(el => el.classList.remove('active'));
            item.classList.add('active');
            engine.activeBlockType = key;
        });

        paletteGrid.appendChild(item);
    }

    // 4. Tool Selectors (Orbit, Place, Destroy)
    const toolButtons = {
        orbit: document.getElementById('toolOrbit'),
        place: document.getElementById('toolPlace'),
        destroy: document.getElementById('toolDestroy')
    };

    const setTool = (toolName) => {
        engine.activeTool = toolName;
        Object.values(toolButtons).forEach(btn => btn.classList.remove('active'));
        if (toolButtons[toolName]) toolButtons[toolName].classList.add('active');
        engine.controls.enabled = (toolName === "orbit");
    };

    toolButtons.orbit.addEventListener('click', () => setTool("orbit"));
    toolButtons.place.addEventListener('click', () => setTool("place"));
    toolButtons.destroy.addEventListener('click', () => setTool("destroy"));

    // 5. Preset Shelf
    const presetShelf = document.getElementById('presetShelf');
    presetShelf.querySelectorAll('.preset-chip').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const presetKey = e.currentTarget.dataset.preset;
            if (VoxelRecipes[presetKey]) {
                presetShelf.querySelectorAll('.preset-chip').forEach(c => c.classList.remove('active'));
                e.currentTarget.classList.add('active');

                const recipe = VoxelRecipes[presetKey];
                engine.loadRecipe(recipe);

                // Update JSON Area
                document.getElementById('recipeJsonArea').value = JSON.stringify(recipe, null, 2);
            }
        });
    });

    // 6. Layer Slicer Slider
    const sliceSlider = document.getElementById('sliceSlider');
    const sliceValue = document.getElementById('sliceValue');
    const btnResetSlice = document.getElementById('btnResetSlice');

    sliceSlider.addEventListener('input', (e) => {
        const val = parseInt(e.target.value, 10);
        sliceValue.innerText = val;
        engine.setSliceLimit(val);
    });

    btnResetSlice.addEventListener('click', () => {
        sliceSlider.value = 24;
        sliceValue.innerText = "24";
        engine.setSliceLimit(24);
    });

    // 7. Viewport Actions (Turntable, Night Glow, Camera Reset)
    const btnToggleTurntable = document.getElementById('btnToggleTurntable');
    btnToggleTurntable.addEventListener('click', () => {
        const spinning = engine.toggleTurntable();
        btnToggleTurntable.innerText = spinning ? "⏸ Stop" : "🎡 Spin";
    });

    const btnToggleLighting = document.getElementById('btnToggleLighting');
    btnToggleLighting.addEventListener('click', () => {
        const night = engine.toggleLighting();
        btnToggleLighting.innerText = night ? "☀️ Day" : "🌙 Night";
    });

    const btnResetCamera = document.getElementById('btnResetCamera');
    btnResetCamera.addEventListener('click', () => {
        engine.setCameraView("iso");
    });

    // 8. Camera Angle Presets
    document.querySelectorAll('.cam-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const view = e.currentTarget.dataset.view;
            engine.setCameraView(view);
        });
    });

    // 9. Inspector Tabs (Palette vs JSON)
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));

            e.currentTarget.classList.add('active');
            const targetTab = document.getElementById(e.currentTarget.dataset.tab);
            if (targetTab) targetTab.classList.add('active');
        });
    });

    // 10. Raw JSON Recipe Apply
    const btnApplyJson = document.getElementById('btnApplyJson');
    const recipeJsonArea = document.getElementById('recipeJsonArea');
    btnApplyJson.addEventListener('click', () => {
        try {
            const recipe = JSON.parse(recipeJsonArea.value);
            engine.loadRecipe(recipe);
        } catch (err) {
            alert(`JSON Parse Error: ${err.message}`);
        }
    });

    // 11. AI Recipe Prompt Input & Quick Ideas
    const promptInput = document.getElementById('recipePromptInput');
    const btnGenerate = document.getElementById('btnGenerateRecipe');

    btnGenerate.addEventListener('click', () => {
        aiGen.generate(promptInput.value);
    });

    promptInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            aiGen.generate(promptInput.value);
        }
    });

    document.querySelectorAll('.quick-chip').forEach(chip => {
        chip.addEventListener('click', (e) => {
            promptInput.value = e.currentTarget.innerText;
            aiGen.generate(promptInput.value);
        });
    });

    // 12. Export JSON and OBJ
    const btnExportJson = document.getElementById('btnExportJson');
    btnExportJson.addEventListener('click', () => {
        const json = engine.exportJson();
        downloadFile(json, 'voxel_world_recipe.json', 'application/json');
    });

    const btnExportObj = document.getElementById('btnExportObj');
    btnExportObj.addEventListener('click', () => {
        const obj = engine.exportObj();
        downloadFile(obj, 'voxel_world.obj', 'text/plain');
    });

    function downloadFile(content, fileName, contentType) {
        const a = document.createElement("a");
        const file = new Blob([content], { type: contentType });
        a.href = URL.createObjectURL(file);
        a.download = fileName;
        a.click();
        URL.revokeObjectURL(a.href);
    }

    // 13. Load default starter recipe: Aether Island
    const defaultRecipe = VoxelRecipes.aetherIsland;
    engine.loadRecipe(defaultRecipe);
    recipeJsonArea.value = JSON.stringify(defaultRecipe, null, 2);
    console.log("🧊 VoxelStudio Initialized Successfully!");
});
