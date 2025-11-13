<template>
  <div class="history-wrapper">
    <Background3D />
    
    <section class="history-section">
      <!-- Header -->
      <div class="history-header">
        <div class="header-content">
          <h1 class="history-title">Detection History</h1>
          <p class="history-subtitle">Comprehensive analysis records and insights</p>
        </div>
        <div class="header-actions">
          <div class="view-toggle-group" role="tablist">
            <button 
              class="toggle-btn" 
              :class="{ active: viewMode === 'grid' }"
              @click="viewMode = 'grid'"
              title="Grid View"
              role="tab"
              aria-selected="viewMode === 'grid'"
            >
              <span class="btn-icon">⊞</span>
              <span class="btn-text">Grid</span>
            </button>
            <button 
              class="toggle-btn" 
              :class="{ active: viewMode === 'table' }"
              @click="viewMode = 'table'"
              title="Table View"
              role="tab"
              aria-selected="viewMode === 'table'"
            >
              <span class="btn-icon">📋</span>
              <span class="btn-text">Table</span>
            </button>
          </div>
          <button 
            v-if="filteredHistory.length > 0" 
            class="export-btn" 
            @click="exportHistory"
            title="Export to CSV"
          >
            <span class="btn-icon">📥</span>
            <span class="btn-text">Export</span>
          </button>
        </div>
      </div>

      <!-- Statistics Cards -->
      <div v-if="history.length > 0" class="stats-grid">
        <div class="stat-card">
          <div class="stat-icon-wrapper">
            <div class="stat-icon">📊</div>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ history.length }}</div>
            <div class="stat-label">Total Scans</div>
            <div class="stat-trend" v-if="history.length > 1">
              <span class="trend-indicator">↗</span>
              <span class="trend-text">Active</span>
            </div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon-wrapper">
            <div class="stat-icon">🍎</div>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ uniqueFruits }}</div>
            <div class="stat-label">Unique Fruits</div>
            <div class="stat-trend">
              <span class="trend-text">{{ mostCommonFruit }}</span>
            </div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon-wrapper">
            <div class="stat-icon">📈</div>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ avgConfidence }}%</div>
            <div class="stat-label">Avg Confidence</div>
            <div class="stat-trend">
              <span class="trend-indicator" :class="avgConfidence >= 90 ? 'trend-up' : avgConfidence >= 70 ? 'trend-stable' : 'trend-down'">
                {{ avgConfidence >= 90 ? '↑' : avgConfidence >= 70 ? '→' : '↓' }}
              </span>
              <span class="trend-text">{{ getConfidenceLevel(avgConfidence) }}</span>
            </div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon-wrapper">
            <div class="stat-icon">✓</div>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ freshCount }}</div>
            <div class="stat-label">Fresh Items</div>
            <div class="stat-trend">
              <span class="trend-text">{{ freshPercentage }}% of total</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Filters and Actions -->
      <div v-if="history.length > 0" class="controls-bar">
        <div class="filter-group">
          <select v-model="filterFruit" class="filter-select">
            <option value="">All Fruits</option>
            <option v-for="fruit in uniqueFruitList" :key="fruit" :value="fruit">{{ fruit }}</option>
          </select>
          <select v-model="filterFreshness" class="filter-select">
            <option value="">All Freshness</option>
            <option value="Fresh">Fresh</option>
            <option value="Not Fresh">Not Fresh</option>
            <option value="Mixed">Mixed</option>
          </select>
        </div>
        <div class="action-group">
          <button 
            class="action-btn secondary" 
            @click="clearFilters"
            v-if="filterFruit || filterFreshness"
          >
            <span class="btn-icon">↻</span>
            <span class="btn-text">Reset Filters</span>
          </button>
          <button 
            class="action-btn danger" 
            @click="clearHistory" 
            v-if="history.length > 0"
          >
            <span class="btn-icon">🗑</span>
            <span class="btn-text">Clear All</span>
          </button>
        </div>
      </div>

      <!-- Table View -->
      <div v-if="filteredHistory.length > 0 && viewMode === 'table'" class="table-container">
        <table class="professional-table">
          <thead>
            <tr>
              <th>Timestamp</th>
              <th>Fruit Type</th>
              <th>Freshness Status</th>
              <th>Confidence</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr 
              v-for="(item, index) in filteredHistory" 
              :key="`${item.date}-${index}`"
              class="table-row"
            >
              <td class="timestamp-cell">
                <div class="timestamp-primary">{{ formatDate(item.date) }}</div>
                <div class="timestamp-secondary">{{ formatTime(item.date) }}</div>
              </td>
              <td class="fruit-cell">
                <div class="fruit-cell-content">
                  <span class="fruit-icon">{{ getFruitEmoji(item.fruit) }}</span>
                  <span class="fruit-name-text">{{ item.fruit }}</span>
                </div>
              </td>
              <td>
                <span class="freshness-badge" :class="getFreshnessBadgeClass(item.freshness)">
                  <span class="badge-dot"></span>
                  {{ item.freshness }}
                </span>
              </td>
              <td>
                <div class="confidence-cell">
                  <div class="confidence-bar-wrapper">
                    <div 
                      class="confidence-bar-professional" 
                      :style="{ width: item.confidence + '%' }"
                      :class="getConfidenceClass(item.confidence)"
                    ></div>
                  </div>
                  <span class="confidence-value">{{ item.confidence.toFixed(1) }}%</span>
                </div>
              </td>
              <td>
                <button 
                  class="table-action-btn" 
                  @click="deleteItem(index)" 
                  title="Delete record"
                >
                  <span class="action-icon">🗑</span>
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Grid View -->
      <div v-if="filteredHistory.length > 0 && viewMode === 'grid'" class="history-grid">
        <div 
          v-for="(item, index) in filteredHistory" 
          :key="`${item.date}-${index}`"
          class="history-card"
          :class="getFreshnessClass(item.freshness)"
        >
          <div class="card-header">
            <div class="fruit-info">
              <div class="fruit-icon-wrapper">
                <span class="fruit-emoji">{{ getFruitEmoji(item.fruit) }}</span>
              </div>
              <div class="fruit-details">
                <h3 class="fruit-name">{{ item.fruit }}</h3>
                <p class="fruit-date">{{ formatDate(item.date) }}</p>
                <p class="fruit-time">{{ formatTime(item.date) }}</p>
              </div>
            </div>
            <button class="delete-btn" @click="deleteItem(index)" title="Delete">
              <span class="delete-icon">×</span>
            </button>
          </div>
          
          <div class="card-body">
            <div class="info-row">
              <span class="info-label">Freshness Status</span>
              <span class="info-value" :class="getFreshnessBadgeClass(item.freshness)">
                <span class="badge-dot"></span>
                {{ item.freshness }}
              </span>
            </div>
            <div class="info-row">
              <span class="info-label">Confidence Level</span>
              <div class="confidence-display">
                <div class="confidence-bar-container">
                  <div 
                    class="confidence-bar" 
                    :style="{ width: item.confidence + '%' }"
                    :class="getConfidenceClass(item.confidence)"
                  ></div>
                </div>
                <span class="confidence-text">{{ item.confidence.toFixed(1) }}%</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Empty State -->
      <div v-else-if="history.length === 0" class="empty-state">
        <div class="empty-icon-wrapper">
          <div class="empty-icon">📊</div>
        </div>
        <h2 class="empty-title">No Detection History</h2>
        <p class="empty-message">Begin analyzing fruits to build your comprehensive detection history and insights.</p>
        <button class="empty-action-btn" @click="$router.push('/detect')">
          <span class="btn-icon">🔍</span>
          <span class="btn-text">Start Detection</span>
        </button>
      </div>

      <!-- No Results State -->
      <div v-else class="empty-state">
        <div class="empty-icon-wrapper">
          <div class="empty-icon">🔍</div>
        </div>
        <h2 class="empty-title">No Results Found</h2>
        <p class="empty-message">No records match your current filter criteria. Try adjusting your search parameters.</p>
        <button class="empty-action-btn" @click="clearFilters">
          <span class="btn-icon">↻</span>
          <span class="btn-text">Reset Filters</span>
        </button>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import Background3D from './Background3D.vue'
