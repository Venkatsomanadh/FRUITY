<template>
  <div class="main-area login-page" style="max-width:920px;margin:140px auto;">
    <div class="card login-card">
      <div style="text-align:center;margin-bottom:28px;">
        <div class="logo-container">
          <div class="logo-icon-large">
            <span class="fruit-emoji-large">🍎</span>
            <div class="logo-glow-large"></div>
          </div>
          <div class="logo-text-large">
            <span class="logo-main-large">FRUITY</span>
            <span class="logo-sub-large"></span>
          </div>
        </div>
        <div class="muted" style="font-size:1.3rem;margin-top:16px;">Secure sign in to access detection</div>
      </div>

      <div style="margin-top:10px;">
        <input
          v-model="username"
          class="input login-input"
          placeholder="Username"
          :disabled="isLoading"
          @keyup.enter="signin"
        />
        <div class="mt-12"></div>
        <input
          v-model="password"
          type="password"
          class="input login-input"
          placeholder="Password"
          :disabled="isLoading"
          @keyup.enter="signin"
        />
        <div class="mt-12"></div>

        <div style="display:flex;gap:16px;justify-content:center;margin-top:12px;">
          <button 
            class="btn btn-primary login-btn" 
            @click="signin"
            :disabled="isLoading"
          >
            {{ isLoading ? "Signing In..." : "Sign In" }}
          </button>
          <button 
            class="btn btn-ghost login-btn" 
            @click="signup"
            :disabled="isLoading"
          >
            Sign Up
          </button>
        </div>

        <p
          v-if="err"
          style="color:#ff8b8b;margin-top:16px;font-weight:700;text-align:center;font-size:1.1rem;"
        >
          {{ err }}
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from "vue";
import { useRouter } from "vue-router";
import apiService from "../services/api.js";
import { saveAuthToken, saveUserInfo } from "../utils/auth.js";

const router = useRouter();
const username = ref("");
const password = ref("");
const err = ref("");
const isLoading = ref(false);
let navbarElement = null;

// ✅ Hide navbar only while on login page
onMounted(() => {
  navbarElement = document.querySelector(".navbar");
  if (navbarElement) navbarElement.style.display = "none";
});

onBeforeUnmount(() => {
  if (navbarElement) navbarElement.style.display = "flex"; // ✅ Show it again on leaving login
});

async function signin() {
  // Clear previous error
  err.value = "";

  // Basic validation
  if (!username.value || !password.value) {
    err.value = "Please enter both username and password";
    setTimeout(() => (err.value = ""), 2000);
    return;
  }

  isLoading.value = true;

  try {
    const result = await apiService.login(username.value, password.value);

    if (result.success && result.token) {
      // Save token and user info
      saveAuthToken(result.token);
      if (result.user) {
        saveUserInfo(result.user);
      }
      
      // Redirect to home
      router.push("/home");
    } else {
      err.value = result.error || "Login failed";
      setTimeout(() => (err.value = ""), 3000);
    }
  } catch (error) {
    console.error("Login error:", error);
    err.value = error.response?.data?.error || "Invalid username or password";
    setTimeout(() => (err.value = ""), 3000);
  } finally {
    isLoading.value = false;
  }
}

function signup() {
  router.push("/signup");
}
</script>

<style scoped>
.login-card {
  padding: 50px 60px;
  border-radius: 18px;
  background: rgba(0, 0, 0, 0.45);
  border: 2px solid rgba(0, 255, 255, 0.3);
  box-shadow: 0 0 40px rgba(0, 255, 255, 0.15);
  backdrop-filter: blur(10px);
}

.login-input {
  font-size: 1.1rem;
  padding: 14px 16px;
  border: 2px solid rgba(0, 255, 255, 0.4) !important;
  background: rgba(0, 0, 0, 0.35) !important;
  color: #eafaff !important;
  border-radius: 10px;
}

.login-input:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.login-input:focus {
  border-color: rgba(0, 255, 255, 0.8) !important;
  box-shadow: 0 0 12px rgba(0, 255, 255, 0.4);
}

.login-btn {
  font-size: 1.1rem;
  padding: 12px 24px;
  border-radius: 10px;
}

.login-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.logo-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
}

.logo-icon-large {
  position: relative;
  width: 80px;
  height: 80px;
  border-radius: 20px;
  background: linear-gradient(135deg, rgba(0, 188, 212, 0.2) 0%, rgba(0, 255, 255, 0.15) 100%);
  border: 2px solid rgba(0, 255, 255, 0.4);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 
    0 0 40px rgba(0, 255, 255, 0.3),
    inset 0 0 40px rgba(0, 255, 255, 0.1);
  overflow: hidden;
}

.fruit-emoji-large {
  font-size: 48px;
  display: block;
  position: relative;
  z-index: 2;
  filter: drop-shadow(0 0 8px rgba(0, 255, 255, 0.6));
  animation: float 3s ease-in-out infinite;
}

.logo-glow-large {
  position: absolute;
  top: 50%;
  left: 50%;
  width: 100%;
  height: 100%;
  background: radial-gradient(circle, rgba(0, 255, 255, 0.4) 0%, transparent 70%);
  transform: translate(-50%, -50%);
  animation: pulse 2s ease-in-out infinite;
  z-index: 1;
}

.logo-text-large {
  display: flex;
  flex-direction: column;
  align-items: center;
  line-height: 1;
}

.logo-main-large {
  font-size: 2.5rem;
  font-weight: 900;
  background: linear-gradient(135deg, #00ffff 0%, #00eaff 50%, #00bcd4 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  letter-spacing: 2px;
  text-shadow: 0 0 30px rgba(0, 255, 255, 0.5);
  position: relative;
}

.logo-main-large::after {
  content: '';
  position: absolute;
  bottom: -4px;
  left: 50%;
  transform: translateX(-50%);
  width: 80%;
  height: 3px;
  background: linear-gradient(90deg, transparent, #00eaff, transparent);
  opacity: 0.7;
}

.logo-sub-large {
  font-size: 0.9rem;
  font-weight: 700;
  color: rgba(0, 255, 255, 0.8);
  letter-spacing: 4px;
  margin-top: 4px;
  text-transform: uppercase;
}

@keyframes float {
  0%, 100% {
    transform: translateY(0px);
  }
  50% {
    transform: translateY(-6px);
  }
}

@keyframes pulse {
  0%, 100% {
    opacity: 0.5;
    transform: translate(-50%, -50%) scale(1);
  }
  50% {
    opacity: 0.9;
    transform: translate(-50%, -50%) scale(1.15);
  }
}

.h1 {
  color: #00eaff;
  text-shadow: 0 0 10px rgba(0, 255, 255, 0.4);
}
.muted {
  color: #b0d8e5;
}
</style>
