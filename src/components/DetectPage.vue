<template>
  <div class="detect-wrapper">
    <Background3D />

    <section class="detect-section">
      <h1>Fruit Detection</h1>
      <p class="subtitle">Upload image — nutrition appears below automatically after analysis.</p>

      <!-- Upload -->
      <div
        class="upload-container"
        @dragover.prevent="onDragOver"
        @dragleave.prevent="onDragLeave"
        @drop.prevent="onDrop"
      >
        <input
          ref="fileInput"
          type="file"
          accept="image/*"
          class="upload-input-hidden"
          @change="onFileChange"
        />

        <div
          class="upload-area"
          :class="{ 'drag-over': isDragOver, 'has-file': !!selectedFile }"
          role="button"
          tabindex="0"
          @click="triggerFileSelect"
          @keydown.enter.prevent="triggerFileSelect"
          @keydown.space.prevent="triggerFileSelect"
        >
          <div v-if="!imageUrl" class="upload-placeholder">
            <div class="upload-icon">⇪</div>
            <p class="upload-title">Drag & drop an image</p>
            <p class="upload-subtitle">or click to browse files</p>
            <p class="upload-hint">JPG, PNG, GIF, or WEBP — up to 10MB</p>
          </div>

          <div v-else class="upload-preview">
            <img :src="imageUrl" alt="Selected image preview" class="preview-image" />
            <div class="upload-details">
              <p class="file-name">{{ selectedFileName }}</p>
              <p v-if="selectedFileSize" class="file-size">{{ selectedFileSize }}</p>
            </div>
            <button type="button" class="mini-btn" @click.stop="clearImage">Remove</button>
          </div>
        </div>
      </div>

      <!-- Error Message -->
      <div v-if="errorMessage" class="error-message">
        {{ errorMessage }}
      </div>

      <!-- Buttons -->
      <div class="button-row">
        <button class="main-btn" @click="analyzeImage" :disabled="!selectedFile || isLoading">
          {{ isLoading ? "Analyzing..." : "Analyze Image" }}
        </button>
        <button class="main-btn secondary" @click="clearImage">Clear</button>
      </div>

      <!-- Results -->
      <div v-if="result" class="result-card">
        <div class="result-header">
          <div>
            <img v-if="imageUrl" :src="imageUrl" alt="Uploaded fruit" class="uploaded-image" />
            <h2>Fruit: {{ result.fruit }}</h2>
            <p>Freshness: <span class="highlight">{{ result.freshness }}</span></p>
          </div>
          <div class="confidence">
            <p>Confidence</p>
            <h2>{{ result.confidence.toFixed(1) }}%</h2>
          </div>
        </div>

        <div class="result-content">
          <div class="info-box">
            <h3>Nutrition</h3>
            <ul>
              <li v-for="(val, key) in result.nutrition" :key="key">
                {{ key }}: {{ val }}
              </li>
            </ul>
          </div>

          <div class="info-box">
            <h3>AI Companion</h3>
            <p v-if="!isAiAvailable" class="ai-warning">
              Gemini API key not configured. Please set GEMINI_API_KEY to generate recipes.
            </p>
            <div class="ai-companion-body">
              <p class="ai-companion-copy">
                Get three curated recipes tailored to this detection. Generation takes a moment.
              </p>
              <button
                class="main-btn"
                :class="{ 'loading': isRecipeLoading }"
                @click="fetchAiRecipes"
                :disabled="!result || isRecipeLoading"
              >
                <template v-if="!result">
                  Analyze Image First
                </template>
                <template v-else>
                  {{ isRecipeLoading ? "Generating Recipes..." : hasRecipeResults ? "Refresh Recipes" : "Generate Recipes" }}
                </template>
              </button>
              <p v-if="aiError" class="ai-error">{{ aiError }}</p>
              <p v-if="hasRecipeResults && !isRecipeLoading" class="ai-success">
                Recipes updated below. Re-run if you need fresh ideas.
              </p>
            </div>
            <button class="main-btn secondary" @click="$router.push('/recipes')">Browse Recipe Library</button>
          </div>
        </div>
      </div>

      <!-- Recipe Suggestion -->
      <div v-if="recipeSuggestion || aiError" class="recipe-card">
        <div class="recipe-card-header">
          <h3>AI Recipe Ideas</h3>
          <span class="recipe-pill">{{ result?.fruit }}</span>
        </div>

        <p v-if="recipeSuggestion?.safety_advice" class="safety-advice">
          {{ recipeSuggestion.safety_advice }}
        </p>
        <p v-if="recipeSuggestion?.confidence_note" class="confidence-note">
          {{ recipeSuggestion.confidence_note }}
        </p>

        <div v-if="hasRecipeResults" class="recipe-list">
          <article
            v-for="(recipe, index) in recipeSuggestion.recipes"
            :key="`${recipe.title}-${index}`"
            class="recipe-item"
          >
            <header class="recipe-item-header">
              <span class="recipe-count">Recipe {{ index + 1 }}</span>
              <h4>{{ recipe.title }}</h4>
              <p v-if="recipe.suitability" class="recipe-suitability">{{ recipe.suitability }}</p>
            </header>

            <p v-if="recipe.description" class="recipe-description">{{ recipe.description }}</p>

            <div v-if="recipe.ingredients?.length" class="recipe-section">
              <h5>Ingredients</h5>
              <ul>
                <li v-for="(ingredient, idx) in recipe.ingredients" :key="`ing-${index}-${idx}`">
                  {{ ingredient }}
                </li>
              </ul>
            </div>

            <div v-if="recipe.steps?.length" class="recipe-section">
              <h5>Steps</h5>
              <ol>
                <li v-for="(step, idx) in recipe.steps" :key="`step-${index}-${idx}`">
                  {{ step }}
                </li>
              </ol>
            </div>
          </article>
        </div>

        <!-- Fallback: show raw text if structured recipes are unavailable -->
        <details v-else-if="recipeSuggestion?.raw_text" class="ai-raw-fallback" open>
          <summary>AI Response (expand/collapse)</summary>
          <pre class="ai-raw-pre">{{ recipeSuggestion.raw_text }}</pre>
        </details>

        <p v-if="aiError" class="ai-error">{{ aiError }}</p>
      </div>
    </section>
  </div>
