<template>
  <div class="h-full overflow-y-auto pb-10 pr-2 scrollbar-thin scrollbar-thumb-cyan-500 scrollbar-track-slate-800">
    <header class="mb-6">
      <h2 class="text-2xl font-bold text-white mb-1">履约中台监控</h2>
      <p class="text-sm text-slate-400">实时监控合同履约状态，自动预警风险节点</p>
    </header>

    <!-- 状态概览 -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
      <div v-for="item in statusData" :key="item.label" class="glass glass-hover p-4 rounded-xl">
        <div class="flex items-center gap-3">
          <div :class="`w-3 h-3 rounded-full ${item.color}`"></div>
          <div>
            <p class="text-2xl font-bold text-white">{{ item.count }}</p>
            <p class="text-xs text-slate-400">{{ item.label }}</p>
          </div>
        </div>
      </div>
    </div>

    <!-- 合同列表 -->
    <div class="glass rounded-2xl p-6 mb-6">
      <h3 class="text-lg font-semibold text-white mb-4 flex items-center gap-2">
        <FileText class="w-5 h-5 text-cyan-400" /> 合同状态监控
      </h3>
      <div class="space-y-3">
        <div v-for="contract in contracts" :key="contract.id" class="glass glass-hover p-4 rounded-xl border-l-4" :class="getContractBorderColor(contract.status)" @click="viewContractDetails(contract.id)">
          <div class="flex justify-between items-start cursor-pointer">
            <div>
              <h4 class="text-sm font-semibold text-white">{{ contract.name }}</h4>
              <p class="text-xs text-slate-400 mt-1">{{ contract.party }} · {{ contract.type }}</p>
            </div>
            <span :class="`text-[10px] px-2 py-0.5 rounded ${getContractStatusStyle(contract.status)}`">{{ contract.statusText }}</span>
          </div>
          <div class="flex justify-between items-center mt-3 text-xs text-slate-400">
            <span>生效日期：{{ contract.effectiveDate }}</span>
            <span>终止日期：{{ contract.endDate }}</span>
          </div>
          <div class="flex justify-between items-center mt-2 text-xs" :class="contract.status === '逾期' ? 'text-red-400' : contract.status === '即将到期' ? 'text-orange-400' : 'text-green-400'">
            <span>{{ contract.daysLeftText }}</span>
            <span v-if="contract.autoDetected" class="text-cyan-400">自动识别</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 履约列表 -->
    <div class="glass rounded-2xl p-6">
      <h3 class="text-lg font-semibold text-white mb-4 flex items-center gap-2">
        <ShieldCheck class="w-5 h-5 text-cyan-400" /> 待执行合同节点
      </h3>
      <div class="space-y-3">
        <div v-for="item in contractNodes" :key="item.id" class="glass glass-hover p-4 rounded-xl border-l-4" :class="getBorderColor(item.status)">
          <div class="flex justify-between items-start">
            <div>
              <h4 class="text-sm font-semibold text-white">{{ item.title }}</h4>
              <p class="text-xs text-slate-400 mt-1">{{ item.contract }} · {{ item.party }}</p>
            </div>
            <span :class="`text-[10px] px-2 py-0.5 rounded ${getStatusStyle(item.status)}`">{{ item.statusText }}</span>
          </div>
          <div class="flex justify-between items-center mt-3 text-xs text-slate-400">
            <span>截止日期：{{ item.deadline }}</span>
            <span v-if="item.daysLeft" :class="item.daysLeft <= 7 ? 'text-red-400' : 'text-orange-400'">
              剩余 {{ item.daysLeft }} 天
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ShieldCheck, FileText } from 'lucide-vue-next'

const statusData = ref([
  { label: '正常履约', count: 42, color: 'bg-green-500' },
  { label: '即将到期', count: 8, color: 'bg-orange-500' },
  { label: '已逾期', count: 3, color: 'bg-red-500' },
  { label: '待执行节点', count: 15, color: 'bg-cyan-500' }
])

const contractNodes = ref([
  { id: 1, title: '季度数据安全审计报告提交', contract: '数据服务框架协议', party: '甲方：数据科技有限公司', status: 'warning', statusText: '即将到期', deadline: '2026-04-08', daysLeft: 4 },
  { id: 2, title: '源代码交付验收', contract: '软件开发服务合同', party: '乙方：XX软件公司', status: 'normal', statusText: '进行中', deadline: '2026-04-15', daysLeft: 11 },
  { id: 3, title: '年度知识产权审计', contract: '技术合作框架协议', party: '双方共同', status: 'overdue', statusText: '已逾期', deadline: '2026-04-01', daysLeft: -3 },
  { id: 4, title: '安全合规认证更新', contract: '云服务采购合同', party: '腾讯云科技有限公司', status: 'normal', statusText: '待执行', deadline: '2026-04-20', daysLeft: 16 },
  { id: 5, title: '性能指标对账', contract: '运维服务协议', party: '甲方：YY集团', status: 'warning', statusText: '即将到期', deadline: '2026-04-06', daysLeft: 2 }
])

const contracts = ref([
  { 
    id: '1', 
    name: '框架合作协议_V3', 
    party: '腾讯云科技有限公司', 
    type: '服务合同',
    effectiveDate: '2024-01-15',
    endDate: '2026-01-14',
    status: '正常',
    statusText: '执行中',
    daysLeftText: '剩余 270 天',
    autoDetected: true
  },
  { 
    id: '2', 
    name: '劳动合同_2024', 
    party: '张三', 
    type: '劳动合同',
    effectiveDate: '2024-02-01',
    endDate: '2026-02-01',
    status: '正常',
    statusText: '执行中',
    daysLeftText: '剩余 300 天',
    autoDetected: true
  },
  { 
    id: '3', 
    name: '服务合同_技术支持', 
    party: 'XX科技有限公司', 
    type: '服务合同',
    effectiveDate: '2023-12-01',
    endDate: '2024-04-30',
    status: '即将到期',
    statusText: '即将到期',
    daysLeftText: '剩余 22 天',
    autoDetected: true
  },
  { 
    id: '4', 
    name: '保密协议_NDA', 
    party: '李四', 
    type: '保密协议',
    effectiveDate: '2023-11-01',
    endDate: '2024-03-31',
    status: '逾期',
    statusText: '已逾期',
    daysLeftText: '已逾期 5 天',
    autoDetected: true
  }
])

const getBorderColor = (status) => {
  if (status === 'overdue') return 'border-l-red-500'
  if (status === 'warning') return 'border-l-orange-500'
  return 'border-l-green-500'
}

const getStatusStyle = (status) => {
  if (status === 'overdue') return 'bg-red-500/20 text-red-300 border border-red-500/30'
  if (status === 'warning') return 'bg-orange-500/20 text-orange-300 border border-orange-500/30'
  return 'bg-green-500/20 text-green-300 border border-green-500/30'
}

const getContractBorderColor = (status) => {
  if (status === '逾期') return 'border-l-red-500'
  if (status === '即将到期') return 'border-l-orange-500'
  return 'border-l-green-500'
}

const getContractStatusStyle = (status) => {
  if (status === '逾期') return 'bg-red-500/20 text-red-300 border border-red-500/30'
  if (status === '即将到期') return 'bg-orange-500/20 text-orange-300 border border-orange-500/30'
  return 'bg-green-500/20 text-green-300 border border-green-500/30'
}

const viewContractDetails = (contractId) => {
  alert(`查看合同 ${contractId} 的详细内容...\n\n功能开发中，敬请期待！`)
}
</script>