import { STORAGE_KEYS } from '../config/constants.js'

const router = useRouter()
const history = ref([])
const filterFruit = ref('')
const filterFreshness = ref('')
const viewMode = ref('grid') // 'grid' or 'table'

// Fruit emoji mapping
const fruitEmojis = {
  'Apple': '🍎',
  'Banana': '🍌',
  'Cherry': '🍒',
  'Chickoo': '🥭',
  'Grapes': '🍇',
  'Guava': '🍈',
  'Kiwi': '🥝',
  'Mango': '🥭',
  'Orange': '🍊',
  'Pomegranate': '🍑',
  'Strawberry': '🍓'
}

const getFruitEmoji = (fruitName) => {
  return fruitEmojis[fruitName] || '🍎'
}

const formatDate = (dateString) => {
  try {
    const date = new Date(dateString)
    const now = new Date()
    const diffMs = now - date
    const diffMins = Math.floor(diffMs / 60000)
    const diffHours = Math.floor(diffMs / 3600000)
    const diffDays = Math.floor(diffMs / 86400000)

    if (diffMins < 1) return 'Just now'
    if (diffMins < 60) return `${diffMins} min ago`
    if (diffHours < 24) return `${diffHours} hour${diffHours > 1 ? 's' : ''} ago`
    if (diffDays < 7) return `${diffDays} day${diffDays > 1 ? 's' : ''} ago`
    
    return date.toLocaleDateString('en-US', { 
      month: 'short', 
      day: 'numeric', 
      year: date.getFullYear() !== now.getFullYear() ? 'numeric' : undefined 
    })
  } catch {
    return dateString
  }
}