</template>

<script setup>
import { computed, ref } from "vue";
import Background3D from "./Background3D.vue";
import apiService from "../services/api.js";
import { STORAGE_KEYS, ERROR_MESSAGES, UPLOAD_CONFIG } from "../config/constants.js";

const isDragOver = ref(false);
const result = ref(null);
const selectedFile = ref(null);
const fileInput = ref(null);
const isLoading = ref(false);
const errorMessage = ref(null);
const aiError = ref(null);
const imageUrl = ref(null);
const recipeSuggestion = ref(null);
const isRecipeLoading = ref(false);

const selectedFileName = computed(() => selectedFile.value?.name || "");
const selectedFileSize = computed(() => {
  if (!selectedFile.value) return "";
  const size = selectedFile.value.size;
  if (size < 1024) return `${size} B`;
  if (size < 1024 * 1024) return `${(size / 1024).toFixed(1)} KB`;
  return `${(size / (1024 * 1024)).toFixed(2)} MB`;
});
const isAiAvailable = computed(() => !!result.value?.ai_available);
const hasRecipeResults = computed(() => {
  const recipes = recipeSuggestion.value?.recipes;
  return Array.isArray(recipes) && recipes.length > 0;
});

// Attempt to extract a JSON object from a raw text response
function extractJsonPayload(raw) {
  if (!raw || typeof raw !== "string") return null;
  let text = raw.trim();
  if (text.startsWith("```json")) text = text.slice(7);
  else if (text.startsWith("```")) text = text.slice(3);
  if (text.endsWith("```")) text = text.slice(0, -3);
  text = text.trim();
  try {
    return JSON.parse(text);
  } catch (e) {
    // Try to find the first {...} block
    const start = text.indexOf("{");
    const end = text.lastIndexOf("}");
    if (start !== -1 && end !== -1 && end > start) {
      try {
        return JSON.parse(text.slice(start, end + 1));
      } catch {
        return null;
      }
    }
    return null;
  }
}

