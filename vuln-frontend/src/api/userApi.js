import request from '@/utils/request'
import { ElMessage } from 'element-plus' // 导入Element Plus提示组件

/**
 * 用户登录
 * @param {Object} data - 登录信息 {username, password}
 * @returns {Promise}
 */
export function login(data) {
  // 关键修改1：接口路径从 /user/login 改为 /api/login（匹配后端接口）
  return request({
    url: '/api/login', 
    method: 'post',
    data
  }).catch(err => {
    // 统一捕获登录错误，友好提示
    ElMessage.error(err.message || '登录失败，请检查账号密码')
    return Promise.reject(err)
  })
}

/**
 * 用户注册
 * @param {Object} data - 注册信息 {username, password, email?}
 * @returns {Promise}
 */
export function register(data) {
  // 关键修改2：接口路径从 /user/register 改为 /api/register（匹配后端接口）
  return request({
    url: '/api/register',
    method: 'post',
    data
  }).catch(err => {
    // 统一捕获注册错误，友好提示
    ElMessage.error(err.message || '注册失败，请重试')
    return Promise.reject(err)
  })
}

/**
 * 获取当前用户信息
 * @returns {Promise}
 */
export function getUserInfo() {
  // 若后端实现了/user/info接口，需确保后端路径是 /api/user/info；若未实现可先注释
  return request({
    url: '/api/user/info', // 补充/api前缀，匹配代理规则
    method: 'get'
  }).catch(err => {
    ElMessage.error(err.message || '获取用户信息失败')
    return Promise.reject(err)
  })
}

/**
 * 退出登录（可选，补充常用功能）
 */
export function logout() {
  // 清除本地存储的token和用户信息
  localStorage.removeItem('token')
  localStorage.removeItem('userInfo')
  ElMessage.success('退出登录成功')
  return Promise.resolve({ msg: '退出成功' })
}

// ========== 补充：如果你的request.js（@/utils/request）未配置响应拦截器，需在utils/request.js中添加 ==========
// 以下是 @/utils/request.js 的完整配置（如果未配置，需新建/替换）：
/*
import axios from 'axios'
import { ElMessage } from 'element-plus'

// 创建axios实例
const service = axios.create({
  baseURL: '', // 空值，依赖vue.config.js的代理（若直接写/api也可）
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json;charset=utf-8'
  }
})

// 请求拦截器：携带JWT Token
service.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      // 关键：Token格式为 Bearer + 空格 + token（匹配后端JWT验证规则）
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    ElMessage.error('请求发送失败：' + error.message)
    return Promise.reject(error)
  }
)

// 响应拦截器：统一处理后端返回结果
service.interceptors.response.use(
  (response) => {
    const res = response.data
    // 后端返回code≠200时，抛出错误（匹配后端接口返回格式）
    if (res.code !== 200) {
      ElMessage.error(res.msg || '操作失败')
      return Promise.reject(new Error(res.msg || 'Error'))
    } else {
      // 成功时可选提示（如登录/注册成功）
      if (response.config.url.includes('login') || response.config.url.includes('register')) {
        ElMessage.success(res.msg || '操作成功')
      }
      return res
    }
  },
  (error) => {
    // 处理网络错误/404/500等
    let msg = '请求失败'
    if (error.response) {
      switch (error.response.status) {
        case 401:
          msg = '未登录或Token过期，请重新登录'
          localStorage.removeItem('token') // 清除失效Token
          // 可跳转登录页：window.location.href = '/login'
          break
        case 404:
          msg = '接口不存在'
          break
        case 500:
          msg = '服务器内部错误'
          break
        default:
          msg = error.response.data?.msg || '请求失败'
      }
    }
    ElMessage.error(msg)
    return Promise.reject(error)
  }
)

export default service
*/