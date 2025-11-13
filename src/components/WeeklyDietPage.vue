<template>
  <div class="page-wrapper">
    <Background3D />
    <section class="page-section">
      <h1>📅 Weekly Plan</h1>
      <p class="muted">Plan your fruit intake for the week to stay balanced and healthy.</p>

      <table class="weekly-table">
        <tr><th>Day</th><th>Fruit</th><th>Target Calories</th></tr>
        <tr v-for="d in plan" :key="d.day">
          <td>{{ d.day }}</td>
          <td>{{ d.fruit }}</td>
          <td>{{ d.calories }}</td>
        </tr>
      </table>
    </section>
  </div>
</template>

<script setup>
import Background3D from "./Background3D.vue";

const plan = [
  { day: "Monday", fruit: "Apple", calories: "52 kcal" },
  { day: "Tuesday", fruit: "Banana", calories: "96 kcal" },
  { day: "Wednesday", fruit: "Orange", calories: "47 kcal" },
  { day: "Thursday", fruit: "Mango", calories: "60 kcal" },
  { day: "Friday", fruit: "Papaya", calories: "43 kcal" },
  { day: "Saturday", fruit: "Guava", calories: "68 kcal" },
  { day: "Sunday", fruit: "Kiwi", calories: "41 kcal" },
];
</script>

<style scoped>
.page-wrapper {
  position: relative;
  min-height: 100vh;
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
.weekly-table {
  width: 80%;
  margin: 40px auto;
  border-collapse: collapse;
  border: 1px solid rgba(0, 255, 255, 0.3);
  box-shadow: 0 0 15px rgba(0, 255, 255, 0.15);
}
th,
td {
  border: 1px solid rgba(0, 255, 255, 0.2);
  padding: 12px;
}
th {
  background: rgba(0, 0, 0, 0.4);
  color: #00eaff;
}
</style>
