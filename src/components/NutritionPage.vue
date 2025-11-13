<template>
  <div class="page-wrapper">
    <Background3D />

    <section class="page-section">
      <h1>🍎 Nutrition Insights</h1>
      <p class="muted">Quickly check calories, vitamins, and nutrient values.</p>

      <div v-if="isLoading" class="loading">Loading nutrition data...</div>
      <div v-else-if="errorMessage" class="error">{{ errorMessage }}</div>
      <div v-else-if="nutritionData.length === 0" class="muted">No nutrition data available.</div>
      <div v-else class="nutrition-grid">
        <div class="nutrition-card" v-for="n in nutritionData" :key="n.name">
          <h2>{{ n.name }}</h2>
          <ul>
            <li v-for="(value, key) in n.values" :key="key">{{ key }}: {{ value }}</li>
          </ul>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import Background3D from "./Background3D.vue";
import apiService from "../services/api.js";

const nutritionData = ref([]);
const isLoading = ref(true);
const errorMessage = ref(null);

onMounted(async () => {
  try {
    isLoading.value = true;
    const data = await apiService.getAllNutrition();
    
    // Transform API data to match component structure
    nutritionData.value = Object.keys(data).map(fruit => ({
      name: fruit.charAt(0).toUpperCase() + fruit.slice(1),
      values: data[fruit]
    }));
  } catch (err) {
    console.error("Error fetching nutrition data:", err);
    errorMessage.value = "Failed to load nutrition data. Please try again later.";
    nutritionData.value = [];
  } finally {
    isLoading.value = false;
  }
});
</script>

<style scoped>
.page-wrapper { position: relative; min-height: 100vh; }
.page-wrapper canvas { position: fixed; inset: 0; z-index: 0; }
.page-section { position: relative; z-index: 2; text-align: center; padding: 120px 20px; color: #eafaff; }
.nutrition-grid { display: flex; flex-wrap: wrap; justify-content: center; gap: 24px; margin-top: 40px; }
.nutrition-card { background: rgba(0,0,0,0.35); border:2px solid rgba(0,255,255,0.25); border-radius:14px; padding:22px; width:260px; transition:0.3s; }
.nutrition-card:hover { transform:scale(1.05); border-color:rgba(0,255,255,0.6); box-shadow:0 0 20px rgba(0,255,255,0.2); }
.nutrition-card h2 { color:#00eaff; margin-bottom:10px; }
.nutrition-card ul { list-style:disc; padding-left:20px; text-align:left; }
</style>
