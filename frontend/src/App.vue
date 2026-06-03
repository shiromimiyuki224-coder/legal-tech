<template>
  <!-- 未登录时显示登录页面 -->
  <LoginView v-if="!isLoggedIn" @login-success="handleLoginSuccess" />
  
  <!-- 已登录时显示主应用 -->
  <template v-else>
    <!-- 动态背景 -->
    <div class="ambient-bg" :class="{ 'light-mode': !isDarkMode }">
      <div class="orb-1"></div>
      <div class="orb-2"></div>
    </div>

    <div class="flex w-full h-screen p-4 gap-4" :class="{ 'light-mode': !isDarkMode }">
      <!-- 左侧导航栏 -->
      <Sidebar 
        :navItems="navItems" 
        :currentView="currentView" 
        @navigate="currentView = $event" 
        :isDarkMode="isDarkMode"
        :language="language"
        :user="currentUser"
        @toggle-dark-mode="isDarkMode = !isDarkMode"
        @toggle-language="language = language === 'zh' ? 'en' : 'zh'"
        @logout="handleLogout"
      />

      <!-- 主内容区 -->
      <main class="flex-1 h-full flex flex-col relative z-10 overflow-y-auto scrollbar-thin scrollbar-thumb-cyan-500 scrollbar-track-slate-800">
        <div 
          class="animate-fade-in slide-up" 
          :key="currentView + language"
        >
          <DashboardView v-if="currentView === 'dashboard'" :language="language" />
          <ReviewView v-else-if="currentView === 'review' " 
            @rewrite-clause="handleRewriteClause" 
            :language="language"
          />
          <ChatView v-else-if="currentView === 'chat'" :language="language" />
          <MarketView v-else-if="currentView === 'market'" :language="language" />
          <MonitorView v-else-if="currentView === 'monitor'" :language="language" />
          <ProfileView v-else-if="currentView === 'profile'" :language="language" @navigate="currentView = $event" />
        </div>
      </main>
    </div>
  </template>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import Sidebar from './components/Sidebar.vue'
import LoginView from './views/LoginView.vue'
import DashboardView from './views/DashboardView.vue'
import ReviewView from './views/ReviewView.vue'
import ChatView from './views/ChatView.vue'
import MarketView from './views/MarketView.vue'
import MonitorView from './views/MonitorView.vue'
import ProfileView from './views/ProfileView.vue'
import { getToken, getUser, fetchMe, logout as apiLogout } from './lib/api.js'

const isLoggedIn = ref(false)
const currentUser = ref(null)
const currentView = ref('dashboard')
const isDarkMode = ref(true)
const language = ref('zh')

// 页面加载时检查登录状态
onMounted(async () => {
  const token = getToken()
  if (token) {
    const user = await fetchMe()
    if (user) {
      isLoggedIn.value = true
      currentUser.value = user
    }
  }
})

const navItems = computed(() => {
  if (language.value === 'zh') {
    return [
      { id: 'dashboard', name: '全局仪表盘', icon: 'layout-dashboard' },
      { id: 'review', name: '智能审查Agent', icon: 'file-search' },
      { id: 'chat', name: '自然语言审查', icon: 'message-square-text', badge: true },
      { id: 'market', name: '规则Playbook', icon: 'shopping-cart' },
      { id: 'monitor', name: '履约中台监控', icon: 'shield-check' }
    ]
  } else {
    return [
      { id: 'dashboard', name: 'Dashboard', icon: 'layout-dashboard' },
      { id: 'review', name: 'AI Review Agent', icon: 'file-search' },
      { id: 'chat', name: 'Chat Review', icon: 'message-square-text', badge: true },
      { id: 'market', name: 'Playbook Market', icon: 'shopping-cart' },
      { id: 'monitor', name: 'Contract Monitor', icon: 'shield-check' }
    ]
  }
})

const handleLoginSuccess = (user) => {
  currentUser.value = user || getUser()
  isLoggedIn.value = true
}

const handleLogout = () => {
  apiLogout()
  isLoggedIn.value = false
  currentUser.value = null
  currentView.value = 'dashboard'
}

const handleRewriteClause = (data) => {
  console.log('Rewriting clause:', data)
}
</script>
