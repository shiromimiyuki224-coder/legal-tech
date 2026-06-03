<template>
  <div class="h-full flex flex-col animate-fade-in pb-4 overflow-y-auto scrollbar-thin scrollbar-thumb-cyan-500 scrollbar-track-slate-800">
    <header class="flex justify-between items-center py-2 mb-4 shrink-0">
      <div>
        <h2 class="text-2xl font-bold text-white flex items-center gap-2">
          智能审查 Agent
          <span class="text-xs font-normal px-2 py-1 rounded bg-cyan-500/20 text-cyan-400 border border-cyan-500/30 ml-2 text-glow">AI Powered</span>
        </h2>
        <p class="text-xs text-slate-400 mt-1">多模态解析 · 结构化台账 · Redline红线标注</p>
      </div>
      <div class="flex gap-2">
        <button 
          @click="searchRelevantCases"
          :disabled="isSearching"
          class="text-xs px-3 py-1.5 rounded-lg bg-cyan-500/20 text-cyan-300 border border-cyan-500/30 hover:bg-cyan-500/30 transition disabled:opacity-50">
          🔍 相关案例
        </button>
        <button 
          @click="searchRelevantLaws"
          :disabled="isSearching"
          class="text-xs px-3 py-1.5 rounded-lg bg-purple-500/20 text-purple-300 border border-purple-500/30 hover:bg-purple-500/30 transition disabled:opacity-50">
          📚 相关法规
        </button>
        <button 
          v-if="fileUploaded"
          @click="exportWithRedline"
          :disabled="isExporting"
          class="text-xs px-3 py-1.5 rounded-lg bg-green-500/20 text-green-300 border border-green-500/30 hover:bg-green-500/30 transition disabled:opacity-50">
          📄 导出修订版
        </button>
      </div>
    </header>

    <!-- 上传区域 -->
    <div v-if="!fileUploaded" class="flex-1 flex items-center justify-center">
      <div class="glass glass-hover w-full max-w-2xl p-12 rounded-3xl border-dashed border-2 border-cyan-500/30 flex flex-col items-center justify-center text-center cursor-pointer relative overflow-hidden group" @click="triggerFileInput">
        <input 
          ref="fileInput" 
          type="file" 
          class="hidden"
          accept=".pdf,.doc,.docx,.txt,.jpg,.jpeg,.png"
          @change="handleFileUpload"
        >
        <div class="absolute inset-0 bg-gradient-to-b from-cyan-500/5 to-blue-600/5 translate-y-full group-hover:translate-y-0 transition-transform duration-500"></div>
        <div class="w-20 h-20 bg-slate-800 border border-cyan-500/40 rounded-full flex items-center justify-center mb-6 shadow-[0_0_30px_rgba(34,211,238,0.15)] group-hover:shadow-[0_0_40px_rgba(34,211,238,0.4)] transition-shadow">
          <UploadCloud class="w-10 h-10 text-cyan-400" />
        </div>
        <h3 class="text-xl font-semibold text-white mb-2">拖拽或点击上传合同文件</h3>
        <p class="text-sm text-slate-400 mb-6">支持 PDF, Word, 扫描件图片 (支持多模态理解 OCR)</p>
        <div class="flex gap-4 flex-wrap justify-center">
          <span class="text-xs bg-slate-800 text-cyan-300 px-3 py-1 rounded-full border border-cyan-500/20">🤖 AI智能条款提取</span>
          <span class="text-xs bg-slate-800 text-orange-300 px-3 py-1 rounded-full border border-orange-500/20">🔴 Redline 风险标注</span>
          <span class="text-xs bg-slate-800 text-green-300 px-3 py-1 rounded-full border border-green-500/20">📊 结构化台账</span>
          <span class="text-xs bg-slate-800 text-blue-300 px-3 py-1 rounded-full border border-blue-500/20">⚖️ 合规校验</span>
        </div>
      </div>
    </div>

    <!-- 已上传状态 - 完整的双屏对照交互 -->
    <div v-else class="flex-1 flex gap-4 h-full overflow-hidden">
      <!-- 左侧：原文 + 结构化摘要 + 高亮 -->
      <div class="glass rounded-2xl w-1/2 flex flex-col border-cyan-500/20">
        <!-- 文件头部 -->
        <div class="p-4 border-b border-cyan-500/20 flex justify-between items-center bg-slate-900/50 rounded-t-2xl">
          <span class="font-medium text-slate-200 flex items-center gap-2">
            <FileText class="w-4 h-4 text-cyan-400" /> {{ fileName }}
          </span>
          <div class="flex gap-2">
            <button @click="showStructureSummary = !showStructureSummary" class="text-xs text-cyan-400 hover:text-cyan-300 transition">
              {{ showStructureSummary ? '隐藏' : '显示' }}结构化摘要
            </button>
            <button @click="fileUploaded = false" class="text-xs text-slate-400 hover:text-red-400">重新上传</button>
          </div>
        </div>

        <!-- 结构化台账面板 -->
        <div v-if="showStructureSummary" class="p-4 border-b border-cyan-500/20 bg-gradient-to-r from-cyan-900/20 to-blue-900/20 animate-fade-in">
          <h4 class="text-sm font-semibold text-white mb-3 flex items-center gap-2">
            <Database class="w-4 h-4 text-cyan-400" /> 结构化台账
          </h4>
          <div class="grid grid-cols-2 gap-3 text-xs">
            <div class="bg-slate-800/50 p-2 rounded-lg">
              <span class="text-slate-400">甲方：</span>
              <span class="text-white font-medium">{{ contractInfo.partyA }}</span>
            </div>
            <div class="bg-slate-800/50 p-2 rounded-lg">
              <span class="text-slate-400">乙方：</span>
              <span class="text-white font-medium">{{ contractInfo.partyB }}</span>
            </div>
            <div class="bg-slate-800/50 p-2 rounded-lg">
              <span class="text-slate-400">标的额：</span>
              <span class="text-cyan-300 font-bold">{{ contractInfo.amount }}</span>
            </div>
            <div class="bg-slate-800/50 p-2 rounded-lg">
              <span class="text-slate-400">违约金比例：</span>
              <span class="text-red-400 font-bold">{{ contractInfo.penaltyRate }}</span>
            </div>
            <div class="bg-slate-800/50 p-2 rounded-lg">
              <span class="text-slate-400">管辖法院：</span>
              <span class="text-white font-medium">{{ contractInfo.court }}</span>
            </div>
            <div class="bg-slate-800/50 p-2 rounded-lg">
              <span class="text-slate-400">付款节点：</span>
              <span class="text-green-300 font-medium">{{ contractInfo.paymentTerms }}</span>
            </div>
          </div>
        </div>

        <!-- 原文内容（真实合同文本 + 风险高亮） -->
        <div class="flex-1 p-6 overflow-y-auto text-sm leading-relaxed text-slate-300 space-y-4 scrollbar-thin scrollbar-thumb-cyan-500 scrollbar-track-slate-800" ref="documentContent">
          <!-- 合同文本加载中 -->
          <div v-if="loadingReview" class="flex items-center justify-center h-full">
            <div class="text-center">
              <Loader2 class="w-8 h-8 text-cyan-400 animate-spin mx-auto mb-2" />
              <p class="text-slate-400">正在解析合同文本...</p>
            </div>
          </div>
          <!-- 展示真实合同文本 + 风险高亮标注 -->
          <div v-else-if="contractRawText" class="whitespace-pre-wrap text-xs leading-relaxed">
            <p class="text-xs text-slate-500 mb-3">📄 {{ fileName }} · {{ contractRawText.length }} 字符</p>
            <!-- 遍历风险点，在文本中高亮标注 -->
            <template v-for="risk in reviewRisks" :key="risk.id">
              <mark 
                v-if="risk.original_text"
                :class="[
                  'px-0.5 rounded cursor-pointer border-b-2 hover:opacity-80 transition-all',
                  getRiskColor(risk.risk_level) === 'red' ? 'bg-red-500/30 text-red-200 border-red-500 hover:bg-red-500/40' :
                  getRiskColor(risk.risk_level) === 'orange' ? 'bg-orange-500/30 text-orange-200 border-orange-500 hover:bg-orange-500/40' :
                  'bg-yellow-500/30 text-yellow-200 border-yellow-500 hover:bg-yellow-500/40'
                ]"
                @mouseenter="highlightRisk(risk.id)"
                @mouseleave="unhighlightRisk(risk.id)"
              >{{ risk.original_text }}</mark>
            </template>
            <p v-if="reviewRisks.length === 0" class="text-slate-400 whitespace-pre-wrap">{{ contractRawText }}</p>
          </div>
          <!-- 无文本时的占位 -->
          <div v-else class="flex items-center justify-center h-full">
            <p class="text-slate-500">合同文本加载中，或尝试重新上传...</p>
          </div>
        </div>
      </div>

      <!-- 右侧：多智能体审查结果 -->
      <div class="w-1/2 flex flex-col gap-4">
        <!-- 审查概览仪表盘 -->
        <div class="glass p-5 rounded-2xl shrink-0">
          <div class="flex items-center justify-between mb-4">
            <h3 class="text-lg font-bold text-white flex items-center gap-2">
              <ShieldCheck class="w-5 h-5 text-cyan-400" /> 多智能体协同审查
            </h3>
            <div class="flex gap-2">
              <button 
                v-for="agent in activeAgents" 
                :key="agent.id"
                @click="switchAgent(agent.id)"
                :class="`text-[10px] px-2 py-1 rounded ${currentAgent === agent.id ? agent.activeClass : 'bg-slate-700 text-slate-300'} transition`"
              >
                {{ agent.icon }} {{ agent.name }}
              </button>
            </div>
          </div>
          
          <!-- 风险评分环形图 -->
          <div class="flex items-center gap-6">
            <div class="relative w-24 h-24 shrink-0">
              <svg class="w-full h-full transform -rotate-90">
                <circle cx="48" cy="48" r="44" stroke="rgba(34,211,238,0.1)" stroke-width="8" fill="none" />
                <circle cx="48" cy="48" r="44" stroke="#f87171" stroke-width="8" fill="none" stroke-dasharray="276" stroke-dashoffset="97" class="transition-all duration-1000" />
              </svg>
              <div class="absolute inset-0 flex flex-col items-center justify-center">
                <span class="text-xl font-bold text-red-400">{{ riskScore }}</span>
                <span class="text-[10px] text-slate-400">风险分</span>
              </div>
            </div>
            
            <!-- 风险分级统计 -->
            <div class="flex-1 grid grid-cols-3 gap-2">
              <div class="bg-red-500/10 border border-red-500/30 rounded-lg p-2 text-center">
                <div class="text-lg font-bold text-red-400">{{ riskStats.high }}</div>
                <div class="text-[10px] text-red-300">高危</div>
              </div>
              <div class="bg-orange-500/10 border border-orange-500/30 rounded-lg p-2 text-center">
                <div class="text-lg font-bold text-orange-400">{{ riskStats.medium }}</div>
                <div class="text-[10px] text-orange-300">中风险</div>
              </div>
              <div class="bg-yellow-500/10 border border-yellow-500/30 rounded-lg p-2 text-center">
                <div class="text-lg font-bold text-yellow-400">{{ riskStats.low }}</div>
                <div class="text-[10px] text-yellow-300">低风险</div>
              </div>
            </div>
          </div>
        </div>

        <!-- 风险卡片列表（AI真实审查结果） -->
        <div class="flex-1 overflow-y-auto space-y-4 pr-2 scrollbar-thin scrollbar-thumb-cyan-500 scrollbar-track-slate-800">
          <!-- AI审查加载中 -->
          <div v-if="loadingReview" class="flex flex-col items-center justify-center py-12">
            <Loader2 class="w-10 h-10 text-cyan-400 animate-spin mb-3" />
            <p class="text-slate-300 text-sm">AI 正在全面审查合同条款...</p>
            <p class="text-xs text-slate-500 mt-1">调用 SiliconFlow GLM-4.7 多智能体协同审查</p>
          </div>
          
          <!-- 审查摘要（仅审查成功时显示） -->
          <div v-else-if="reviewCompleted && reviewSummary" class="glass p-3 rounded-lg border border-cyan-500/20 text-xs text-slate-300 leading-relaxed">
            <span class="text-cyan-400 font-medium">AI 审查摘要：</span>{{ reviewSummary }}
          </div>
          
          <!-- 动态风险卡片（来自AI真实审查） -->
          <RiskCard 
            v-for="risk in reviewRisks" 
            :key="risk.id"
            :id="risk.id"
            :title="risk.risk_name"
            :level="getRiskLevelLabel(risk.risk_level)"
            :levelColor="getRiskColor(risk.risk_level)"
            :originalText="risk.original_text"
            :analysis="risk.redline_suggestion"
            :agentAnalysis="risk.legal_basis || ''"
            :playbookRule="risk.playbook_reference || 'AI 智能分析'"
            :rewrittenText="rewrittenClauses[risk.id]"
            :isRewriting="!!isRewriting[risk.id]"
            :isActive="activeRiskId === risk.id"
            @rewrite="rewriteRiskClause(risk)"
            @adopt-change="adoptChange(risk.id)"
          />
          
          <!-- 审查成功但无风险（极少见） -->
          <div v-if="!loadingReview && reviewCompleted && reviewRisks.length === 0" class="text-center py-8">
            <ShieldCheck class="w-12 h-12 text-green-400 mx-auto mb-3" />
            <p class="text-green-300 text-sm">未发现重大风险</p>
            <p class="text-xs text-slate-400 mt-1">该合同条款基本合规</p>
          </div>
          
          <!-- 审查失败/未完成 -->
          <div v-if="!loadingReview && !reviewCompleted && reviewRisks.length === 0" class="text-center py-8">
            <AlertTriangle class="w-10 h-10 text-red-400 mx-auto mb-3" />
            <p class="text-red-300 text-sm">AI 审查未完成</p>
            <p class="text-xs text-slate-400 mt-1 max-w-xs mx-auto">
              {{ reviewError || reviewSummary || '请检查后端服务及 SiliconFlow API 配置' }}
            </p>
          </div>
        </div>

        <!-- 导出操作栏 -->
        <div class="glass p-4 rounded-2xl shrink-0 flex justify-between items-center">
          <div class="text-xs text-slate-400">
            已采纳 <span class="text-green-400 font-bold">{{ adoptedChanges.length }}</span> 处修改
          </div>
          <div class="flex gap-2">
            <button 
              @click="exportWithRedline"
              :disabled="isExporting || adoptedChanges.length === 0"
              class="text-xs px-4 py-2 rounded-lg bg-green-600 hover:bg-green-500 text-white transition disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
            >
              <Download class="w-4 h-4" /> 导出Word修订版
            </button>
            <button 
              @click="exportReport"
              class="text-xs px-4 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white transition flex items-center gap-2"
            >
              <FileText class="w-4 h-4" /> 导出审查报告
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- 法律信息检索结果弹窗 -->
    <div v-if="showLegalModal" class="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4" @click.self="showLegalModal = false">
      <div class="glass w-full max-w-4xl max-h-[80vh] rounded-2xl border border-cyan-500/30 overflow-hidden animate-fade-in">
        <div class="p-5 border-b border-cyan-500/20 flex justify-between items-center bg-slate-900/80">
          <h3 class="text-lg font-bold text-white flex items-center gap-2">
            <Scale v-if="legalModalType === 'cases'" class="w-5 h-5 text-cyan-400" />
            <BookOpen v-else class="w-5 h-5 text-purple-400" />
            {{ legalModalType === 'cases' ? '🔍 相关法律案例' : '📚 相关法律法规' }}
          </h3>
          <button @click="showLegalModal = false" class="text-slate-400 hover:text-white transition">
            ✕
          </button>
        </div>

        <div class="p-6 overflow-y-auto max-h-[calc(80vh-120px)] scrollbar-thin scrollbar-thumb-cyan-500">
          <!-- 搜索关键词区域 -->
          <div class="mb-6 p-4 bg-slate-800/50 rounded-xl border border-slate-700">
            <div class="flex items-center justify-between mb-3">
              <span class="text-xs font-medium text-slate-400 flex items-center gap-2">
                <Search class="w-3.5 h-3.5" />
                搜索关键词
              </span>
              <button @click="retrySearch" class="text-[11px] px-3 py-1 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white transition flex items-center gap-1">
                <RefreshCw class="w-3 h-3" />
                重新搜索
              </button>
            </div>
            <div class="flex flex-wrap gap-2">
              <span v-for="(kw, idx) in currentKeywords" :key="idx" class="px-3 py-1.5 text-[11px] rounded-full bg-cyan-500/20 text-cyan-300 border border-cyan-500/30">
                {{ kw }}
              </span>
            </div>
          </div>

          <!-- 加载状态 -->
          <div v-if="isSearching" class="flex flex-col items-center justify-center py-12">
            <Loader2 class="w-12 h-12 text-cyan-400 animate-spin mb-4" />
            <p class="text-slate-300">正在检索{{ legalModalType === 'cases' ? '案例' : '法规' }}...</p>
            <p class="text-xs text-slate-500 mt-2">调用得理法律AI引擎</p>
          </div>

          <!-- 错误状态 -->
          <div v-else-if="legalError" class="text-center py-12">
            <AlertCircle class="w-16 h-16 text-red-400 mx-auto mb-4" />
            <p class="text-red-300 font-medium">检索失败</p>
            <p class="text-xs text-slate-400 mt-2">{{ legalError }}</p>
            <button @click="retrySearch" class="mt-4 px-4 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white text-sm transition">
              🔄 重试
            </button>
          </div>

          <!-- 案例列表 -->
          <div v-else-if="legalModalType === 'cases' && legalInfo.cases?.data?.body?.data" class="space-y-4">
            <div class="text-sm text-slate-400 mb-4">
              找到 <span class="text-cyan-400 font-bold">{{ legalInfo.cases.data.body.data.length }}</span> 个相关案例
              <span class="text-xs text-slate-500 ml-2">（点击查看完整内容）</span>
            </div>
            <div
              v-for="(caseItem, index) in legalInfo.cases.data.body.data"
              :key="index"
              @click="loadCaseDetail(caseItem)"
              :class="[
                'bg-slate-800/50 p-4 rounded-xl border transition cursor-pointer',
                selectedCaseId === caseItem.id ? 'border-cyan-500 bg-cyan-900/20' : 'border-cyan-500/20 hover:border-cyan-500/40'
              ]"
            >
              <div class="flex items-start justify-between mb-2">
                <h4 class="text-sm font-semibold text-white flex items-center gap-2">
                  <Gavel class="w-4 h-4 text-orange-400" />
                  {{ caseItem.caseNumber || `案例 ${index + 1}` }}
                </h4>
                <div class="flex items-center gap-2">
                  <span class="text-[10px] px-2 py-1 rounded bg-orange-500/20 text-orange-300">{{ caseItem.caseType || '民事案件' }}</span>
                  <ChevronRight v-if="selectedCaseId !== caseItem.id" class="w-4 h-4 text-slate-500" />
                  <ChevronDown v-else class="w-4 h-4 text-cyan-400" />
                </div>
              </div>
              <p class="text-xs text-slate-300 leading-relaxed line-clamp-3 mb-3">
                {{ caseItem.summary || caseItem.title || (caseItem.content ? caseItem.content.substring(0, 150) : '') || caseItem.caseName || '案例内容加载中...' }}
              </p>
              <div class="flex gap-4 text-[10px] text-slate-500">
                <span>🏛️ {{ caseItem.court || '法院信息' }}</span>
                <span>📅 {{ caseItem.judgementDate || '裁判日期' }}</span>
              </div>

              <!-- 案例详情（展开显示） -->
              <div v-if="selectedCaseId === caseItem.id && caseDetail" class="mt-4 pt-4 border-t border-cyan-500/30 animate-fade-in">
                <div v-if="isLoadingCaseDetail" class="flex items-center justify-center py-6">
                  <Loader2 class="w-6 h-6 text-cyan-400 animate-spin mr-2" />
                  <span class="text-sm text-slate-300">正在加载案例详情...</span>
                </div>
                <div v-else-if="caseDetailError" class="bg-red-900/20 p-3 rounded-lg border border-red-500/30">
                  <AlertCircle class="w-4 h-4 text-red-400 inline mr-1" />
                  <span class="text-red-300 text-xs">{{ caseDetailError }}</span>
                </div>
                <div v-else class="space-y-3">
                  <div class="grid grid-cols-2 gap-2 text-xs">
                    <div class="bg-slate-900/50 p-2 rounded">
                      <span class="text-slate-500">案号：</span>
                      <span class="text-white">{{ caseDetail.caseNumber || '-' }}</span>
                    </div>
                    <div class="bg-slate-900/50 p-2 rounded">
                      <span class="text-slate-500">案件类型：</span>
                      <span class="text-white">{{ caseDetail.caseType || '-' }}</span>
                    </div>
                    <div class="bg-slate-900/50 p-2 rounded">
                      <span class="text-slate-500">审理法院：</span>
                      <span class="text-white">{{ caseDetail.court || '-' }}</span>
                    </div>
                    <div class="bg-slate-900/50 p-2 rounded">
                      <span class="text-slate-500">裁判日期：</span>
                      <span class="text-white">{{ caseDetail.judgementDate || '-' }}</span>
                    </div>
                  </div>

                  <div class="bg-slate-900/50 p-3 rounded">
                    <h5 class="text-xs font-semibold text-slate-300 mb-2">当事人</h5>
                    <div class="text-xs text-slate-400 space-y-1">
                      <div v-for="(party, idx) in caseDetail.parties" :key="idx">{{ party }}</div>
                    </div>
                  </div>

                  <div class="bg-gradient-to-br from-slate-900 to-slate-800 p-4 rounded-lg border border-cyan-500/20">
                    <h5 class="text-sm font-semibold text-white mb-3 flex items-center gap-2">
                      <FileText class="w-4 h-4 text-cyan-400" /> 裁判文书
                    </h5>
                    <div class="text-xs text-slate-300 leading-relaxed whitespace-pre-wrap max-h-96 overflow-y-auto scrollbar-thin scrollbar-thumb-cyan-500 pr-2">
                      {{ caseDetail.content || '暂无内容' }}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 法规列表 -->
          <div v-else-if="legalModalType === 'laws' && legalInfo.laws?.data?.body?.data" class="space-y-4">
            <div class="text-sm text-slate-400 mb-4">
              找到 <span class="text-purple-400 font-bold">{{ legalInfo.laws.data.body.data.length }}</span> 条相关法规
              <span class="text-xs text-slate-500 ml-2">（点击查看完整内容）</span>
            </div>
            <div
              v-for="(law, index) in legalInfo.laws.data.body.data"
              :key="index"
              @click="loadLawDetail(law)"
              :class="[
                'bg-slate-800/50 p-4 rounded-xl border transition cursor-pointer',
                selectedLawId === (law.id || law.lawsId || law.lawId) ? 'border-purple-500 bg-purple-900/20' : 'border-purple-500/20 hover:border-purple-500/40'
              ]"
            >
              <div class="flex items-start justify-between mb-2">
                <h4 class="text-sm font-semibold text-white flex items-center gap-2">
                  <BookOpen class="w-4 h-4 text-purple-400" />
                  {{ law.lawName || `法规 ${index + 1}` }}
                </h4>
                <div class="flex items-center gap-2">
                  <span class="text-[10px] px-2 py-1 rounded bg-purple-500/20 text-purple-300">{{ law.lawLevel || '法律法规' }}</span>
                  <ChevronRight v-if="selectedLawId !== (law.id || law.lawsId || law.lawId)" class="w-4 h-4 text-slate-500" />
                  <ChevronDown v-else class="w-4 h-4 text-purple-400" />
                </div>
              </div>
              <p class="text-xs text-slate-300 leading-relaxed line-clamp-3 mb-3">
                {{ law.content || law.article || '点击加载详细内容...' }}
              </p>
              <div class="flex gap-4 text-[10px] text-slate-500">
                <span v-if="law.publishedDate">📅 发布：{{ law.publishedDate }}</span>
                <span v-if="law.effectiveDate">✨ 生效：{{ law.effectiveDate }}</span>
              </div>

              <!-- 法规详情（展开显示） -->
              <div v-if="selectedLawId === (law.id || law.lawsId || law.lawId) && lawDetail" class="mt-4 pt-4 border-t border-purple-500/30 animate-fade-in">
                <div v-if="isLoadingDetail" class="flex items-center justify-center py-6">
                  <Loader2 class="w-6 h-6 text-purple-400 animate-spin mr-2" />
                  <span class="text-sm text-slate-300">正在加载法规详情...</span>
                </div>
                <div v-else-if="detailError" class="bg-red-900/20 p-3 rounded-lg border border-red-500/30">
                  <AlertCircle class="w-4 h-4 text-red-400 inline mr-1" />
                  <span class="text-red-300 text-xs">{{ detailError }}</span>
                </div>
                <div v-else class="space-y-3">
                  <div class="grid grid-cols-2 gap-2 text-xs">
                    <div class="bg-slate-900/50 p-2 rounded">
                      <span class="text-slate-500">发布机关：</span>
                      <span class="text-white">{{ lawDetail.publisherName || law.publisherName || '-' }}</span>
                    </div>
                    <div class="bg-slate-900/50 p-2 rounded">
                      <span class="text-slate-500">发布日期：</span>
                      <span class="text-white">{{ lawDetail.publishDate || law.publishDate || '-' }}</span>
                    </div>
                    <div class="bg-slate-900/50 p-2 rounded">
                      <span class="text-slate-500">时效性：</span>
                      <span :class="(lawDetail.timelinessName || law.timelinessName) === '现行有效' ? 'text-green-400' : 'text-orange-400'">
                        {{ lawDetail.timelinessName || law.timelinessName || '-' }}
                      </span>
                    </div>
                    <div class="bg-slate-900/50 p-2 rounded">
                      <span class="text-slate-500">效力层级：</span>
                      <span class="text-cyan-300">{{ lawDetail.levelName || law.lawLevel || law.levelName || '-' }}</span>
                    </div>
                  </div>

                  <div class="bg-gradient-to-br from-slate-900 to-slate-800 p-4 rounded-lg border border-purple-500/20">
                    <h5 class="text-sm font-semibold text-white mb-3 flex items-center gap-2">
                      <FileText class="w-4 h-4 text-purple-400" /> 法规正文
                    </h5>
                    <div class="text-xs text-slate-300 leading-relaxed whitespace-pre-wrap max-h-96 overflow-y-auto scrollbar-thin scrollbar-thumb-purple-500 pr-2">
                      {{ lawDetail.content || lawDetail.lawDetailContent || law.summary || '点击加载详细内容...' }}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 无数据 -->
          <div v-else class="text-center py-12">
            <FileText class="w-16 h-16 text-slate-600 mx-auto mb-4" />
            <p class="text-slate-400">暂无数据</p>
          </div>
        </div>

        <div class="p-4 border-t border-cyan-500/20 bg-slate-900/80 flex justify-end">
          <button @click="showLegalModal = false" class="px-6 py-2 rounded-lg glass glass-hover text-slate-300 text-sm transition">
            关闭
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { UploadCloud, FileText, Database, ShieldCheck, Download, Scale, BookOpen, Loader2, AlertCircle, AlertTriangle, Gavel, ChevronRight, ChevronDown, Search, RefreshCw } from 'lucide-vue-next'
import { getToken } from '../lib/api.js'
import RiskCard from '../components/RiskCard.vue'

