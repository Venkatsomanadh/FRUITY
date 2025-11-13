<template>
  <div class="home-wrapper">
    <!-- 🌊 3D Background -->
    <Background3D />

    <section class="home-section fade-in">
      <!-- HERO AREA -->
      <div class="hero">
        <h1 class="hero-title">🍎 FRUITY AI DASHBOARD</h1>
        <p class="hero-subtitle">
          Identify fruits, analyze nutrition, and optimize your weekly diet — all in one place.
        </p>
        <button class="detect-btn" @click="$router.push('/detect')">
          <span>🔍 Start Fruity</span>
        </button>
      </div>

      <!-- MAIN SECTIONS -->
      <div class="section-grid">
        <!-- Detection Section -->
        <div class="section-card hoverable" @click="$router.push('/detect')">
          <div class="section-header">
            <h2>Latest Detection</h2>
            <div class="bar"></div>
          </div>
          <p>View your most recent fruit scans and their freshness levels.</p>
        </div>

        <!-- Nutrition Section -->
        <div class="section-card hoverable" @click="$router.push('/nutrition')">
          <div class="section-header">
            <h2>Nutrition Insights</h2>
            <div class="bar"></div>
          </div>
          <p>Quickly check calories, vitamins, and other nutrient values.</p>
        </div>

        <!-- Weekly Plan Section -->
        <div class="section-card hoverable" @click="$router.push('/weekly')">
          <div class="section-header">
            <h2>Weekly Plan</h2>
            <div class="bar"></div>
          </div>
          <p>Plan your fruit intake throughout the week for optimal health.</p>
        </div>
      </div>

      <!-- FOOTER STATS -->
      <div class="footer-bar">
        <div class="status-dot"></div>
        <span>FRUITY -- v5.3</span>
        <div class="divider"></div>
        <span class="right">Fruity</span>
      </div>
    </section>
  </div>
</template>

<script setup>
import Background3D from "./Background3D.vue";
</script>

<style scoped>
.home-wrapper {
  position: relative;
  width: 100%;
  min-height: 100vh;
  overflow: hidden;
}

/* Make sure 3D animation stays behind everything */
.home-wrapper canvas,
.home-wrapper .bg-3d {
  position: fixed;
  inset: 0;
  z-index: 0;
}

/* MAIN SECTION */
.home-section {
  background: transparent; /* ✅ So 3D animation is visible behind */
  min-height: 100vh;
  padding: 60px 80px;
  color: #dbeef2;
  font-family: "Inter", sans-serif;
  position: relative;
  z-index: 2; /* Keeps UI on top of 3D canvas */
  overflow: hidden;
}

/* HERO SECTION */
.hero {
  text-align: center;
  margin-bottom: 50px;
}
.hero-title {
  font-size: 2.2rem;
  letter-spacing: 1px;
  color: #e0f7fa;
  font-weight: 700;
  text-transform: uppercase;
  text-shadow: 0 0 15px rgba(0, 255, 255, 0.4);
}
.hero-subtitle {
  color: #90a4ae;
  font-size: 1rem;
  margin: 10px 0 24px;
}
.detect-btn {
  background: linear-gradient(90deg, #00bcd4, #00838f);
  border: none;
  color: white;
  padding: 14px 28px;
  border-radius: 30px;
  font-weight: 600;
  cursor: pointer;
  transition: 0.3s ease;
  box-shadow: 0 0 20px rgba(0, 188, 212, 0.25);
}
.detect-btn:hover {
  background: linear-gradient(90deg, #00acc1, #007a83);
  transform: translateY(-2px);
}

/* MAIN GRID */
.section-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 28px;
  margin-top: 40px;
}

/* SECTION CARD */
.section-card {
  background: rgba(255, 255, 255, 0.03);
  border: 10px solid rgba(255, 255, 255, 0.08);
  border-radius: 28px;
  padding: 28px;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}
.section-card:hover {
  transform: translateY(-5px);
  border-color: rgba(0, 188, 212, 0.5);
  box-shadow: 0 0 25px rgba(0, 188, 212, 0.15);
}
.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.section-header h2 {
  font-size: 1.2rem;
  color: #b2ebf2;
}
.bar {
  height: 9px;
  width: 60px;
  background: linear-gradient(90deg, #00bcd4, transparent);
  border-radius: 10px;
}
.section-card p {
  color: #90a4ae;
  margin-top: 10px;
  font-size: 0.95rem;
  line-height: 1.5;
}

/* FOOTER BAR */
.footer-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  height: 50px;
  background: rgba(255, 255, 255, 0.02);
  border-top: 1px solid rgba(255, 255, 255, 0.05);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  font-size: 13px;
  color: #bfeef4;
  backdrop-filter: blur(8px);
  z-index: 3;
}
.status-dot {
  width: 8px;
  height: 8px;
  background: #00e676;
  border-radius: 50%;
  box-shadow: 0 0 8px #00e676;
  animation: pulse 2s infinite ease-in-out;
}
@keyframes pulse {
  0%, 100% {
    transform: scale(1);
    opacity: 0.9;
  }
  50% {
    transform: scale(1.4);
    opacity: 1;
  }
}
.divider {
  width: 1px;
  height: 16px;
  background: rgba(255, 255, 255, 0.1);
}
.footer-bar .right {
  position: absolute;
  right: 20px;
  color: #90a4ae;
  font-weight: 600;
}

/* Fade animation */
.fade-in {
  animation: fadeIn 0.6s ease;
}
@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
