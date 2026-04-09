import { setToken, getToken, setUserInfo, getUserInfo, logout as localLogout } from '@/utils/auth'
import { login, register, getUserInfo as fetchUserInfo } from '@/api/userApi' // 重命名避免冲突

const state = {
  token: getToken() || '',
  userInfo: getUserInfo() || {},
  isLogin: !!getToken() // 初始化时直接计算登录状态
}

const mutations = {
  SET_TOKEN: (state, token) => {
    state.token = token
    state.isLogin = !!token // 同步更新登录状态
  },
  SET_USER_INFO: (state, userInfo) => {
    state.userInfo = userInfo
  },
  CLEAR_USER_STATE: (state) => {
    state.token = ''
    state.userInfo = {}
    state.isLogin = false
  }
}

const actions = {
  // 注册action
  register({ commit }, userInfo) {
    return new Promise((resolve, reject) => {
      const formatUserInfo = {
        username: (userInfo.username || '').trim(),
        password: (userInfo.password || '').trim(),
        email: (userInfo.email || '').trim()
      }
      if (!formatUserInfo.username || !formatUserInfo.password || !formatUserInfo.email) {
        reject(new Error('用户名、密码、邮箱不能为空'))
        return
      }
      register(formatUserInfo).then(response => {
        const { data } = response
        resolve(data)
      }).catch(error => {
        reject(error)
      })
    })
  },

  // 登录action（优化错误提示+代码可读性）
  login({ commit }, userInfo) {
    return new Promise((resolve, reject) => {
      const formatUserInfo = {
        username: (userInfo.username || '').trim(),
        password: (userInfo.password || '').trim()
      }

      if (!formatUserInfo.username || !formatUserInfo.password) {
        reject(new Error('用户名和密码不能为空'))
        return
      }

      login(formatUserInfo).then(response => {
        const { data } = response
        console.log('后端返回的完整响应数据：', response)
        console.log('后端返回的 data 字段：', data)

        if (!data || !data.token || !data.userInfo) {
          reject(new Error('登录失败：未获取到有效登录信息'))
          return
        }

        try {
          setToken(data.token)
          setUserInfo(data.userInfo)
          console.log('登录状态已成功持久化存储')
          console.log('存储后 Token：', getToken())
          console.log('存储后用户信息：', getUserInfo())
        } catch (storageError) {
          console.warn('本地存储登录状态失败：', storageError)
          reject(new Error('登录失败：本地存储异常，请检查浏览器权限'))
          return
        }

        commit('SET_TOKEN', data.token)
        commit('SET_USER_INFO', data.userInfo)
        resolve(data)
      }).catch(error => {
        console.error('登录请求后端异常：', error)
        // 优化错误提示：区分网络错误/后端业务错误
        const errMsg = error.response?.data?.msg || '登录失败：服务器异常'
        reject(new Error(errMsg))
      })
    })
  },

  // 获取用户信息action（修复state.token访问方式+重命名避免冲突）
  getUserInfo({ commit, state }) {
    return new Promise((resolve, reject) => {
      // 修复：通过state参数访问，而非直接访问外部state
      if (!state.token && !getToken()) {
        reject(new Error('未登录：请先登录再获取用户信息'))
        return
      }
      // 重命名后：fetchUserInfo 对应 api 方法
      fetchUserInfo().then(response => {
        const { data } = response
        if (!data) {
          reject(new Error('获取用户信息失败：返回数据无效'))
          return
        }
        commit('SET_USER_INFO', data)
        setUserInfo(data)
        resolve(data)
      }).catch(error => {
        reject(error)
      })
    })
  },

  // 退出登录action（修复：调用localLogout而非同名的action）
  logout({ commit }) {
    return new Promise(resolve => {
      // 修复：避免调用自身action，使用重命名后的localLogout
      localLogout() 
      commit('CLEAR_USER_STATE')
      resolve()
    })
  }
}

const getters = {
  isAdmin: state => state.userInfo.role === 'admin',
  username: state => state.userInfo.username || '',
  userId: state => state.userInfo.id || '',
  isLogin: state => !!state.token
}

export default {
  namespaced: true,
  state,
  mutations,
  actions,
  getters
}