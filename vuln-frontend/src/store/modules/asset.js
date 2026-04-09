import { getAssetList, getAssetDetail, createAsset, updateAsset, deleteAsset } from '@/api/assetApi'

const state = {
  assetList: [],
  assetDetail: {},
  total: 0,
  loading: false
}

const mutations = {
  SET_ASSET_LIST: (state, list) => {
    state.assetList = list
  },
  SET_ASSET_DETAIL: (state, detail) => {
    state.assetDetail = detail
  },
  SET_TOTAL: (state, total) => {
    state.total = total
  },
  SET_LOADING: (state, loading) => {
    state.loading = loading
  }
}

const actions = {
  // 获取资产列表
  getAssetList({ commit }, params) {
    commit('SET_LOADING', true)
    return new Promise((resolve, reject) => {
      getAssetList(params).then(response => {
        const { data } = response
        commit('SET_ASSET_LIST', data.list)
        commit('SET_TOTAL', data.total)
        commit('SET_LOADING', false)
        resolve(data)
      }).catch(error => {
        commit('SET_LOADING', false)
        reject(error)
      })
    })
  },

  // 获取资产详情
  getAssetDetail({ commit }, id) {
    commit('SET_LOADING', true)
    return new Promise((resolve, reject) => {
      getAssetDetail(id).then(response => {
        const { data } = response
        commit('SET_ASSET_DETAIL', data)
        commit('SET_LOADING', false)
        resolve(data)
      }).catch(error => {
        commit('SET_LOADING', false)
        reject(error)
      })
    })
  },

  // 创建资产
  createAsset({ commit }, data) {
    return new Promise((resolve, reject) => {
      createAsset(data).then(response => {
        resolve(response)
      }).catch(error => {
        reject(error)
      })
    })
  },

  // 更新资产
  updateAsset({ commit }, { id, data }) {
    return new Promise((resolve, reject) => {
      updateAsset(id, data).then(response => {
        resolve(response)
      }).catch(error => {
        reject(error)
      })
    })
  },

  // 删除资产
  deleteAsset({ commit }, id) {
    return new Promise((resolve, reject) => {
      deleteAsset(id).then(response => {
        resolve(response)
      }).catch(error => {
        reject(error)
      })
    })
  }
}

export default {
  namespaced: true,
  state,
  mutations,
  actions
}