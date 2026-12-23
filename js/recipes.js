/**
 * recipes.js - Built-in 3D Procedural Voxel Recipes
 * Supports procedural primitives (box, cylinder, sphere, pyramid, tree, waterfall)
 * Grid dimensions: 32 (X) x 24 (Y) x 32 (Z)
 */

const VoxelRecipes = {
    // 0. Voxel Castle & Causeway (AI One-Shot Creation)
    castleRoad: {
        name: "Voxel Castle & Causeway",
        description: "Compact castle with water moat, round corner towers, paved road, and two glowing lantern posts at the gate.",
        palette: "medieval",
        commands: [
            { type: "box", x: 0, y: 0, z: 0, w: 32, h: 1, d: 32, block: "grass" },
            { type: "box", x: 5, y: 1, z: 5, w: 22, h: 1, d: 22, block: "water" },
            { type: "box", x: 8, y: 1, z: 8, w: 16, h: 1, d: 16, block: "stone" },
            { type: "box", x: 10, y: 2, z: 10, w: 12, h: 5, d: 12, block: "stone" },
            { type: "box", x: 14, y: 2, z: 10, w: 4, h: 6, d: 1, block: "cobble" },
            { type: "box", x: 15, y: 2, z: 10, w: 2, h: 5, d: 1, block: "wood_plank" },
            { type: "cylinder", cx: 10, cz: 10, yMin: 2, yMax: 9, radius: 2, block: "stone" },
            { type: "cylinder", cx: 21, cz: 10, yMin: 2, yMax: 9, radius: 2, block: "stone" },
            { type: "cylinder", cx: 10, cz: 21, yMin: 2, yMax: 9, radius: 2, block: "stone" },
            { type: "cylinder", cx: 21, cz: 21, yMin: 2, yMax: 9, radius: 2, block: "stone" },
            { type: "box", x: 14, y: 1, z: 0, w: 4, h: 1, d: 10, block: "cobble" },
            { type: "box", x: 13, y: 2, z: 5, w: 1, h: 2, d: 1, block: "gold" },
            { type: "box", x: 13, y: 4, z: 5, w: 1, h: 1, d: 1, block: "lantern" },
            { type: "box", x: 18, y: 2, z: 5, w: 1, h: 2, d: 1, block: "gold" },
            { type: "box", x: 18, y: 4, z: 5, w: 1, h: 1, d: 1, block: "lantern" }
        ]
    },

    // 0.5. Voxel Steve Character Model
    steveModel: {
        name: "Voxel Steve Character",
        description: "The legendary voxel adventurer featuring teal shirt, indigo jeans, charcoal shoes, and brown hair.",
        palette: "character",
        commands: [
            // Pedestal base
            { type: "box", x: 10, y: 0, z: 10, w: 12, h: 1, d: 12, block: "stone" },
            // Shoes (y: 1 to 2)
            { type: "box", x: 12, y: 1, z: 14, w: 4, h: 2, d: 4, block: "metal" },
            { type: "box", x: 16, y: 1, z: 14, w: 4, h: 2, d: 4, block: "metal" },
            // Pants (y: 3 to 10)
            { type: "box", x: 12, y: 3, z: 14, w: 4, h: 8, d: 4, block: "solar" },
            { type: "box", x: 16, y: 3, z: 14, w: 4, h: 8, d: 4, block: "solar" },
            // Torso (y: 11 to 18)
            { type: "box", x: 12, y: 11, z: 14, w: 8, h: 8, d: 4, block: "crystal_cyan" },
            // Left Arm (y: 11 to 18)
            { type: "box", x: 8, y: 15, z: 14, w: 4, h: 4, d: 4, block: "crystal_cyan" },
            { type: "box", x: 8, y: 11, z: 14, w: 4, h: 4, d: 4, block: "sand" },
            // Right Arm (y: 11 to 18)
            { type: "box", x: 20, y: 15, z: 14, w: 4, h: 4, d: 4, block: "crystal_cyan" },
            { type: "box", x: 20, y: 11, z: 14, w: 4, h: 4, d: 4, block: "sand" },
            // Head (y: 19 to 24)
            { type: "box", x: 12, y: 19, z: 12, w: 8, h: 5, d: 8, block: "sand" },
            { type: "box", x: 12, y: 22, z: 12, w: 8, h: 2, d: 8, block: "wood" },
            { type: "box", x: 12, y: 19, z: 12, w: 8, h: 4, d: 2, block: "wood" },
            // Eyes
            { type: "box", x: 13, y: 20, z: 19, w: 2, h: 1, d: 1, block: "quartz" },
            { type: "box", x: 17, y: 20, z: 19, w: 2, h: 1, d: 1, block: "quartz" },
            { type: "box", x: 14, y: 20, z: 20, w: 1, h: 1, d: 1, block: "solar" },
            { type: "box", x: 18, y: 20, z: 20, w: 1, h: 1, d: 1, block: "solar" }
        ]
    },

    // 1. Floating Aether Sky Island with waterfall & shrine
    aetherIsland: {
        name: "Floating Aether Island",
        description: "An ancient floating celestial island with terraced stone, waterfalls, and a mystical shrine.",
        palette: "fantasy",
        commands: [
            // Floating inverted stone cone base (y: 2 to 10)
            { type: "cylinder", cx: 16, cz: 16, yMin: 2, yMax: 5, radius: 4, block: "stone" },
            { type: "cylinder", cx: 16, cz: 16, yMin: 5, yMax: 8, radius: 8, block: "stone" },
            { type: "cylinder", cx: 16, cz: 16, yMin: 8, yMax: 11, radius: 12, block: "stone" },
            { type: "cylinder", cx: 16, cz: 16, yMin: 11, yMax: 12, radius: 13, block: "dirt" },
            { type: "cylinder", cx: 16, cz: 16, yMin: 13, yMax: 13, radius: 14, block: "grass" },

            // Mountain peak on north side
            { type: "pyramid", cx: 16, cz: 8, yBase: 14, height: 6, block: "stone" },
            { type: "box", x: 15, y: 19, z: 7, w: 3, h: 2, d: 3, block: "snow" },

            // Shrine & Archway (south side)
            { type: "box", x: 13, y: 14, z: 20, w: 2, h: 4, d: 2, block: "quartz" },
            { type: "box", x: 17, y: 14, z: 20, w: 2, h: 4, d: 2, block: "quartz" },
            { type: "box", x: 13, y: 18, z: 20, w: 6, h: 1, d: 2, block: "gold" },
            { type: "box", x: 15, y: 14, z: 20, w: 2, h: 2, d: 2, block: "crystal_cyan" }, // Glowing core

            // Waterfall pouring into the void from mountain pool
            { type: "cylinder", cx: 16, cz: 12, yMin: 13, yMax: 13, radius: 3, block: "water" },
            { type: "box", x: 15, y: 2, z: 28, w: 2, h: 12, d: 1, block: "water" },

            // Trees
            { type: "tree", x: 8, y: 14, z: 12, height: 4, wood: "wood", leaves: "leaves" },
            { type: "tree", x: 23, y: 14, z: 15, height: 5, wood: "wood", leaves: "leaves" },
            { type: "tree", x: 10, y: 14, z: 22, height: 4, wood: "wood", leaves: "leaves" },

            // Wooden walking trail
            { type: "box", x: 15, y: 14, z: 14, w: 2, h: 1, d: 6, block: "wood_plank" }
        ]
    },

    // 2. Medieval Castle Keep with Moat & Corner Towers
    castleKeep: {
        name: "Medieval Castle Keep",
        description: "Fortified stone fortress with surrounding moat, corner watchtowers, and crenellations.",
        palette: "medieval",
        commands: [
            // Grass courtyard ground
            { type: "box", x: 0, y: 0, z: 0, w: 32, h: 2, d: 32, block: "dirt" },
            { type: "box", x: 0, y: 2, z: 0, w: 32, h: 1, d: 32, block: "grass" },

            // Surrounding Water Moat
            { type: "box", x: 3, y: 2, z: 3, w: 26, h: 1, d: 26, block: "water" },
            { type: "box", x: 6, y: 2, z: 6, w: 20, h: 1, d: 20, block: "cobble" },

            // Main Outer Walls (Height 6)
            { type: "box", x: 7, y: 3, z: 7, w: 18, h: 6, d: 2, block: "stone" },
            { type: "box", x: 7, y: 3, z: 23, w: 18, h: 6, d: 2, block: "stone" },
            { type: "box", x: 7, y: 3, z: 7, w: 2, h: 6, d: 18, block: "stone" },
            { type: "box", x: 23, y: 3, z: 7, w: 2, h: 6, d: 18, block: "stone" },

            // Corner Towers
            { type: "box", x: 6, y: 3, z: 6, w: 4, h: 10, d: 4, block: "cobble" },
            { type: "box", x: 22, y: 3, z: 6, w: 4, h: 10, d: 4, block: "cobble" },
            { type: "box", x: 6, y: 3, z: 22, w: 4, h: 10, d: 4, block: "cobble" },
            { type: "box", x: 22, y: 3, z: 22, w: 4, h: 10, d: 4, block: "cobble" },

            // Central Keep Tower
            { type: "box", x: 12, y: 3, z: 12, w: 8, h: 12, d: 8, block: "stone" },
            { type: "pyramid", cx: 16, cz: 16, yBase: 15, height: 4, block: "wood_plank" },

            // Torches / Lanterns
            { type: "box", x: 7, y: 13, z: 7, w: 2, h: 1, d: 2, block: "lantern" },
            { type: "box", x: 23, y: 13, z: 7, w: 2, h: 1, d: 2, block: "lantern" },
            { type: "box", x: 7, y: 13, z: 23, w: 2, h: 1, d: 2, block: "lantern" },
            { type: "box", x: 23, y: 13, z: 23, w: 2, h: 1, d: 2, block: "lantern" },

            // Wooden drawbridge across south moat
            { type: "box", x: 14, y: 3, z: 24, w: 4, h: 1, d: 6, block: "wood_plank" }
        ]
    },

    // 3. Cyberpunk Starbase Outpost
    sciFiOutpost: {
        name: "Cyberpunk Starbase Outpost",
        description: "Sci-fi red planet base with elevated landing pad, communications dish, and glowing conduits.",
        palette: "scifi",
        commands: [
            // Martian red sand surface
            { type: "box", x: 0, y: 0, z: 0, w: 32, h: 2, d: 32, block: "sand" },
            { type: "box", x: 4, y: 2, z: 4, w: 24, h: 1, d: 24, block: "sand" },

            // Crater rim
            { type: "cylinder", cx: 8, cz: 8, yMin: 2, yMax: 4, radius: 5, block: "stone" },
            { type: "cylinder", cx: 8, cz: 8, yMin: 2, yMax: 3, radius: 3, block: "sand" },

            // Elevated Hex Landing Pad
            { type: "box", x: 16, y: 2, z: 16, w: 4, h: 5, d: 4, block: "metal" },
            { type: "cylinder", cx: 18, cz: 18, yMin: 7, yMax: 8, radius: 8, block: "metal" },
            // Neon Landing Markings
            { type: "box", x: 14, y: 9, z: 17, w: 8, h: 1, d: 2, block: "crystal_amber" },
            { type: "box", x: 17, y: 9, z: 14, w: 2, h: 1, d: 8, block: "crystal_amber" },

            // Habitation Dome / Bunker
            { type: "box", x: 5, y: 3, z: 18, w: 7, h: 4, d: 7, block: "metal" },
            { type: "box", x: 6, y: 7, z: 19, w: 5, h: 2, d: 5, block: "glass" },

            // Solar / Communications Relay Tower
            { type: "box", x: 24, y: 3, z: 6, w: 2, h: 12, d: 2, block: "metal" },
            { type: "box", x: 22, y: 14, z: 4, w: 6, h: 2, d: 6, block: "solar" },
            { type: "box", x: 24, y: 16, z: 6, w: 2, h: 4, d: 2, block: "crystal_cyan" },

            // Glowing subterranean energy pipes
            { type: "box", x: 12, y: 3, z: 18, w: 5, h: 1, d: 1, block: "crystal_cyan" },
            { type: "box", x: 20, y: 3, z: 10, w: 1, h: 1, d: 7, block: "crystal_cyan" }
        ]
    },

    // 4. Volcanic Nether Caldera & Magma Bridge
    volcanicCrag: {
        name: "Volcanic Nether Caldera",
        description: "Dark basalt crags with fiery magma lakes, obsidian bridges, and glowing lava channels.",
        palette: "volcanic",
        commands: [
            // Basalt base
            { type: "box", x: 0, y: 0, z: 0, w: 32, h: 3, d: 32, block: "stone" },

            // Flowing Lava Sea
            { type: "box", x: 4, y: 3, z: 4, w: 24, h: 2, d: 24, block: "lava" },

            // Jagged Obsidian Islands
            { type: "cylinder", cx: 10, cz: 10, yMin: 3, yMax: 8, radius: 4, block: "obsidian" },
            { type: "cylinder", cx: 22, cz: 22, yMin: 3, yMax: 9, radius: 5, block: "obsidian" },
            { type: "cylinder", cx: 22, cz: 9, yMin: 3, yMax: 7, radius: 3, block: "obsidian" },

            // Central Volcano Peak with Magma Core
            { type: "pyramid", cx: 10, cz: 10, yBase: 8, height: 6, block: "stone" },
            { type: "box", x: 9, y: 13, z: 9, w: 2, h: 3, d: 2, block: "lava" },

            // Ancient Obsidian Bridge connecting crags
            { type: "box", x: 10, y: 7, z: 12, w: 3, h: 1, d: 10, block: "obsidian" },
            { type: "box", x: 13, y: 7, z: 21, w: 8, h: 1, d: 3, block: "obsidian" },

            // Magma Spire Crystal
            { type: "box", x: 21, y: 9, z: 21, w: 2, h: 5, d: 2, block: "crystal_amber" }
        ]
    },

    // 5. Alpine Lake Valley with Pine Forests
    pineValley: {
        name: "Alpine Lake Valley",
        description: "Mountain valley with tiered pine forests, a winding creek, and a crystal alpine lake.",
        palette: "nature",
        commands: [
            // Deep valley ground
            { type: "box", x: 0, y: 0, z: 0, w: 32, h: 3, d: 32, block: "stone" },
            { type: "box", x: 0, y: 3, z: 0, w: 32, h: 1, d: 32, block: "dirt" },
            { type: "box", x: 0, y: 4, z: 0, w: 32, h: 1, d: 32, block: "grass" },

            // Left Ridge Mountains
            { type: "pyramid", cx: 4, cz: 8, yBase: 5, height: 7, block: "stone" },
            { type: "box", x: 3, y: 11, z: 7, w: 3, h: 2, d: 3, block: "snow" },
            { type: "pyramid", cx: 5, cz: 22, yBase: 5, height: 8, block: "stone" },
            { type: "box", x: 4, y: 12, z: 21, w: 3, h: 2, d: 3, block: "snow" },

            // Central Alpine Lake
            { type: "cylinder", cx: 18, cz: 16, yMin: 4, yMax: 4, radius: 7, block: "water" },

            // Dense Pine Forest Clusters
            { type: "tree", x: 12, y: 5, z: 6, height: 5, wood: "wood", leaves: "pine" },
            { type: "tree", x: 15, y: 5, z: 8, height: 4, wood: "wood", leaves: "pine" },
            { type: "tree", x: 23, y: 5, z: 7, height: 6, wood: "wood", leaves: "pine" },
            { type: "tree", x: 25, y: 5, z: 14, height: 4, wood: "wood", leaves: "pine" },
            { type: "tree", x: 22, y: 5, z: 23, height: 5, wood: "wood", leaves: "pine" },
            { type: "tree", x: 14, y: 5, z: 25, height: 4, wood: "wood", leaves: "pine" }
        ]
    }
};

