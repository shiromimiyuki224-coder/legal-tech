<template>
  <div class="h-full overflow-y-auto pb-10 pr-2 scrollbar-thin scrollbar-thumb-cyan-500 scrollbar-track-slate-800">
    <header class="mb-6">
      <div class="flex justify-between items-start">
        <div>
          <h2 class="text-2xl font-bold text-white mb-1 flex items-center gap-2">
            📚 Playbook 审查规则引擎
            <span class="text-xs font-normal px-2 py-1 rounded bg-purple-500/20 text-purple-400 border border-purple-500/30 ml-2">Dynamic</span>
          </h2>
          <p class="text-sm text-slate-400">自然语言配置规则 · 行业标准规则包订阅 · 企业级合规管理</p>
        </div>
        <button 
          @click="showRuleCreator = !showRuleCreator"
          class="text-xs px-4 py-2 rounded-lg bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-500 hover:to-pink-500 text-white transition flex items-center gap-2"
        >
          <Plus class="w-4 h-4" /> 创建规则
        </button>
      </div>
    </header>

    <!-- 自然语言规则创建器 -->
    <div v-if="showRuleCreator" class="glass p-6 rounded-2xl mb-6 border border-purple-500/30 animate-fade-in">
      <h3 class="text-lg font-semibold text-white mb-4 flex items-center gap-2">
        <Wand2 class="w-5 h-5 text-purple-400" /> 自然语言规则创建器
        <span class="text-[10px] px-2 py-0.5 rounded bg-green-500/20 text-green-300">AI Powered</span>
      </h3>
      
      <div class="space-y-4">
        <!-- 示例提示 -->
        <div class="bg-slate-800/50 p-3 rounded-lg text-xs text-slate-400">
          <p class="font-medium text-white mb-2">💡 示例输入：</p>
          <ul class="space-y-1 list-disc list-inside">
            <li>"只要违约金超过合同总额的20%就标红"</li>
            <li>"如果管辖法院不在乙方所在地，标记为中风险"</li>
            <li>"所有涉及数据出境的条款都需要特别审查"</li>
          </ul>
        </div>

        <!-- 输入区域 -->
        <textarea
          v-model="ruleInput"
          placeholder="用自然语言描述您的审查规则，例如：违约金比例超过日0.05%时标记为高风险..."
          class="w-full h-24 bg-slate-900/50 border border-purple-500/30 rounded-xl p-4 text-sm text-white focus:outline-none focus:border-purple-400 resize-none placeholder:text-slate-500"
        ></textarea>

        <!-- 规则分类选择 -->
        <div class="grid grid-cols-3 gap-3">
          <select v-model="ruleCategory" class="bg-slate-900/50 border border-purple-500/30 rounded-lg p-2 text-xs text-white focus:outline-none focus:border-purple-400">
            <option value="">选择分类</option>
            <option value="financial">财务条款</option>
            <option value="legal">法律合规</option>
            <option value="ip">知识产权</option>
            <option value="data">数据安全</option>
            <option value="operation">运营风险</option>
          </select>
          
          <select v-model="ruleLevel" class="bg-slate-900/50 border border-purple-500/30 rounded-lg p-2 text-xs text-white focus:outline-none focus:border-purple-400">
            <option value="">触发级别</option>
            <option value="high">高危 (致命条款)</option>
            <option value="medium">中风险 (利益偏离)</option>
            <option value="low">低风险 (格式规范)</option>
          </select>

          <select v-model="ruleContractType" class="bg-slate-900/50 border border-purple-500/30 rounded-lg p-2 text-xs text-white focus:outline-none focus:border-purple-400">
            <option value="">适用合同类型</option>
            <option value="all">全部合同</option>
            <option value="procurement">采购合同</option>
            <option value="nda">保密协议</option>
            <option value="labor">劳动合同</option>
            <option value="lease">租赁合同</option>
          </select>
        </div>

        <!-- 操作按钮 -->
        <div class="flex gap-3">
          <button 
            @click="createRuleWithAI"
            :disabled="!ruleInput || isCreatingRule"
            class="flex-1 bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-500 hover:to-pink-500 disabled:from-slate-700 disabled:to-slate-600 text-white text-sm py-2.5 rounded-lg transition flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <Sparkles v-if="!isCreatingRule" class="w-4 h-4" />
            <Loader2 v-else class="w-4 h-4 animate-spin" />
            {{ isCreatingRule ? 'AI正在解析...' : '✨ AI 生成规则' }}
          </button>
          <button 
            @click="showRuleCreator = false"
            class="px-6 py-2.5 rounded-lg glass glass-hover text-slate-300 text-sm transition"
          >
            取消
          </button>
        </div>
      </div>
    </div>

    <!-- 搜索和筛选栏 -->
    <div class="flex gap-4 mb-6">
      <input 
        type="text" 
        v-model="searchQuery"
        placeholder="搜索规则包：例如 软件外包、跨境投资、采购..." 
        class="glass px-4 py-2 rounded-lg text-sm flex-1 max-w-md focus:border-cyan-400 focus:outline-none text-white border border-transparent" 
      />
      <div class="flex gap-2">
        <button 
          @click="activeTab = 'market'"
          :class="`px-4 py-2 rounded-lg text-sm transition ${activeTab === 'market' ? 'bg-cyan-600 text-white' : 'glass glass-hover text-slate-300'}`"
        >
          🏪 规则市场
        </button>
        <button 
          @click="activeTab = 'subscribed'"
          :class="`px-4 py-2 rounded-lg text-sm transition ${activeTab === 'subscribed' ? 'bg-cyan-600 text-white' : 'glass glass-hover text-slate-300'}`"
        >
          ⭐ 我订阅的 ({{ subscribedPlaybooks.length }})
        </button>
        <button 
          @click="activeTab = 'custom'"
          :class="`px-4 py-2 rounded-lg text-sm transition ${activeTab === 'custom' ? 'bg-cyan-600 text-white' : 'glass glass-hover text-slate-300'}`"
        >
          ✏️ 自定义规则 ({{ customRules.length }})
        </button>
      </div>
    </div>

    <!-- 规则市场列表 -->
    <div v-if="activeTab === 'market'" class="grid grid-cols-1 md:grid-cols-3 gap-6">
      <div v-for="pb in filteredPlaybooks" :key="pb.title" class="glass glass-hover p-5 rounded-2xl flex flex-col h-full relative overflow-hidden transform hover:scale-[1.02] transition-all duration-300">
        <!-- PRO标签 -->
        <div v-if="pb.pro" class="absolute top-0 right-0 bg-gradient-to-r from-orange-500 to-yellow-500 text-white text-[10px] font-bold px-3 py-1 rounded-bl-lg shadow-lg">PRO</div>
        
        <!-- 图标和标题 -->
        <div class="flex items-center gap-3 mb-3">
          <div class="w-12 h-12 rounded-xl bg-gradient-to-br from-cyan-500/20 to-blue-600/20 border border-cyan-500/30 flex items-center justify-center">
            <component :is="getIcon(pb.icon)" class="w-6 h-6 text-cyan-400" />
          </div>
          <div class="flex-1">
            <h3 class="text-base font-bold text-white">{{ pb.title }}</h3>
            <p class="text-xs text-slate-400">{{ pb.author }}</p>
          </div>
        </div>

        <!-- 描述 -->
        <p class="text-xs text-slate-300 mb-4 flex-1 line-clamp-3 leading-relaxed">{{ pb.desc }}</p>

        <!-- 标签 -->
        <div class="flex flex-wrap gap-1 mb-4">
          <span v-for="tag in pb.tags" :key="tag" class="text-[10px] px-2 py-0.5 rounded-full bg-slate-800 text-cyan-300 border border-cyan-500/20">
            {{ tag }}
          </span>
        </div>

        <!-- 底部操作区 -->
        <div class="flex justify-between items-center mt-auto pt-4 border-t border-cyan-500/20">
          <div class="flex flex-col gap-1">
            <div class="flex items-center gap-1 text-xs text-cyan-400">
              <DownloadCloud class="w-3 h-3" /> {{ pb.downloads }} 次使用
            </div>
            <div class="flex items-center gap-1 text-xs" :class="pb.price === 0 ? 'text-green-400' : 'text-orange-400'">
              <Star class="w-3 h-3" /> {{ pb.rating }} 分
            </div>
          </div>
          <div class="flex gap-2">
            <button 
              @click="previewPlaybook(pb)"
              class="text-xs bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-300 px-3 py-1.5 rounded-lg transition flex items-center gap-1"
            >
              <Eye class="w-3 h-3" /> 预览
            </button>
            <button 
              @click="buyPlaybook(pb)"
              :disabled="isPurchasing === pb.id"
              :class="`text-xs px-3 py-1.5 rounded-lg transition flex items-center gap-1 ${pb.price === 0 ? 'bg-green-600 hover:bg-green-500 text-white' : 'bg-gradient-to-r from-orange-600 to-red-600 hover:from-orange-500 hover:to-red-500 text-white'} disabled:opacity-50`"
            >
              <Loader2 v-if="isPurchasing === pb.id" class="w-3 h-3 animate-spin" />
              <ShoppingCart v-else class="w-3 h-3" />
              {{ pb.price === 0 ? '免费获取' : '￥' + pb.price }}
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- 我订阅的规则列表 -->
    <div v-else-if="activeTab === 'subscribed'" class="space-y-4">
      <div v-if="subscribedPlaybooks.length === 0" class="glass p-8 rounded-2xl text-center">
        <PackageOpen class="w-16 h-16 text-slate-600 mx-auto mb-4" />
        <h3 class="text-lg font-semibold text-white mb-2">暂无已订阅的规则</h3>
        <p class="text-sm text-slate-400 mb-4">去规则市场发现适合您行业的专业审查规则吧！</p>
        <button @click="activeTab = 'market'" class="px-6 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white text-sm transition">
          浏览规则市场
        </button>
      </div>
      
      <div v-else v-for="pb in subscribedPlaybooks" :key="pb.id" class="glass p-4 rounded-xl flex items-center justify-between">
        <div class="flex items-center gap-3">
          <component :is="getIcon(pb.icon)" class="w-8 h-8 text-cyan-400" />
          <div>
            <h4 class="text-sm font-semibold text-white">{{ pb.title }}</h4>
            <p class="text-xs text-slate-400">{{ pb.ruleCount }} 条规则 · 订阅于 {{ pb.subscribedDate }}</p>
          </div>
        </div>
        <div class="flex gap-2">
          <button class="text-xs px-3 py-1.5 rounded-lg bg-cyan-500/20 text-cyan-300 hover:bg-cyan-500/30 transition">启用</button>
          <button class="text-xs px-3 py-1.5 rounded-lg bg-red-500/20 text-red-300 hover:bg-red-500/30 transition">取消订阅</button>
        </div>
      </div>
    </div>

    <!-- 自定义规则列表 -->
    <div v-else-if="activeTab === 'custom'" class="space-y-4">
      <div v-if="customRules.length === 0" class="glass p-8 rounded-2xl text-center">
        <Wand2 class="w-16 h-16 text-slate-600 mx-auto mb-4" />
        <h3 class="text-lg font-semibold text-white mb-2">还没有自定义规则</h3>
        <p class="text-sm text-slate-400 mb-4">使用自然语言创建您的专属审查规则，AI会自动解析并生成可执行的规则代码。</p>
        <button @click="showRuleCreator = true; activeTab = 'market'" class="px-6 py-2 rounded-lg bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-500 hover:to-pink-500 text-white text-sm transition">
          创建第一条规则
        </button>
      </div>
      
      <div v-else v-for="rule in customRules" :key="rule.id" class="glass p-4 rounded-xl border-l-4" :class="`border-l-${rule.levelColor}-500`">
        <div class="flex justify-between items-start mb-2">
          <div>
            <h4 class="text-sm font-semibold text-white flex items-center gap-2">
              <FileCode2 class="w-4 h-4 text-cyan-400" /> {{ rule.name }}
            </h4>
            <p class="text-xs text-slate-400 mt-1">{{ rule.description }}</p>
          </div>
          <span :class="`text-[10px] px-2 py-0.5 rounded ${rule.levelStyle}`">{{ rule.levelText }}</span>
        </div>
        <div class="flex gap-2 mt-3">
          <button class="text-xs px-3 py-1.5 rounded-lg bg-cyan-500/20 text-cyan-300 hover:bg-cyan-500/30 transition">编辑</button>
          <button class="text-xs px-3 py-1.5 rounded-lg bg-green-500/20 text-green-300 hover:bg-green-500/30 transition">测试</button>
          <button class="text-xs px-3 py-1.5 rounded-lg bg-red-500/20 text-red-300 hover:bg-red-500/30 transition">删除</button>
        </div>
      </div>
    </div>

    <!-- 支付弹窗（模拟） -->
    <div v-if="showPaymentModal" class="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 flex items-center justify-center p-4 animate-fade-in">
      <div class="glass p-8 rounded-2xl max-w-md w-full relative">
        <button @click="showPaymentModal = false" class="absolute top-4 right-4 text-slate-400 hover:text-white">
          <X class="w-5 h-5" />
        </button>
        
        <h3 class="text-xl font-bold text-white mb-2">购买规则包</h3>
        <p class="text-sm text-slate-400 mb-6">{{ selectedPlaybook?.title }}</p>
        
        <div class="space-y-4 mb-6">
          <div class="flex justify-between text-sm">
            <span class="text-slate-400">价格：</span>
            <span class="text-orange-400 font-bold text-lg">￥{{ selectedPlaybook?.price }}/年</span>
          </div>
          <div class="flex justify-between text-sm">
            <span class="text-slate-400">包含规则数：</span>
            <span class="text-white">{{ selectedPlaybook?.rulesCount || '100+' }} 条</span>
          </div>
          <div class="flex justify-between text-sm">
            <span class="text-slate-400">更新频率：</span>
            <span class="text-white">每季度更新</span>
          </div>
        </div>

        <div class="space-y-3">
          <button 
            @click="processPayment('wechat')"
            class="w-full bg-green-600 hover:bg-green-500 text-white py-3 rounded-lg font-medium transition flex items-center justify-center gap-2"
          >
            💚 微信支付
          </button>
          <button 
            @click="processPayment('alipay')"
            class="w-full bg-blue-600 hover:bg-blue-500 text-white py-3 rounded-lg font-medium transition flex items-center justify-center gap-2"
          >
          💙 支付宝
          </button>
        </div>
      </div>
    </div>

    <!-- 预览弹窗 -->
    <div v-if="showPreviewModal && selectedPlaybook" class="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 flex items-center justify-center p-4 animate-fade-in overflow-y-auto">
      <div class="glass p-8 rounded-2xl max-w-3xl w-full my-8 relative">
        <button @click="showPreviewModal = false" class="absolute top-4 right-4 text-slate-400 hover:text-white">
          <X class="w-5 h-5" />
        </button>
        
        <div class="mb-6">
          <div class="flex items-center gap-3 mb-4">
            <div class="w-14 h-14 rounded-xl bg-gradient-to-br from-cyan-500/20 to-blue-600/20 border border-cyan-500/30 flex items-center justify-center">
              <component :is="getIcon(selectedPlaybook.icon)" class="w-7 h-7 text-cyan-400" />
            </div>
            <div>
              <h3 class="text-2xl font-bold text-white">{{ selectedPlaybook.title }}</h3>
              <p class="text-sm text-slate-400">{{ selectedPlaybook.author }}</p>
            </div>
          </div>
          
          <p class="text-sm text-slate-300 leading-relaxed mb-6">{{ selectedPlaybook.desc }}</p>
          
          <!-- 预览规则列表 -->
          <div class="bg-slate-900/50 rounded-xl p-4 border border-cyan-500/20">
            <h4 class="text-sm font-semibold text-white mb-3 flex items-center gap-2">
              <ListChecks class="w-4 h-4 text-cyan-400" /> 包含的主要规则（预览前10条）
            </h4>
            <div class="space-y-2">
              <div v-for="(rule, index) in selectedPlaybook.previewRules" :key="index" class="flex items-start gap-2 text-xs">
                <span :class="`mt-1 w-2 h-2 rounded-full shrink-0 ${rule.color}`"></span>
                <span class="text-slate-300">{{ rule.text }}</span>
              </div>
            </div>
          </div>
        </div>

        <div class="flex gap-3">
          <button 
            @click="buyPlaybook(selectedPlaybook); showPreviewModal = false"
            class="flex-1 bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white py-3 rounded-lg font-medium transition"
          >
            立即获取
          </button>
          <button 
            @click="showPreviewModal = false"
            class="px-6 py-3 rounded-lg glass glass-hover text-slate-300 transition"
          >
            关闭
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { Code, Database, BatteryCharging, DownloadCloud, Plus, Wand2, Sparkles, Loader2, Eye, ShoppingCart, Star, PackageOpen, FileCode2, X, ListChecks } from 'lucide-vue-next'

