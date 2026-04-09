import request from '@/utils/request'

/**
 * 获取漏洞列表
 * @param {Object} params - 查询参数
 * @returns {Promise}
 */
export function getVulnList(params) {
  return request({
    url: '/vulnerability/list',
    method: 'get',
    params
  })
}

/**
 * 获取漏洞详情
 * @param {Number} id - 漏洞ID
 * @returns {Promise}
 */
export function getVulnDetail(id) {
  return request({
    url: `/vulnerability/${id}`,
    method: 'get'
  })
}

/**
 * 更新漏洞信息
 * @param {Number} id - 漏洞ID
 * @param {Object} data - 更新数据
 * @returns {Promise}
 */
export function updateVuln(id, data) {
  return request({
    url: `/vulnerability/update/${id}`,
    method: 'put',
    data
  })
}