const formatTime = (dateString) => {
  try {
    const date = new Date(dateString)
    return date.toLocaleTimeString('en-US', { 
      hour: '2-digit', 
      minute: '2-digit',
      hour12: true 
    })
  } catch {
    return ''
  }
}

const getFreshnessClass = (freshness) => {
  const map = {
    'Fresh': 'fresh',
    'Not Fresh': 'not-fresh',
    'Mixed': 'mixed'
  }
  return map[freshness] || ''
}

const getFreshnessBadgeClass = (freshness) => {
  const map = {
    'Fresh': 'badge-fresh',
    'Not Fresh': 'badge-not-fresh',
    'Mixed': 'badge-mixed'
  }
  return map[freshness] || ''
}

const filteredHistory = computed(() => {
  let filtered = [...history.value]
  
  if (filterFruit.value) {
    filtered = filtered.filter(item => 
      item.fruit.toLowerCase().includes(filterFruit.value.toLowerCase())
    )
  }
  
  if (filterFreshness.value) {
    filtered = filtered.filter(item => item.freshness === filterFreshness.value)
  }
  
  return filtered
})

const uniqueFruitList = computed(() => {
  const fruits = new Set(history.value.map(item => item.fruit))
  return Array.from(fruits).sort()
})

const uniqueFruits = computed(() => uniqueFruitList.value.length)

const avgConfidence = computed(() => {
  if (history.value.length === 0) return 0
  const sum = history.value.reduce((acc, item) => acc + item.confidence, 0)
  return (sum / history.value.length).toFixed(1)
})

const freshCount = computed(() => {
  return history.value.filter(item => item.freshness === 'Fresh').length
})

const freshPercentage = computed(() => {
  if (history.value.length === 0) return 0
  return Math.round((freshCount.value / history.value.length) * 100)
})