const emit = defineEmits(['rewrite-clause'])

const fileUploaded = ref(false)
const fileName = ref('框架合作协议_V3.pdf')
const showStructureSummary = ref(true)
const rewrittenClauses = reactive({ penalty: null, ip: null, resource: null })
const isRewriting = reactive({ penalty: false, ip: false, resource: false })
const isSearching = ref(false)
const isExporting = ref(false)
const legalInfo = ref({ cases: null, laws: null })
const activeRiskId = ref(null)
const currentAgent = ref('extract')
const adoptedChanges = ref([])
const fileInput = ref(null)
const documentContent = ref(null)
const reviewRisks = ref([])
const loadingReview = ref(false)
const reviewSummary = ref('')
const reviewError = ref('')  // 后端返回的具体失败原因
const contractRawText = ref('')
const reviewCompleted = ref(false)  // 区分「审查成功」与「审查失败」

// 法律检索弹窗状态
const showLegalModal = ref(false)
const legalModalType = ref('cases') // 'cases' 或 'laws'
const legalError = ref(null)
const currentKeywords = ref([])

// 法规详情状态
const selectedLawId = ref(null)
const lawDetail = ref(null)
const isLoadingDetail = ref(false)
const detailError = ref(null)

// 案例详情状态
const selectedCaseId = ref(null)
const caseDetail = ref(null)
const isLoadingCaseDetail = ref(false)
const caseDetailError = ref(null)

