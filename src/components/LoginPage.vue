<template>
  <div class="main-area" style="max-width:420px;margin:80px auto;">
    <div class="card">
      <div style="text-align:center;margin-bottom:12px;">
        <div class="h1">FRUITY AI</div>
        <div class="muted">Secure sign in to access detection</div>
      </div>

      <div style="margin-top:12px;">
        <input v-model="username" class="input" placeholder="Username" />
        <div class="mt-12"></div>
        <input v-model="password" type="password" class="input" placeholder="Password" />
        <div class="mt-12"></div>

        <div style="display:flex;gap:12px;">
          <button class="btn btn-primary" @click="signin">Sign In</button>
          <button class="btn btn-ghost" @click="signup">Sign Up</button>
        </div>

        <p v-if="err" style="color:#ff8b8b;margin-top:12px;font-weight:700;">{{ err }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
const router = useRouter()
const username = ref(''), password = ref(''), err = ref('')
function signin(){
  if(username.value && password.value) router.push('/home')
  else { err.value = 'Invalid credentials'; setTimeout(()=> err.value='', 2000) }
}
function signup(){ alert('Signup coming soon') }
</script>
