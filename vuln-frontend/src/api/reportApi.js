import request from '@/utils/request'

/**
 * 导出漏洞报表
 * @param {Object} params - 查询参数
 * @returns {Promise}
 */
export function exportVulnExcel(params) {
  return request({
    url: '/report/vulnerability',
    method: 'get',
    params,
    responseType: 'blob' // 二进制流
  })
}

/**
 * 导出工单报表
 * @param {Object} params - 查询参数
 * @returns {Promise}
 */
export function exportWorkOrderExcel(params) {
  return request({
    url: '/report/workorder',
    method: 'get',
    params,
    responseType: 'blob'
  })
}