const iconMap = { code: Code, database: Database, 'battery-charging': BatteryCharging }
const getIcon = (name) => iconMap[name] || Code

// 状态管理
const showRuleCreator = ref(false)
const ruleInput = ref('')
const ruleCategory = ref('')
const ruleLevel = ref('')
const ruleContractType = ref('')
const isCreatingRule = ref(false)
const searchQuery = ref('')
const activeTab = ref('market')
const isPurchasing = ref(null)
const showPaymentModal = ref(false)
const showPreviewModal = ref(false)
const selectedPlaybook = ref(null)

// 已订阅的规则
const subscribedPlaybooks = ref([])

// 自定义规则
const customRules = ref([])

// 规则市场数据
const playbooks = ref([
  { 
    id: 1,
    title: '通用软件外包审查', 
    author: 'LegalAI 官方团队', 
    desc: '包含源码归属、数据安全、交付验收等 120 个核心检查点。适用于IT服务、软件开发、系统集成等各类外包场景。', 
    downloads: '1.2w', 
    price: 0, 
    icon: 'code', 
    pro: false,
    rating: 4.8,
    tags: ['软件开发', '外包', 'IT服务'],
    rulesCount: 120,
    previewRules: [
      { text: '源码知识产权归属必须明确约定', color: 'bg-red-500' },
      { text: '交付验收标准需量化且可执行', color: 'bg-orange-500' },
      { text: '保密期限应覆盖项目结束后至少2年', color: 'bg-yellow-500' },
      { text: '付款节点应与里程碑挂钩', color: 'bg-green-500' },
      { text: '违约责任应设置合理上限', color: 'bg-red-500' },
      { text: '变更控制流程需明确', color: 'bg-orange-500' },
      { text: 'SLA服务水平协议应具体化', color: 'bg-yellow-500' },
      { text: '知识产权侵权赔偿条款', color: 'bg-red-500' },
      { text: '人员安全背景调查要求', color: 'bg-green-500' },
      { text: '数据跨境传输合规性检查', color: 'bg-red-500' }
    ]
  },
  { 
    id: 2,
    title: '高科技企业数据合规', 
    author: '某红圈所资深合伙人', 
    desc: '深度贴合《个保法》《数据安全法》，含跨境数据流转审查。专为处理大量个人数据和敏感信息的企业设计。', 
    downloads: '3.4k', 
    price: 4999, 
    icon: 'database', 
    pro: true,
    rating: 4.9,
    tags: ['数据合规', '个保法', 'GDPR'],
    rulesCount: 200,
    previewRules: [
      { text: '个人信息收集必须获得明确同意', color: 'bg-red-500' },
      { text: '数据处理目的限制原则', color: 'bg-red-500' },
      { text: '数据最小化原则检查', color: 'bg-orange-500' },
      { text: '跨境数据传输安全评估', color: 'bg-red-500' },
      { text: '数据主体权利响应机制', color: 'bg-orange-500' },
      { text: '数据泄露通知义务', color: 'bg-red-500' },
      { text: '第三方数据处理者监管', color: 'bg-yellow-500' },
      { text: '数据留存期限合理性', color: 'bg-green-500' },
      { text: '匿名化/假名化要求', color: 'bg-orange-500' },
      { text: 'DPO数据保护官职责', color: 'bg-yellow-500' }
    ]
  },
  { 
    id: 3,
    title: '新能源采购合同专版', 
    author: '制造行业法务联盟', 
    desc: '覆盖电池、芯片等供应链特有风险点。针对新能源汽车产业链的特殊需求定制。', 
    downloads: '890', 
    price: 2999, 
    icon: 'battery-charging', 
    pro: true,
    rating: 4.7,
    tags: ['新能源', '供应链', '制造业'],
    rulesCount: 85,
    previewRules: [
      { text: '原材料价格波动调整机制', color: 'bg-orange-500' },
      { text: '质量标准和检验程序', color: 'bg-red-500' },
      { text: '环保合规性声明', color: 'bg-red-500' },
      { text: '供应链中断应急预案', color: 'bg-orange-500' },
      { text: '技术规格参数准确性', color: 'bg-yellow-500' },
      { text: '知识产权许可范围', color: 'bg-red-500' },
      { text: '产品责任保险要求', color: 'bg-orange-500' },
      { text: '回收和处理义务', color: 'bg-green-500' },
      { text: '碳足迹追踪要求', color: 'bg-yellow-500' },
      { text: '补贴政策合规性', color: 'bg-green-500' }
    ]
  },
  {
    id: 4,
    title: '劳动合同标准化',
    author: 'HR法务专家团队',
    desc: '涵盖入职、在职、离职全流程，符合最新劳动法规。帮助企业规避用工风险。', 
    downloads: '5.6k', 
    price: 1999, 
    icon: 'code',
    pro: false,
    rating: 4.6,
    tags: ['劳动法', 'HR', '用工风险'],
    rulesCount: 95,
    previewRules: [
      { text: '试用期长度合法性', color: 'bg-red-500' },
      { text: '社保缴纳基数合规', color: 'bg-red-500' },
      { text: '竞业限制补偿金标准', color: 'bg-orange-500' },
      { text: '加班费计算方式', color: 'bg-orange-500' },
      { text: '解除劳动合同条件', color: 'bg-red-500' },
      { text: '经济补偿金计算', color: 'bg-yellow-500' },
      { text: '工作时间和休息休假', color: 'bg-green-500' },
      { text: '女职工特殊保护', color: 'bg-orange-500' },
      { text: '培训服务期协议', color: 'bg-yellow-500' },
      { text: '保密与竞业限制竞合', color: 'bg-red-500' }
    ]
  },
  {
    id: 5,
    title: 'NDA保密协议模板',
    author: 'IP保护专家',
    desc: '全方位保护商业秘密，涵盖定义、例外、期限等核心要素。适用于各类商业合作场景。', 
    downloads: '8.2k', 
    price: 0, 
    icon: 'database',
    pro: false,
    rating: 4.9,
    tags: ['NDA', '商业秘密', 'IP'],
    rulesCount: 45,
    previewRules: [
      { text: '保密信息定义清晰度', color: 'bg-red-500' },
      { text: '除外条款完整性', color: 'bg-orange-500' },
      { text: '保密期限合理性', color: 'bg-yellow-500' },
      { text: '返还和销毁义务', color: 'bg-orange-500' },
      { text: '禁止反向工程条款', color: 'bg-green-500' },
      { text: '救济措施充分性', color: 'bg-orange-500' },
      { text: '第三方披露限制', color: 'bg-red-500' },
      { text: '员工保密义务延伸', color: 'bg-yellow-500' }
    ]
  }
])

