import { getWorkOrderList, getWorkOrderDetail, createWorkOrder, updateWorkOrder } from '@/api/workorderApi'

const state = {
  workOrderList: [],
  workOrderDetail: {},
  total: 0,
  loading: false
}

const mutations = {
  SET_WORK_ORDER_LIST: (state, list) => {
    state.workOrderList = list
  },
  SET_WORK_ORDER_DETAIL: (state, detail) => {
    state.workOrderDetail = detail
  },
  SET_TOTAL: (state, total) => {
    state.total = total
  },
  SET_LOADING: (state, loading) => {
    state.loading = loading
  }
}

const actions = {
  // 获取工单列表
  getWorkOrderList({ commit }, params) {
    commit('SET_LOADING', true)
    return new Promise((resolve, reject) => {
      getWorkOrderList(params).then(response => {
        const { data } = response
        commit('SET_WORK_ORDER_LIST', data.list)
        commit('SET_TOTAL', data.total)
        commit('SET_LOADING', false)
        resolve(data)
      }).catch(error => {
        commit('SET_LOADING', false)
        reject(error)
      })
    })
  },

  // 获取工单详情
  getWorkOrderDetail({ commit }, id) {
    commit('SET_LOADING', true)
    return new Promise((resolve, reject) => {
      getWorkOrderDetail(id).then(response => {
        const { data } = response
        commit('SET_WORK_ORDER_DETAIL', data)
        commit('SET_LOADING', false)
        resolve(data)
      }).catch(error => {
        commit('SET_LOADING', false)
        reject(error)
      })
    })
  },

  // 创建工单
  createWorkOrder({ commit }, data) {
    return new Promise((resolve, reject) => {
      createWorkOrder(data).then(response => {
        resolve(response)
      }).catch(error => {
        reject(error)
      })
    })
  },

  // 更新工单
  updateWorkOrder({ commit }, { id, data }) {
    return new Promise((resolve, reject) => {
      updateWorkOrder(id, data).then(response => {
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