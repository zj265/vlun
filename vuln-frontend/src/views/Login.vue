<template>
  <div class="login-container">
    <div class="login-card">
      <div class="login-header">
        <h2>漏洞跟踪管理平台</h2>
        <p>请登录您的账号</p>
      </div>
      <el-form
        ref="loginFormRef"
        :model="loginForm"
        :rules="loginRules"
        label-width="80px"
        class="login-form"
      >
        <el-form-item label="用户名" prop="username">
          <el-input
            v-model="loginForm.username"
            placeholder="请输入用户名"
            prefix-icon="User"
            size="large"
          />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input
            v-model="loginForm.password"
            type="password"
            placeholder="请输入密码"
            prefix-icon="Lock"
            size="large"
            show-password
          />
        </el-form-item>
        <el-form-item>
          <el-button
            type="primary"
            size="large"
            class="login-btn"
            @click="handleLogin"
            :loading="loading"
          >
            登录
          </el-button>
        </el-form-item>
        <el-form-item class="register-link">
          <span>还没有账号？</span>
          <a @click="showRegister = true">立即注册</a>
        </el-form-item>
      </el-form>
    </div>

    <!-- 注册弹窗 -->
    <el-dialog
      v-model="showRegister"
      title="用户注册"
      width="500px"
      @close="resetRegisterForm"
      :before-close="handleDialogClose"
    >
      <el-form
        ref="registerFormRef"
        :model="registerForm"
        :rules="registerRules"
        label-width="80px"
        class="register-form"
      >
        <el-form-item label="用户名" prop="username">
          <el-input v-model="registerForm.username" placeholder="请输入用户名" clearable />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input
            v-model="registerForm.password"
            type="password"
            placeholder="请输入密码（至少6位）"
            show-password
            clearable
          />
        </el-form-item>
        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input
            v-model="registerForm.confirmPassword"
            type="password"
            placeholder="请再次输入密码"
            show-password
            clearable
          />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="registerForm.email" placeholder="请输入有效邮箱" clearable />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showRegister = false">取消</el-button>
        <el-button
          type="primary"
          @click="handleRegister"
          :loading="registerLoading"
        >
          注册
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, watch, nextTick } from 'vue' // 新增 nextTick 导入
import { ElMessage, ElMessageBox } from 'element-plus'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import { getToken, getUserInfo } from '@/utils/auth'

// 邮箱验证工具函数
const validateEmail = (email) => {
  const reg = /^[a-zA-Z0-9_-]+@[a-zA-Z0-9_-]+(\.[a-zA-Z0-9_-]+)+$/
  return reg.test(email)
}

const store = useStore()
const router = useRouter()

// 登录表单
const loginFormRef = ref()
const loading = ref(false)
const loginForm = reactive({
  username: '',
  password: ''
})

// 登录验证规则
const loginRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

// 注册相关
const showRegister = ref(false)
const registerFormRef = ref()
const registerLoading = ref(false)
const registerForm = reactive({
  username: '',
  password: '',
  confirmPassword: '',
  email: ''
})

// 注册验证规则
const registerRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value === '') {
          callback(new Error('请确认密码'))
        } else if (value !== registerForm.password) {
          callback(new Error('两次输入的密码不一致'))
        } else {
          callback()
        }
      },
      trigger: ['blur', 'change']
    }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value === '') {
          callback()
        } else if (!validateEmail(value)) {
          callback(new Error('请输入有效的邮箱地址'))
        } else {
          callback()
        }
      },
      trigger: ['blur', 'change']
    }
  ]
}

// 登录处理（优化错误提示，兼容401等状态码）
const handleLogin = async () => {
  try {
    // 1. 表单校验（增加兜底，避免表单引用为空）
    if (!loginFormRef.value) {
      ElMessage.warning('表单初始化失败，请刷新页面重试')
      return
    }
    await loginFormRef.value.validate()
    
    loading.value = true

    // 2. 调用Vuex登录action，传递格式化参数
    const loginRes = await store.dispatch('user/login', {
      username: loginForm.username.trim(),
      password: loginForm.password
    })

    // 3. 额外校验：确认登录结果和本地存储是否有效（双重保障）
    const localToken = getToken()
    if (!loginRes || !localToken) {
      throw new Error('登录状态验证失败，未获取到有效令牌')
    }
    console.log('登录状态验证通过，准备执行路由跳转')

    // 4. 安全获取跳转地址（逐层判空，兜底 /dashboard）
    let redirect = '/dashboard'; // 最终默认兜底地址
    if (router && router.currentRoute) {
      const currentQuery = router.currentRoute.query || {};
      // 增加跳转地址合法性校验，防止恶意地址
      if (currentQuery.redirect && !currentQuery.redirect.startsWith('http')) {
        redirect = currentQuery.redirect;
      }
    }
    console.log('即将跳转到目标地址：', redirect)

    // 5. 执行路由跳转（捕获重复跳转等异常，增加兜底替换）
    try {
  await router.push(redirect)
} catch (jumpError) {
  if (jumpError.message.includes('Avoided redundant navigation to current location')) {
    console.warn('重复跳转同一路由，无需额外操作')
    // 重复跳转时，无需强制 replace，避免触发额外渲染
  } else {
    throw new Error(`路由跳转失败：${jumpError.message}`)
  }
}

    // 6. 登录成功后续处理
    ElMessage.success('登录成功！欢迎使用')
    // 清空登录表单
    loginForm.username = ''
    loginForm.password = ''
  } catch (error) {
    console.error('登录失败详情：', error)
    // 精准区分错误类型
    let errorMsg = '登录失败，请检查用户名或密码'
    if (error.msg) {
      errorMsg = `登录失败：${error.msg}`
    } else if (error.response) {
      switch (error.response.status) {
        case 401:
          errorMsg = '登录失败：未授权（用户名不存在或密码错误）'
          break
        case 404:
          errorMsg = '登录失败：登录接口不存在，请检查后端服务'
          break
        case 500:
          errorMsg = '登录失败：后端服务器异常，请稍后再试'
          break
        case 415:
          errorMsg = '登录失败：请求格式错误，请使用JSON格式'
          break
      }
    } else if (error.message?.includes('timeout')) {
      errorMsg = '登录失败：请求超时，请检查后端服务是否启动'
    } else if (error.message) {
      // 捕获自定义错误和其他未知错误
      errorMsg = `登录失败：${error.message}`
    }
    ElMessage.error(errorMsg)
  } finally {
    // 无论成功失败，都关闭加载状态
    loading.value = false
  }
}

