/**
 * ai-generator.js - Local Qwen 27B / WebGPU Voxel Recipe Synthesizer
 * Streams 3D procedural recipes in real-time from local llama-server
 */

class VoxelAIGenerator {
    constructor(engine) {
        this.engine = engine;
        this.apiEndpoint = "http://127.0.0.1:8081/v1/chat/completions";
        this.isGenerating = false;

        this.streamOverlay = document.getElementById('aiStreamOverlay');
        this.streamSnippet = document.getElementById('streamSnippet');
        this.genBtn = document.getElementById('btnGenerateRecipe');
        this.genIcon = document.getElementById('genBtnIcon');
        this.recipeJsonArea = document.getElementById('recipeJsonArea');
        this.modelSelector = document.getElementById('modelSelector');
        this.engineBadge = document.getElementById('engineBadge');

        this.initEngineSelector();
    }

    initEngineSelector() {
        if (!this.modelSelector) return;
        this.modelSelector.addEventListener('change', (e) => {
            const val = e.target.value;
            if (val === 'local-qwen') {
                this.engineBadge.innerText = "⚡ Qwen 27B Ready (:8081)";
                this.engineBadge.style.color = "var(--accent-emerald)";
            } else {
                this.engineBadge.innerText = "⚡ WebGPU Mode Active";
                this.engineBadge.style.color = "var(--accent-cyan)";
            }
        });
    }

