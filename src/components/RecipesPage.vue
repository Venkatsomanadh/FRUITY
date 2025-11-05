<template>
  <section>
    <div class="card" style="max-width:1100px;margin:0 auto;">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <div>
          <div class="h2">Recipes</div>
          <div class="muted">Tap a recipe card to view ingredients & steps</div>
        </div>
        <div>
          <button class="btn btn-outline" @click="addSample">Add Sample</button>
        </div>
      </div>

      <div style="margin-top:14px" class="grid-3">
        <div v-for="r in recipes" :key="r.title" class="card" @click="open(r)" style="cursor:pointer">
          <div style="font-size:22px;margin-bottom:8px">{{ r.icon }}</div>
          <div style="font-weight:800">{{ r.title }}</div>
          <div class="muted" style="margin-top:6px">{{ r.desc }}</div>
        </div>
      </div>
    </div>

    <transition name="fade">
      <div v-if="selected" class="modal-overlay" @click.self="selected=null">
        <div class="modal">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
            <div class="h2" style="font-size:18px">{{ selected.title }}</div>
            <button class="btn btn-ghost" @click="selected=null">Close</button>
          </div>

          <div style="margin-top:10px;">
            <div style="font-weight:700">Ingredients</div>
            <ul style="color:#bfeef4;margin-top:8px">
              <li v-for="i in selected.ingredients" :key="i">{{ i }}</li>
            </ul>

            <div style="font-weight:700;margin-top:12px">Steps</div>
            <ol style="color:#cfeff6;margin-top:8px">
              <li v-for="s in selected.steps" :key="s">{{ s }}</li>
            </ol>
          </div>
        </div>
      </div>
    </transition>
  </section>
</template>

<script setup>
import { ref } from 'vue'
const selected = ref(null)
const recipes = ref([
  { icon: '🥤', title: 'Apple Smoothie', desc:'Yogurt + honey', ingredients:['1 Apple','1 cup Yogurt','1 tsp Honey'], steps:['Chop apple','Blend all','Serve cold'] },
  { icon: '🥞', title: 'Banana Pancakes', desc:'Oats & banana', ingredients:['2 Bananas','1 cup Oats','1 Egg'], steps:['Mash banana','Mix batter','Cook pancakes'] },
  { icon: '🍓', title: 'Berry Bowl', desc:'Yogurt & berries', ingredients:['1 cup Yogurt','½ cup Berries','1 tbsp Honey'], steps:['Assemble bowl','Top with granola'] }
])

function open(r){ selected.value = r }
function addSample(){
  recipes.value.push({ icon:'🍍', title:'Pineapple Splash', desc:'Fresh & tangy', ingredients:['1 cup Pineapple','½ cup Yogurt'], steps:['Chop pineapple','Mix & serve']})
}
</script>