const API_BASE = '/api/v1'

// 结构化台账数据（上传合同后由AI提取填充）
const contractInfo = reactive({
  partyA: '--',
  partyB: '--',
  amount: '--',
  penaltyRate: '--',
  court: '--',
  paymentTerms: '--',
  preamble: '上传合同后将自动提取结构化信息...'
})

// 当前审查的合同类型（由后端判断，供关键词提取使用）
const contractType = ref('')

// 风险统计数据（由AI审查结果填充）
const riskScore = ref(0)
const riskStats = reactive({
  high: 0,
  medium: 0,
  low: 0
})

// 多智能体配置
const activeAgents = [
  { id: 'extract', name: '信息提取', icon: '🤖', activeClass: 'bg-cyan-500/20 text-cyan-300 border border-cyan-500/30' },
  { id: 'debate', name: '对抗辩论', icon: '⚔️', activeClass: 'bg-red-500/20 text-red-300 border border-red-500/30' },
  { id: 'compliance', name: '合规校验', icon: '✅', activeClass: 'bg-green-500/20 text-green-300 border border-green-500/30' }
]

// 文件上传处理
const triggerFileInput = () => {
  fileInput.value.click()
}

const handleFileUpload = async (event) => {
  const file = event.target.files[0]
  if (!file) return
  
  if (file.size > 50 * 1024 * 1024) {
    alert('文件大小超过50MB限制')
    return
  }
  
  // 立即切换到已上传状态，显示加载
  fileName.value = file.name
  fileUploaded.value = true
  loadingReview.value = true
  reviewRisks.value = []
  reviewSummary.value = ''
  reviewError.value = ''
  reviewCompleted.value = false
  
  const formData = new FormData()
  formData.append('file', file)
  formData.append('auto_review', 'true')
  
  try {
    // 使用一体化接口：上传+AI审查
    const response = await fetch(`${API_BASE}/document/upload-with-review`, {
      method: 'POST',
      body: formData
    })
    
    if (!response.ok) {
      const errText = await response.text().catch(() => '未知错误')
      throw new Error(`HTTP ${response.status}: ${errText}`)
    }
    
    const result = await response.json()
    console.log('上传+审查结果:', result)
    
    // 填充审查结果
    const review = result.review
    if (review && review.verified) {
      // 更新风险评分
      riskScore.value = review.score || 0
      
      // 更新风险统计
      const risks = review.risks || []
      reviewRisks.value = risks
      riskStats.high = risks.filter(r => r.risk_level === '高').length
      riskStats.medium = risks.filter(r => r.risk_level === '中').length
      riskStats.low = risks.filter(r => r.risk_level === '低').length
      
      // 更新审查摘要
      reviewSummary.value = review.summary || ''
      
      // 存储合同类型（供后续案例检索关键词使用）
      contractType.value = review.contract_type || ''
      console.log(`📋 合同类型: ${contractType.value}`)
      
      // 尝试从AI结果中提取合同结构化信息
      const ci = review.contract_info || {}
      if (ci.party_a || ci.甲方) contractInfo.partyA = ci.party_a || ci.甲方 || '--'
      if (ci.party_b || ci.乙方) contractInfo.partyB = ci.party_b || ci.乙方 || '--'
      if (ci.amount || ci.金额 || ci.标的额) contractInfo.amount = ci.amount || ci.金额 || ci.标的额 || '--'
      if (ci.penalty || ci.违约金) contractInfo.penaltyRate = ci.penalty || ci.违约金 || '--'
      if (ci.court || ci.管辖法院) contractInfo.court = ci.court || ci.管辖法院 || '--'
      if (ci.payment || ci.付款) contractInfo.paymentTerms = ci.payment || ci.付款 || '--'
      
      console.log(`✅ AI审查完成：${risks.length}个风险点，评分${review.score}`)
      reviewCompleted.value = true
    } else {
      // AI审查未完成或失败 - 不设 reviewSummary，让错误UI显示
      reviewCompleted.value = false
      reviewError.value = result.review_error || '后端返回了空审查结果'
      console.warn('未获取到AI审查结果', result)
    }
    
    // 尝试获取合同文本内容用于左侧显示
    if (result.doc_id) {
      try {
        const contentResp = await fetch(`${API_BASE}/document/${result.doc_id}/content`)
        if (contentResp.ok) {
          const contentData = await contentResp.json()
          contractRawText.value = contentData.content || ''
        }
      } catch (e) {
        console.warn('获取合同文本失败:', e)
      }
    }
    
  } catch (error) {
    console.error('上传+审查失败:', error)
    reviewCompleted.value = false
    reviewSummary.value = error.message || '网络请求失败'
    fileUploaded.value = true  // 保持上传状态，让用户可以重试
  } finally {
    loadingReview.value = false
  }
}

