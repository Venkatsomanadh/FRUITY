<template>
  <div>
    <NavBar />
    <div class="container">
      <div class="card" style="max-width:760px;margin:0 auto">
        <h2>Diet Planner</h2>
        <p class="muted">Personalized weekly fruit suggestions.</p>
        <button class="btn btn-primary" @click="generate">Generate</button>
        <div v-if="plan" style="margin-top:12px">{{ plan }}</div>
      </div>
    </div>
  </div>
</template>
<script setup>
import NavBar from './NavBar.vue'
import { ref } from 'vue'
const plan = ref('')
function generate(){ plan.value = 'Morning: Apple; Evening: Berries' }
</script>
