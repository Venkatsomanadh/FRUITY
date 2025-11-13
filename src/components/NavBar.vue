<template>
  <header class="navbar">
    <div class="brand" @click="$router.push('/home')">
      <div class="logo-icon">
        <span class="fruit-emoji">🍎</span>
        <div class="logo-glow"></div>
      </div>
      <div class="logo-text">
        <span class="logo-main">FRUITY</span>
        <span class="logo-sub"></span>
      </div>
    </div>

    <nav class="nav-links">
      <router-link to="/recipes" active-class="active">Recipes</router-link>
      <router-link to="/history" active-class="active">History</router-link>
      <button class="logout-btn" @click="handleLogout">Logout</button>
    </nav>
  </header>
</template>

<script setup>
import { useRouter } from 'vue-router'
import apiService from '../services/api.js'
import { clearAuth } from '../utils/auth.js'

const router = useRouter()

async function handleLogout() {
  try {
    await apiService.logout()
  } catch (error) {
    console.error('Logout error:', error)
  } finally {
    clearAuth()
    router.push('/')
  }
}
</script>

<style scoped>
.brand {
  cursor: pointer;
  transition: transform 0.3s ease;
}

.brand:hover {
  transform: translateY(-2px);
}

.logo-icon {
  position: relative;
  width: 42px;
  height: 42px;
  border-radius: 12px;
  background: linear-gradient(135deg, rgba(0, 188, 212, 0.15) 0%, rgba(0, 255, 255, 0.1) 100%);
  border: 1.5px solid rgba(0, 255, 255, 0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 
    0 0 20px rgba(0, 255, 255, 0.2),
    inset 0 0 20px rgba(0, 255, 255, 0.05);
  transition: all 0.3s ease;
  overflow: hidden;
}

.brand:hover .logo-icon {
  border-color: rgba(0, 255, 255, 0.6);
  box-shadow: 
    0 0 30px rgba(0, 255, 255, 0.4),
    inset 0 0 30px rgba(0, 255, 255, 0.1);
  transform: rotate(5deg) scale(1.05);
}

.fruit-emoji {
  font-size: 24px;
  display: block;
  position: relative;
  z-index: 2;
  filter: drop-shadow(0 0 4px rgba(0, 255, 255, 0.5));
  animation: float 3s ease-in-out infinite;
}

@keyframes float {
  0%, 100% {
    transform: translateY(0px);
  }
  50% {
    transform: translateY(-4px);
  }
}

.logo-glow {
  position: absolute;
  top: 50%;
  left: 50%;
  width: 100%;
  height: 100%;
  background: radial-gradient(circle, rgba(0, 255, 255, 0.3) 0%, transparent 70%);
  transform: translate(-50%, -50%);
  animation: pulse 2s ease-in-out infinite;
  z-index: 1;
}

@keyframes pulse {
  0%, 100% {
    opacity: 0.5;
    transform: translate(-50%, -50%) scale(1);
  }
  50% {
    opacity: 0.8;
    transform: translate(-50%, -50%) scale(1.1);
  }
}

.logo-text {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  line-height: 1;
  margin-left: 4px;
}

.logo-main {
  font-size: 18px;
  font-weight: 800;
  background: linear-gradient(135deg, #00eaff 0%, #00bcd4 50%, #00a8cc 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  letter-spacing: 1px;
  text-shadow: 0 0 20px rgba(0, 255, 255, 0.3);
  position: relative;
}

.logo-main::after {
  content: '';
  position: absolute;
  bottom: -2px;
  left: 0;
  width: 100%;
  height: 2px;
  background: linear-gradient(90deg, transparent, #00eaff, transparent);
  opacity: 0.6;
}

.logo-sub {
  font-size: 10px;
  font-weight: 600;
  color: rgba(0, 255, 255, 0.7);
  letter-spacing: 2px;
  margin-top: -2px;
  text-transform: uppercase;
}

.brand:hover .logo-main {
  background: linear-gradient(135deg, #00ffff 0%, #00eaff 50%, #00bcd4 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.brand:hover .logo-sub {
  color: rgba(0, 255, 255, 1);
}

.logout-btn {
  padding: 8px 16px;
  background: rgba(255, 0, 0, 0.2);
  border: 1px solid rgba(255, 0, 0, 0.4);
  border-radius: 6px;
  color: #ffaaaa;
  cursor: pointer;
  font-size: 0.95rem;
  transition: all 0.3s ease;
}

.logout-btn:hover {
  background: rgba(255, 0, 0, 0.3);
  border-color: rgba(255, 0, 0, 0.6);
  color: #ffcccc;
}
</style>
