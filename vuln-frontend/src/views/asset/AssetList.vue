<template>
    <div class="page-container">
      <div class="page-header">
        <h2 class="page-title">资产管理</h2>
        <el-button type="primary" @click="toCreate">新增资产</el-button>
      </div>
  
      <!-- 搜索表单 -->
      <SearchForm 
        :form-data="searchForm" 
        :reset-fields="['name', 'ip', 'asset_type']"
        @search="handleSearch"
        @reset="handleReset"
      >
        <el-form-item label="资产名称" prop="name">
          <el-input 
            v-model="searchForm.name" 
            placeholder="请输入资产名称"
          />
        </el-form-item>
        <el-form-item label="IP地址" prop="ip">
          <el-input 
            v-model="searchForm.ip" 
            placeholder="请输入IP地址"
          />
        </el-form-item>
        <el-form-item label="资产类型" prop="asset_type">
          <el-select 
            v-model="searchForm.asset_type" 
            placeholder="请选择资产类型"
          >
            <el-option label="服务器" value="server" />
            <el-option label="数据库" value="database" />
            <el-option label="中间件" value="middleware" />
            <el-option label="应用系统" value="application" />
          </el-select>
        </el-form-item>
      </SearchForm>
  
      <!-- 表格 -->
      <el-table 
        :data="assetList" 
        border 
        stripe 
        v-loading="loading"
      >
        <el-table-column prop="name" label="资产名称" min-width="150" />
        <el-table-column prop="ip" label="IP地址" width="150" />
        <el-table-column prop="asset_type" label="资产类型" width="120">
          <template #default="scope">
            <el-tag>{{ getAssetTypeName(scope.row.asset_type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="os" label="操作系统" width="150" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'active' ? 'success' : 'danger'">
              {{ scope.row.status === 'active' ? '运行中' : '已停用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="创建时间" width="180">
          <template #default="scope">
            {{ formatDate(scope.row.create_time) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200">
          <template #default="scope">
            <el-button 
              type="primary" 
              size="small" 
              @click="toDetail(scope.row.id)"
            >
              详情
            </el-button>
            <el-button 
              type="warning" 
              size="small" 
              @click="toEdit(scope.row.id)"
            >
              编辑
            </el-button>
            <el-button 
              type="danger" 
              size="small" 
              @click="deleteAsset(scope.row.id)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
  
      <!-- 分页 -->
      <Pagination 
        :current-page="pagination.page"
        :page-size="pagination.size"
        :total="pagination.total"
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
      />
    </div>
  </template>
  
  <script setup>
  import { ref, reactive, onMounted } from 'vue'
  import { useStore } from 'vuex'
  import { useRouter } from 'vue-router'
  import { ElMessage, ElMessageBox } from 'element-plus'
  import SearchForm from '@/components/SearchForm.vue'
  import Pagination from '@/components/Pagination.vue'
  import { formatDate } from '@/utils/format'
  
  const store = useStore()
  const router = useRouter()
  
  // 搜索表单
  const searchForm = reactive({
    name: '',
    ip: '',
    asset_type: ''
  })
  
  // 分页参数
  const pagination = reactive({
    page: 1,
    size: 10,
    total: 0
  })
  
  // 表格数据
  const assetList = ref([])
  const loading = ref(false)
  
  // 初始化数据
  const initData = async () => {
    try {
      loading.value = true
      const res = await store.dispatch('asset/getAssetList', {
        page: pagination.page,
        size: pagination.size,
        ...searchForm
      })
      assetList.value = res.list
      pagination.total = res.total
    } catch (error) {
      ElMessage.error('获取资产列表失败')
    } finally {
      loading.value = false
    }
  }
  
  // 搜索
  const handleSearch = (formData) => {
    pagination.page = 1
    initData()
  }
  
  // 重置
  const handleReset = () => {
    pagination.page = 1
    initData()
  }
  
  // 分页大小改变
  const handleSizeChange = (val) => {
    pagination.size = val
    initData()
  }
  
  // 当前页改变
  const handleCurrentChange = (val) => {
    pagination.page = val
    initData()
  }
  
  // 跳转到详情
  const toDetail = (id) => {
    router.push({ name: 'AssetDetail', params: { id } })
  }
  
  // 跳转到编辑
  const toEdit = (id) => {
    router.push({ name: 'AssetEdit', params: { id } })
  }
  
  // 跳转到创建
  const toCreate = () => {
    router.push({ name: 'AssetCreate' })
  }
  
  // 删除资产
  const deleteAsset = async (id) => {
    try {
      await ElMessageBox.confirm(
        '确定要删除该资产吗？',
        '提示',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      )
      
      await store.dispatch('asset/deleteAsset', id)
      ElMessage.success('删除成功')
      initData()
    } catch (error) {
      ElMessage.info('已取消删除')
    }
  }
  
  // 获取资产类型名称
  const getAssetTypeName = (type) => {
    const map = {
      'server': '服务器',
      'database': '数据库',
      'middleware': '中间件',
      'application': '应用系统'
    }
    return map[type] || type
  }
  
  onMounted(() => {
    initData()
  })
  </script>