<template>
  <div>
    <h2>Weekly Diet Plan</h2>
    <ul>
      <li v-for="(plan, day) in weekly" :key="day" class="card mt">
        <strong>{{ day }}:</strong> {{ plan }}
      </li>
    </ul>
  </div>
</template>

<script setup>
const weekly = {
  Monday: "Apple Smoothie",
  Tuesday: "Mango Salad",
  Wednesday: "Berry Bowl",
  Thursday: "Kiwi Juice",
  Friday: "Pineapple Mix",
  Saturday: "Papaya Shake",
  Sunday: "Hydration + Rest",
};
</script>

<style scoped>
ul { list-style: none; padding: 0; }
li strong { color: #00bcd4; }
</style>
