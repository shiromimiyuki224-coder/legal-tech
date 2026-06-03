<template>
  <div 
    class="glass p-4 rounded-xl border-l-4 transition-all duration-300" 
    :class="[
      `border-l-${levelColor}-500`,
      isActive ? 'ring-2 ring-cyan-500/50 bg-cyan-900/10 scale-[1.02]' : 'hover:scale-[1.01]'
    ]"
  >
    <!-- 第一层：概览（默认可见 -->
    <div 
      @click="toggleExpand('overview')"
      class="cursor-pointer"
    >
      <div class="flex justify-between items-start">
        <h4 class="text-sm font-bold text-white flex items-center gap-2">
          <AlertTriangle v-if="levelColor === 'red'" class="w-4 h-4 text-red-500" />
          <Scale3d v-else-if="levelColor === 'orange'" class="w-4 h-4 text-orange-500" />
          <Info v-else class="w-4 h-4 text-yellow-500" />
          {{ title }}
        </h4>
        <div class="flex items-center gap-2">
          <span :class="`text-[10px] font-medium px-2 py-0.5 rounded border ${getLevelStyle()}`">{{ level }}</span>
          <ChevronRight 
            :class="[
              'w-4 h-4 text-slate-400 transition-transform duration-300', 
              expandedOverview ? 'rotate-90' : ''
            ]" 
          />
        </div>
      </div>
    </div>

    <!-- 第二层：原文和分析（展开后可见） -->
    <div v-if="expandedOverview" class="mt-3 space-y-2 animate-fade-in">
      <p class="text-xs text-slate-300 bg-slate-800/50 p-2 rounded border-l-2 border-slate-600">
        <span class="text-slate-400">原文：</span>"{{ originalText }}"
      </p>
      
      <div class="flex items-center gap-2">
        <button 
          @click.stop="toggleExpand('details')"
          class="text-[10px] text-cyan-400 hover:text-cyan-300 flex items-center gap-1 transition"
        >
          {{ expandedDetails ? '收起详情' : '展开详情' }}{{ !expandedDetails ? '...' : '' }}
          <ChevronRight 
            :class="[
              'w-3 h-3 transition-transform duration-300', 
              expandedDetails ? 'rotate-90' : ''
            ]" 
          />
        </button>
      </div>
    </div>

    <!-- 第三层：详细分析、Agent分析、Playbook（再展开后可见） -->
    <div v-if="expandedDetails" class="mt-3 space-y-2 animate-fade-in">
      <p class="text-xs text-slate-400 leading-relaxed">{{ analysis }}</p>
      
      <!-- 多智能体分析 -->
      <div v-if="agentAnalysis" class="bg-gradient-to-r from-purple-900/20 to-pink-900/20 p-2 rounded border-l-2 border-purple-500/50">
        <p class="text-xs text-purple-300 leading-relaxed flex items-start gap-1">
          <Bot class="w-3 h-3 mt-0.5 shrink-0" />
          {{ agentAnalysis }}
        </p>
      </div>
      
      <!-- Playbook规则引用 -->
      <div v-if="playbookRule" class="bg-gradient-to-r from-green-900/20 to-emerald-900/20 p-2 rounded border-l-2 border-green-500/50">
        <p class="text-xs text-green-300 leading-relaxed flex items-start gap-1">
          <BookOpen class="w-3 h-3 mt-0.5 shrink-0" />
          {{ playbookRule }}
        </p>
      </div>
    </div>

    <!-- 操作区域（始终在最下面，只有展开详情后才显示 -->
    <div v-if="expandedDetails" class="mt-4 bg-slate-900/50 p-3 rounded-lg border border-cyan-500/20 animate-fade-in">
      <!-- 初始状态：显示AI重写按钮 -->
      <div v-if="!rewrittenText && !isRewriting" class="flex flex-col items-center justify-center py-2">
        <button 
          @click="$emit('rewrite')"
          class="flex items-center gap-2 bg-gradient-to-r from-blue-600 to-cyan-500 hover:from-blue-500 hover:to-cyan-400 text-white text-xs px-4 py-2 rounded-lg shadow-[0_0_15px_rgba(34,211,238,0.3)] transition-all transform hover:scale-105"
        >
          <Sparkles class="w-4 h-4" /> AI 智能重写 (得理tech)
        </button>
      </div>

      <!-- 加载状态：显示思考动画 -->
      <div v-else-if="isRewriting" class="flex items-center justify-center gap-2 py-2 text-cyan-400 text-xs animate-pulse">
        <Loader2 class="w-4 h-4 animate-spin" />
        <span>得理tech 正在分析法律依据并生成修改方案...</span>
      </div>

      <!-- 结果状态：显示建议条款和操作按钮 -->
      <div v-else class="animate-fade-in space-y-3">
        <!-- 建议条款内容 -->
        <div>
          <p class="text-xs text-cyan-300 mb-2 font-semibold flex items-center gap-1">
            <Sparkles class="w-3 h-3" /> 得理tech 建议条款：
          </p>
          <div class="text-xs text-slate-200 leading-relaxed markdown-body bg-cyan-950/30 p-3 rounded border border-cyan-500/20" v-html="rewrittenText"></div>
        </div>

        <!-- 操作按钮组 -->
        <div class="flex gap-2">
          <!-- 采纳修改按钮（Redline功能） -->
          <button 
            @click="$emit('adopt-change')"
            class="flex-1 bg-gradient-to-r from-green-600 to-emerald-500 hover:from-green-500 hover:to-emerald-400 text-white text-xs py-2 rounded-lg transition transform hover:scale-105 flex items-center justify-center gap-1 shadow-[0_0_10px_rgba(16,185,129,0.3)]"
          >
            <CheckCircle class="w-3 h-3" /> 采纳修改
          </button>
          
          <!-- 重新生成按钮 -->
          <button 
            @click="$emit('rewrite')" 
            class="flex-1 bg-slate-700 hover:bg-slate-600 text-slate-200 text-xs py-2 rounded-lg transition flex items-center justify-center gap-1 border border-slate-600"
          >
            <RefreshCw class="w-3 h-3" /> 重新生成
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { AlertTriangle, Scale3d, Info, Loader2, Sparkles, Bot, BookOpen, CheckCircle, RefreshCw, ChevronRight } from 'lucide-vue-next'

const props = defineProps({
  id: String,
  title: String,
  level: String,
  levelColor: String,
  originalText: String,
  analysis: String,
  agentAnalysis: { type: String, default: '' },
  playbookRule: { type: String, default: '' },
  rewrittenText: [String, null],
  isRewriting: Boolean,
  isActive: { type: Boolean, default: false }
})

defineEmits(['rewrite', 'adopt-change'])

// 展开状态
const expandedOverview = ref(false)
const expandedDetails = ref(false)

const toggleExpand = (level) => {
  if (level === 'overview') {
    expandedOverview.value = !expandedOverview.value
    if (!expandedOverview.value) {
      expandedDetails.value = false
    }
  } else if (level === 'details') {
    expandedDetails.value = !expandedDetails.value
  }
}

const getLevelStyle = () => {
  const styles = {
    red: 'bg-red-500/20 text-red-300 border border-red-500/30',
    orange: 'bg-orange-500/20 text-orange-300 border border-orange-500/30',
    yellow: 'bg-yellow-500/20 text-yellow-300 border border-yellow-500/30'
  }
  return styles[props.levelColor] || styles.yellow
}
</script>

<style scoped>
.animate-fade-in {
  animation: fadeIn 0.2s ease-out;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(-5px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
