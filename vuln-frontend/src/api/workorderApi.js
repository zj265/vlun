import request from '@/utils/request'

/**
 * 获取工单列表
 * @param {Object} params - 查询参数
 * @returns {Promise}
 */
export function getWorkOrderList(params) {
  return request({
    url: '/workorder/list',
    method: 'get',
    params
  })
}

/**
 * 获取工单详情
 * @param {Number} id - 工单ID
 * @returns {Promise}
 */
export function getWorkOrderDetail(id) {
  return request({
    url: `/workorder/${id}`,
    method: 'get'
  })
}

/**
 * 创建工单
 * @param {Object} data - 工单信息
 * @returns {Promise}
 */
export function createWorkOrder(data) {
  return request({
    url: '/workorder/create',
    method: 'post',
    data
  })
}

/**
 * 更新工单
 * @param {Number} id - 工单ID
 * @param {Object} data - 更新数据
 * @returns {Promise}
 */
export function updateWorkOrder(id, data) {
  return request({
    url: `/workorder/update/${id}`,
    method: 'put',
    data
  })
}