// 重试审查（不重新上传文件，只调用审查接口）
const retryReview = () => {
  if (!contractRawText.value && !reviewSummary.value) return
  alert('请重新上传文件以触发审查')
  fileUploaded.value = false
}

// 高亮联动功能
const highlightRisk = (riskId) => {
  activeRiskId.value = riskId
}

const unhighlightRisk = (riskId) => {
  if (activeRiskId.value === riskId) {
    activeRiskId.value = null
  }
}

// 切换智能体视角
const switchAgent = (agentId) => {
  currentAgent.value = agentId
}

// 条款重写功能（AI辅助 - 调用 SiliconFlow GLM-4.7）
const rewriteClause = async (riskId, originalText, problemDesc) => {
  isRewriting[riskId] = true

  try {
    // 1. 先调用得理法律API获取法规支撑（并行）
    const lawPromise = fetch(`${API_BASE}/deli/law`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        keywords: [problemDesc.substring(0, 20), '合同法'],
        page_no: 1,
        page_size: 3
      })
    }).catch(e => null)

    // 2. 调用后端 LLM 进行条款重写
    const llmResponse = await fetch(`${API_BASE}/chat/rewrite`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message: `${originalText}|${problemDesc}`
      })
    })

    let resultText = ''

    if (llmResponse.ok) {
      const llmResult = await llmResponse.json()
      if (llmResult.success && llmResult.rewritten) {
        resultText = llmResult.rewritten.replace(/\n/g, '<br>')
        // 简单格式化加粗
        resultText = resultText.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      }
    }

    // 3. 如果 LLM 失败，使用本地智能模板 + 法规信息作为回退
    if (!resultText) {
      await new Promise(resolve => setTimeout(resolve, 800))

      const mockResults = {
        penalty: `建议修改为："每日向甲方支付合同总额 <strong>0.05%</strong> 的违约金，且违约金总额不超过合同总价的 <strong>20%</strong>。<br><br><em style='color:#22d3ee;'>📚 法律依据：《民法典》第585条 - 约定的违约金过分高于造成的损失，人民法院可以根据当事人请求予以适当减少。</em>"`,
        ip: `建议修改为："双方共同开发的成果及知识产权<strong>归双方共有</strong>，各方均有权独立使用和商业化上述成果。<br><br><em style='color:#22d3ee;'>📚 法律依据：《民法典》第859条 - 合作开发完成的发明创造，申请专利的权利属于合作开发的当事人共有。</em>"`,
        resource: `建议明确为："甲方应向乙方提供不低于 <strong>100TB</strong> 的对象存储服务，可用性SLA不低于 <strong>99.9%</strong>，具体技术规格详见附件一。<br><br><em style='color:#22d3ee;'>💡 提示：明确技术参数可减少后续履约争议风险。</em>"`,
        default: `建议修改为：<strong>[基于AI分析的优化版本]</strong><br><br>⚠️ LLM 服务未配置或调用失败。请确认后端 .env 中已设置 SILICONFLOW_API_KEY 以启用真实 AI 重写功能。`
      }

      resultText = mockResults[riskId] || mockResults.default

      // 如果 LLM 未配置，在末尾添加提示
      if (!resultText.includes('SILICONFLOW')) {
        resultText += '<br><br><span style="font-size:11px;color:#888">[当前使用本地分析模式 · 配置 SILICONFLOW_API_KEY 可启用 GLM-4.7 真实 AI]</span>'
      }
    } else {
      resultText += '<br><br><span style="font-size:11px;color:#22d3ee">✨ Powered by SiliconFlow GLM-4.7</span>'
    }

    rewrittenClauses[riskId] = resultText
    emit('rewrite-clause', { riskId, originalText, result: resultText })
  } catch (error) {
    console.error('重写失败:', error)
    rewrittenClauses[riskId] = `<strong>⚠️ 重写失败：</strong>${error.message}<br><br>请检查后端服务是否正常运行`
  } finally {
    isRewriting[riskId] = false
  }
}

