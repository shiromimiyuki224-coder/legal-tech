<template>
  <div class="h-full overflow-y-auto pr-2 space-y-6 animate-fade-in pb-10 scrollbar-thin scrollbar-thumb-cyan-500 scrollbar-track-slate-800">
    <header class="flex justify-between items-center py-2">
      <div>
        <h2 class="text-2xl font-bold text-white mb-1">{{ language === 'zh' ? '全局合规洞察' : 'Global Compliance Insights' }}</h2>
        <p class="text-sm text-slate-400">{{ language === 'zh' ? '基于多模态大模型实时监控合同风险情况' : 'Real-time contract risk monitoring based on multimodal AI' }}</p>
      </div>
      <div class="flex gap-3">
        <button 
          @click="exportReport"
          class="glass glass-hover px-4 py-2 rounded-lg text-sm flex items-center gap-2 text-cyan-300 hover:bg-cyan-500/20 transition cursor-pointer"
        >
          <Download class="w-4 h-4" /> {{ language === 'zh' ? '导出报告' : 'Export Report' }}
        </button>
        <button 
          @click="viewDetails"
          class="glass glass-hover px-4 py-2 rounded-lg text-sm flex items-center gap-2 text-cyan-300 hover:bg-cyan-500/20 transition cursor-pointer"
        >
          <Eye class="w-4 h-4" /> {{ language === 'zh' ? '查看详情' : 'View Details' }}
        </button>
      </div>
    </header>

    <!-- 数据概览 -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
      <div v-for="stat in stats" :key="stat.title" class="glass glass-hover p-5 rounded-2xl relative overflow-hidden group transform hover:scale-105 transition-transform duration-300">
        <div class="absolute -right-4 -top-4 w-20 h-20 bg-cyan-500/10 rounded-full blur-xl group-hover:bg-cyan-500/20 transition-all"></div>
        <div class="flex justify-between items-start mb-4 relative z-10">
          <div :class="`p-2 rounded-lg bg-${stat.color}-500/20 text-${stat.color}-400 border border-${stat.color}-500/30`">
            <component :is="getIcon(stat.icon)" class="w-5 h-5" />
          </div>
          <span :class="`text-xs font-medium px-2 py-1 rounded bg-${stat.trendColor}-500/10 text-${stat.trendColor}-400`">{{stat.trend}}</span>
        </div>
        <h3 class="text-3xl font-bold text-white mb-1 relative z-10">{{ stat.value }}</h3>
        <p class="text-sm text-slate-400 relative z-10">{{ stat.title }}</p>
      </div>
    </div>

    <!-- 新增：合同类型分布 -->
    <div class="glass p-6 rounded-2xl">
      <h3 class="text-lg font-semibold text-white flex items-center gap-2 mb-6">
        <PieChart class="w-5 h-5 text-cyan-400" /> {{ language === 'zh' ? '合同类型分布' : 'Contract Type Distribution' }}
      </h3>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div class="flex justify-center items-center">
          <div class="w-64 h-64 relative">
            <div class="absolute inset-0 flex items-center justify-center">
              <div class="text-center">
                <div class="text-3xl font-bold text-white">5</div>
                <div class="text-xs text-slate-400">{{ language === 'zh' ? '合同类型' : 'Contract Types' }}</div>
              </div>
            </div>
            <svg class="w-full h-full" viewBox="0 0 100 100">
              <circle cx="50" cy="50" r="45" fill="none" stroke="rgba(34,211,238,0.1)" stroke-width="8" />
              <circle cx="50" cy="50" r="45" fill="none" stroke="#22d3ee" stroke-width="8" stroke-dasharray="283" stroke-dashoffset="0" transform="rotate(-90 50 50)" />
              <circle cx="50" cy="50" r="45" fill="none" stroke="#3b82f6" stroke-width="8" stroke-dasharray="283" stroke-dashoffset="113" transform="rotate(-90 50 50)" />
              <circle cx="50" cy="50" r="45" fill="none" stroke="#10b981" stroke-width="8" stroke-dasharray="283" stroke-dashoffset="198" transform="rotate(-90 50 50)" />
              <circle cx="50" cy="50" r="45" fill="none" stroke="#f59e0b" stroke-width="8" stroke-dasharray="283" stroke-dashoffset="248" transform="rotate(-90 50 50)" />
              <circle cx="50" cy="50" r="45" fill="none" stroke="#ef4444" stroke-width="8" stroke-dasharray="283" stroke-dashoffset="270" transform="rotate(-90 50 50)" />
            </svg>
          </div>
        </div>
        <div class="space-y-3">
          <div v-for="(type, index) in contractTypes" :key="index" class="flex items-center gap-3">
            <div :class="`w-3 h-3 rounded-full ${type.color}`"></div>
            <div class="flex-1">
              <div class="flex justify-between text-sm mb-1">
                <span class="text-slate-300">{{ type.name }}</span>
                <span class="text-slate-400">{{ type.percentage }}</span>
              </div>
              <div class="h-2 w-full bg-slate-800 rounded-full overflow-hidden">
                <div :class="`h-full rounded-full ${type.color}`" :style="`width: ${type.percentage}`"></div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- 条款偏离度雷达图 -->
      <div class="glass p-6 rounded-2xl">
        <div class="flex justify-between items-center mb-6">
          <h3 class="text-lg font-semibold text-white flex items-center gap-2">
            <Target class="w-5 h-5 text-purple-400" /> {{ language === 'zh' ? '条款偏离度雷达图' : 'Clause Deviation Radar' }}
          </h3>
        </div>
        <div class="flex justify-center items-center">
          <svg viewBox="0 0 400 400" class="w-full max-w-sm">
            <!-- 雷达网格 -->
            <g stroke="rgba(148, 163, 184, 0.15)" fill="none" stroke-width="1">
              <polygon points="200,40 340,120 340,280 200,360 60,280 60,120" />
              <polygon points="200,80 300,140 300,260 200,320 100,260 100,140" />
              <polygon points="200,120 260,160 260,240 200,280 140,240 140,160" />
              <polygon points="200,160 220,180 220,220 200,240 180,220 180,180" />
            </g>
            <!-- 坐标轴 -->
            <g stroke="rgba(148, 163, 184, 0.2)" stroke-width="1">
              <line x1="200" y1="40" x2="200" y2="200" />
              <line x1="340" y1="120" x2="200" y2="200" />
              <line x1="340" y1="280" x2="200" y2="200" />
              <line x1="200" y1="360" x2="200" y2="200" />
              <line x1="60" y1="280" x2="200" y2="200" />
              <line x1="60" y1="120" x2="200" y2="200" />
            </g>
            <!-- 雷达数据多边形 -->
            <polygon 
              :points="radarPoints" 
              fill="rgba(168, 85, 247, 0.2)" 
              stroke="rgba(168, 85, 247, 0.8)" 
              stroke-width="2"
              class="animate-pulse"
            />
            <!-- 数据点 -->
            <circle v-for="(p, i) in radarPointList" :key="i" :cx="p.x" :cy="p.y" r="5" fill="rgba(168, 85, 247, 1)" />
            <!-- 标签 -->
            <text x="200" y="25" text-anchor="middle" fill="#e2e8f0" font-size="11">{{ language === 'zh' ? '违约责任' : 'Liability' }}</text>
            <text x="355" y="125" text-anchor="start" fill="#e2e8f0" font-size="11">{{ language === 'zh' ? '付款周期' : 'Payment' }}</text>
            <text x="355" y="285" text-anchor="start" fill="#e2e8f0" font-size="11">{{ language === 'zh' ? '知识产权' : 'IP Rights' }}</text>
            <text x="200" y="380" text-anchor="middle" fill="#e2e8f0" font-size="11">{{ language === 'zh' ? '保密条款' : 'NDA' }}</text>
            <text x="45" y="285" text-anchor="end" fill="#e2e8f0" font-size="11">{{ language === 'zh' ? '管辖法院' : 'Jurisdiction' }}</text>
            <text x="45" y="125" text-anchor="end" fill="#e2e8f0" font-size="11">{{ language === 'zh' ? '免责条款' : 'Disclaimer' }}</text>
          </svg>
        </div>
      </div>

      <!-- 实时协作审查动态 -->
      <div class="glass p-6 rounded-2xl">
        <h3 class="text-lg font-semibold text-white flex items-center gap-2 mb-6">
          <Activity class="w-5 h-5 text-blue-400" /> {{ language === 'zh' ? '实时协作审查动态' : 'Real-time Collaboration' }}
        </h3>
        <div class="space-y-4 relative before:absolute before:inset-0 before:ml-5 before:-translate-x-px md:before:mx-auto md:before:translate-x-0 before:h-full before:w-0.5 before:bg-gradient-to-b before:from-transparent before:via-cyan-500/30 before:to-transparent">
          <div 
            v-for="(act, i) in activities" 
            :key="i" 
            class="relative flex items-center justify-between md:justify-normal md:odd:flex-row-reverse group is-active animate-fade-in"
            :style="{ animationDelay: i * 0.1 + 's' }"
          >
            <div class="flex items-center justify-center w-10 h-10 rounded-full border border-cyan-500/50 bg-slate-900 text-cyan-400 shadow-[0_0_10px_rgba(34,211,238,0.2)] shrink-0 md:order-1 md:group-odd:-translate-x-1/2 md:group-even:translate-x-1/2 z-10">
              <component :is="getIcon(act.icon)" class="w-4 h-4" />
            </div>
            <div class="glass glass-hover w-[calc(100%-4rem)] md:w-[calc(50%-2.5rem)] p-4 rounded-xl transform hover:translate-x-1 transition-transform">
              <div class="flex justify-between mb-1">
                <span class="text-sm font-semibold text-cyan-300">{{ act.user }}</span>
                <span class="text-xs text-slate-500">{{ language === 'zh' ? act.time : getTimeEn(act.time) }}</span>
              </div>
              <p class="text-xs text-slate-300">{{ act.desc }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 合规健康度和趋势分析 -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <!-- 合规健康度卡片 -->
      <div class="glass p-6 rounded-2xl lg:col-span-1">
        <h3 class="text-lg font-semibold text-white flex items-center gap-2 mb-6">
          <TrendingUp class="w-5 h-5 text-green-400" /> {{ language === 'zh' ? '合规健康度' : 'Compliance Health' }}
        </h3>
        <div class="flex flex-col items-center">
          <div class="relative w-48 h-48">
            <svg class="w-full h-full -rotate-90" viewBox="0 0 100 100">
              <circle cx="50" cy="50" r="40" fill="none" stroke="rgba(148,163,184,0.2)" stroke-width="8" />
              <circle cx="50" cy="50" r="40" fill="none" stroke="url(#healthGradient)" stroke-width="8" stroke-linecap="round" stroke-dasharray="251.2" :stroke-dashoffset="healthOffset" />
              <defs>
                <linearGradient id="healthGradient" x1="0%" y1="0%" x2="100%" y2="0%">
                  <stop offset="0%" stop-color="#22c55e" />
                  <stop offset="100%" stop-color="#84cc16" />
                </linearGradient>
              </defs>
            </svg>
            <div class="absolute inset-0 flex flex-col items-center justify-center">
              <span class="text-4xl font-bold text-white">{{ healthScore }}</span>
              <span class="text-sm text-green-400 mt-1">{{ language === 'zh' ? '分' : 'pts' }}</span>
            </div>
          </div>
          <div class="mt-4 grid grid-cols-2 gap-3 w-full text-center">
            <div class="bg-slate-800/50 p-3 rounded-lg">
              <p class="text-xs text-slate-400">{{ language === 'zh' ? '较上月' : 'vs Last Month' }}</p>
              <p class="text-lg font-bold text-green-400 flex items-center justify-center gap-1">
                <TrendingUp class="w-4 h-4" /> +8
              </p>
            </div>
            <div class="bg-slate-800/50 p-3 rounded-lg">
              <p class="text-xs text-slate-400">{{ language === 'zh' ? '风险数' : 'Risks' }}</p>
              <p class="text-lg font-bold text-orange-400 flex items-center justify-center gap-1">
                <TrendingDown class="w-4 h-4" /> 3
              </p>
            </div>
          </div>
        </div>
      </div>

      <!-- 月度趋势折线图 -->
      <div class="glass p-6 rounded-2xl lg:col-span-2">
        <h3 class="text-lg font-semibold text-white flex items-center gap-2 mb-6">
          <TrendingUp class="w-5 h-5 text-cyan-400" /> {{ language === 'zh' ? '月度趋势分析' : 'Monthly Trend Analysis' }}
        </h3>
        <div class="h-64 relative">
          <!-- 网格线 -->
          <svg class="absolute inset-0 w-full h-full" viewBox="0 0 600 200">
            <g stroke="rgba(148,163,184,0.1)" stroke-width="1">
              <line x1="50" y1="20" x2="50" y2="180" />
              <line x1="50" y1="60" x2="580" y2="60" />
              <line x1="50" y1="100" x2="580" y2="100" />
              <line x1="50" y1="140" x2="580" y2="140" />
              <line x1="50" y1="180" x2="580" y2="180" />
            </g>
            <!-- Y轴标签 -->
            <text x="40" y="25" text-anchor="end" fill="#94a3b8" font-size="10">100</text>
            <text x="40" y="65" text-anchor="end" fill="#94a3b8" font-size="10">75</text>
            <text x="40" y="105" text-anchor="end" fill="#94a3b8" font-size="10">50</text>
            <text x="40" y="145" text-anchor="end" fill="#94a3b8" font-size="10">25</text>
            <text x="40" y="185" text-anchor="end" fill="#94a3b8" font-size="10">0</text>
            <!-- 折线 -->
            <polyline 
              :points="trendLinePoints" 
              fill="none" 
              stroke="url(#lineGradient)" 
              stroke-width="3"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
            <!-- 区域填充 -->
            <polygon 
              :points="trendAreaPoints" 
              fill="url(#areaGradient)"
            />
            <!-- 数据点 -->
            <circle v-for="(p, i) in trendPointList" :key="i" :cx="p.x" :cy="p.y" r="5" fill="#22d3ee" stroke="#0ea5e9" stroke-width="2" />
            <defs>
              <linearGradient id="lineGradient" x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="0%" stop-color="#0ea5e9" />
                <stop offset="100%" stop-color="#8b5cf6" />
              </linearGradient>
              <linearGradient id="areaGradient" x1="0%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" stop-color="rgba(139,92,246,0.3)" />
                <stop offset="100%" stop-color="rgba(139,92,246,0)" />
              </linearGradient>
            </defs>
          </svg>
          <!-- X轴标签 -->
          <div class="absolute bottom-0 left-12 right-4 flex justify-between text-xs text-slate-400">
            <span v-for="(month, index) in months" :key="index">{{ language === 'zh' ? month.name : month.nameEn }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick } from 'vue'
import { 
  Download, Radar as RadarIcon, Activity, Files, AlertTriangle, 
  Clock, CheckCircle, User, Bot, Check, Eye, ChevronDown, ChevronUp, PieChart, TrendingUp, TrendingDown, Target
} from 'lucide-vue-next'

const props = defineProps({
  language: {
    type: String,
    default: 'zh'
  }
})

const iconMap = { files: Files, 'alert-triangle': AlertTriangle, clock: Clock, 'check-circle': CheckCircle, user: User, bot: Bot, check: Check }
const getIcon = (name) => iconMap[name] || Files

const getRiskColor = (level) => {
  if (level === '高') return 'bg-gradient-to-r from-red-600 to-red-400'
  if (level === '中') return 'bg-gradient-to-r from-orange-600 to-orange-400'
  return 'bg-gradient-to-r from-green-600 to-green-400'
}

const showRiskDetails = ref(false)

const stats = computed(() => {
  if (props.language === 'zh') {
    return [
      { title: '本月处理合同', value: '1,284', trend: '+12%', trendColor: 'green', icon: 'files', color: 'blue' },
      { title: '拦截高危风险', value: '156', trend: '降低4%', trendColor: 'orange', icon: 'alert-triangle', color: 'red' },
      { title: '平均审查耗时', value: '4.2m', trend: '-80%', trendColor: 'green', icon: 'clock', color: 'cyan' },
      { title: 'Playbook 覆盖率', value: '94%', trend: '优', trendColor: 'cyan', icon: 'check-circle', color: 'green' }
    ]
  } else {
    return [
      { title: 'Contracts Processed', value: '1,284', trend: '+12%', trendColor: 'green', icon: 'files', color: 'blue' },
      { title: 'High Risks Blocked', value: '156', trend: '-4%', trendColor: 'orange', icon: 'alert-triangle', color: 'red' },
      { title: 'Avg. Review Time', value: '4.2m', trend: '-80%', trendColor: 'green', icon: 'clock', color: 'cyan' },
      { title: 'Playbook Coverage', value: '94%', trend: 'Excellent', trendColor: 'cyan', icon: 'check-circle', color: 'green' }
    ]
  }
})

const risks = ref([
  { name: '违约责任不均等', score: 85, level: '高' },
  { name: '付款周期过长', score: 62, level: '中' },
  { name: '知识产权归属', score: 45, level: '低' },
  { name: '保密条款缺失', score: 92, level: '高' },
  { name: '管辖法院不便', score: 30, level: '低' }
])

const activities = ref([
  { user: '张律师 (外部)', time: '10分钟前', desc: '在《数据共享协议》中标注了数据出境合规风险，并@了李法务。', icon: 'user' },
  { user: 'AI Agent', time: '半小时前', desc: '自动完成了 5 份标准采购合同的合规排查，未发现异常。', icon: 'bot' },
  { user: '王总监', time: '2小时前', desc: '批准了《SaaS订阅服务条款》的新版 Playbook 规则。', icon: 'check' }
])

const contractTypes = ref([
  { name: '服务合同', percentage: '40%', color: 'bg-cyan-500' },
  { name: '采购合同', percentage: '25%', color: 'bg-blue-500' },
  { name: '劳动合同', percentage: '15%', color: 'bg-green-500' },
  { name: '保密协议', percentage: '10%', color: 'bg-yellow-500' },
  { name: '其他合同', percentage: '10%', color: 'bg-red-500' }
])

const months = ref([
  { name: '1月', nameEn: 'Jan', value: 30 },
  { name: '2月', nameEn: 'Feb', value: 45 },
  { name: '3月', nameEn: 'Mar', value: 60 },
  { name: '4月', nameEn: 'Apr', value: 85 },
  { name: '5月', nameEn: 'May', value: 75 },
  { name: '6月', nameEn: 'Jun', value: 90 },
  { name: '7月', nameEn: 'Jul', value: 65 },
  { name: '8月', nameEn: 'Aug', value: 70 },
  { name: '9月', nameEn: 'Sep', value: 80 },
  { name: '10月', nameEn: 'Oct', value: 95 },
  { name: '11月', nameEn: 'Nov', value: 85 },
  { name: '12月', nameEn: 'Dec', value: 100 }
])

// 雷达图数据（6个维度：违约责任、付款周期、知识产权、保密条款、管辖法院、免责条款）
const radarData = ref([0.85, 0.62, 0.45, 0.92, 0.30, 0.70])

// 计算雷达图多边形的点
const radarPoints = computed(() => {
  const center = { x: 200, y: 200 }
  const maxRadius = 160
  const angles = [
    -90, -30, 30, 90, 150, 210
  ]
  
  return radarData.value.map((val, i) => {
    const angle = angles[i] * Math.PI / 180
    const radius = val * maxRadius
    const x = center.x + radius * Math.cos(angle)
    const y = center.y + radius * Math.sin(angle)
    return `${x},${y}`
  }).join(' ')
})

const radarPointList = computed(() => {
  const center = { x: 200, y: 200 }
  const maxRadius = 160
  const angles = [-90, -30, 30, 90, 150, 210]
  
  return radarData.value.map((val, i) => {
    const angle = angles[i] * Math.PI / 180
    const radius = val * maxRadius
    return {
      x: center.x + radius * Math.cos(angle),
      y: center.y + radius * Math.sin(angle)
    }
  })
})

// 合规健康度
const healthScore = ref(82)
const healthOffset = computed(() => {
  return 251.2 * (1 - healthScore.value / 100)
})

// 趋势线数据
const trendData = ref([30, 45, 60, 85, 75, 90, 65, 70, 80, 95, 85, 100])

const trendLinePoints = computed(() => {
  const startX = 50
  const endX = 580
  const startY = 180
  const endY = 20
  const stepX = (endX - startX) / (trendData.value.length - 1)
  
  return trendData.value.map((val, i) => {
    const x = startX + i * stepX
    const y = startY - (val / 100) * (startY - endY)
    return `${x},${y}`
  }).join(' ')
})

const trendAreaPoints = computed(() => {
  const startX = 50
  const endX = 580
  const startY = 180
  const endY = 20
  const stepX = (endX - startX) / (trendData.value.length - 1)
  
  const points = trendData.value.map((val, i) => {
    const x = startX + i * stepX
    const y = startY - (val / 100) * (startY - endY)
    return `${x},${y}`
  })
  
  return `${points.join(' ')} ${endX},${startY} ${startX},${startY}`
})

const trendPointList = computed(() => {
  const startX = 50
  const endX = 580
  const startY = 180
  const endY = 20
  const stepX = (endX - startX) / (trendData.value.length - 1)
  
  return trendData.value.map((val, i) => {
    const x = startX + i * stepX
    const y = startY - (val / 100) * (startY - endY)
    return { x, y }
  })
})

const toggleRiskDetails = () => {
  showRiskDetails.value = !showRiskDetails.value
}

const getRiskNameEn = (name) => {
  const riskMap = {
    '违约责任不均等': 'Uneven Liability',
    '付款周期过长': 'Long Payment Cycle',
    '知识产权归属': 'IP Ownership',
    '保密条款缺失': 'Missing NDA',
    '管辖法院不便': 'Inconvenient Jurisdiction'
  }
  return riskMap[name] || name
}

const getRiskDescription = (name) => {
  const descMap = {
    '违约责任不均等': '合同中违约责任条款对我方过于严格，建议调整为对等责任。',
    '付款周期过长': '付款周期超过行业平均水平，可能影响现金流。',
    '知识产权归属': '知识产权归属条款可能影响我方后续产品开发。',
    '保密条款缺失': '缺少详细的保密条款，可能导致信息泄露风险。',
    '管辖法院不便': '管辖法院设置在对方所在地，可能增加诉讼成本。'
  }
  return descMap[name] || ''
}

const getRiskDescriptionEn = (name) => {
  const descMap = {
    '违约责任不均等': 'Liability clauses are too strict for our party,建议 adjust to reciprocal liability.',
    '付款周期过长': 'Payment cycle exceeds industry average, may affect cash flow.',
    '知识产权归属': 'IP ownership clauses may impact our subsequent product development.',
    '保密条款缺失': 'Missing detailed confidentiality clauses, may lead to information leakage risks.',
    '管辖法院不便': 'Jurisdiction set in the other party\'s location, may increase litigation costs.'
  }
  return descMap[name] || ''
}

const getTimeEn = (time) => {
  const timeMap = {
    '10分钟前': '10 min ago',
    '半小时前': '30 min ago',
    '2小时前': '2 hours ago'
  }
  return timeMap[time] || time
}

const exportReport = async () => {
  try {
    const response = await fetch(`${API_BASE}/dashboard/export`, {
      method: 'GET'
    })
    
    if (response.ok) {
      const blob = await response.blob()
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = props.language === 'zh' ? `合规报告_${new Date().toISOString().slice(0, 10)}.pdf` : `Compliance_Report_${new Date().toISOString().slice(0, 10)}.pdf`
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
      window.URL.revokeObjectURL(url)
      alert(props.language === 'zh' ? '报告导出成功！' : 'Report exported successfully!')
    } else {
      console.error('导出失败:', response.statusText)
      alert(props.language === 'zh' ? '导出失败，请重试' : 'Export failed, please try again')
    }
  } catch (error) {
    console.error('导出错误:', error)
    alert(props.language === 'zh' ? '导出失败，请检查网络连接' : 'Export failed, please check network connection')
  }
}

const viewDetails = () => {
  if (props.language === 'zh') {
    alert('正在打开详细报告...\n\n报告包含：\n- 详细的风险分析\n- 条款偏离度图表\n- 历史趋势分析\n- 合规建议')
  } else {
    alert('Opening detailed report...\n\nReport includes:\n- Detailed risk analysis\n- Clause deviation charts\n- Historical trend analysis\n- Compliance recommendations')
  }
  // 这里可以添加打开详细报告页面的逻辑
}

const API_BASE = '/api/v1'
</script>
