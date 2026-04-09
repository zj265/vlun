/**
 * 权限管理工具
 */
const TOKEN_KEY = 'vuln_platform_token'
const USER_INFO_KEY = 'vuln_platform_user'

// 获取Token
export function getToken() {
  return localStorage.getItem(TOKEN_KEY)
}

// 设置Token
export function setToken(token) {
  // 增加参数校验：避免存储空值
  if (!token) {
    console.warn('Token为空，无法存储');
    return '';
  }
  return localStorage.setItem(TOKEN_KEY, token)
}

// 移除Token
export function removeToken() {
  return localStorage.removeItem(TOKEN_KEY)
}

// 获取用户信息
export function getUserInfo() {
  try {
    const userInfoStr = localStorage.getItem(USER_INFO_KEY) || ''
    return userInfoStr ? JSON.parse(userInfoStr) : null
  } catch (error) {
    console.error('获取用户信息失败：', error)
    return null
  }
}

// 设置用户信息（核心修复：参数名和内部使用保持一致）
export function setUserInfo(user) {
  // 增加参数校验：避免存储空值/非对象
  if (!user || typeof user !== 'object') {
    console.warn('用户信息格式错误，无法存储');
    return '';
  }
  try {
    // 修复：将未定义的 userInfo 改为方法参数 user
    const userInfoStr = JSON.stringify(user)
    return localStorage.setItem(USER_INFO_KEY, userInfoStr)
  } catch (error) {
    console.error('存储用户信息失败：', error)
    return ''
  }
}

// 移除用户信息
export function removeUserInfo() {
  return localStorage.removeItem(USER_INFO_KEY)
}

// 退出登录
export function logout() {
  removeToken()
  removeUserInfo()
}

// 判断是否登录
export function isLogin() {
  return !!getToken()
}