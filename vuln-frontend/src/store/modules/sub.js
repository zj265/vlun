import { getSubList, createSub, updateSub, deleteSub } from '@/api/subApi'

const state = {
  subList: [],
  total: 0,
  loading: false
}

const mutations = {
  SET_SUB_LIST: (state, list) => {
    state.subList = list
  },
  SET_TOTAL: (state, total) => {
    state.total = total
  },
  SET_LOADING: (state, loading) => {
    state.loading = loading
  }
}

const actions = {
  // 获取订阅列表
  getSubList({ commit }, params) {
    commit('SET_LOADING', true)
    return new Promise((resolve, reject) => {
      getSubList(params).then(response => {
        const { data } = response
        commit('SET_SUB_LIST', data.list)
        commit('SET_TOTAL', data.total)
        commit('SET_LOADING', false)
        resolve(data)
      }).catch(error => {
        commit('SET_LOADING', false)
        reject(error)
      })
    })
  },

  // 创建订阅
  createSub({ commit }, data) {
    return new Promise((resolve, reject) => {
      createSub(data).then(response => {
        resolve(response)
      }).catch(error => {
        reject(error)
      })
    })
  },

  // 更新订阅
  updateSub({ commit }, { id, data }) {
    return new Promise((resolve, reject) => {
      updateSub(id, data).then(response => {
        resolve(response)
      }).catch(error => {
        reject(error)
      })
    })
  },

  // 删除订阅
  deleteSub({ commit }, id) {
    return new Promise((resolve, reject) => {
      deleteSub(id).then(response => {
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