// 过滤后的规则列表
const filteredPlaybooks = computed(() => {
  if (!searchQuery.value) return playbooks.value
  
  const query = searchQuery.value.toLowerCase()
  return playbooks.value.filter(pb => 
    pb.title.toLowerCase().includes(query) ||
    pb.desc.toLowerCase().includes(query) ||
    pb.tags.some(tag => tag.toLowerCase().includes(query)) ||
    pb.author.toLowerCase().includes(query)
  )
})

// AI创建规则
const createRuleWithAI = async () => {
  if (!ruleInput.value.trim()) return
  
  isCreatingRule.value = true
  
  try {
    // 模拟AI解析过程
    await new Promise(resolve => setTimeout(resolve, 2000))
    
    const newRule = {
      id: Date.now(),
      name: `自定义规则 #${customRules.value.length + 1}`,
      description: ruleInput.value,
      level: ruleLevel.value || 'medium',
      levelText: ruleLevel.value === 'high' ? '高危' : ruleLevel.value === 'low' ? '低风险' : '中风险',
      levelColor: ruleLevel.value === 'high' ? 'red' : ruleLevel.value === 'low' ? 'yellow' : 'orange',
      levelStyle: ruleLevel.value === 'high' ? 'bg-red-500/20 text-red-300 border border-red-500/30' : ruleLevel.value === 'low' ? 'bg-yellow-500/20 text-yellow-300 border border-yellow-500/30' : 'bg-orange-500/20 text-orange-300 border border-orange-500/30',
      category: ruleCategory.value,
      contractType: ruleContractType.value,
      createdAt: new Date().toLocaleDateString()
    }
    
    customRules.value.push(newRule)
    
    alert(`✅ 规则创建成功！\n\n"${newRule.name}"\n${newRule.description}\n\n该规则已添加到您的自定义规则库中，可在审查时自动应用。`)
    
    // 重置表单
    ruleInput.value = ''
    ruleCategory.value = ''
    ruleLevel.value = ''
    ruleContractType.value = ''
    showRuleCreator.value = false
    activeTab.value = 'custom'
    
  } catch (error) {
    console.error('创建规则失败:', error)
    alert('❌ 规则创建失败，请重试')
  } finally {
    isCreatingRule.value = false
  }
}

