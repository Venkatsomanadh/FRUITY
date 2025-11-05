<template>
  <section>
    <div class="card" style="max-width:900px;margin:0 auto;">
      <div class="h2">Detection History</div>
      <div class="muted" style="margin-bottom:10px">Recent fruit scans (local)</div>

      <table class="table">
        <thead>
          <tr><th>Date</th><th>Fruit</th><th>Freshness</th><th>Confidence</th></tr>
        </thead>
        <tbody>
          <tr v-for="h in history" :key="h.date">
            <td>{{ h.date }}</td>
            <td>{{ h.fruit }}</td>
            <td>{{ h.freshness }}</td>
            <td>{{ (h.confidence*100).toFixed(1) }}%</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>

<script setup>
import { ref, onMounted } from 'vue'
const history = ref([])

onMounted(()=>{
  const h = JSON.parse(localStorage.getItem('fruity_history') || '[]')
  history.value = h.length ? h : [
    { date:'2025-11-01 10:00', fruit:'Apple', freshness:'Fresh', confidence:0.95 }
  ]
})
</script>