// 采纳修改（Redline功能）
const adoptChange = (riskId) => {
  if (!adoptedChanges.value.includes(riskId)) {
    adoptedChanges.value.push(riskId)
    alert(`✅ 已采纳 "${riskId}" 条款的修改建议\n\n该修改将以Word修订模式标记`)
  }
}

// 导出带Redline标记的Word文档
const exportWithRedline = async () => {
  isExporting.value = true

  try {
    const response = await fetch(`${API_BASE}/export/redline`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        contract_text: contractRawText.value || `甲方：${contractInfo.partyA}\n乙方：${contractInfo.partyB}\n${contractInfo.preamble}`,
        adopted_changes: adoptedChanges.value,
        original_clauses: reviewRisks.value.reduce((acc, r) => {
          acc[r.id] = r.original_text
          return acc
        }, {}),
        rewritten_clauses: reviewRisks.value.reduce((acc, r) => {
          acc[r.id] = rewrittenClauses[r.id] || r.redline_suggestion || 'AI建议修改'
          return acc
        }, {})
      })
    })

    if (response.ok) {
      const blob = await response.blob()
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `合同修订版_Redline_${new Date().toISOString().slice(0, 10).replace(/-/g, '')}.docx`
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
      window.URL.revokeObjectURL(url)
    } else {
      const errText = await response.text()
      console.error('导出Word失败:', response.status, errText)

      // Word导出失败时降级到HTML报告
      const htmlResponse = await fetch(`${API_BASE}/dashboard/export?format=html`)
      if (htmlResponse.ok) {
        const blob = await htmlResponse.blob()
        const url = window.URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = `审查报告_${new Date().toISOString().slice(0, 10)}.html`
        document.body.appendChild(a)
        a.click()
        document.body.removeChild(a)
        window.URL.revokeObjectURL(url)
      } else {
        alert(`导出失败 (${response.status})。请确认后端已安装 python-docx:\npip install python-docx`)
      }
    }
  } catch (error) {
    console.error('导出失败:', error)
    alert('导出失败，请检查网络连接或后端服务是否正常（端口8000）')
  } finally {
    isExporting.value = false
  }
}

