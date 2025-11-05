import { createRouter, createWebHistory } from 'vue-router'
import LoginPage from '../components/LoginPage.vue'
import HomePage from '../components/HomePage.vue'
import DetectPage from '../components/DetectPage.vue'
import NutritionPage from '../components/NutritionPage.vue'
import RecipesPage from '../components/RecipesPage.vue'
import WeeklyPage from '../components/WeeklyDietPage.vue'
import HistoryPage from '../components/HistoryPage.vue'

const routes = [
  { path: '/', name: 'Login', component: LoginPage },
  { path: '/home', name: 'Home', component: HomePage },
  { path: '/detect', name: 'Detect', component: DetectPage },
  { path: '/nutrition', name: 'Nutrition', component: NutritionPage },
  { path: '/recipes', name: 'Recipes', component: RecipesPage },
  { path: '/weekly', name: 'Weekly', component: WeeklyPage },
  { path: '/history', name: 'History', component: HistoryPage }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