const mostCommonFruit = computed(() => {
  if (history.value.length === 0) return 'N/A'
  const fruitCounts = {}
  history.value.forEach(item => {
    fruitCounts[item.fruit] = (fruitCounts[item.fruit] || 0) + 1
  })
  const mostCommon = Object.entries(fruitCounts).reduce((a, b) => 
    fruitCounts[a[0]] > fruitCounts[b[0]] ? a : b
  )
  return mostCommon[0]
})

const getConfidenceLevel = (confidence) => {
  if (confidence >= 90) return 'Excellent'
  if (confidence >= 70) return 'Good'
  if (confidence >= 50) return 'Fair'
  return 'Low'
}

const getConfidenceClass = (confidence) => {
  if (confidence >= 90) return 'confidence-excellent'
  if (confidence >= 70) return 'confidence-good'
  if (confidence >= 50) return 'confidence-fair'
  return 'confidence-low'
}

const toggleView = () => {
  viewMode.value = viewMode.value === 'grid' ? 'table' : 'grid'
}

const exportHistory = () => {
  const headers = ['Timestamp', 'Fruit', 'Freshness', 'Confidence (%)']
  const rows = filteredHistory.value.map(item => [
    new Date(item.date).toISOString(),
    item.fruit,
    item.freshness,
    item.confidence.toFixed(1)
  ])
  
  const csvContent = [
    headers.join(','),
    ...rows.map(row => row.map(cell => `"${cell}"`).join(','))
  ].join('\n')
  
  const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
  const link = document.createElement('a')
  const url = URL.createObjectURL(blob)
  link.setAttribute('href', url)
  link.setAttribute('download', `fruity_history_${new Date().toISOString().split('T')[0]}.csv`)
  link.style.visibility = 'hidden'
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
}

const loadHistory = () => {
  const h = JSON.parse(localStorage.getItem(STORAGE_KEYS.DETECTION_HISTORY) || '[]')
  history.value = h
}

const deleteItem = (index) => {
  if (confirm('Are you sure you want to delete this record?')) {
    const originalIndex = history.value.findIndex(item => 
      item.date === filteredHistory.value[index].date &&
      item.fruit === filteredHistory.value[index].fruit
    )
    if (originalIndex !== -1) {
      history.value.splice(originalIndex, 1)
      localStorage.setItem(
        STORAGE_KEYS.DETECTION_HISTORY,
        JSON.stringify(history.value)
      )
    }
  }
}

const clearHistory = () => {
  if (confirm('Are you sure you want to clear all history? This action cannot be undone.')) {
    history.value = []
    localStorage.setItem(STORAGE_KEYS.DETECTION_HISTORY, JSON.stringify([]))
  }
}

const clearFilters = () => {
  filterFruit.value = ''
  filterFreshness.value = ''
}

onMounted(() => {
  loadHistory()
})
</script>

<style scoped>
.history-wrapper {
  position: relative;
  min-height: 100vh;
  overflow-y: auto;
}

.history-section {
  position: relative;
  z-index: 2;
  max-width: 1200px;
  margin: 120px auto;
  padding: 40px;
}

.history-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 40px;
  gap: 20px;
  flex-wrap: wrap;
}

.header-content {
  flex: 1;
}

.history-title {
  font-size: 2.2rem;
  font-weight: 700;
  color: #eafaff;
  margin-bottom: 8px;
  letter-spacing: -0.5px;
}

.history-subtitle {
  font-size: 1rem;
  color: #7db1c5;
  font-weight: 400;
}

.header-actions {
  display: flex;
  gap: 12px;
  align-items: center;
}

.view-toggle-group {
  display: inline-flex;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 10px;
  padding: 4px;
}

.toggle-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 12px;
  border-radius: 8px;
  color: #9fbfc6;
  background: transparent;
  border: none;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.2s ease;
}

.toggle-btn:hover {
  color: #eafaff;
  background: rgba(255, 255, 255, 0.06);
}

