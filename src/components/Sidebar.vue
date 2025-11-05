<template>
  <aside class="sidebar">
    <div class="logo">🍏</div>
    <nav>
      <router-link v-for="item in items" :key="item.to" :to="item.to" class="nav-link" active-class="active">
        <svg v-html="item.icon" class="icon"></svg>
      </router-link>
    </nav>
  </aside>
</template>

<script setup>
const items = [
  { to: "/home", icon: `<path d='M3 12l9-9 9 9v9a3 3 0 0 1-3 3h-12a3 3 0 0 1-3-3z' />` },
  { to: "/detect", icon: `<circle cx='12' cy='12' r='3'/><path d='M19.4 15a9 9 0 1 1 0-6'/>` },
  { to: "/nutrition", icon: `<path d='M12 2v20M2 12h20' />` },
  { to: "/recipes", icon: `<path d='M4 4h16v16H4z' />` },
  { to: "/weekly", icon: `<path d='M3 8h18M3 16h18M8 3v18M16 3v18' />` },
  { to: "/history", icon: `<path d='M3 3v5h5M3 13a9 9 0 1 0 9-9' />` },
];
</script>

<style scoped>
.sidebar {
  width: 70px;
  background: #0d0d0d;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-top: 20px;
  border-right: 1px solid #1f1f1f;
}
.logo {
  font-size: 1.8rem;
  color: #00bcd4;
  margin-bottom: 30px;
}
.nav-link {
  display: block;
  margin: 20px 0;
  transition: all 0.3s;
  position: relative;
}
.icon {
  width: 28px;
  height: 28px;
  stroke: #6f6f6f;
  fill: none;
  stroke-width: 2;
  stroke-linecap: round;
  stroke-linejoin: round;
  transition: stroke 0.3s, transform 0.3s;
}
.nav-link:hover .icon {
  stroke: #00bcd4;
  transform: scale(1.15);
}
.active .icon {
  stroke: #00bcd4;
}
</style>