    async generate(promptText) {
        if (!promptText || promptText.trim().length === 0) return;
        if (this.isGenerating) return;

        this.isGenerating = true;
        this.streamOverlay.style.display = 'block';
        this.streamSnippet.innerText = "Connecting to Local Qwen 27B (:8081)...";
        this.genBtn.disabled = true;
        this.genIcon.innerText = "⏳";

        const systemPrompt = `You are VoxelStudio, an elite 3D procedural voxel world architect.
Your mission is to convert the user's prompt into a compact procedural voxel world recipe.
The world grid is 32 (X) x 24 (Y) x 32 (Z), where Y is up (0=bedrock, 23=sky).

Valid block types:
"grass", "dirt", "stone", "cobble", "wood", "wood_plank", "leaves", "pine", "water", "lava", "sand", "snow", "obsidian", "quartz", "gold", "crystal_cyan", "crystal_amber", "metal", "glass", "lantern", "solar".

You must respond ONLY with a valid JSON object adhering to this schema:
{
  "name": "Title of World",
  "description": "Brief 1-sentence description",
  "commands": [
    { "type": "box", "x": 0, "y": 0, "z": 0, "w": 32, "h": 2, "d": 32, "block": "stone" },
    { "type": "cylinder", "cx": 16, "cz": 16, "yMin": 2, "yMax": 6, "radius": 8, "block": "dirt" },
    { "type": "pyramid", "cx": 16, "cz": 16, "yBase": 7, "height": 6, "block": "stone" },
    { "type": "tree", "x": 10, "y": 7, "z": 10, "height": 4, "wood": "wood", "leaves": "leaves" }
  ]
}

Available primitive command types:
- box: { "type": "box", "x": int, "y": int, "z": int, "w": int, "h": int, "d": int, "block": "..." }
- cylinder: { "type": "cylinder", "cx": int, "cz": int, "yMin": int, "yMax": int, "radius": int, "block": "..." }
- pyramid: { "type": "pyramid", "cx": int, "cz": int, "yBase": int, "height": int, "block": "..." }
- sphere: { "type": "sphere", "cx": int, "cy": int, "cz": int, "radius": int, "block": "..." }
- tree: { "type": "tree", "x": int, "y": int, "z": int, "height": int, "wood": "...", "leaves": "..." }

Rules:
1. All coordinates must stay within bounds: x in 0..31, y in 0..23, z in 0..31.
2. Layer builds logically: terrain base at low Y, structures in mid Y, peaks/trees on top.
3. Keep commands between 8 to 25 concise primitives.
4. Output raw JSON only starting directly with { and ending with }.`;

        const payload = {
            model: "qwen3.8-27b",
            messages: [
                { role: "system", content: systemPrompt },
                { role: "user", content: `Generate a 3D voxel world for: ${promptText}` }
            ],
            temperature: 0.3,
            max_tokens: 1500,
            stream: true
        };

        try {
            const response = await fetch(this.apiEndpoint, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });

            if (!response.ok) {
                const errText = await response.text();
                throw new Error(`HTTP ${response.status} from llama-server: ${errText}`);
            }

            const reader = response.body.getReader();
            const decoder = new TextDecoder();
            let buffer = "";
            let fullContent = "";
            let fullReasoning = "";

            while (true) {
                const { done, value } = await reader.read();
                if (done) break;

                buffer += decoder.decode(value, { stream: true });
                const lines = buffer.split("\n");
                buffer = lines.pop();

                for (const line of lines) {
                    const trimmed = line.trim();
                    if (!trimmed || !trimmed.startsWith("data: ")) continue;
                    const dataStr = trimmed.slice(6);
                    if (dataStr === "[DONE]") break;

                    try {
                        const json = JSON.parse(dataStr);
                        const delta = json.choices?.[0]?.delta;
                        if (!delta) continue;

                        if (delta.reasoning_content) {
                            fullReasoning += delta.reasoning_content;
                            const snippet = fullReasoning.trim().slice(-60);
                            this.streamSnippet.innerText = `🧠 Designing: "${snippet}"`;
                        }

                        if (delta.content) {
                            fullContent += delta.content;
                            this.streamSnippet.innerText = `🧊 Forging voxels (${fullContent.length} chars)...`;

                            if (this.recipeJsonArea) {
                                this.recipeJsonArea.value = fullContent;
                            }
                        }
                    } catch { }
                }
            }

            this.streamSnippet.innerText = "Finalizing 3D voxel geometry...";

            // Find JSON in content or fallback reasoning
            const sourceText = fullContent.trim() || fullReasoning.trim();
            const recipe = this.extractRecipeJson(sourceText);

            if (recipe && recipe.commands && recipe.commands.length > 0) {
                this.engine.loadRecipe(recipe);
                if (this.recipeJsonArea) {
                    this.recipeJsonArea.value = JSON.stringify(recipe, null, 2);
                }
                this.streamSnippet.innerText = `✨ Created "${recipe.name}" (${recipe.commands.length} primitives)!`;
                setTimeout(() => {
                    this.streamOverlay.style.display = 'none';
                }, 1400);
            } else {
                throw new Error("Could not parse 3D recipe primitives from AI response.");
            }

        } catch (err) {
            console.error("AI Generation Error:", err);
            this.streamSnippet.innerText = `⚠️ Error: ${err.message}`;
            setTimeout(() => {
                this.streamOverlay.style.display = 'none';
            }, 3500);
            alert(`AI Generation Notice: ${err.message}\nMake sure local llama-server is running on port 8081.`);
        } finally {
            this.isGenerating = false;
            this.genBtn.disabled = false;
            this.genIcon.innerText = "⚡";
        }
    }

    extractRecipeJson(text) {
        if (!text) return null;

        // Try direct parse first
        try {
            return JSON.parse(text);
        } catch { }

        // Try markdown block
        const mdMatch = text.match(/```(?:json)?([\s\S]*?)```/);
        if (mdMatch) {
            try {
                return JSON.parse(mdMatch[1].trim());
            } catch { }
        }

        // Try bracket search
        const firstBrace = text.indexOf('{');
        const lastBrace = text.lastIndexOf('}');
        if (firstBrace !== -1 && lastBrace !== -1 && lastBrace > firstBrace) {
            const rawJson = text.substring(firstBrace, lastBrace + 1);
            try {
                return JSON.parse(rawJson);
            } catch { }
        }

        return null;
    }
}