.toggle-btn.active {
  background: rgba(0, 255, 255, 0.12);
  color: #00eaff;
  box-shadow: inset 0 0 0 1px rgba(0, 255, 255, 0.35);
}

.export-btn,
.view-toggle-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 18px;
  background: rgba(0, 255, 255, 0.1);
  border: 1.5px solid rgba(0, 255, 255, 0.3);
  border-radius: 8px;
  color: #00eaff;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.export-btn:hover,
.view-toggle-btn:hover {
  background: rgba(0, 255, 255, 0.15);
  border-color: rgba(0, 255, 255, 0.5);
  box-shadow: 0 0 15px rgba(0, 255, 255, 0.2);
  transform: translateY(-2px);
}

.view-toggle-btn {
  padding: 10px 14px;
}

.btn-icon {
  font-size: 1.1rem;
}

.btn-text {
  font-size: 0.9rem;
}

/* Statistics Cards */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(220px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
  align-items: stretch;
}

.stat-card {
  background: rgba(0, 0, 0, 0.4);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 12px;
  padding: 24px;
  display: flex;
  align-items: flex-start;
  gap: 16px;
  transition: all 0.3s ease;
  backdrop-filter: blur(10px);
}

.stat-card:hover {
  border-color: rgba(0, 255, 255, 0.3);
  box-shadow: 0 4px 20px rgba(0, 255, 255, 0.15);
  transform: translateY(-2px);
  background: rgba(0, 0, 0, 0.45);
}

.stat-icon-wrapper {
  width: 48px;
  height: 48px;
  border-radius: 10px;
  background: rgba(0, 255, 255, 0.1);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-icon {
  font-size: 1.8rem;
  filter: drop-shadow(0 0 6px rgba(0, 255, 255, 0.3));
}

.stat-content {
  flex: 1;
}

.stat-value {
  font-size: 2rem;
  font-weight: 700;
  color: #eafaff;
  line-height: 1.2;
  margin-bottom: 6px;
}

.stat-label {
  font-size: 0.85rem;
  color: #7db1c5;
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.8px;
  margin-bottom: 8px;
}

.stat-trend {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 4px;
}

.trend-indicator {
  font-size: 0.9rem;
  font-weight: 600;
}

.trend-indicator.trend-up {
  color: #4ade80;
}

.trend-indicator.trend-stable {
  color: #fbbf24;
}

.trend-indicator.trend-down {
  color: #f87171;
}

.trend-text {
  font-size: 0.75rem;
  color: #9fbfc6;
  font-weight: 500;
}

/* Controls */
.controls-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  gap: 20px;
  flex-wrap: wrap;
}

.filter-group {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.filter-select {
  padding: 10px 16px;
  background: rgba(0, 0, 0, 0.4);
  border: 1.5px solid rgba(0, 255, 255, 0.3);
  border-radius: 8px;
  color: #eafaff;
  font-size: 0.95rem;
  cursor: pointer;
  transition: all 0.3s ease;
}

.filter-select:hover {
  border-color: rgba(0, 255, 255, 0.5);
  background: rgba(0, 0, 0, 0.5);
}

.filter-select:focus {
  outline: none;
  border-color: rgba(0, 255, 255, 0.7);
  box-shadow: 0 0 12px rgba(0, 255, 255, 0.3);
}

.action-group {
  display: flex;
  gap: 12px;
}

.action-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 18px;
  border-radius: 8px;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  border: 1.5px solid;
}

.action-btn.secondary {
  background: rgba(0, 0, 0, 0.3);
  border-color: rgba(255, 255, 255, 0.2);
  color: #b0d8e5;
}

.action-btn.secondary:hover {
  background: rgba(0, 0, 0, 0.4);
  border-color: rgba(255, 255, 255, 0.3);
  color: #eafaff;
  transform: translateY(-2px);
}

