<template>
  <section>
    <div class="card" style="max-width:720px;margin:0 auto;">
      <div class="h2">Fruit Detection</div>
      <div class="muted" style="margin-bottom:12px;">Upload image — nutrition appears below automatically.</div>

      <input type="file" @change="onFile" accept="image/*" class="input" />
      <div class="mt-12"></div>
      <div style="display:flex;gap:12px;">
        <button class="btn btn-primary" @click="runDetect" :disabled="loading">{{ loading ? 'Analyzing...' : 'Analyze Image' }}</button>
        <button class="btn btn-ghost" @click="clear">Clear</button>
      </div>

      <transition name="fade">
        <div v-if="result" style="margin-top:18px;">
          <div class="card">
            <div style="display:flex;justify-content:space-between;align-items:center;">
              <div>
                <div style="font-weight:800;font-size:16px;color:#e9fbff;">{{ result.name }}</div>
                <div class="muted" style="margin-top:6px;">Freshness: <strong style="color:#bff7fb">{{ result.freshness }}</strong></div>
              </div>
              <div style="text-align:right;">
                <div class="muted" style="font-size:12px;">Confidence</div>
                <div style="font-weight:800;color:#dff;">{{ Math.round(result.confidence*100) }}%</div>
              </div>
            </div>

            <!-- Nutrition auto-show -->
            <div style="margin-top:14px; display:flex;gap:14px;flex-wrap:wrap;">
              <div class="card" style="flex:1;min-width:220px">
                <div class="h2" style="font-size:16px">Nutrition</div>
                <ul style="margin-top:8px;color:#bfeef4">
                  <li>Calories: 52 kcal</li>
                  <li>Carbs: 14 g</li>
                  <li>Fiber: 2.4 g</li>
                  <li>Vitamin C: 7%</li>
                </ul>
              </div>

              <div class="card" style="width:220px;display:flex;flex-direction:column;justify-content:space-between;">
                <div>
                  <div class="muted" style="font-size:13px">Action</div>
                  <div style="font-weight:700;margin-top:6px">Recipes</div>
                </div>
                <div style="text-align:right;">
                  <router-link to="/recipes"><button class="btn btn-outline">View Recipes</button></router-link>
                </div>
              </div>
            </div>
          </div>
        </div>
      </transition>
    </div>
  </section>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
const router = useRouter()
const file = ref(null)
const result = ref(null)
const loading = ref(false)

function onFile(e){ file.value = e.target.files[0]; }
function runDetect(){
  if(!file.value){ alert('Please upload an image'); return }
  loading.value = true
  setTimeout(()=>{
    // simulated detection result: you can integrate real API here
    result.value = { name: 'Apple', freshness: 'Fresh', confidence: 0.94, time: new Date().toLocaleString() }
    loading.value = false

    // save to local history
    const h = JSON.parse(localStorage.getItem('fruity_history'|| '[]') || '[]')
    h.unshift({ date: result.value.time, fruit: result.value.name, freshness: result.value.freshness, confidence: result.value.confidence })
    localStorage.setItem('fruity_history', JSON.stringify(h))
  }, 1100)
}
function clear(){ file.value = null; result.value = null; }
</script>