// 导出审查报告
const exportReport = async () => {
  try {
    // 优先尝试 HTML 格式（始终可用）
    const format = 'html'
    const response = await fetch(`${API_BASE}/dashboard/export?format=${format}`)

    if (response.ok) {
      const blob = await response.blob()
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `合规审查报告_${new Date().toISOString().slice(0, 10)}_${format === 'pdf' ? '.pdf' : '.' + format}`
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
      window.URL.revokeObjectURL(url)
      alert('✅ 审查报告导出成功！\n\n如需 PDF 版本，请在浏览器中打开后使用 Ctrl+P 打印为 PDF。')
    } else {
      alert('导出失败，请重试（' + response.status + '）')
    }
  } catch (error) {
    console.error('导出失败:', error)
    alert('导出失败，请检查后端服务是否正常运行')
  }
}

// 基于合同类型和实际信息动态生成搜索关键词
const extractKeywords = () => {
  const keywords = []
  const ct = contractType.value
  
  // 1. 优先根据合同类型生成精准关键词
  if (ct) {
    keywords.push(ct)
    if (ct.includes('跨境') || ct.includes('涉外') || ct.includes('外贸')) {
      keywords.push('涉外合同纠纷', '跨境贸易', '国际仲裁', '法律适用', '准据法')
    } else if (ct.includes('劳动') || ct.includes('员工') || ct.includes('聘用')) {
      keywords.push('劳动争议', '劳动合同纠纷', '违法解除', '经济补偿')
    } else if (ct.includes('采购') || ct.includes('销售') || ct.includes('买卖')) {
      keywords.push('买卖合同纠纷', '货款纠纷', '交货争议', '质量异议')
    } else if (ct.includes('技术') || ct.includes('开发')) {
      keywords.push('技术合同纠纷', '软件开发', '知识产权', '交付验收')
    } else if (ct.includes('保密') || ct.includes('竞业')) {
      keywords.push('竞业限制', '商业秘密', '保密义务')
    } else if (ct.includes('服务') || ct.includes('外包')) {
      keywords.push('服务合同纠纷', '服务质量', '外包争议')
    } else if (ct.includes('租赁')) {
      keywords.push('租赁合同纠纷', '租金争议', '租赁物返还')
    } else if (ct.includes('借款') || ct.includes('贷款')) {
      keywords.push('借款合同纠纷', '民间借贷', '利息计算')
    } else if (ct.includes('股权') || ct.includes('投资')) {
      keywords.push('股权转让纠纷', '投资协议', '对赌协议')
    } else if (ct.includes('合伙')) {
      keywords.push('合伙协议纠纷', '合伙清算', '退伙争议')
    }
  }
  
  // 2. 从合同中已识别的具体信息补充关键词
  if (contractInfo.penaltyRate && contractInfo.penaltyRate !== '--') {
    keywords.push('违约金', '违约赔偿')
  }
  if (contractInfo.court && contractInfo.court !== '--') {
    keywords.push('管辖争议', contractInfo.court)
  }
  if (contractInfo.amount && contractInfo.amount !== '--') {
    keywords.push('合同价款', '价款支付')
  }
  
  // 3. 兜底：从风险点中提取关键领域
  if (reviewRisks.value.length > 0) {
    const riskNames = reviewRisks.value.map(r => r.risk_name).join(' ')
    if (riskNames.includes('违约金') || riskNames.includes('违约')) keywords.push('违约责任')
    if (riskNames.includes('知识') || riskNames.includes('IP') || riskNames.includes('专利')) keywords.push('知识产权纠纷')
    if (riskNames.includes('管辖') || riskNames.includes('仲裁')) keywords.push('管辖权异议')
    if (riskNames.includes('数据') || riskNames.includes('信息')) keywords.push('数据合规')
    if (riskNames.includes('解除') || riskNames.includes('终止')) keywords.push('合同解除')
  }
  
  // 4. 添加合同纠纷兜底
  if (keywords.length === 0) {
    keywords.push('合同纠纷', '民事案件', '违约责任')
  }
  
  return [...new Set(keywords)].slice(0, 8)
}

