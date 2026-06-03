<template>
  <div class="h-full flex flex-col animate-fade-in relative">
    <div class="glass p-4 rounded-t-2xl border-b border-cyan-500/20 shrink-0">
      <h2 class="text-lg font-bold text-white flex items-center gap-2">
        <Bot class="w-5 h-5 text-cyan-400" /> {{ language === 'zh' ? '合同智能问答' : 'Contract Chat' }} (✨ Powered by 得理tech)
      </h2>
      <p class="text-xs text-slate-400">{{ language === 'zh' ? '自然语言询问合同风险、提取信息，或者要求修改建议。' : 'Ask about contract risks, extract information, or request modification suggestions.' }}</p>
      
      <div class="flex flex-wrap gap-2 mt-3 items-center">
        <div class="flex items-center gap-2">
          <span class="text-xs text-slate-400">{{ language === 'zh' ? '选择合同：' : 'Select Contract:' }}</span>
          <select v-model="selectedContract" class="text-xs px-2 py-1 rounded-lg bg-slate-900/50 border border-cyan-500/30 text-white focus:outline-none focus:border-cyan-400">
            <option value="">{{ language === 'zh' ? '全部合同' : 'All Contracts' }}</option>
            <option v-for="contract in contracts" :key="contract.id" :value="contract.id">
              {{ contract.name }}
            </option>
          </select>
        </div>
        <!-- 上传合同按钮 -->
        <label class="text-xs px-3 py-1.5 rounded-lg bg-cyan-500/20 text-cyan-300 border border-cyan-500/30 hover:bg-cyan-500/30 transition cursor-pointer">
          📎 {{ language === 'zh' ? '上传合同' : 'Upload' }}
          <input type="file" accept=".txt,.docx,.doc,.pdf" class="hidden" @change="handleChatUpload" />
        </label>
        <span v-if="uploadingFile" class="text-xs text-cyan-400 animate-pulse">{{ language === 'zh' ? '解析中...' : 'Parsing...' }}</span>
        <button 
          @click="searchLegalCases"
          :disabled="isSearching"
          class="text-xs px-3 py-1.5 rounded-lg bg-cyan-500/20 text-cyan-300 border border-cyan-500/30 hover:bg-cyan-500/30 transition disabled:opacity-50">
          🔍 {{ language === 'zh' ? '查询案例' : 'Search Cases' }}
        </button>
        <button 
          @click="searchLaws"
          :disabled="isSearching"
          class="text-xs px-3 py-1.5 rounded-lg bg-purple-500/20 text-purple-300 border border-purple-500/30 hover:bg-purple-500/30 transition disabled:opacity-50">
          📚 {{ language === 'zh' ? '查询法规' : 'Search Laws' }}
        </button>
      </div>
    </div>
    
    <div class="flex-1 glass overflow-y-auto p-6 space-y-6 flex flex-col border-y-0 rounded-none scrollbar-thin scrollbar-thumb-cyan-500 scrollbar-track-slate-800" ref="chatContainer" style="max-height: calc(100vh - 200px);">
      <div v-for="(msg, index) in chatMessages" :key="index" :class="['flex gap-4 animate-fade-in', msg.role === 'user' ? 'flex-row-reverse' : '']">
        <div v-if="msg.role === 'model'" class="w-8 h-8 rounded-full bg-cyan-900 border border-cyan-500 flex items-center justify-center shrink-0 shadow-[0_0_10px_rgba(34,211,238,0.3)]">
          <Sparkles class="w-4 h-4 text-cyan-300" />
        </div>
        <img v-else src="https://ui-avatars.com/api/?name=Admin&background=0D8ABC&color=fff" class="w-8 h-8 rounded-full shrink-0 border border-cyan-500/50">
        
        <div :class="['p-3 rounded-2xl max-w-[80%] markdown-body text-sm', 
                    msg.role === 'user' ? 'bg-cyan-600/30 border border-cyan-500/30 rounded-tr-none text-white backdrop-blur-md' : 'glass rounded-tl-none text-slate-200']">
          <div v-if="msg.loading" class="flex items-center gap-2 text-cyan-400">
            <Loader2 class="w-4 h-4 animate-spin" /> 思考中...
          </div>
          <div v-else v-html="msg.text"></div>
        </div>
      </div>
    </div>

    <div class="glass p-4 rounded-b-2xl border-t border-cyan-500/20 shrink-0">
      <div class="relative flex items-center">
        <input 
          type="text" 
          v-model="userInput" 
          @keyup.enter="sendMessage" 
          :disabled="isGeneratingChat"
          :placeholder="language === 'zh' ? '输入问题，例如：这份合同对我方最不利的条款是什么？' : 'Ask a question, e.g.: What are the most unfavorable clauses for us?'" 
          class="w-full bg-slate-900/50 border border-cyan-500/30 rounded-xl py-3 pl-4 pr-12 text-sm text-white focus:outline-none focus:border-cyan-400 focus:ring-1 focus:ring-cyan-400 transition disabled:opacity-50">
        <button 
          @click="sendMessage" 
          :disabled="isGeneratingChat || !userInput.trim()"
          class="absolute right-2 p-2 bg-cyan-500/20 hover:bg-cyan-500/40 disabled:hover:bg-cyan-500/20 text-cyan-300 rounded-lg transition disabled:opacity-50">
          <Send class="w-4 h-4" />
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, nextTick, computed, onMounted } from 'vue'
import { Bot, Sparkles, Loader2, Send } from 'lucide-vue-next'

