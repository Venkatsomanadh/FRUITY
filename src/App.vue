<template>
  <div id="app">
    <!-- Shared 3D Background -->
    <Background3D />

    <!-- Top Navigation Bar -->
    <NavBar />

    <!-- Page Content -->
    <router-view />
  </div>
</template>

<script setup>
import NavBar from './components/NavBar.vue'
import Background3D from './components/Background3D.vue'
</script>

<style>
#app {
  position: relative;
  z-index: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
}
#app :deep(router-view),
#app :deep(.router-view) {
  position: relative;
  z-index: 1;
}
</style>
z