// 查询相关案例
const searchRelevantCases = async () => {
  const keywords = extractKeywords()
  console.log('🎯 案例检索关键词:', keywords)
  currentKeywords.value = keywords
  legalModalType.value = 'cases'
  showLegalModal.value = true
  legalError.value = null
  isSearching.value = true

  try {
    console.log('正在调用案例API:', `${API_BASE}/deli/case`)
    const response = await fetch(`${API_BASE}/deli/case`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ keywords, page_no: 1, page_size: 5 })
    })

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${response.statusText}`)
    }

    const result = await response.json()
    console.log('案例查询成功:', result)
    legalInfo.value.cases = result

    if (result.success && result.data?.body?.data) {
      alert(`✅ 案例检索完成！\n\n搜索关键词：${keywords.join('、')}\n找到 ${result.data.body.data.length} 个相关判例\n已在弹窗中展示详细内容`)
    } else {
      throw new Error('返回数据格式异常')
    }
  } catch (error) {
    console.error('查询案例失败:', error)
    legalError.value = `检索失败：${error.message}\n\n可能原因：\n• 后端服务未启动\n• 网络连接问题\n• API配置错误`
    alert(`❌ 案例检索失败\n\n错误信息：${error.message}\n\n请检查后端服务是否正常运行（端口8002）`)
  } finally {
    isSearching.value = false
  }
}

// 基于合同类型动态生成法规搜索关键词
const extractLawKeywords = () => {
  const keywords = []
  const ct = contractType.value
  
  // 1. 根据合同类型生成相关法律关键词
  if (ct) {
    if (ct.includes('跨境') || ct.includes('涉外') || ct.includes('外贸')) {
      keywords.push('涉外民事关系法律适用法', '国际贸易', '联合国国际货物销售合同公约', '涉外经济合同法')
    } else if (ct.includes('劳动') || ct.includes('员工') || ct.includes('聘用')) {
      keywords.push('劳动合同法', '劳动争议', '劳动法', '社会保险法')
    } else if (ct.includes('技术') || ct.includes('开发')) {
      keywords.push('技术合同', '著作权法', '专利法', '软件保护条例')
    } else if (ct.includes('采购') || ct.includes('销售') || ct.includes('买卖')) {
      keywords.push('买卖合同', '产品质量法', '消费者权益保护法')
    } else if (ct.includes('保密') || ct.includes('竞业')) {
      keywords.push('反不正当竞争法', '劳动合同法', '商业秘密')
    } else if (ct.includes('服务') || ct.includes('外包')) {
      keywords.push('服务合同', '外包服务', '民法典合同编')
    } else if (ct.includes('租赁')) {
      keywords.push('租赁合同', '民法典', '房屋租赁')
    } else if (ct.includes('借款') || ct.includes('贷款')) {
      keywords.push('借款合同', '民间借贷', '利息')
    } else if (ct.includes('股权') || ct.includes('投资')) {
      keywords.push('公司法', '股权转让', '投资协议')
    } else if (ct.includes('合伙')) {
      keywords.push('合伙企业法', '合伙协议', '民法典')
    }
  }
  
  // 2. 从合同中已识别的具体信息补充
  if (contractInfo.penaltyRate && contractInfo.penaltyRate !== '--') {
    keywords.push('违约责任', '违约金')
  }
  if (contractInfo.court && contractInfo.court !== '--') {
    keywords.push('民事诉讼', '管辖')
  }
  
  // 3. 兜底：民法典相关
  if (keywords.length === 0) {
    keywords.push('民法典', '合同法', '公司法')
  }
  
  return [...new Set(keywords)].slice(0, 8)
}

// 查询相关法规
const searchRelevantLaws = async () => {
  const keywords = extractLawKeywords()
  console.log('🎯 法规检索关键词:', keywords)
  currentKeywords.value = keywords
  legalModalType.value = 'laws'
  showLegalModal.value = true
  legalError.value = null
  isSearching.value = true

  try {
    console.log('正在调用法规API:', `${API_BASE}/deli/law`)
    const response = await fetch(`${API_BASE}/deli/law`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ keywords, page_no: 1, page_size: 5 })
    })

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${response.statusText}`)
    }

    const result = await response.json()
    console.log('法规查询成功:', result)
    legalInfo.value.laws = result

    if (result.success && result.data?.body?.data) {
      alert(`✅ 法规检索完成！\n\n搜索关键词：${keywords.join('、')}\n找到 ${result.data.body.data.length} 条相关法律法规\n已在弹窗中展示详细内容`)
    } else {
      throw new Error('返回数据格式异常')
    }
  } catch (error) {
    console.error('查询法规失败:', error)
    legalError.value = `检索失败：${error.message}\n\n可能原因：\n• 后端服务未启动\n• 网络连接问题\n• API配置错误`
    alert(`❌ 法规检索失败\n\n错误信息：${error.message}\n\n请检查后端服务是否正常运行（端口8002）`)
  } finally {
    isSearching.value = false
  }
}

