<template>
    <el-dialog
      v-model="visible"
      :title="title"
      :width="width"
      :before-close="handleClose"
      @close="emit('close')"
    >
      <div v-html="content"></div>
      <template #footer>
        <el-button @click="visible = false">取消</el-button>
        <el-button type="primary" @click="handleConfirm">确认</el-button>
      </template>
    </el-dialog>
  </template>
  
  <script setup>
  import { defineProps, defineEmits, ref, watch } from 'vue'
  
  const props = defineProps({
    title: {
      type: String,
      default: '提示'
    },
    content: {
      type: String,
      required: true
    },
    width: {
      type: String,
      default: '400px'
    },
    modelValue: {
      type: Boolean,
      default: false
    }
  })
  
  const emit = defineEmits(['confirm', 'close', 'update:modelValue'])
  
  const visible = ref(props.modelValue)
  
  watch(
    () => props.modelValue,
    (val) => {
      visible.value = val
    }
  )
  
  watch(
    () => visible.value,
    (val) => {
      emit('update:modelValue', val)
    }
  )
  
  const handleClose = () => {
    visible.value = false
  }
  
  const handleConfirm = () => {
    emit('confirm')
    visible.value = false
  }
  </script>