const props = defineProps({
  language: {
    type: String,
    default: 'zh'
  }
})

const chatContainer = ref(null)
const userInput = ref('')
const isGeneratingChat = ref(false)
const isSearching = ref(false)
const selectedContract = ref('')

const API_BASE = '/api/v1'

const contracts = ref([])
const contractsLoading = ref(false)
const uploadingFile = ref(false)

const loadContracts = async () => {
  contractsLoading.value = true
  try {
    const { fetchContracts } = await import('../lib/api.js')
    const list = await fetchContracts()
    contracts.value = (list || []).map(c => ({
      id: c.id,
      name: c.filename || c.name || '未命名合同'
    }))
  } catch (e) {
    console.error('加载合同列表失败:', e)
    contracts.value = []
  } finally {
    contractsLoading.value = false
  }
}

const handleChatUpload = async (event) => {
  const file = event.target.files[0]
  if (!file) return
  uploadingFile.value = true
  try {
    const { getToken } = await import('../lib/api.js')
    const token = getToken()
    const formData = new FormData()
    formData.append('file', file)
    const res = await fetch(`${API_BASE}/document/upload`, {
      method: 'POST',
      headers: token ? { 'Authorization': `Bearer ${token}` } : {},
      body: formData
    })
    if (res.ok) {
      await loadContracts()
    } else {
      const err = await res.json().catch(() => ({}))
      alert(err.detail || '上传失败')
    }
  } catch (e) {
    console.error('上传失败:', e)
    alert('上传失败，请重试')
  } finally {
    uploadingFile.value = false
    event.target.value = ''
  }
}

onMounted(loadContracts)

const chatMessages = ref([
  { 
    role: 'model', 
    text: props.language === 'zh' ? 
      '你好！我已经解析了《框架合作协议_V3》。我内置了 <strong>得理tech</strong> 模型。你可以向我询问关于这份合同的任何问题，或者让我帮你起草一份回复邮件。' : 
      'Hello! I have analyzed the "Framework Cooperation Agreement_V3". I have built-in <strong>DeLi Tech</strong> model. You can ask me any questions about this contract, or ask me to draft a reply email.', 
    loading: false 
  }
])

const formatMarkdown = (text) => {
  if (!text) return ''
  return text
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
}

const scrollToBottom = () => {
  nextTick(() => {
    if (chatContainer.value) {
      chatContainer.value.scrollTop = chatContainer.value.scrollHeight
    }
  })
}

