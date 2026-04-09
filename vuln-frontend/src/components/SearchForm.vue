<template>
    <el-form :inline="inline" :model="formData" :label-width="labelWidth" class="search-form">
      <slot />
      <el-form-item>
        <el-button type="primary" @click="handleSearch">查询</el-button>
        <el-button @click="handleReset">重置</el-button>
      </el-form-item>
    </el-form>
  </template>
  
  <script setup>
  import { defineProps, defineEmits, reactive, watch } from 'vue'
  
  const props = defineProps({
    inline: {
      type: Boolean,
      default: true
    },
    labelWidth: {
      type: String,
      default: '80px'
    },
    formData: {
      type: Object,
      required: true
    },
    resetFields: {
      type: Array,
      default: () => []
    }
  })
  
  const emit = defineEmits(['search', 'reset'])
  
  const handleSearch = () => {
    emit('search', props.formData)
  }
  
  const handleReset = () => {
    // 重置表单字段
    props.resetFields.forEach(field => {
      if (props.formData.hasOwnProperty(field)) {
        props.formData[field] = ''
      }
    })
    emit('reset', props.formData)
  }
  </script>
  
  <style scoped>
  .search-form {
    margin-bottom: 20px;
  }
  </style>