function normalizeParsedSuggestion(parsed) {
  if (!parsed || typeof parsed !== "object") return null;
  const out = {
    safety_advice: parsed.safety_advice || "",
    confidence_note: parsed.confidence_note || "",
    recipes: Array.isArray(parsed.recipes) ? parsed.recipes.slice(0, 3) : [],
  };
  // Normalize each recipe object
  out.recipes = out.recipes
    .filter((r) => r && typeof r === "object")
    .map((r) => ({
      title: String(r.title || "").trim(),
      suitability: r.suitability ? String(r.suitability).trim() : "",
      description: r.description ? String(r.description).trim() : "",
      ingredients: Array.isArray(r.ingredients)
        ? r.ingredients.map((i) => String(i)).slice(0, 12)
        : [],
      steps: Array.isArray(r.steps)
        ? r.steps.map((s) => String(s)).slice(0, 10)
        : [],
    }));
  return out;
}

const resetFileState = () => {
  selectedFile.value = null;
  if (imageUrl.value) {
    URL.revokeObjectURL(imageUrl.value);
    imageUrl.value = null;
  }
};

const handleFile = (file) => {
  if (!file) return;

  if (!UPLOAD_CONFIG.ALLOWED_TYPES.includes(file.type)) {
    errorMessage.value = ERROR_MESSAGES.INVALID_FILE_TYPE;
    resetFileState();
    return;
  }

  if (file.size > UPLOAD_CONFIG.MAX_FILE_SIZE) {
    errorMessage.value = ERROR_MESSAGES.FILE_TOO_LARGE;
    resetFileState();
    return;
  }

  if (imageUrl.value) {
    URL.revokeObjectURL(imageUrl.value);
  }

    selectedFile.value = file;
    imageUrl.value = URL.createObjectURL(file);
    result.value = null;
  recipeSuggestion.value = null;
  aiError.value = null;
  isRecipeLoading.value = false;
    errorMessage.value = null;
};

const onFileChange = (event) => {
  const file = event.target.files?.[0];
  handleFile(file);
};

const onDragOver = () => {
  isDragOver.value = true;
};

const onDragLeave = () => {
  isDragOver.value = false;
};

const onDrop = (event) => {
  const file = event.dataTransfer?.files?.[0];
  isDragOver.value = false;
  handleFile(file);
};

const triggerFileSelect = () => {
  fileInput.value?.click();
};

const analyzeImage = async () => {
  if (!selectedFile.value) {
    errorMessage.value = ERROR_MESSAGES.NO_FILE_SELECTED;
    return;
  }

  isLoading.value = true;
  errorMessage.value = null;
  aiError.value = null;
  isRecipeLoading.value = false;

  try {
    const analysisResult = await apiService.analyzeImage(selectedFile.value);
    
    // Check if the image was identified as not a fruit
    if (analysisResult.is_unknown || analysisResult.error === 'Not a fruit') {
      errorMessage.value = analysisResult.message || 
        `⚠️ This image doesn't appear to be a fruit. Please upload an image of a fruit.`;
      result.value = null;
      recipeSuggestion.value = null;
      return;
    }
    
    result.value = analysisResult;
    recipeSuggestion.value = null;
    
    // Save to history
    const history = JSON.parse(localStorage.getItem(STORAGE_KEYS.DETECTION_HISTORY) || "[]");
    history.unshift({
      date: new Date().toLocaleString(),
      fruit: result.value.fruit,
      freshness: result.value.freshness,
      confidence: result.value.confidence,
    });
    localStorage.setItem(
      STORAGE_KEYS.DETECTION_HISTORY,
      JSON.stringify(history.slice(0, STORAGE_KEYS.MAX_HISTORY_ITEMS))
    );
  } catch (err) {
    console.error("Error analyzing image:", err);
    
    // Handle the "Not a fruit" error specifically
    if (err.response?.status === 400 && err.response?.data?.is_unknown) {
      errorMessage.value = err.response.data.message || 
        `⚠️ This image doesn't appear to be a fruit. Please upload an image of a fruit.`;
      result.value = null;
      recipeSuggestion.value = null;
    } else {
      errorMessage.value = err.response?.data?.error 
        ? `⚠️ ${err.response.data.error}`
        : ERROR_MESSAGES.ANALYSIS_ERROR;
    }
  } finally {
    isLoading.value = false;
  }
};

