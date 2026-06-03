<template>
  <aside class="glass rounded-2xl w-64 flex flex-col h-full shrink-0 z-10 relative">
    <div class="p-6 flex items-center gap-3 border-b border-cyan-500/20">
      <div class="w-8 h-8 rounded-lg bg-gradient-to-br from-cyan-400 to-blue-600 flex items-center justify-center shadow-[0_0_15px_rgba(34,211,238,0.5)]">
        <Scale class="w-5 h-5 text-white" />
      </div>
      <h1 class="text-xl font-bold tracking-wider text-transparent bg-clip-text bg-gradient-to-r from-cyan-300 to-blue-400">LegalAI</h1>
    </div>
    
    <nav class="flex-1 p-4 space-y-2 overflow-y-auto">
      <button 
        v-for="nav in navItems" 
        :key="nav.id" 
        @click="$emit('navigate', nav.id)"
        :class="[
          'w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-300 text-sm font-medium',
          currentView === nav.id 
            ? 'bg-gradient-to-r from-cyan-500/20 to-blue-500/10 border border-cyan-400/30 text-cyan-300 shadow-[inset_2px_0_0_rgba(34,211,238,1)]' 
            : 'text-slate-400 hover:text-cyan-200 hover:bg-slate-800/50 hover:translate-x-1'
        ]">
        <component :is="getIcon(nav.icon)" class="w-5 h-5" />
        {{ nav.name }}
        <span v-if="nav.badge" class="ml-auto text-[10px] bg-cyan-500/20 text-cyan-300 px-2 py-0.5 rounded-full border border-cyan-500/30">Beta</span>
      </button>
    </nav>

    <div class="p-4 border-t border-cyan-500/20 relative" ref="userMenuContainer">
      <div class="flex gap-2 mb-4">
        <button 
          @click="$emit('toggle-dark-mode')"
          class="flex-1 glass glass-hover p-3 rounded-xl flex items-center justify-center gap-2 transition-all"
        >
          <Moon v-if="isDarkMode" class="w-4 h-4 text-slate-300" />
          <Sun v-else class="w-4 h-4 text-amber-400" />
          <span class="text-xs font-medium text-slate-300">{{ isDarkMode ? '暗色' : '亮色' }}</span>
        </button>
        <button 
          @click="$emit('toggle-language')"
          class="flex-1 glass glass-hover p-3 rounded-xl flex items-center justify-center gap-2 transition-all"
        >
          <Globe class="w-4 h-4 text-slate-300" />
          <span class="text-xs font-medium text-slate-300">{{ language === 'zh' ? '中文' : 'English' }}</span>
        </button>
      </div>
      <div class="flex items-center justify-between gap-2">
        <div
          @click="showMenu = !showMenu"
          class="glass glass-hover p-4 rounded-xl flex items-center gap-3 cursor-pointer flex-1 relative"
        >
          <img :src="`https://ui-avatars.com/api/?name=${encodeURIComponent(user?.username || 'User')}&background=0D8ABC&color=fff`" alt="User" class="w-10 h-10 rounded-full border border-cyan-500/50">
          <div class="min-w-0">
            <p class="text-sm font-semibold text-slate-200 truncate">{{ user?.username || (language === 'zh' ? '法务总监' : 'Legal Director') }}</p>
            <p class="text-xs text-cyan-400 truncate">{{ user?.email || 'Tencent Cloud' }}</p>
          </div>

          <!-- 下拉菜单 -->
          <transition name="dropdown">
            <div
              v-if="showMenu"
              class="absolute left-0 right-0 bottom-full mb-2 glass rounded-xl border border-cyan-500/20 shadow-2xl z-50 overflow-hidden"
            >
              <button
                @click.stop="$emit('navigate', 'profile'); showMenu = false"
                class="w-full flex items-center gap-3 px-4 py-3 text-sm text-slate-200 hover:bg-cyan-500/10 transition-all"
              >
                <User class="w-4 h-4 text-cyan-400" />
                {{ language === 'zh' ? '个人主页' : 'Profile' }}
              </button>
              <div class="h-px bg-slate-700/50 mx-3"></div>
              <button
                @click.stop="$emit('logout'); showMenu = false"
                class="w-full flex items-center gap-3 px-4 py-3 text-sm text-red-400 hover:bg-red-500/10 transition-all"
              >
                <LogOut class="w-4 h-4" />
                {{ language === 'zh' ? '退出登录' : 'Logout' }}
              </button>
            </div>
          </transition>
        </div>
        <!-- 退出按钮保留做快捷方式 -->
        <button
          @click="$emit('logout')"
          class="p-3 rounded-xl bg-red-500/10 hover:bg-red-500/20 text-red-400 hover:text-red-300 transition-all shrink-0"
          :title="language === 'zh' ? '退出登录' : 'Logout'"
        >
          <LogOut class="w-5 h-5" />
        </button>
      </div>
    </div>
  </aside>
</template>

<script setup>
import { 
  Scale, LayoutDashboard, FileSearch, MessageSquareText, 
  ShoppingCart, ShieldCheck, Moon, Sun, Globe, LogOut, User
} from 'lucide-vue-next'
import { ref, onMounted, onUnmounted } from 'vue'

const props = defineProps({
  navItems: Array,
  currentView: String,
  isDarkMode: Boolean,
  language: String,
  user: Object
})

defineEmits(['navigate', 'toggle-dark-mode', 'toggle-language', 'logout'])

const showMenu = ref(false)
const userMenuContainer = ref(null)

// 点击外部关闭菜单
const onClickOutside = (e) => {
  if (userMenuContainer.value && !userMenuContainer.value.contains(e.target)) {
    showMenu.value = false
  }
}
onMounted(() => document.addEventListener('click', onClickOutside))
onUnmounted(() => document.removeEventListener('click', onClickOutside))

const iconMap = {
  'layout-dashboard': LayoutDashboard,
  'file-search': FileSearch,
  'message-square-text': MessageSquareText,
  'shopping-cart': ShoppingCart,
  'shield-check': ShieldCheck
}

const getIcon = (name) => iconMap[name] || Scale
</script>
