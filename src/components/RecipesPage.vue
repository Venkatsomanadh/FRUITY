<template>
  <div class="page-wrapper">
    <Background3D />

    <section class="page-section">
      <!-- 🔹 Header -->
      <div class="top-row">
        <div class="header-text">
          <h1>🍓 Recipes</h1>
          <p class="muted">Tap a recipe card to view ingredients & steps.</p>
        </div>
        <button class="add-btn" @click="showAddModal = true">Add Sample</button>
      </div>

      <!-- 🔹 Recipe Grid -->
      <div class="recipe-grid">
        <div class="recipe-card" v-for="r in recipes" :key="r.name" @click="openRecipe(r)">
          <div class="emoji">{{ r.icon }}</div>
          <h2>{{ r.name }}</h2>
          <p>{{ r.desc }}</p>
        </div>
      </div>

      <!-- 🔹 Recipe View Modal -->
      <div v-if="selectedRecipe" class="modal-overlay" @click.self="selectedRecipe = null">
        <div class="modal">
          <h2>{{ selectedRecipe.name }}</h2>
          <p class="muted">Ingredients & Steps:</p>
          <ul>
            <li v-for="(step, i) in selectedRecipe.steps" :key="i">{{ step }}</li>
          </ul>
          <button class="close-btn" @click="selectedRecipe = null">Close</button>
        </div>
      </div>

      <!-- 🔹 Add Sample Modal -->
      <div v-if="showAddModal" class="modal-overlay" @click.self="showAddModal = false">
        <div class="modal">
          <h2>Add New Recipe</h2>
          <div class="form-group">
            <label>Recipe Name</label>
            <input v-model="newRecipe.name" type="text" placeholder="Enter recipe name" />
          </div>
          <div class="form-group">
            <label>Description</label>
            <input v-model="newRecipe.desc" type="text" placeholder="Short description" />
          </div>
          <div class="form-group">
            <label>Emoji/Icon</label>
            <input v-model="newRecipe.icon" type="text" placeholder="🍎" />
          </div>

          <div class="btn-row">
            <button class="save-btn" @click="addSampleRecipe">Save</button>
            <button class="close-btn" @click="showAddModal = false">Cancel</button>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref } from "vue";
import Background3D from "./Background3D.vue";

const recipes = ref([
  {
    name: "Apple Pie",
    desc: "Classic homemade apple pie with cinnamon",
    icon: "🍎",
    steps: [
      "Preheat oven to 375°F (190°C)",
      "Prepare pie crust for bottom and top",
      "Peel and slice 6 apples",
      "Mix apples with sugar, cinnamon, and flour",
      "Place filling in crust, cover with top crust",
      "Bake for 45-50 minutes until golden"
    ]
  },
  {
    name: "Banana Smoothie",
    desc: "Healthy banana smoothie with yogurt",
    icon: "🍌",
    steps: [
      "Peel 2 ripe bananas",
      "Add bananas to blender with 1 cup yogurt",
      "Add 1/2 cup milk and honey to taste",
      "Blend until smooth",
      "Serve immediately"
    ]
  },
  {
    name: "Orange Juice",
    desc: "Fresh squeezed orange juice",
    icon: "🍊",
    steps: [
      "Cut 4-6 oranges in half",
      "Squeeze juice using juicer or by hand",
      "Strain to remove pulp if desired",
      "Serve chilled or over ice"
    ]
  },
  {
    name: "Grape Salad",
    desc: "Fresh grape salad with nuts",
    icon: "🍇",
    steps: [
      "Wash and dry 2 cups grapes",
      "Mix with chopped walnuts and feta cheese",
      "Drizzle with honey and lemon juice",
      "Chill for 30 minutes before serving"
    ]
  },
  {
    name: "Kiwi Parfait",
    desc: "Layered kiwi yogurt parfait",
    icon: "🥝",
    steps: [
      "Peel and slice 4 kiwis",
      "Layer kiwi slices with Greek yogurt",
      "Add granola and honey between layers",
      "Top with fresh berries",
      "Serve immediately"
    ]
  },
  {
    name: "Mango Salsa",
    desc: "Fresh mango salsa with lime",
    icon: "🥭",
    steps: [
      "Dice 2 ripe mangoes",
      "Chop red onion, cilantro, and jalapeño",
      "Mix with lime juice and salt",
      "Let sit for 15 minutes to meld flavors",
      "Serve with tortilla chips"
    ]
  }
]);

const selectedRecipe = ref(null);
const showAddModal = ref(false);
const newRecipe = ref({ name: "", desc: "", icon: "🍎" });

const openRecipe = (recipe) => (selectedRecipe.value = recipe);

const addSampleRecipe = () => {
  if (newRecipe.value.name.trim() === "") return alert("Please enter a recipe name!");
  recipes.value.push({
    ...newRecipe.value,
    steps: ["New custom recipe steps can go here."],
  });
  showAddModal.value = false;
  newRecipe.value = { name: "", desc: "", icon: "🍎" };
};
</script>