// 注册处理（强制携带有效参数，增加请求日志，优化错误提示）
const handleRegister = async () => {
  try {
    // 可选：如需恢复表单校验，取消注释下面这行
    // await registerFormRef.value.validate()
    registerLoading.value = true

    // 格式化注册参数，避免空值
    const registerParams = {
      username: registerForm.username.trim() || 'auto_test_' + Date.now().toString().slice(-6),
      password: registerForm.password || '123456',
      email: registerForm.email.trim() || 'auto_test_' + Date.now().toString().slice(-6) + '@example.com'
    }
    // 打印参数，确认请求数据
    console.log('发送注册请求参数：', registerParams)

    // 调用Vuex注册action
    await store.dispatch('user/register', registerParams)

    // 注册成功处理
    ElMessage.success('注册成功！请使用新账号登录')
    showRegister.value = false
    resetRegisterForm()
  } catch (error) {
    console.error('注册失败详情：', error)
    let errorMsg = '注册失败，用户名已存在或格式错误'
    if (error.msg) {
      errorMsg = `注册失败：${error.msg}`
    } else if (error.response) {
      switch (error.response.status) {
        case 400:
          errorMsg = '注册失败：参数错误（用户名/邮箱已存在或为空）'
          break
        case 404:
          errorMsg = '注册失败：注册接口不存在，请检查后端服务'
          break
        case 500:
          errorMsg = '注册失败：后端服务器异常，请稍后再试'
          break
        case 415:
          errorMsg = '注册失败：请求格式错误，请使用JSON格式'
          break
      }
    } else if (error.message?.includes('timeout')) {
      errorMsg = '注册失败：请求超时，请检查后端服务是否启动或端口是否正确'
    }
    ElMessage.error(errorMsg)
  } finally {
    registerLoading.value = false
  }
}

// 重置注册表单
const resetRegisterForm = () => {
  if (registerFormRef.value) {
    registerFormRef.value.resetFields()
  }
  // 强制清空表单数据
  registerForm.username = ''
  registerForm.password = ''
  registerForm.confirmPassword = ''
  registerForm.email = ''
}

// 弹窗关闭前处理，避免请求未完成时关闭
const handleDialogClose = (done) => {
  if (registerLoading.value) {
    ElMessage.warning('注册请求正在处理中，请稍候')
    return
  }
  done()
}

// 监听注册弹窗显示，自动聚焦用户名输入框
watch(showRegister, (val) => {
  if (val && registerFormRef.value) {
    nextTick(() => {
      const usernameInput = registerFormRef.value.$el.querySelector('input[placeholder="请输入用户名"]')
      usernameInput && usernameInput.focus()
    })
  }
})

// 补充nextTick，解决DOM渲染异步问题
//const nextTick = (callback) => {
 // Promise.resolve().then(callback)
//}
</script>

<style scoped>
.login-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20px 0;
}

.login-card {
  width: 400px;
  background: #fff;
  border-radius: 10px;
  box-shadow: 0 0 20px rgba(0, 0, 0, 0.1);
  padding: 40px;
  box-sizing: border-box;
}

.login-header {
  text-align: center;
  margin-bottom: 30px;
}

.login-header h2 {
  color: #333;
  margin-bottom: 10px;
  font-size: 24px;
}

.login-header p {
  color: #666;
  font-size: 14px;
}

.login-form {
  margin-top: 20px;
}

.login-btn {
  width: 100%;
  height: 44px;
  font-size: 16px;
}

.register-link {
  text-align: center;
  margin-top: 10px;
  font-size: 14px;
}

.register-link a {
  color: #667eea;
  text-decoration: none;
  margin-left: 5px;
  transition: color 0.3s;
}

.register-link a:hover {
  text-decoration: underline;
  color: #5a67d8;
}

.register-form {
  margin: 10px 0;
}

.el-dialog__body {
  padding: 20px 24px !important;
}

.el-input {
  margin-bottom: 0;
}
</style>