const clearImage = () => {
  result.value = null;
  errorMessage.value = null;
  recipeSuggestion.value = null;
  aiError.value = null;
  isRecipeLoading.value = false;
  resetFileState();
  isDragOver.value = false;
  if (fileInput.value) fileInput.value.value = "";
};

const fetchAiRecipes = async () => {
  if (!result.value) {
    aiError.value = "⚠️ Analyze an image first to unlock recipes.";
    return;
  }
  isRecipeLoading.value = true;
  aiError.value = null;
  recipeSuggestion.value = null;
  try {
    let suggestion;
    if (selectedFile.value) {
      suggestion = await apiService.getRecipeSuggestionWithImage(
        result.value.fruit,
        result.value.freshness,
        result.value.confidence,
        selectedFile.value
      );
    } else {
      suggestion = await apiService.getRecipeSuggestion(
        result.value.fruit,
        result.value.freshness,
        result.value.confidence
      );
    }
    recipeSuggestion.value = suggestion.ai_recipes || suggestion;
    // Try to parse any JSON-looking text into structured recipes for professional rendering
    let parsed = null;
    if (recipeSuggestion.value?.raw_text) {
      parsed = extractJsonPayload(recipeSuggestion.value.raw_text);
    } else if (typeof recipeSuggestion.value === "string") {
      parsed = extractJsonPayload(recipeSuggestion.value);
    }
    if (parsed) {
      const normalized = normalizeParsedSuggestion(parsed);
      if (normalized && normalized.recipes.length > 0) {
        recipeSuggestion.value = normalized;
        aiError.value = null;
      } else {
        aiError.value = null; // show raw fallback without error
      }
    } else {
      aiError.value = suggestion.ai_recipes_error || null;
    }
  } catch (err) {
    console.error("Error getting recipe suggestion:", err);
    aiError.value = err.response?.data?.error
      ? `⚠️ ${err.response.data.error}`
      : "Failed to get recipe suggestion";
  } finally {
    isRecipeLoading.value = false;
  }
};
</script>

<style scoped>
.detect-wrapper {
  position: relative;
  min-height: 100vh;
  overflow-y: auto;
}

.detect-section {
  position: relative;
  z-index: 2;
  max-width: 700px;
  margin: 120px auto;
  padding: 60px 40px;
  background: rgba(0, 0, 0, 0.35);
  border: 2px solid rgba(0, 255, 255, 0.25);
  border-radius: 24px;
  text-align: center;
  color: #eafaff;
  backdrop-filter: blur(10px);
  box-shadow: 0 0 40px rgba(0, 255, 255, 0.1);
}

h1 {
  font-size: 2.2rem;
  color: #eafaff;
  text-shadow: 0 0 10px rgba(0, 255, 255, 0.4);
}
.subtitle {
  font-size: 1.1rem;
  color: #b0d8e5;
  margin-bottom: 30px;
}