const sendMessage = async () => {
  const text = userInput.value.trim()
  if (!text || isGeneratingChat.value) return

  chatMessages.value.push({ role: 'user', text: formatMarkdown(text), loading: false })
  userInput.value = ''
  isGeneratingChat.value = true
  scrollToBottom()

  const modelMsgIndex = chatMessages.value.push({ role: 'model', text: '', loading: true, loadingText: '正在分析合同并查询法律知识...' }) - 1
  scrollToBottom()

  try {
    // 1. 从后端获取真实合同内容
    let contractContent = ''
    if (selectedContract.value) {
      const selected = contracts.value.find(c => c.id === selectedContract.value)
      if (selected) {
        try {
          const { getToken } = await import('../lib/api.js')
          const token = getToken()
          const contentRes = await fetch(`/api/v1/document/${selectedContract.value}/content`, {
            headers: { 'Authorization': `Bearer ${token}` }
          })
          if (contentRes.ok) {
            const data = await contentRes.json()
            contractContent = data.content || ''
          }
        } catch (e) {
          console.error('获取合同内容失败:', e)
        }
        if (!contractContent) {
          contractContent = `合同名称：${selected.name}\n[合同内容加载失败，请确认文件已正确上传]`
        }
      }
    }

    // 2. 分析用户问题
    const isCaseQuery = text.includes('案例') || text.includes('判例') || text.includes('判决') || text.includes('纠纷')
    const isLawQuery = text.includes('法') || text.includes('规定') || text.includes('条款') || text.includes('法律')
    const isContractQuery = text.includes('合同') || text.includes('条款') || text.includes('风险') || text.includes('违约')
    
    let responseText = ''
    
    if (isContractQuery) {
      // 合同相关问题，先分析合同内容，然后调用API
      responseText = '<strong>📄 合同分析：</strong><br><br>'
      
      if (contractContent) {
        responseText += `已提取合同内容：${contracts.value.find(c => c.id === selectedContract.value)?.name}<br><br>`
        
        // 3. 分别调用法规和案例API（关键词基于合同类型智能生成）
        const { type: ctType, keywords: ctCaseKeywords, lawKeywords: ctLawKeywords } = detectContractType()
        responseText += `<strong>🔍 ${ctType}合同相关法律分析：</strong><br><br>`
        
        // 调用法规API
        try {
          const lawKw = [ctType, ...ctLawKeywords.slice(0, 3)]
          const lawResponse = await fetch(`${API_BASE}/deli/law`, {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json'
            },
            body: JSON.stringify({
              keywords: lawKw,
              page_no: 1,
              page_size: 3
            })
          })
          
          const lawResult = await lawResponse.json()
          if (lawResult.success && lawResult.data) {
            const laws = lawResult.data.body?.data || lawResult.data.list || []
            if (laws.length > 0) {
              responseText += '<strong>📚 相关法律法规：</strong><br><br>'
              laws.forEach((item, index) => {
                responseText += `${index + 1}. ${item.title || '法规名称'}<br>`
                if (item.publisherName) responseText += `   发布部门：${item.publisherName}<br>`
                responseText += '<br>'
              })
            }
          }
        } catch (error) {
          console.error('法规查询失败:', error)
        }
        
        // 调用案例API
        try {
          const caseResponse = await fetch(`${API_BASE}/deli/case`, {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json'
            },
            body: JSON.stringify({
              keywords: [ctType, ...ctCaseKeywords.slice(0, 3)],
              page_no: 1,
              page_size: 3
            })
          })
          
          const caseResult = await caseResponse.json()
          if (caseResult.success && caseResult.data) {
            const cases = caseResult.data.body?.data || caseResult.data.list || []
            if (cases.length > 0) {
              responseText += '<strong>📋 相关法律案例：</strong><br><br>'
              cases.forEach((item, index) => {
                responseText += `${index + 1}. ${item.title || '案例名称'}<br>`
                if (item.court) responseText += `   法院：${item.court}<br>`
                responseText += '<br>'
              })
            }
          }
        } catch (error) {
          console.error('案例查询失败:', error)
        }
        
        // 4. 基于实际API数据生成分析，不再使用硬编码假内容
        responseText += '<strong>💡 综合分析：</strong><br><br>'
        responseText += `针对您关于"${text}"的问题，系统已从得理法律数据库检索到与<b>${ctType}合同</b>相关的法律法规和司法案例（如上所示）。<br><br>`
        responseText += '建议您：<br>'
        responseText += '• 参考上述法规了解您的法律权利<br>'
        responseText += '• 查看类似案例了解司法实践中的处理方式<br>'
        responseText += '• 如需深入分析某具体条款，可在上部"🛡️ 智能审查 Agent"模块上传合同后使用 AI 审查功能'
      } else {
        responseText += '⚠️ 未选择合同或合同内容为空，请先在「智能审查 Agent」模块上传合同文件。'
      }
    } else if (isCaseQuery || isLawQuery) {
      // 直接的法律查询，关键词结合用户输入 + 合同类型
      const apiEndpoint = isCaseQuery ? '/deli/case' : '/deli/law'
      const { type: dcType, keywords: dcKeywords, lawKeywords: dcLawKeywords } = detectContractType()
      const smartKw = (isCaseQuery ? dcKeywords : dcLawKeywords).slice(0, 2)
      const keywords = [...new Set([...smartKw, text.length > 20 ? text.substring(0, 20) : text])]
      
      const response = await fetch(`${API_BASE}${apiEndpoint}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          keywords: keywords,
          page_no: 1,
          page_size: 5
        })
      })
      
      const result = await response.json()
      
      if (result.success && result.data) {
        const items = result.data.body?.data || result.data.list || []
        if (items.length > 0) {
          responseText = isCaseQuery 
            ? '<strong>📋 相关法律案例：</strong><br><br>'
            : '<strong>📚 相关法律法规：</strong><br><br>'
          
          items.forEach((item, index) => {
            responseText += `${index + 1}. ${item.title || '未命名'}<br>`
            if (item.court || item.publisherName) {
              responseText += `   ${isCaseQuery ? '法院' : '部门'}：${item.court || item.publisherName}<br>`
            }
            if (item.caseNumber || item.activeDate) {
              responseText += `   ${isCaseQuery ? '案号' : '生效日期'}：${item.caseNumber || item.activeDate}<br>`
            }
            responseText += '<br>'
          })
        } else {
          responseText = `<strong>⚠️ 未找到相关${isCaseQuery ? '案例' : '法规'}。</strong><br>尝试使用其他关键词搜索。`
        }
      } else {
        responseText = `<strong>⚠️ 查询${isCaseQuery ? '案例' : '法规'}失败</strong><br>请稍后重试或检查API配置。`
      }
    } else {
      // 其他问题 - 尝试调用 SiliconFlow LLM
      responseText = `您的问题是："${text}"<br><br>`
      responseText += '正在调用 AI 模型分析...<br>'
      
      try {
        const llmResponse = await fetch(`${API_BASE}/chat`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            question: text + (selectedContract.value ? `\n\n（当前选中合同：${contracts.value.find(c => c.id === selectedContract.value)?.name || ''}）` : '')
          })
        })
        
        if (llmResponse.ok) {
          const llmResult = await llmResponse.json()
          if (llmResult.reply && !llmResult.reply.includes('功能开发中') && !llmResult.reply.includes('未配置')) {
            // 直接显示 LLM 回答，不做 Markdown 格式化
            responseText = llmResult.reply.replace(/\n/g, '<br>')
          } else {
            responseText += '<br><br>⚠️ LLM 服务未就绪，请检查后端 SILICONFLOW_API_KEY 配置。'
            responseText += '<br><br>' + _getFallbackResponse(text)
          }
        } else {
          responseText += `<br><br>LLM 调用失败 (${llmResponse.status})，使用本地分析：`
          responseText += '<br><br>' + _getFallbackResponse(text)
        }
      } catch (llmError) {
        console.error('LLM调用错误:', llmError)
        responseText += '<br><br>' + _getFallbackResponse(text)
      }
    }

    chatMessages.value[modelMsgIndex].loading = false
    chatMessages.value[modelMsgIndex].text = responseText
  } catch (error) {
    chatMessages.value[modelMsgIndex].loading = false
    chatMessages.value[modelMsgIndex].text = `<strong>⚠️ 发生错误：</strong><br>${error.message}<br><br>请确保后端服务已启动（运行 python app/main.py）`
  }
  
  isGeneratingChat.value = false
  scrollToBottom()
}

// 智能检测当前选中合同的类型，用于生成精准搜索关键词
const detectContractType = () => {
  const selected = selectedContract.value 
    ? contracts.value.find(c => c.id === selectedContract.value) 
    : null
  const name = (selected?.name || selected?.filename || '').toLowerCase()
  
  if (!name) return { type: '通用', keywords: ['合同纠纷'], lawKeywords: ['民法典', '合同法'] }
  
  if (name.includes('跨境') || name.includes('涉外') || name.includes('外贸') || name.includes('国际')) {
    return { type: '跨境/涉外', keywords: ['涉外商事', '跨境贸易', '国际仲裁', '涉外合同', '法律适用'], lawKeywords: ['涉外民事关系法律适用法', '联合国国际货物销售合同公约', '国际贸易', '涉外经济法'] }
  }
  if (name.includes('劳动') || name.includes('员工') || name.includes('聘用') || name.includes('人事')) {
    return { type: '劳动', keywords: ['劳动争议', '劳动合同', '违法解除', '经济补偿'], lawKeywords: ['劳动合同法', '劳动法', '社会保险法', '劳动争议'] }
  }
  if (name.includes('技术') || name.includes('开发') || name.includes('软件')) {
    return { type: '技术', keywords: ['技术合同', '软件开发', '知识产权', '交付验收'], lawKeywords: ['专利法', '著作权法', '软件保护条例', '技术合同'] }
  }
  if (name.includes('采购') || name.includes('销售') || name.includes('买卖')) {
    return { type: '买卖', keywords: ['买卖合同', '货款纠纷', '质量争议', '交付'], lawKeywords: ['民法典合同编', '买卖合同', '产品质量法'] }
  }
  if (name.includes('保密') || name.includes('竞业')) {
    return { type: '保密/竞业', keywords: ['竞业限制', '商业秘密', '保密义务'], lawKeywords: ['反不正当竞争法', '劳动合同法', '商业秘密'] }
  }
  if (name.includes('服务') || name.includes('外包')) {
    return { type: '服务', keywords: ['服务合同', '服务质量', '外包纠纷'], lawKeywords: ['民法典合同编', '服务合同', '外包服务'] }
  }
  if (name.includes('股权') || name.includes('投资')) {
    return { type: '股权/投资', keywords: ['股权转让', '投资纠纷', '对赌协议'], lawKeywords: ['公司法', '股权转让', '证券法'] }
  }
  return { type: '通用', keywords: ['合同纠纷', '违约责任'], lawKeywords: ['民法典', '合同法'] }
}

const searchLegalCases = async () => {
  const { type, keywords } = detectContractType()
  console.log(`📋 检测到合同类型: ${type}，案例搜索关键词:`, keywords)
  isSearching.value = true
  
  const modelMsgIndex = chatMessages.value.push({ 
    role: 'model', 
    text: '', 
    loading: true,
    loadingText: '正在查询相关案例，请稍候...'
  }) - 1
  scrollToBottom()
  
  try {
    console.log('正在调用案例API:', `${API_BASE}/deli/case`)
    const response = await fetch(`${API_BASE}/deli/case`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        keywords: keywords,
        page_no: 1,
        page_size: 5
      })
    })

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${response.statusText}`)
    }

    const result = await response.json()
    console.log('案例查询结果:', result)

    let responseText = '<strong>📋 相关法律案例：</strong><br><br>'
    
    if (result.success && result.data?.body?.data && result.data.body.data.length > 0) {
      const cases = result.data.body.data
      responseText += `找到 ${cases.length} 个相关案例（来自得理法律数据库）<br><br>`
      cases.forEach((item, index) => {
        responseText += `${index + 1}. ${item.title || item.caseName || `案例 ${index + 1}`}<br>`
        if (item.court) responseText += `   法院：${item.court}<br>`
        if (item.caseNumber) responseText += `   案号：${item.caseNumber}<br>`
        if (item.judgementDate) responseText += `   裁判日期：${item.judgementDate}<br>`
        if (item.cause) responseText += `   案由：${item.cause.substring(0, 50)}<br>`
        if (item.content) responseText += `   ${item.content.substring(0, 80)}...<br>`
        responseText += '<br>'
      })
      responseText += `<br>以上为根据您上传的${type}合同匹配的真实法律案例。`
    } else {
      responseText = '<strong>📋 案例查询结果</strong><br><br>'
      responseText += `未找到与${type}合同相关的案例数据。<br><br>`
      responseText += '这可能是因为：<br>'
      responseText += '• 合同内容较为特殊，暂无匹配案例<br>'
      responseText += '• 可尝试更换合同类型或关键词重新查询<br>'
    }

    chatMessages.value[modelMsgIndex].text = responseText
  } catch (error) {
    console.error('查询案例失败:', error)
    chatMessages.value[modelMsgIndex].text = `<strong>⚠️ 案例查询失败：</strong><br>${error.message}<br><br>请检查后端服务是否正常运行`
  }
  
  chatMessages.value[modelMsgIndex].loading = false
  isSearching.value = false
  scrollToBottom()
}

