import { createRouter, createWebHistory } from 'vue-router'
import LoginPage from '../components/LoginPage.vue'
import SignupPage from '../components/SignupPage.vue'
import HomePage from '../components/HomePage.vue'
import DetectPage from '../components/DetectPage.vue'
import NutritionPage from '../components/NutritionPage.vue'
import RecipesPage from '../components/RecipesPage.vue'
import WeeklyPage from '../components/WeeklyDietPage.vue'
import HistoryPage from '../components/HistoryPage.vue'
import { isAuthenticated } from '../utils/auth.js'

const routes = [
  { path: '/', name: 'Login', component: LoginPage },
  { path: '/signup', name: 'Signup', component: SignupPage },
  { 
    path: '/home', 
    name: 'Home', 
    component: HomePage,
    meta: { requiresAuth: true }
  },
  { 
    path: '/detect', 
    name: 'Detect', 
    component: DetectPage,
    meta: { requiresAuth: true }
  },
  { 
    path: '/nutrition', 
    name: 'Nutrition', 
    component: NutritionPage,
    meta: { requiresAuth: true }
  },
  { 
    path: '/recipes', 
    name: 'Recipes', 
    component: RecipesPage,
    meta: { requiresAuth: true }
  },
  { 
    path: '/weekly', 
    name: 'Weekly', 
    component: WeeklyPage,
    meta: { requiresAuth: true }
  },
  { 
    path: '/history', 
    name: 'History', 
    component: HistoryPage,
    meta: { requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// Route guard to protect authenticated routes
router.beforeEach((to, from, next) => {
  // Check if route requires authentication
  if (to.matched.some(record => record.meta.requiresAuth)) {
    if (!isAuthenticated()) {
      // Redirect to login if not authenticated
      next({ path: '/', query: { redirect: to.fullPath } })
    } else {
      next()
    }
  } else {
    // If already logged in and trying to access login/signup, redirect to home
    if ((to.path === '/' || to.path === '/signup') && isAuthenticated()) {
      next({ path: '/home' })
    } else {
      next()
    }
  }
})

export default router