// 重试搜索
const retrySearch = () => {
  if (legalModalType.value === 'cases') {
    searchRelevantCases()
  } else {
    searchRelevantLaws()
  }
}

// 加载法规详情
const loadLawDetail = async (law) => {
  // 获取正确的法规ID (支持多个可能的字段名)
  const lawId = law.id || law.lawsId || law.lawId || ''
  
  // 如果已经展开该法规，则收起
  if (selectedLawId.value === lawId) {
    selectedLawId.value = null
    lawDetail.value = null
    return
  }

  // 设置选中的法规ID并加载详情
  selectedLawId.value = lawId
  lawDetail.value = null
  detailError.value = null
  isLoadingDetail.value = true

  try {
    console.log('正在加载法规详情:', lawId)
    const response = await fetch(`${API_BASE}/deli/law/detail?law_id=${lawId}&merge=true`)

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${response.statusText}`)
    }

    const result = await response.json()
    console.log('法规详情加载成功:', result)

    if (result.success && result.data) {
      lawDetail.value = result.data
    } else {
      throw new Error(result.detail || '返回数据格式异常')
    }
  } catch (error) {
    console.error('加载法规详情失败:', error)
    detailError.value = error.message
  } finally {
    isLoadingDetail.value = false
  }
}

// 加载案例详情（使用得理API返回的真实数据，不再硬编码假案例）
const loadCaseDetail = async (caseItem) => {
  const caseId = caseItem.id || ''
  
  if (selectedCaseId.value === caseId) {
    selectedCaseId.value = null
    caseDetail.value = null
    return
  }
  
  selectedCaseId.value = caseId
  caseDetail.value = null
  caseDetailError.value = null
  isLoadingCaseDetail.value = true
  
  try {
    console.log('正在加载案例详情:', caseId)
    
    // 使用得理API返回的真实数据构建详情
    const hasRealContent = caseItem.content && caseItem.content.length > 50
    
    if (hasRealContent) {
      // 列表项已包含完整内容，直接使用
      caseDetail.value = {
        caseNumber: caseItem.caseNumber || caseItem.caseNum || caseItem.number || '-',
        caseType: caseItem.caseType || caseItem.type || '民事案件',
        court: caseItem.court || caseItem.judgeCourt || '-',
        judgementDate: caseItem.judgementDate || caseItem.date || '-',
        parties: caseItem.parties || (caseItem.party ? [caseItem.party] : []),
        summary: caseItem.summary || (caseItem.content ? caseItem.content.substring(0, 100) : '暂无摘要'),
        content: caseItem.content || '暂无裁判文书内容'
      }
      console.log('✅ 使用得理API真实案例数据')
    } else {
      // 列表项没有完整内容，尝试从摘要字段拼接
      const title = caseItem.title || caseItem.caseName || caseItem.name || ''
      const brief = caseItem.summary || caseItem.brief || caseItem.abstract || ''
      
      caseDetail.value = {
        caseNumber: caseItem.caseNumber || caseItem.caseNum || caseItem.number || '-',
        caseType: caseItem.caseType || caseItem.type || '民事案件',
        court: caseItem.court || caseItem.judgeCourt || '-',
        judgementDate: caseItem.judgementDate || caseItem.date || '-',
        parties: caseItem.parties || (caseItem.party ? [caseItem.party] : []),
        summary: brief || title || '案例摘要暂无',
        content: brief || title || '案例正文暂无。请通过搜索更多关键词获取完整内容。'
      }
      console.log('⚠️ 案例列表不含完整正文，显示摘要信息')
    }
    
    console.log('案例详情加载成功')
  } catch (error) {
    console.error('加载案例详情失败:', error)
    caseDetailError.value = error.message
  } finally {
    isLoadingCaseDetail.value = false
  }
}

// ========== AI审查辅助方法 ==========

// 风险等级 → 颜色映射（给 RiskCard 的 levelColor prop）
function getRiskColor(level) {
  const map = { '高': 'red', '中': 'orange', '低': 'yellow' }
  return map[level] || 'yellow'
}

// 风险等级 → 显示标签（给 RiskCard 的 level prop）
function getRiskLevelLabel(level) {
  const map = { '高': '高危风险', '中': '中度偏离', '低': '低风险' }
  return map[level] || '低风险'
}

// 对动态风险发起 AI 重写请求
function rewriteRiskClause(risk) {
  const problemDesc = risk.redline_suggestion || risk.risk_name || '请优化此条款'
  rewriteClause(risk.id, risk.original_text, problemDesc)
}
</script>