.action-btn.danger {
  background: rgba(255, 0, 0, 0.15);
  border-color: rgba(255, 0, 0, 0.3);
  color: #ffaaaa;
}

.action-btn.danger:hover {
  background: rgba(255, 0, 0, 0.25);
  border-color: rgba(255, 0, 0, 0.5);
  color: #ffcccc;
  transform: translateY(-2px);
}

/* History Grid */
.history-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
}

.history-card {
  background: rgba(0, 0, 0, 0.35);
  border: 1.5px solid rgba(0, 255, 255, 0.2);
  border-radius: 16px;
  padding: 20px;
  transition: all 0.3s ease;
  backdrop-filter: blur(10px);
  animation: fadeIn 0.5s ease;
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

.history-card:hover {
  border-color: rgba(0, 255, 255, 0.4);
  box-shadow: 0 0 25px rgba(0, 255, 255, 0.2);
  transform: translateY(-4px);
}

.history-card.fresh {
  border-left: 4px solid #4ade80;
}

.history-card.not-fresh {
  border-left: 4px solid #f87171;
}

.history-card.mixed {
  border-left: 4px solid #fbbf24;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
}

.fruit-info {
  display: flex;
  align-items: center;
  gap: 12px;
  flex: 1;
}

.fruit-emoji {
  font-size: 2.5rem;
  filter: drop-shadow(0 0 8px rgba(0, 255, 255, 0.4));
}

.fruit-details {
  flex: 1;
}

.fruit-name {
  font-size: 1.3rem;
  font-weight: 700;
  color: #eafaff;
  margin: 0 0 4px 0;
}

.fruit-date {
  font-size: 0.85rem;
  color: #7db1c5;
  margin: 0;
}

.delete-btn {
  width: 28px;
  height: 28px;
  border-radius: 6px;
  border: 1px solid rgba(255, 0, 0, 0.3);
  background: rgba(255, 0, 0, 0.1);
  color: #ffaaaa;
  font-size: 1.2rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
  line-height: 1;
  padding: 0;
}

.delete-btn:hover {
  background: rgba(255, 0, 0, 0.2);
  border-color: rgba(255, 0, 0, 0.5);
  transform: scale(1.1);
}

.card-body {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.info-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.info-label {
  font-size: 0.9rem;
  color: #b0d8e5;
  font-weight: 600;
}

.info-value {
  font-size: 0.95rem;
  font-weight: 700;
}

.badge-fresh {
  color: #4ade80;
  padding: 4px 12px;
  background: rgba(74, 222, 128, 0.15);
  border-radius: 12px;
  border: 1px solid rgba(74, 222, 128, 0.3);
}

.badge-not-fresh {
  color: #f87171;
  padding: 4px 12px;
  background: rgba(248, 113, 113, 0.15);
  border-radius: 12px;
  border: 1px solid rgba(248, 113, 113, 0.3);
}

.badge-mixed {
  color: #fbbf24;
  padding: 4px 12px;
  background: rgba(251, 191, 36, 0.15);
  border-radius: 12px;
  border: 1px solid rgba(251, 191, 36, 0.3);
}

.confidence-bar-container {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 8px;
  max-width: 120px;
}

.confidence-bar {
  height: 6px;
  background: linear-gradient(90deg, #00eaff, #00bcd4);
  border-radius: 3px;
  transition: width 0.3s ease;
  box-shadow: 0 0 8px rgba(0, 255, 255, 0.4);
}

.confidence-text {
  font-size: 0.85rem;
  color: #00eaff;
  font-weight: 700;
  min-width: 45px;
  text-align: right;
}

/* Empty State */
.empty-state {
  text-align: center;
  padding: 60px 20px;
  background: rgba(0, 0, 0, 0.25);
  border: 2px dashed rgba(0, 255, 255, 0.3);
  border-radius: 20px;
  margin-top: 40px;
}

.empty-icon {
  font-size: 4rem;
  margin-bottom: 20px;
  filter: drop-shadow(0 0 20px rgba(0, 255, 255, 0.3));
  animation: float 3s ease-in-out infinite;
}

@keyframes float {
  0%, 100% {
    transform: translateY(0px);
  }
  50% {
    transform: translateY(-10px);
  }
}

.empty-title {
  font-size: 1.8rem;
  color: #00eaff;
  margin-bottom: 12px;
}

.empty-message {
  font-size: 1.1rem;
  color: #b0d8e5;
  margin-bottom: 24px;
}

.empty-action-btn {
  padding: 12px 28px;
  background: linear-gradient(135deg, rgba(0, 255, 255, 0.2), rgba(0, 188, 212, 0.2));
  border: 2px solid rgba(0, 255, 255, 0.4);
  border-radius: 10px;
  color: #00eaff;
  font-size: 1rem;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.3s ease;
}

.empty-action-btn:hover {
  background: linear-gradient(135deg, rgba(0, 255, 255, 0.3), rgba(0, 188, 212, 0.3));
  border-color: rgba(0, 255, 255, 0.6);
  box-shadow: 0 0 20px rgba(0, 255, 255, 0.3);
  transform: translateY(-2px);
}

/* Professional Table */
.table-container {
  background: rgba(0, 0, 0, 0.3);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 12px;
  overflow: hidden;
  margin-top: 20px;
}

.professional-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.9rem;
}

.professional-table thead {
  background: rgba(0, 255, 255, 0.08);
  border-bottom: 2px solid rgba(0, 255, 255, 0.2);
}

.professional-table th {
  padding: 16px 20px;
  text-align: left;
  font-weight: 700;
  color: #eafaff;
  font-size: 0.85rem;
  text-transform: uppercase;
  letter-spacing: 0.8px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}

.professional-table tbody tr {
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  transition: all 0.2s ease;
}

.professional-table tbody tr:hover {
  background: rgba(0, 255, 255, 0.05);
}

.professional-table td {
  padding: 16px 20px;
  color: #b0d8e5;
  vertical-align: middle;
}

.timestamp-cell {
  min-width: 140px;
}

.timestamp-primary {
  font-weight: 600;
  color: #eafaff;
  font-size: 0.9rem;
  margin-bottom: 4px;
}

.timestamp-secondary {
  font-size: 0.75rem;
  color: #7db1c5;
}

.fruit-cell {
  min-width: 150px;
}

.fruit-cell-content {
  display: flex;
  align-items: center;
  gap: 10px;
}

.fruit-icon {
  font-size: 1.5rem;
}

.fruit-name-text {
  font-weight: 600;
  color: #eafaff;
}

.freshness-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 6px;
  font-size: 0.85rem;
  font-weight: 600;
}

.badge-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  display: inline-block;
}

