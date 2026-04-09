/**
 * 验证工具类
 */

// 验证CVE编号
export function validateCveId(cveId) {
    const reg = /^CVE-\d{4}-\d{4,7}$/
    return reg.test(cveId)
  }
  
  // 验证CVSS评分
  export function validateCvssScore(score) {
    if (score === '' || score === null || score === undefined) return true
    const num = Number(score)
    return !isNaN(num) && num >= 0 && num <= 10
  }
  
  // 验证邮箱
  export function validateEmail(email) {
    const reg = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/
    return reg.test(email)
  }
  
  // 验证IP地址
  export function validateIp(ip) {
    if (!ip) return true
    const reg = /^((25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}(25[0-5]|2[0-4]\d|[01]?\d\d?)$/
    return reg.test(ip)
  }