import request from '@/utils/request'

/**
 * 获取资产列表
 * @param {Object} params - 查询参数
 * @returns {Promise}
 */
export function getAssetList(params) {
  return request({
    url: '/asset/list',
    method: 'get',
    params
  })
}

/**
 * 获取资产详情
 * @param {Number} id - 资产ID
 * @returns {Promise}
 */
export function getAssetDetail(id) {
  return request({
    url: `/asset/${id}`,
    method: 'get'
  })
}

/**
 * 创建资产
 * @param {Object} data - 资产信息
 * @returns {Promise}
 */
export function createAsset(data) {
  return request({
    url: '/asset/create',
    method: 'post',
    data
  })
}

/**
 * 更新资产
 * @param {Number} id - 资产ID
 * @param {Object} data - 更新数据
 * @returns {Promise}
 */
export function updateAsset(id, data) {
  return request({
    url: `/asset/update/${id}`,
    method: 'put',
    data
  })
}

/**
 * 删除资产
 * @param {Number} id - 资产ID
 * @returns {Promise}
 */
export function deleteAsset(id) {
  return request({
    url: `/asset/delete/${id}`,
    method: 'delete'
  })
}