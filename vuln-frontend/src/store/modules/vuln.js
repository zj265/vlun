import { getVulnList, getVulnDetail, updateVuln } from '@/api/vulnApi'

const state = {
  vulnList: [],
  vulnDetail: {},
  total: 0,
  loading: false
}

const mutations = {
  SET_VULN_LIST: (state, list) => {
    state.vulnList = list
  },
  SET_VULN_DETAIL: (state, detail) => {
    state.vulnDetail = detail
  },
  SET_TOTAL: (state, total) => {
    state.total = total
  },
  SET_LOADING: (state, loading) => {
    state.loading = loading
  }
}

const actions = {
  // 获取漏洞列表
  getVulnList({ commit }, params) {
    commit('SET_LOADING', true)
    return new Promise((resolve, reject) => {
      getVulnList(params).then(response => {
        const { data } = response
        commit('SET_VULN_LIST', data.list)
        commit('SET_TOTAL', data.total)
        commit('SET_LOADING', false)
        resolve(data)
      }).catch(error => {
        commit('SET_LOADING', false)
        reject(error)
      })
    })
  },

  // 获取漏洞详情
  getVulnDetail({ commit }, id) {
    commit('SET_LOADING', true)
    return new Promise((resolve, reject) => {
      getVulnDetail(id).then(response => {
        const { data } = response
        commit('SET_VULN_DETAIL', data)
        commit('SET_LOADING', false)
        resolve(data)
      }).catch(error => {
        commit('SET_LOADING', false)
        reject(error)
      })
    })
  },

  // 更新漏洞信息
  updateVuln({ commit }, { id, data }) {
    return new Promise((resolve, reject) => {
      updateVuln(id, data).then(response => {
        resolve(response)
      }).catch(error => {
        reject(error)
      })
    })
  }
}

const getters = {
  // 根据CVSS评分筛选高风险漏洞
  highRiskVulns: state => {
    return state.vulnList.filter(vuln => vuln.cvss_score >= 7)
  }
}

export default {
  namespaced: true,
  state,
  mutations,
  actions,
  getters
}