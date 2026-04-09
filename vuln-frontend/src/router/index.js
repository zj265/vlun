import { createRouter, createWebHistory } from 'vue-router'
import { getToken, getUserInfo } from '@/utils/auth'

// 布局组件
import Layout from '@/components/Layout.vue'

// 懒加载页面组件
const Login = () => import('@/views/Login.vue')
const Dashboard = () => import('@/views/dashboard/Dashboard.vue')

// 漏洞管理
const VulnList = () => import('@/views/vulnerability/VulnList.vue')
const VulnDetail = () => import('@/views/vulnerability/VulnDetail.vue')
const VulnEdit = () => import('@/views/vulnerability/VulnEdit.vue')

// 资产管理
const AssetList = () => import('@/views/asset/AssetList.vue')
const AssetDetail = () => import('@/views/asset/AssetDetail.vue')
const AssetForm = () => import('@/views/asset/AssetForm.vue')

// 订阅管理
const SubList = () => import('@/views/subscription/SubList.vue')
const SubForm = () => import('@/views/subscription/SubForm.vue')

// 工单管理
const WorkOrderList = () => import('@/views/workorder/WorkOrderList.vue')
const WorkOrderDetail = () => import('@/views/workorder/WorkOrderDetail.vue')
const WorkOrderForm = () => import('@/views/workorder/WorkOrderForm.vue')

// 报表中心
const ReportCenter = () => import('@/views/report/ReportCenter.vue')

// 兜底：定义isLogin函数（若@/utils/auth不存在，防止报错）
const isLogin = () => {
  const token = getToken()
  const userInfo = getUserInfo()
  // 必须同时满足：Token 非空、用户信息非空，才判定为已登录
  return !!token && !!userInfo && Object.keys(userInfo).length > 0
}

// 路由规则
const routes = [
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { title: '登录', requiresAuth: false }
  },
  {
    path: '/',
    component: Layout,
    meta: { requiresAuth: true },
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: Dashboard,
        meta: { title: '控制台', icon: 'Dashboard' }
      },
      {
        path: 'vulnerability',
        name: 'Vulnerability',
        component: VulnList,
        meta: { title: '漏洞管理', icon: 'Warning' }
      },
      {
        path: 'vulnerability/:id',
        name: 'VulnDetail',
        component: VulnDetail,
        meta: { title: '漏洞详情', requiresAuth: true },
        hidden: true
      },
      {
        path: 'vulnerability/edit/:id',
        name: 'VulnEdit',
        component: VulnEdit,
        meta: { title: '编辑漏洞', requiresAuth: true },
        hidden: true
      },
      {
        path: 'asset',
        name: 'Asset',
        component: AssetList,
        meta: { title: '资产管理', icon: 'Server' }
      },
      {
        path: 'asset/:id',
        name: 'AssetDetail',
        component: AssetDetail,
        meta: { title: '资产详情', requiresAuth: true },
        hidden: true
      },
      {
        path: 'asset/create',
        name: 'AssetCreate',
        component: AssetForm,
        meta: { title: '创建资产', requiresAuth: true },
        hidden: true
      },
      {
        path: 'asset/edit/:id',
        name: 'AssetEdit',
        component: AssetForm,
        meta: { title: '编辑资产', requiresAuth: true },
        hidden: true
      },
      {
        path: 'subscription',
        name: 'Subscription',
        component: SubList,
        meta: { title: '订阅管理', icon: 'Bell' }
      },
      {
        path: 'subscription/create',
        name: 'SubCreate',
        component: SubForm,
        meta: { title: '创建订阅', requiresAuth: true },
        hidden: true
      },
      {
        path: 'subscription/edit/:id',
        name: 'SubEdit',
        component: SubForm,
        meta: { title: '编辑订阅', requiresAuth: true },
        hidden: true
      },
      {
        path: 'workorder',
        name: 'WorkOrder',
        component: WorkOrderList,
        meta: { title: '工单管理', icon: 'Ticket' }
      },
      {
        path: 'workorder/:id',
        name: 'WorkOrderDetail',
        component: WorkOrderDetail,
        meta: { title: '工单详情', requiresAuth: true },
        hidden: true
      },
      {
        path: 'workorder/create',
        name: 'WorkOrderCreate',
        component: WorkOrderForm,
        meta: { title: '创建工单', requiresAuth: true },
        hidden: true
      },
      {
        path: 'workorder/edit/:id',
        name: 'WorkOrderEdit',
        component: WorkOrderForm,
        meta: { title: '编辑工单', requiresAuth: true },
        hidden: true
      },
      {
        path: 'report',
        name: 'Report',
        component: ReportCenter,
        meta: { title: '报表中心', icon: 'Document' }
      }
    ]
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/dashboard'
  }
]

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL || '/'),  // 兜底BASE_URL
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  // 1. 设置页面标题（保持不变）
  if (to.meta.title) {
    document.title = `${to.meta.title} - 漏洞跟踪管理平台`
  } else {
    document.title = '漏洞跟踪管理平台'
  }

  // 2. 权限校验核心逻辑（优化判断顺序，避免误判）
  const requiresAuth = to.meta.requiresAuth || false // 兜底 false，避免 undefined

  if (requiresAuth) {
    // 目标页面需要登录权限
    if (isLogin()) {
      // 已登录，正常放行
      next()
    } else {
      // 未登录，跳转到登录页，并携带回跳地址
      next({
        path: '/login',
        query: { redirect: to.fullPath } // 保存当前要访问的路径
      })
    }
  } else {
    // 目标页面不需要登录权限（如登录页）
    if (to.path === '/login' && isLogin()) {
      // 已登录且访问登录页，自动跳转到仪表盘
      next('/dashboard')
    } else {
      // 未登录访问白名单页面，正常放行
      next()
    }
  }
})

export default router