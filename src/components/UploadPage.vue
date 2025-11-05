<template>
  <div>
    <NavBar />
    <div class="container">
      <div class="card" style="max-width:760px;margin:0 auto">
        <h2>Upload</h2>
        <input type="file" @change="onFile" accept="image/*" />
        <div v-if="fileName" class="muted" style="margin-top:10px">Selected: {{ fileName }}</div>
      </div>
    </div>
  </div>
</template>
<script setup>
import NavBar from './NavBar.vue'
import { ref } from 'vue'
const fileName = ref('')
function onFile(e){ const f = e.target.files[0]; if(f) fileName.value = f.name }
</script>