<style scoped>
.page-wrapper {
  position: relative;
  min-height: 100vh;
  overflow: hidden;
}
.page-wrapper canvas {
  position: fixed;
  inset: 0;
  z-index: 0;
}

.page-section {
  position: relative;
  z-index: 2;
  text-align: center;
  padding: 120px 20px;
  color: #eafaff;
}

/* === Header === */
.top-row {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 20px;
  flex-wrap: wrap;
  margin-bottom: 50px;
}

.header-text h1 {
  font-size: 2rem;
  font-weight: 700;
  color: #00eaff;
  text-shadow: 0 0 12px rgba(0, 255, 255, 0.4);
}
.header-text p {
  color: #b0d8e5;
  font-size: 1rem;
  margin-top: 6px;
}

.add-btn {
  padding: 20px 22px;
  border-radius: 122px;
  border: 2px solid rgba(0, 255, 255, 0.4);
  background: rgba(0, 0, 0, 0.45);
  color: #eafaff;
  font-weight: 600;
  cursor: pointer;
  transition: 0.3s;
  box-shadow: 0 0 15px rgba(0, 255, 255, 0.25);
}
.add-btn:hover {
  background: linear-gradient(135deg, #00d1ff, #0077ff);
  box-shadow: 0 0 25px rgba(0, 255, 255, 0.5);
  transform: scale(1.05);
}

/* === Recipe Cards === */
.recipe-grid {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 28px;
  margin-top: 20px;
}

.recipe-card {
  width: 260px;
  background: rgba(0, 0, 0, 0.35);
  border: 2px solid rgba(0, 255, 255, 0.35);
  border-radius: 20px;
  padding:  20px 24px;
  text-align: center;
  transition: all 0.3s ease;
  box-shadow: 0 0 20px rgba(0, 255, 255, 0.1);
  cursor: pointer;
}
.recipe-card:hover {
  transform: translateY(-6px);
  border-color: rgba(0, 255, 255, 0.7);
  box-shadow: 0 0 35px rgba(0, 255, 255, 0.3);
}

.recipe-card .emoji {
  font-size: 2.6rem;
  margin-bottom: 10px;
}
.recipe-card h2 {
  font-size: 1.45rem;
  font-weight: 700;
  color: #00eaff;
  margin-bottom: 8px;
  text-shadow: 0 0 10px rgba(0, 255, 255, 0.3);
}
.recipe-card p {
  color: #bfeef4;
  font-size: 1rem;
}

/* === Modal Overlay === */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 10, 20, 0.8);
  backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10;
}

/* === Modal === */
.modal {
  background: rgba(0, 0, 0, 0.6);
  border: 2px solid rgba(0, 255, 255, 0.4);
  border-radius: 18px;
  padding: 28px 36px;
  width: 90%;
  max-width: 500px;
  color: #eafaff;
  box-shadow: 0 0 30px rgba(0, 255, 255, 0.25);
  text-align: left;
}
.modal h2 {
  color: #00eaff;
  font-weight: 700;
  margin-bottom: 12px;
}
.modal ul {
  margin-top: 8px;
  padding-left: 20px;
}
.modal li {
  margin-bottom: 8px;
  color: #bfeef4;
  font-size: 1rem;
}
.form-group {
  display: flex;
  flex-direction: column;
  margin-bottom: 16px;
}
.form-group label {
  font-size: 0.95rem;
  color: #9feff7;
  margin-bottom: 6px;
}
.form-group input {
  background: rgba(0, 0, 0, 0.5);
  border: 1.5px solid rgba(0, 255, 255, 0.3);
  border-radius: 8px;
  color: #eafaff;
  padding: 10px;
  outline: none;
}
.form-group input:focus {
  border-color: rgba(0, 255, 255, 0.6);
  box-shadow: 0 0 12px rgba(0, 255, 255, 0.3);
}

/* === Buttons === */
.btn-row {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}
.save-btn,
.close-btn {
  padding: 8px 18px;
  border-radius: 10px;
  font-weight: 600;
  cursor: pointer;
  transition: 0.3s;
}
.save-btn {
  border: 1.5px solid rgba(0, 255, 255, 0.6);
  background: linear-gradient(135deg, #00d1ff, #0077ff);
  color: #fff;
}
.save-btn:hover {
  box-shadow: 0 0 20px rgba(0, 255, 255, 0.6);
}
.close-btn {
  border: 1.5px solid rgba(255, 255, 255, 0.3);
  background: rgba(0, 0, 0, 0.4);
  color: #eafaff;
}
.close-btn:hover {
  box-shadow: 0 0 15px rgba(0, 255, 255, 0.5);
  transform: scale(1.05);
}
</style>