/**
 * Compiles procedural commands into a 3D grid array: grid[x][y][z] = blockType
 */
function compileVoxelRecipe(recipe, gridW = 32, gridH = 24, gridD = 32) {
    const grid = {};
    const setBlock = (x, y, z, block) => {
        if (x < 0 || x >= gridW || y < 0 || y >= gridH || z < 0 || z >= gridD) return;
        const key = `${x},${y},${z}`;
        grid[key] = { x, y, z, type: block };
    };

    if (!recipe || !recipe.commands) return grid;

    recipe.commands.forEach(cmd => {
        switch (cmd.type) {
            case "box": {
                for (let x = cmd.x; x < cmd.x + cmd.w; x++) {
                    for (let y = cmd.y; y < cmd.y + cmd.h; y++) {
                        for (let z = cmd.z; z < cmd.z + cmd.d; z++) {
                            setBlock(x, y, z, cmd.block);
                        }
                    }
                }
                break;
            }

            case "cylinder": {
                const r2 = cmd.radius * cmd.radius;
                for (let x = cmd.cx - cmd.radius; x <= cmd.cx + cmd.radius; x++) {
                    for (let z = cmd.cz - cmd.radius; z <= cmd.cz + cmd.radius; z++) {
                        const dist = (x - cmd.cx) * (x - cmd.cx) + (z - cmd.cz) * (z - cmd.cz);
                        if (dist <= r2) {
                            for (let y = cmd.yMin; y <= cmd.yMax; y++) {
                                setBlock(x, y, z, cmd.block);
                            }
                        }
                    }
                }
                break;
            }

            case "sphere": {
                const r2 = cmd.radius * cmd.radius;
                for (let x = cmd.cx - cmd.radius; x <= cmd.cx + cmd.radius; x++) {
                    for (let y = cmd.cy - cmd.radius; y <= cmd.cy + cmd.radius; y++) {
                        for (let z = cmd.cz - cmd.radius; z <= cmd.cz + cmd.radius; z++) {
                            const dist = (x - cmd.cx)**2 + (y - cmd.cy)**2 + (z - cmd.cz)**2;
                            if (dist <= r2) {
                                setBlock(x, y, z, cmd.block);
                            }
                        }
                    }
                }
                break;
            }

            case "pyramid": {
                for (let h = 0; h < cmd.height; h++) {
                    const r = cmd.height - h;
                    const y = cmd.yBase + h;
                    for (let x = cmd.cx - r; x <= cmd.cx + r; x++) {
                        for (let z = cmd.cz - r; z <= cmd.cz + r; z++) {
                            setBlock(x, y, z, cmd.block);
                        }
                    }
                }
                break;
            }

            case "tree": {
                // Trunk
                for (let y = cmd.y; y < cmd.y + cmd.height; y++) {
                    setBlock(cmd.x, y, cmd.z, cmd.wood || "wood");
                }
                // Foliage canopy
                const topY = cmd.y + cmd.height;
                const leaf = cmd.leaves || "leaves";
                for (let dx = -2; dx <= 2; dx++) {
                    for (let dz = -2; dz <= 2; dz++) {
                        for (let dy = -1; dy <= 1; dy++) {
                            if (Math.abs(dx) + Math.abs(dz) + Math.abs(dy) <= 3) {
                                setBlock(cmd.x + dx, topY + dy, cmd.z + dz, leaf);
                            }
                        }
                    }
                }
                break;
            }
        }
    });

    return grid;
}
