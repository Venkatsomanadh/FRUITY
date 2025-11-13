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
        <div class="muted" style="font-size:1.3rem;margin-top:16px;">Create your account</div>
      </div>

      <div style="margin-top:10px;">
        <input
          v-model="username"
          class="input login-input"
          placeholder="Username (min 3 characters)"
          :disabled="isLoading"
        />
        <div class="mt-12"></div>
        <input
          v-model="email"
          type="email"
          class="input login-input"
          placeholder="Email (optional)"
          :disabled="isLoading"
        />
        <div class="mt-12"></div>
        <input
          v-model="password"
          type="password"
          class="input login-input"
          placeholder="Password (min 6 characters)"
          :disabled="isLoading"
        />
        <div class="mt-12"></div>
        <input
          v-model="confirmPassword"
          type="password"
          class="input login-input"
          placeholder="Confirm Password"
          :disabled="isLoading"
          @keyup.enter="signup"
        />
        <div class="mt-12"></div>

        <div style="display:flex;gap:16px;justify-content:center;margin-top:12px;">
          <button 
            class="btn btn-primary login-btn" 
            @click="signup"
            :disabled="isLoading"
          >
            {{ isLoading ? "Creating Account..." : "Sign Up" }}
          </button>
          <button 
            class="btn btn-ghost login-btn" 
            @click="goToLogin"
            :disabled="isLoading"
          >
            Back to Login
          </button>
        </div>

        <p
          v-if="err"
          style="color:#ff8b8b;margin-top:16px;font-weight:700;text-align:center;font-size:1.1rem;"
        >
          {{ err }}
        </p>
        <p
          v-if="success"
          style="color:#7de3ff;margin-top:16px;font-weight:700;text-align:center;font-size:1.1rem;"
        >
          {{ success }}
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from "vue";
import { useRouter } from "vue-router";
import apiService from "../services/api.js";

let navbarElement = null;

// Hide navbar only while on signup page
onMounted(() => {
  navbarElement = document.querySelector(".navbar");
  if (navbarElement) navbarElement.style.display = "none";
});

onBeforeUnmount(() => {
  if (navbarElement) navbarElement.style.display = "flex"; // Show it again on leaving signup
});

const router = useRouter();
const username = ref("");
const email = ref("");
const password = ref("");
const confirmPassword = ref("");
const err = ref("");
const success = ref("");
const isLoading = ref(false);

function goToLogin() {
  router.push("/");
}

async function signup() {
  // Clear previous messages
  err.value = "";
  success.value = "";

  // Validation
  if (!username.value || username.value.length < 3) {
    err.value = "Username must be at least 3 characters long";
    setTimeout(() => (err.value = ""), 3000);
    return;
  }

  if (!password.value || password.value.length < 6) {
    err.value = "Password must be at least 6 characters long";
    setTimeout(() => (err.value = ""), 3000);
    return;
  }

  if (password.value !== confirmPassword.value) {
    err.value = "Passwords do not match";
    setTimeout(() => (err.value = ""), 3000);
    return;
  }

  isLoading.value = true;

  try {
    const result = await apiService.register(
      username.value,
      password.value,
      email.value || null
    );

    if (result.success) {
      success.value = "Account created successfully! Redirecting to login...";
      setTimeout(() => {
        router.push("/");
      }, 1500);
    } else {
      err.value = result.error || "Registration failed";
      setTimeout(() => (err.value = ""), 3000);
    }
  } catch (error) {
    console.error("Signup error:", error);
    err.value = error.response?.data?.error || error.response?.data?.message || "Registration failed. Please try again.";
    setTimeout(() => (err.value = ""), 3000);
  } finally {
    isLoading.value = false;
  }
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

.login-input:focus {
  border-color: rgba(0, 255, 255, 0.8) !important;
  box-shadow: 0 0 12px rgba(0, 255, 255, 0.4);
}

.login-input:disabled {
  opacity: 0.6;
  cursor: not-allowed;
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

