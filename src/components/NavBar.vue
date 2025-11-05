<template>
  <header class="navbar">
    <div class="brand">
      <div class="logo">AI</div>
      <h1>FRUITY</h1>
    </div>

    <nav class="nav-links">
      <router-link to="/home" active-class="active">Home</router-link>
      <router-link to="/detect" active-class="active">Detect</router-link>
      <router-link to="/recipes" active-class="active">Recipes</router-link>
      <router-link to="/history" active-class="active">History</router-link>
    </nav>
  </header>
</template>

<script setup>
</script>