.freshness-badge.badge-fresh .badge-dot {
  background: #4ade80;
  box-shadow: 0 0 8px rgba(74, 222, 128, 0.5);
}

.freshness-badge.badge-not-fresh .badge-dot {
  background: #f87171;
  box-shadow: 0 0 8px rgba(248, 113, 113, 0.5);
}

.freshness-badge.badge-mixed .badge-dot {
  background: #fbbf24;
  box-shadow: 0 0 8px rgba(251, 191, 36, 0.5);
}

.confidence-cell {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 150px;
}

.confidence-bar-wrapper {
  flex: 1;
  height: 8px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 4px;
  overflow: hidden;
  max-width: 100px;
}

.confidence-bar-professional {
  height: 100%;
  border-radius: 4px;
  transition: width 0.3s ease;
}

.confidence-bar-professional.confidence-excellent {
  background: linear-gradient(90deg, #4ade80, #22c55e);
}

.confidence-bar-professional.confidence-good {
  background: linear-gradient(90deg, #00eaff, #00bcd4);
}

.confidence-bar-professional.confidence-fair {
  background: linear-gradient(90deg, #fbbf24, #f59e0b);
}

.confidence-bar-professional.confidence-low {
  background: linear-gradient(90deg, #f87171, #ef4444);
}

.confidence-value {
  font-weight: 700;
  color: #eafaff;
  font-size: 0.85rem;
  min-width: 45px;
  text-align: right;
}

.table-action-btn {
  width: 32px;
  height: 32px;
  border-radius: 6px;
  border: 1px solid rgba(255, 0, 0, 0.2);
  background: rgba(255, 0, 0, 0.1);
  color: #ffaaaa;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
  padding: 0;
}

.table-action-btn:hover {
  background: rgba(255, 0, 0, 0.2);
  border-color: rgba(255, 0, 0, 0.4);
  transform: scale(1.1);
}

.action-icon {
  font-size: 0.9rem;
}

/* Enhanced Grid Cards */
.fruit-icon-wrapper {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  background: rgba(0, 255, 255, 0.1);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.fruit-emoji {
  font-size: 2rem;
  filter: drop-shadow(0 0 8px rgba(0, 255, 255, 0.3));
}

.fruit-time {
  font-size: 0.75rem;
  color: #7db1c5;
  margin-top: 2px;
}

.confidence-display {
  display: flex;
  align-items: center;
  gap: 12px;
  flex: 1;
}

.confidence-bar.confidence-excellent {
  background: linear-gradient(90deg, #4ade80, #22c55e);
}

.confidence-bar.confidence-good {
  background: linear-gradient(90deg, #00eaff, #00bcd4);
}

.confidence-bar.confidence-fair {
  background: linear-gradient(90deg, #fbbf24, #f59e0b);
}

.confidence-bar.confidence-low {
  background: linear-gradient(90deg, #f87171, #ef4444);
}

/* Enhanced Badges */
.info-value.badge-fresh,
.info-value.badge-not-fresh,
.info-value.badge-mixed {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 6px;
  font-size: 0.85rem;
  font-weight: 600;
}

.info-value.badge-fresh {
  color: #4ade80;
  background: rgba(74, 222, 128, 0.15);
  border: 1px solid rgba(74, 222, 128, 0.3);
}

.info-value.badge-not-fresh {
  color: #f87171;
  background: rgba(248, 113, 113, 0.15);
  border: 1px solid rgba(248, 113, 113, 0.3);
}

.info-value.badge-mixed {
  color: #fbbf24;
  background: rgba(251, 191, 36, 0.15);
  border: 1px solid rgba(251, 191, 36, 0.3);
}

/* Enhanced Empty State */
.empty-icon-wrapper {
  width: 100px;
  height: 100px;
  border-radius: 50%;
  background: rgba(0, 255, 255, 0.1);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 24px;
  border: 2px solid rgba(0, 255, 255, 0.2);
}

.empty-icon {
  font-size: 3rem;
  filter: drop-shadow(0 0 15px rgba(0, 255, 255, 0.3));
}

.empty-action-btn {
  display: flex;
  align-items: center;
  gap: 8px;
}

/* Responsive */
@media (max-width: 768px) {
  .history-section {
    padding: 20px;
    margin-top: 80px;
  }

  .history-header {
    flex-direction: column;
    align-items: stretch;
  }

  .header-actions {
    justify-content: flex-start;
  }

  .history-title {
    font-size: 1.8rem;
  }

  .professional-table {
    font-size: 0.8rem;
  }

  .professional-table th,
  .professional-table td {
    padding: 12px 10px;
  }

  .timestamp-cell,
  .fruit-cell {
    min-width: auto;
  }

  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .view-toggle-group {
    width: 100%;
    justify-content: space-between;
  }

  .history-grid {
    grid-template-columns: 1fr;
  }

  .controls-bar {
    flex-direction: column;
    align-items: stretch;
  }

  .filter-group {
    width: 100%;
  }

  .filter-select {
    flex: 1;
  }
}
</style>
