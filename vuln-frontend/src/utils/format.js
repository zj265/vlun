/**
 * 格式化工具类
 */

// 格式化日期
export function formatDate(date, format = 'YYYY-MM-DD HH:mm:ss') {
    if (!date) return ''
    const d = new Date(date)
    const year = d.getFullYear()
    const month = String(d.getMonth() + 1).padStart(2, '0')
    const day = String(d.getDate()).padStart(2, '0')
    const hour = String(d.getHours()).padStart(2, '0')
    const minute = String(d.getMinutes()).padStart(2, '0')
    const second = String(d.getSeconds()).padStart(2, '0')
  
    return format.replace('YYYY', year)
      .replace('MM', month)
      .replace('DD', day)
      .replace('HH', hour)
      .replace('mm', minute)
      .replace('ss', second)
  }
  
  // 格式化CVSS评分颜色
  export function formatCvssScore(score) {
    if (!score && score !== 0) return { text: '无', type: 'info' }
    
    const numScore = Number(score)
    if (numScore >= 9) {
      return { text: numScore, type: 'danger' }
    } else if (numScore >= 7) {
      return { text: numScore, type: 'warning' }
    } else if (numScore >= 4) {
      return { text: numScore, type: 'primary' }
    } else {
      return { text: numScore, type: 'success' }
    }
  }
  
  // 格式化工单状态
  export function formatWorkOrderStatus(status) {
    const statusMap = {
      pending: { text: '待处理', type: 'warning' },
      processing: { text: '处理中', type: 'primary' },
      fixed: { text: '已修复', type: 'success' },
      closed: { text: '已关闭', type: 'info' }
    }
    return statusMap[status] || { text: status, type: 'info' }
  }
  
  // 格式化优先级
  export function formatPriority(priority) {
    const priorityMap = {
      high: { text: '高', type: 'danger' },
      medium: { text: '中', type: 'warning' },
      low: { text: '低', type: 'success' }
    }
    return priorityMap[priority] || { text: priority, type: 'info' }
  }