const searchLaws = async () => {
  const { type, lawKeywords } = detectContractType()
  const keywords = lawKeywords
  console.log(`📚 检测到合同类型: ${type}，法规搜索关键词:`, keywords)
  isSearching.value = true
  
  const modelMsgIndex = chatMessages.value.push({ 
    role: 'model', 
    text: '', 
    loading: true,
    loadingText: '正在查询相关法规...'
  }) - 1
  scrollToBottom()
  
  try {
    console.log('正在调用法规API:', `${API_BASE}/deli/law`)
    const response = await fetch(`${API_BASE}/deli/law`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        keywords: keywords,
        page_no: 1,
        page_size: 5
      })
    })

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${response.statusText}`)
    }

    const result = await response.json()
    console.log('法规查询结果:', result)

    let responseText = '<strong>📚 相关法律法规：</strong><br><br>'
    
    if (result.success && result.data?.body?.data && result.data.body.data.length > 0) {
      const laws = result.data.body.data
      responseText += `找到 ${laws.length} 条相关法规（来自得理法律数据库）<br><br>`
      laws.forEach((item, index) => {
        responseText += `${index + 1}. ${item.lawName || item.title || `法规 ${index + 1}`}<br>`
        if (item.lawLevel || item.levelName) responseText += `   效力层级：${item.lawLevel || item.levelName}<br>`
        if (item.publisherName) responseText += `   发布机关：${item.publisherName}<br>`
        if (item.publishDate) responseText += `   发布日期：${item.publishDate}<br>`
        if (item.timelinessName) responseText += `   时效性：${item.timelinessName}<br>`
        responseText += '<br>'
      })
      responseText += `以上法规适用于${type}相关问题。`
    } else {
      responseText = '<strong>📚 法规查询结果</strong><br><br>'
      responseText += `未找到与${type}合同相关的法规数据。<br><br>`
      responseText += '建议尝试更换关键词搜索，或直接询问具体法律问题。'
    }

    chatMessages.value[modelMsgIndex].text = responseText
  } catch (error) {
    console.error('查询法规失败:', error)
    chatMessages.value[modelMsgIndex].text = `<strong>⚠️ 法规查询失败：</strong><br>${error.message}<br><br>请检查后端服务是否正常运行`
  }
  
  chatMessages.value[modelMsgIndex].loading = false
  isSearching.value = false
  scrollToBottom()
}

// LLM 不可用时的本地回退回答（不再返回假内容）
const _getFallbackResponse = (question) => {
  if (!selectedContract.value) return '💡 请先选择一个合同，或询问具体的法律问题。'
  
  const { type } = detectContractType()
  return `已收到您的问题："${question}"<br><br>当前选中合同类型：<b>${type}合同</b><br><br>AI 模型暂未就绪（需配置 SILICONFLOW_API_KEY）。<br>建议您：<br>• 使用"🛡️ 智能审查 Agent"模块上传合同进行 AI 自动审查<br>• 点击"🔍 查询案例"或"📚 查询法规"按钮获取得理数据库中的真实法律信息<br>• 尝试更具体的问题`
}
</script>
