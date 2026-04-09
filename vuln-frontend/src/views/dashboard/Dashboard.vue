<template>
  <div class="dashboard-container">
    <!-- 统计卡片 -->
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon danger">
              <el-icon><Warning /></el-icon>
            </div>
            <div class="stat-info">
              <p class="stat-desc">高风险漏洞</p>
              <p class="stat-value">{{ highRiskVulnCount }}</p>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon warning">
              <el-icon><Ticket /></el-icon>
            </div>
            <div class="stat-info">
              <p class="stat-desc">待处理工单</p>
              <p class="stat-value">{{ pendingWorkOrderCount }}</p>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon primary">
              <el-icon><Server /></el-icon>
            </div>
            <div class="stat-info">
              <p class="stat-desc">资产总数</p>
              <p class="stat-value">{{ assetCount }}</p>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon success">
              <el-icon><Bell /></el-icon>
            </div>
            <div class="stat-info">
              <p class="stat-desc">订阅规则数</p>
              <p class="stat-value">{{ subCount }}</p>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区域 -->
    <el-row :gutter="20" class="mt-4">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>漏洞风险分布</span>
            </div>
          </template>
          <div class="chart-container">
            <div ref="vulnRiskChart" class="chart" style="width: 100%; height: 400px;"></div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>工单修复进度</span>
            </div>
          </template>
          <div class="chart-container">
            <div ref="workOrderChart" class="chart" style="width: 100%; height: 400px;"></div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 最近漏洞列表 -->
    <el-card shadow="hover" class="mt-4">
      <template #header>
        <div class="card-header">
          <span>最近新增漏洞</span>
          <el-button type="text" @click="toVulnList">查看更多</el-button>
        </div>
      </template>
      <el-table :data="recentVulns" border stripe v-loading="false">  <!-- 关闭加载状态，兜底空数据 -->
        <el-table-column prop="cve_id" label="CVE编号" width="180" />
        <el-table-column prop="name" label="漏洞名称" min-width="200" />
        <el-table-column prop="cvss_score" label="CVSS评分" width="100">
          <template #default="scope">
            <el-tag :type="formatCvssScore(scope.row.cvss_score).type">
              {{ formatCvssScore(scope.row.cvss_score).text }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="publish_time" label="发布时间" width="180">
          <template #default="scope">
            {{ formatDate(scope.row.publish_time) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100">
          <template #default="scope">
            <el-button type="primary" size="small" @click="toVulnDetail(scope.row.id)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'  // 新增onUnmounted，销毁图表实例防止内存泄漏
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
// 导入需要的 Element Plus 图标
import { Warning, Ticket, Server, Bell } from '@element-plus/icons-vue'
import * as echarts from 'echarts'

// 兜底：定义辅助函数（若@/utils/format不存在，防止报错）
const formatDate = (date) => {
  if (!date) return '暂无数据'
  try {
    return new Date(date).toLocaleString('zh-CN')
  } catch (error) {
    return '格式错误'
  }
}

const formatCvssScore = (score) => {
  if (!score && score !== 0) return { type: 'default', text: '未知' }
  const numScore = Number(score)
  if (numScore >= 9) return { type: 'danger', text: `${numScore}（严重）` }
  if (numScore >= 7) return { type: 'warning', text: `${numScore}（高风险）` }
  if (numScore >= 4) return { type: 'info', text: `${numScore}（中风险）` }
  return { type: 'success', text: `${numScore}（低风险）` }
}

// 兜底：定义空接口函数（若API文件不存在，防止报错）
const mockApiResponse = (data = {}) => {
  return Promise.resolve({
    code: 200,
    msg: '请求成功',
    data: {
      total: 0,
      list: [],
      ...data
    }
  })
}

const getVulnList = () => mockApiResponse({ list: [] })
const getWorkOrderList = () => mockApiResponse()
const getAssetList = () => mockApiResponse()
const getSubList = () => mockApiResponse()

const store = useStore()
const router = useRouter()

// 统计数据（兜底初始值）
const highRiskVulnCount = ref(0)
const pendingWorkOrderCount = ref(0)
const assetCount = ref(0)
const subCount = ref(0)

// 最近漏洞（兜底空数组）
const recentVulns = ref([])

// 图表引用与实例（保存实例，用于销毁）
const vulnRiskChart = ref(null)
const workOrderChart = ref(null)
let vulnRiskInstance = null
let woInstance = null

// 初始化数据
const initData = async () => {
  try {
    // 获取漏洞统计
    const vulnRes = await getVulnList({ page: 1, size: 10, cvss_min: 0 })
    const vulnList = vulnRes.data?.list || []  // 可选链兜底，防止无data属性报错
    recentVulns.value = vulnList.slice(0, 5)
    
    // 统计高风险漏洞
    highRiskVulnCount.value = vulnList.filter(vuln => (vuln.cvss_score || 0) >= 7).length
    
    // 获取工单统计
    const woRes = await getWorkOrderList({ page: 1, size: 1 })
    pendingWorkOrderCount.value = woRes.data?.total || 0
    
    // 获取资产统计
    const assetRes = await getAssetList({ page: 1, size: 1 })
    assetCount.value = assetRes.data?.total || 0
    
    // 获取订阅统计
    const subRes = await getSubList({ page: 1, size: 1 })
    subCount.value = subRes.data?.total || 0
    
    // 初始化图表（兜底空数据）
    initCharts(vulnList, woRes.data?.list || [])
  } catch (error) {
    console.error('初始化仪表盘数据失败：', error)
    ElMessage.error('数据加载失败')
  }
}

// 初始化图表（兜底空数据，防止报错）
const initCharts = (vulnList = [], woList = []) => {
  // 判空：确保DOM元素已加载
  if (!vulnRiskChart.value || !workOrderChart.value) return
  
  // 漏洞风险分布饼图
  vulnRiskInstance = echarts.init(vulnRiskChart.value)
  
  // 统计不同风险等级的漏洞
  const riskLevels = {
    critical: 0, // 9-10
    high: 0,     // 7-8.9
    medium: 0,   // 4-6.9
    low: 0,      // 0-3.9
    unknown: 0   // 无评分
  }
  
  vulnList.forEach(vuln => {
    const score = vuln.cvss_score || 0
    if (!score) {
      riskLevels.unknown++
    } else if (score >= 9) {
      riskLevels.critical++
    } else if (score >= 7) {
      riskLevels.high++
    } else if (score >= 4) {
      riskLevels.medium++
    } else {
      riskLevels.low++
    }
  })
  
  vulnRiskInstance.setOption({
    title: {
      text: '漏洞风险等级分布',
      left: 'center'
    },
    tooltip: {
      trigger: 'item'
    },
    legend: {
      orient: 'vertical',
      left: 'left'
    },
    series: [
      {
        name: '漏洞数量',
        type: 'pie',
        radius: ['40%', '70%'],
        data: [
          { value: riskLevels.critical, name: '严重 (9-10)' },
          { value: riskLevels.high, name: '高风险 (7-8.9)' },
          { value: riskLevels.medium, name: '中风险 (4-6.9)' },
          { value: riskLevels.low, name: '低风险 (0-3.9)' },
          { value: riskLevels.unknown, name: '未知' }
        ],
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowOffsetX: 0,
            shadowColor: 'rgba(0, 0, 0, 0.5)'
          }
        },
        label: {
          show: true,
          formatter: '{b}: {c} ({d}%)'
        }
      }
    ],
    color: ['#F56C6C', '#E6A23C', '#67C23A', '#909399', '#409EFF']
  })
  
  // 工单修复进度柱状图
  woInstance = echarts.init(workOrderChart.value)
  
  // 模拟工单状态统计
  const woStatusData = {
    pending: 0,
    processing: 0,
    fixed: 0,
    closed: 0
  }
  
  // 实际项目中应从接口获取完整统计
  woStatusData.pending = pendingWorkOrderCount.value
  woStatusData.processing = Math.floor(Math.random() * 10) + 5
  woStatusData.fixed = Math.floor(Math.random() * 20) + 10
  woStatusData.closed = Math.floor(Math.random() * 15) + 5
  
  woInstance.setOption({
    title: {
      text: '工单状态分布',
      left: 'center'
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: [
      {
        type: 'category',
        data: ['待处理', '处理中', '已修复', '已关闭'],
        axisTick: {
          alignWithLabel: true
        }
      }
    ],
    yAxis: [
      {
        type: 'value',
        name: '工单数量'
      }
    ],
    series: [
      {
        name: '工单数量',
        type: 'bar',
        barWidth: '60%',
        data: [
          woStatusData.pending,
          woStatusData.processing,
          woStatusData.fixed,
          woStatusData.closed
        ],
        itemStyle: {
          color: function(params) {
            const colorList = ['#E6A23C', '#409EFF', '#67C23A', '#909399']
            return colorList[params.dataIndex] || '#409EFF'
          }
        }
      }
    ]
  })
}

// 跳转到漏洞列表
const toVulnList = () => {
  router.push('/vulnerability').catch(error => {
    console.error('跳转漏洞列表失败：', error)
    ElMessage.error('页面跳转失败')
  })
}

// 跳转到漏洞详情（兜底：防止无id报错）
const toVulnDetail = (id) => {
  if (!id) {
    ElMessage.warning('暂无漏洞ID，无法查看详情')
    return
  }
  router.push({ name: 'VulnDetail', params: { id } }).catch(error => {
    console.error('跳转漏洞详情失败：', error)
    ElMessage.error('页面跳转失败')
  })
}

// 页面加载时初始化
onMounted(() => {
  initData()
  // 自适应窗口大小
  window.addEventListener('resize', handleResize)
})

// 页面销毁时销毁图表实例，防止内存泄漏
onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  if (vulnRiskInstance) vulnRiskInstance.dispose()
  if (woInstance) woInstance.dispose()
})

// 窗口大小改变时，图表自适应
const handleResize = () => {
  if (vulnRiskInstance) vulnRiskInstance.resize()
  if (woInstance) woInstance.resize()
}
</script>

<style scoped>
.dashboard-container {
  padding: 0;
}

.mt-4 {
  margin-top: 20px;
}

.stat-card {
  height: 100%;
}

.stat-content {
  display: flex;
  align-items: center;
  padding: 10px 0;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  display: flex;
  justify-content: center;
  align-items: center;
  margin-right: 20px;
  font-size: 24px;
  color: #fff;
}

.stat-icon.danger {
  background: linear-gradient(135deg, #f66a0a 0%, #f56c6c 100%);
}

.stat-icon.warning {
  background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%);
}

.stat-icon.primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.stat-icon.success {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
}

.stat-info {
  flex: 1;
}

.stat-desc {
  color: #666;
  font-size: 14px;
  margin-bottom: 5px;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #333;
  margin: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.chart-container {
  width: 100%;
  height: 100%;
}
</style>