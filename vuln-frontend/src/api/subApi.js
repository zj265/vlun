import request from '@/utils/request'

/**
 * 获取订阅规则列表
 * @param {Object} params - 查询参数
 * @returns {Promise}
 */
export function getSubList(params) {
  return request({
    url: '/subscription/list',
    method: 'get',
    params
  })
}

/**
 * 创建订阅规则
 * @param {Object} data - 订阅信息
 * @returns {Promise}
 */
export function createSub(data) {
  return request({
    url: '/subscription/create',
    method: 'post',
    data
  })
}

/**
 * 更新订阅规则
 * @param {Number} id - 订阅ID
 * @param {Object} data - 更新数据
 * @returns {Promise}
 */
export function updateSub(id, data) {
  return request({
    url: `/subscription/update/${id}`,
    method: 'put',
    data
  })
}

/**
 * 删除订阅规则
 * @param {Number} id - 订阅ID
 * @returns {Promise}
 */
export function deleteSub(id) {
  return request({
    url: `/subscription/delete/${id}`,
    method: 'delete'
  })
}