/* Upload */
.upload-container {
  max-width: 420px;
  margin: 0 auto 32px;
}
.upload-input-hidden {
  display: none;
}
.upload-area {
  position: relative;
  padding: 36px 28px;
  border: 2px dashed rgba(0, 255, 255, 0.35);
  border-radius: 16px;
  background: rgba(0, 10, 20, 0.55);
  color: #eafaff;
  cursor: pointer;
  text-align: center;
  transition: border-color 0.3s ease, background 0.3s ease, box-shadow 0.3s ease, transform 0.3s ease;
}
.upload-area:hover,
.upload-area:focus-visible {
  border-color: rgba(0, 255, 255, 0.6);
  background: rgba(0, 20, 40, 0.65);
  box-shadow: 0 0 18px rgba(0, 255, 255, 0.35);
  transform: translateY(-2px);
}
.upload-area.drag-over {
  border-color: rgba(0, 255, 255, 0.85);
  background: rgba(0, 40, 60, 0.75);
  box-shadow: 0 0 24px rgba(0, 255, 255, 0.5);
}
.upload-area.has-file {
  border-style: solid;
  border-color: rgba(0, 255, 255, 0.6);
}
.upload-icon {
  font-size: 2.6rem;
  margin-bottom: 12px;
}
.upload-title {
  font-size: 1.2rem;
  font-weight: 600;
  margin-bottom: 6px;
}
.upload-subtitle {
  font-size: 1rem;
  color: #b0d8e5;
  margin-bottom: 12px;
}
.upload-hint {
  font-size: 0.9rem;
  color: #7db1c5;
}
.upload-preview {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}
.preview-image {
  width: 120px;
  height: 120px;
  object-fit: cover;
  border-radius: 12px;
  border: 2px solid rgba(0, 255, 255, 0.3);
  box-shadow: 0 0 20px rgba(0, 255, 255, 0.25);
}
.upload-details {
  text-align: center;
}
.file-name {
  font-size: 1.05rem;
  font-weight: 600;
  margin-bottom: 4px;
}
.file-size {
  font-size: 0.95rem;
  color: #7db1c5;
}
.mini-btn {
  padding: 6px 16px;
  border-radius: 8px;
  border: 1.5px solid rgba(255, 255, 255, 0.3);
  background: rgba(0, 0, 0, 0.5);
  color: #eafaff;
  font-size: 0.95rem;
  font-weight: 600;
  cursor: pointer;
  transition: 0.3s ease;
}
.mini-btn:hover {
  background: linear-gradient(135deg, #00d1ff, #0077ff);
  border-color: transparent;
  box-shadow: 0 0 18px rgba(0, 255, 255, 0.45);
}

/* Buttons */
.button-row {
  display: flex;
  justify-content: center;
  gap: 22px;
  margin-bottom: 36px;
}
.main-btn {
  padding: 12px 26px;
  border-radius: 10px;
  border: 2px solid rgba(0, 255, 255, 0.45);
  background: rgba(0, 0, 0, 0.45);
  color: #eafaff;
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
  transition: 0.3s;
  box-shadow: 0 0 12px rgba(0, 255, 255, 0.3);
}
.main-btn:hover {
  background: linear-gradient(135deg, #00d1ff, #0077ff);
  box-shadow: 0 0 25px rgba(0, 255, 255, 0.6);
  transform: scale(1.05);
}
.main-btn.secondary {
  border-color: rgba(255, 255, 255, 0.3);
}
.main-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

/* Result */
.result-card {
  margin-top: 40px;
  padding: 40px 30px;
  background: rgba(0, 0, 0, 0.35);
  border-radius: 20px;
  border: 1.5px solid rgba(0, 255, 255, 0.2);
  box-shadow: 0 0 25px rgba(0, 255, 255, 0.1);
}
.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 25px;
}
.result-header h2 {
  font-size: 1.6rem;
  color: #eafaff;
}
.uploaded-image {
  width: 100px;
  height: 100px;
  object-fit: cover;
  border-radius: 8px;
  margin-bottom: 10px;
  border: 2px solid rgba(0, 255, 255, 0.3);
}
.result-header p {
  color: #bfeef4;
  font-size: 1.05rem;
}
.confidence h2 {
  color: #00eaff;
  font-size: 1.6rem;
}
.highlight {
  color: #00eaff;
  font-weight: 700;
}
.result-content {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 28px;
}
.info-box {
  flex: 1 1 240px;
  padding: 20px;
  border: 1.5px solid rgba(0, 255, 255, 0.25);
  border-radius: 14px;
  background: rgba(0, 0, 0, 0.2);
  text-align: center;
  box-shadow: 0 0 15px rgba(0, 255, 255, 0.08);
}
.info-box h3 {
  color: #00eaff;
  font-size: 1.25rem;
  margin-bottom: 10px;
}
.info-box ul {
  list-style: disc;
  text-align: left;
  margin-left: 25%;
}
.info-box li {
  color: #eafaff;
  font-size: 1.05rem;
  margin-bottom: 4px;
}
.ai-companion-body {
  display: flex;
  flex-direction: column;
  gap: 12px;
  align-items: center;
  text-align: center;
}
.ai-companion-copy {
  color: #d0f6ff;
  font-size: 0.95rem;
}
.ai-warning {
  color: #f0d676;
  font-size: 0.95rem;
}
.ai-success {
  color: #7de3ff;
  font-size: 0.95rem;
}
.ai-error {
  color: #ffaaaa;
  font-weight: 500;
}
.main-btn.loading {
  position: relative;
  pointer-events: none;
}
.main-btn.loading::after {
  content: "";
  position: absolute;
  top: 50%;
  left: 50%;
  width: 18px;
  height: 18px;
  margin: -9px 0 0 -9px;
  border-radius: 50%;
  border: 2px solid rgba(255, 255, 255, 0.4);
  border-top-color: rgba(255, 255, 255, 0.9);
  animation: spin 0.9s linear infinite;
}
@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

/* Recipe Suggestion */
.recipe-card {
  margin-top: 40px;
  padding: 30px;
  background: rgba(0, 0, 0, 0.35);
  border-radius: 20px;
  border: 1.5px solid rgba(0, 255, 255, 0.2);
  box-shadow: 0 0 25px rgba(0, 255, 255, 0.1);
  text-align: left;
}
.recipe-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}
.recipe-pill {
  padding: 6px 12px;
  border-radius: 12px;
  border: 1px solid rgba(0, 255, 255, 0.4);
  background: rgba(0, 255, 255, 0.08);
  color: #00eaff;
  font-size: 0.9rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}
