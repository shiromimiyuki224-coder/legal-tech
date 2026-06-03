<template>
  <div class="h-full overflow-y-auto p-8 space-y-8 animate-fade-in">
    <!-- 顶部用户信息卡片 -->
    <div class="glass rounded-2xl p-8 flex flex-col md:flex-row items-center gap-8 border border-cyan-500/20 shadow-[0_0_30px_rgba(34,211,238,0.1)]">
      <!-- 头像 -->
      <div class="relative">
        <div class="w-24 h-24 rounded-full bg-gradient-to-br from-cyan-400 to-blue-600 p-1 shadow-[0_0_20px_rgba(34,211,238,0.5)]">
          <img
            :src="`https://ui-avatars.com/api/?name=${encodeURIComponent(user?.username || 'User')}&background=0D8ABC&color=fff&size=128`"
            class="w-full h-full rounded-full bg-slate-900 object-cover"
          />
        </div>
        <div class="absolute -bottom-1 -right-1 w-6 h-6 bg-green-500 rounded-full border-2 border-slate-900 flex items-center justify-center">
          <div class="w-2 h-2 bg-white rounded-full"></div>
        </div>
      </div>

      <!-- 用户信息 -->
      <div class="flex-1 text-center md:text-left">
        <h1 class="text-2xl font-bold text-white mb-1">{{ user?.username || '用户' }}</h1>
        <p class="text-cyan-400 text-sm mb-1">{{ user?.email || '' }}</p>
        <p class="text-slate-500 text-xs">{{ $t('memberSince') }} {{ memberSince }}</p>
      </div>

      <!-- 统计数字 -->
      <div class="grid grid-cols-3 gap-4">
        <div class="glass rounded-xl p-4 text-center border border-cyan-500/10">
          <div class="text-2xl font-bold text-cyan-400">{{ stats.total }}</div>
          <div class="text-xs text-slate-400 mt-1">{{ $t('totalContracts') }}</div>
        </div>
        <div class="glass rounded-xl p-4 text-center border border-amber-500/10">
          <div class="text-2xl font-bold text-amber-400">{{ stats.pending }}</div>
          <div class="text-xs text-slate-400 mt-1">{{ $t('pendingReview') }}</div>
        </div>
        <div class="glass rounded-xl p-4 text-center border border-green-500/10">
          <div class="text-2xl font-bold text-green-400">{{ stats.completed }}</div>
          <div class="text-xs text-slate-400 mt-1">{{ $t('completed') }}</div>
        </div>
      </div>
    </div>

    <!-- 合同列表 -->
    <div class="glass rounded-2xl border border-cyan-500/20 overflow-hidden">
      <div class="p-6 border-b border-cyan-500/20 flex items-center justify-between">
        <h2 class="text-lg font-bold text-white flex items-center gap-2">
          <FileText class="w-5 h-5 text-cyan-400" />
          {{ $t('myContracts') }}
        </h2>
        <button
          @click="$emit('navigate', 'review')"
          class="px-4 py-2 bg-gradient-to-r from-cyan-500 to-blue-600 text-white text-sm rounded-xl hover:shadow-[0_0_20px_rgba(34,211,238,0.4)] transition-all"
        >
          + {{ $t('uploadContract') }}
        </button>
      </div>

      <!-- 加载状态 -->
      <div v-if="loading" class="p-12 text-center">
        <Loader2 class="w-8 h-8 text-cyan-400 animate-spin mx-auto mb-4" />
        <p class="text-slate-400 text-sm">{{ $t('loading') }}</p>
      </div>

      <!-- 空状态 -->
      <div v-else-if="contracts.length === 0" class="p-12 text-center">
        <FileX class="w-16 h-16 text-slate-600 mx-auto mb-4" />
        <p class="text-slate-400 mb-2">{{ $t('noContracts') }}</p>
        <p class="text-slate-500 text-sm">{{ $t('uploadHint') }}</p>
      </div>

      <!-- 合同列表 -->
      <div v-else class="divide-y divide-slate-800/50">
        <div
          v-for="contract in contracts"
          :key="contract.id"
          class="p-5 hover:bg-slate-800/30 transition-all duration-300 group cursor-pointer"
          @click="$emit('navigate', 'chat')"
        >
          <div class="flex items-center gap-4">
            <!-- 文件图标 -->
            <div class="w-10 h-10 rounded-lg flex items-center justify-center shrink-0"
                 :class="getFileIconBg(contract.filename)">
              <FileText class="w-5 h-5" :class="getFileIconColor(contract.filename)" />
            </div>

            <!-- 文件信息 -->
            <div class="flex-1 min-w-0">
              <p class="text-sm font-medium text-white truncate">{{ contract.filename }}</p>
              <p class="text-xs text-slate-500 mt-0.5">
                {{ formatDate(contract.created_at) }}
                <span class="mx-2">·</span>
                {{ formatFileSize(contract.file_size) }}
              </p>
            </div>

            <!-- 风险标签 -->
            <div class="shrink-0">
              <span
                v-if="contract.risk_level"
                class="px-3 py-1 rounded-full text-xs font-medium"
                :class="getRiskBadgeClass(contract.risk_level)"
              >
                {{ getRiskLabel(contract.risk_level) }}
              </span>
              <span v-else class="px-3 py-1 rounded-full text-xs font-medium bg-slate-700/50 text-slate-400">
                {{ $t('pending') }}
              </span>
            </div>

            <!-- 操作按钮 -->
            <button
              @click.stop="deleteContract(contract.id)"
              class="p-2 rounded-lg text-slate-500 hover:text-red-400 hover:bg-red-500/10 transition-all opacity-0 group-hover:opacity-100"
              :title="$t('delete')"
            >
              <Trash2 class="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- 账号信息卡片 -->
    <div class="glass rounded-2xl border border-cyan-500/20 p-6">
      <h2 class="text-lg font-bold text-white mb-4 flex items-center gap-2">
        <User class="w-5 h-5 text-cyan-400" />
        {{ $t('accountInfo') }}
      </h2>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
        <div class="flex justify-between py-2 border-b border-slate-800/50">
          <span class="text-slate-400">{{ $t('username') }}</span>
          <span class="text-white">{{ user?.username }}</span>
        </div>
        <div class="flex justify-between py-2 border-b border-slate-800/50">
          <span class="text-slate-400">{{ $t('email') }}</span>
          <span class="text-white">{{ user?.email }}</span>
        </div>
        <div class="flex justify-between py-2 border-b border-slate-800/50">
          <span class="text-slate-400">{{ $t('userId') }}</span>
          <span class="text-slate-500 font-mono text-xs">{{ user?.id }}</span>
        </div>
        <div class="flex justify-between py-2 border-b border-slate-800/50">
          <span class="text-slate-400">{{ $t('registerDate') }}</span>
          <span class="text-white">{{ memberSince }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { FileText, Loader2, FileX, Trash2, User } from 'lucide-vue-next'
import { fetchContracts, deleteContract as apiDeleteContract } from '../lib/api.js'

const props = defineProps({
  language: { type: String, default: 'zh' }
})

defineEmits(['navigate'])

const user = ref(null)
const contracts = ref([])
const loading = ref(true)

const stats = computed(() => ({
  total: contracts.value.length,
  pending: contracts.value.filter(c => !c.risk_level || c.risk_level === '未知').length,
  completed: contracts.value.filter(c => c.risk_level && c.risk_level !== '未知').length
}))

const memberSince = computed(() => {
  if (!user.value?.created_at) return '—'
  return new Date(user.value.created_at).toLocaleDateString('zh-CN', {
    year: 'numeric', month: 'long', day: 'numeric'
  })
})

const $t = (key) => {
  const zh = {
    memberSince: '注册于',
    totalContracts: '合同总数',
    pendingReview: '待审查',
    completed: '已完成',
    myContracts: '我的合同',
    uploadContract: '上传合同',
    loading: '加载中...',
    noContracts: '暂无合同记录',
    uploadHint: '点击"上传合同"开始使用',
    pending: '待处理',
    delete: '删除',
    accountInfo: '账号信息',
    username: '用户名',
    email: '邮箱',
    userId: '用户ID',
    registerDate: '注册日期',
    confirmDelete: '确定要删除这份合同吗？',
    deleteFailed: '删除失败'
  }
  const en = {
    memberSince: 'Member since',
    totalContracts: 'Total',
    pendingReview: 'Pending',
    completed: 'Done',
    myContracts: 'My Contracts',
    uploadContract: 'Upload Contract',
    loading: 'Loading...',
    noContracts: 'No contracts yet',
    uploadHint: 'Click "Upload Contract" to get started',
    pending: 'Pending',
    delete: 'Delete',
    accountInfo: 'Account Info',
    username: 'Username',
    email: 'Email',
    userId: 'User ID',
    registerDate: 'Registered',
    confirmDelete: 'Delete this contract?',
    deleteFailed: 'Delete failed'
  }
  const dict = props.language === 'en' ? en : zh
  return dict[key] || key
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  return d.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
}

const formatFileSize = (bytes) => {
  if (!bytes) return '—'
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}

const getFileIconBg = (filename) => {
  if (filename?.endsWith('.pdf')) return 'bg-red-500/10'
  if (filename?.endsWith('.docx')) return 'bg-blue-500/10'
  return 'bg-slate-500/10'
}

const getFileIconColor = (filename) => {
  if (filename?.endsWith('.pdf')) return 'text-red-400'
  if (filename?.endsWith('.docx')) return 'text-blue-400'
  return 'text-slate-400'
}

const getRiskBadgeClass = (level) => {
  if (level === '高风险' || level === 'high') return 'bg-red-500/20 text-red-400 border border-red-500/30'
  if (level === '中风险' || level === 'medium') return 'bg-amber-500/20 text-amber-400 border border-amber-500/30'
  if (level === '低风险' || level === 'low') return 'bg-green-500/20 text-green-400 border border-green-500/30'
  return 'bg-slate-700/50 text-slate-400'
}

const getRiskLabel = (level) => {
  if (level === 'high') return '高风险'
  if (level === 'medium') return '中风险'
  if (level === 'low') return '低风险'
  return level
}

const loadData = async () => {
  loading.value = true
  try {
    const { getUser } = await import('../lib/api.js')
    user.value = getUser()
    contracts.value = await fetchContracts()
  } catch (e) {
    console.error('加载数据失败:', e)
  } finally {
    loading.value = false
  }
}

const deleteContract = async (id) => {
  if (!confirm($t('confirmDelete'))) return
  try {
    await apiDeleteContract(id)
    contracts.value = contracts.value.filter(c => c.id !== id)
  } catch (e) {
    alert($t('deleteFailed'))
  }
}

onMounted(loadData)
</script>