// 预览规则包
const previewPlaybook = (playbook) => {
  selectedPlaybook.value = playbook
  showPreviewModal.value = true
}

// 购买规则包
const buyPlaybook = async (playbook) => {
  if (playbook.price === 0) {
    // 免费获取
    const alreadySubscribed = subscribedPlaybooks.value.find(p => p.id === playbook.id)
    if (!alreadySubscribed) {
      subscribedPlaybooks.value.push({
        ...playbook,
        subscribedDate: new Date().toLocaleDateString(),
        ruleCount: playbook.rulesCount || Math.floor(Math.random() * 50) + 50
      })
    }
    alert(`🎉 免费获取 "${playbook.title}" 成功！\n\n规则包已添加到您的订阅列表。\n共包含 ${playbook.rulesCount || '100+'} 条专业审查规则。`)
  } else {
    // 付费购买 - 显示支付弹窗
    selectedPlaybook.value = playbook
    showPaymentModal.value = true
  }
}

// 处理支付
const processPayment = async (method) => {
  isPurchasing.value = selectedPlaybook.value.id
  
  try {
    await new Promise(resolve => setTimeout(resolve, 1500))
    
    const alreadySubscribed = subscribedPlaybooks.value.find(p => p.id === selectedPlaybook.value.id)
    if (!alreadySubscribed) {
      subscribedPlaybooks.value.push({
        ...selectedPlaybook.value,
        subscribedDate: new Date().toLocaleDateString()
      })
    }
    
    alert(`💳 支付成功！\n\n已通过${method === 'wechat' ? '微信' : '支付宝'}完成支付\n规则包：${selectedPlaybook.value.title}\n金额：￥${selectedPlaybook.value.price}/年`)
    
    showPaymentModal.value = false
    selectedPlaybook.value = null
  } catch (error) {
    console.error('支付失败:', error)
    alert('❌ 支付失败，请重试')
  } finally {
    isPurchasing.value = null
  }
}
</script>