.recipe-card h3 {
  color: #00eaff;
  font-size: 1.4rem;
  margin-bottom: 15px;
}
.recipe-card p {
  color: #eafaff;
  font-size: 1.05rem;
  margin-bottom: 10px;
  line-height: 1.5;
}
.confidence-note {
  color: #7db1c5;
  font-style: italic;
}
.recipe-list {
  display: grid;
  gap: 24px;
  margin-top: 20px;
}
.recipe-item {
  padding: 20px;
  border-radius: 16px;
  border: 1.5px solid rgba(0, 255, 255, 0.2);
  background: rgba(0, 0, 0, 0.3);
  box-shadow: inset 0 0 20px rgba(0, 255, 255, 0.05);
}
.recipe-item-header {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin-bottom: 12px;
}
.recipe-count {
  align-self: flex-start;
  padding: 4px 10px;
  background: rgba(0, 255, 255, 0.12);
  border-radius: 999px;
  color: #00d1ff;
  font-size: 0.85rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}
.recipe-item h4 {
  font-size: 1.2rem;
  color: #eafaff;
  margin: 0;
}
.recipe-suitability {
  color: #7de3ff;
  font-size: 0.95rem;
}
.recipe-description {
  margin: 12px 0;
  color: #d4f4ff;
}
.recipe-section {
  margin-top: 16px;
}
.recipe-section h5 {
  color: #00eaff;
  font-size: 1rem;
  margin-bottom: 8px;
}
.recipe-section ul,
.recipe-section ol {
  margin: 0;
  padding-left: 20px;
}
.recipe-section li {
  color: #eafaff;
  font-size: 0.98rem;
  margin-bottom: 6px;
  line-height: 1.4;
}
.recipe-section ol {
  list-style: decimal;
}

/* Error Message */
.error-message {
  margin: 20px auto;
  padding: 12px 20px;
  background: rgba(255, 0, 0, 0.2);
  border: 1.5px solid rgba(255, 0, 0, 0.5);
  border-radius: 8px;
  color: #ffaaaa;
  font-size: 1rem;
  text-align: center;
  max-width: 500px;
}

/* Raw AI fallback */
.ai-raw-fallback {
  margin-top: 16px;
  border: 1.5px solid rgba(0, 255, 255, 0.2);
  border-radius: 12px;
  background: rgba(0, 0, 0, 0.25);
  padding: 10px 12px;
}
.ai-raw-fallback > summary {
  cursor: pointer;
  color: #00eaff;
  font-weight: 600;
  margin-bottom: 8px;
  outline: none;
}
.ai-raw-pre {
  white-space: pre-wrap;
  word-break: break-word;
  overflow-x: auto;
  max-height: 420px;
  color: #eafaff;
  margin: 0;
}
</style>
