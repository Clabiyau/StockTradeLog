<template>
  <form class="stock-form" @submit.prevent="handleSubmit">
    <div v-if="isEdit" class="form-group">
      <label for="stock-date">日期 *</label>
      <input
        id="stock-date"
        type="date"
        v-model="date"
        required
      />
    </div>
    <div class="form-group">
      <label for="stock-code">股票代码 *</label>
      <input
        id="stock-code"
        type="text"
        v-model="code"
        placeholder="例如：000001"
        required
      />
    </div>

    <div class="form-group">
      <label for="stock-name">股票名称 *</label>
      <input
        id="stock-name"
        type="text"
        v-model="name"
        placeholder="例如：平安银行"
        required
      />
    </div>

    <div class="form-group">
      <label for="comment">评价/备注</label>
      <textarea
        id="comment"
        v-model="comment"
        placeholder="记录你的选股理由、分析或评价..."
        rows="4"
      />
    </div>

    <div class="form-group">
      <label for="images">上传图片</label>
      <input
        ref="fileInputRef"
        id="images"
        type="file"
        accept="image/*"
        multiple
        @change="handleImageUpload"
        :disabled="uploading"
      />
      <p v-if="uploading" class="upload-status">上传中...</p>
    </div>

    <div v-if="images.length > 0" class="image-preview-container">
      <p class="preview-label">已上传的图片：</p>
      <div class="image-preview-grid">
        <div v-for="(img, index) in images" :key="index" class="image-preview-item">
          <img :src="getImageUrl(img)" :alt="`预览 ${index + 1}`" />
          <button
            type="button"
            class="remove-image-btn"
            @click="handleRemoveImage(index)"
          >
            ×
          </button>
        </div>
      </div>
    </div>

    <div class="form-actions">
      <button
        v-if="onCancel"
        type="button"
        class="cancel-btn"
        @click="onCancel"
        :disabled="uploading"
      >
        取消
      </button>
      <button type="submit" class="submit-btn" :disabled="uploading">
        {{ uploading ? '上传中...' : isEdit ? '保存修改' : '添加记录' }}
      </button>
    </div>
  </form>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { StockRecord } from '../utils/storage'
import './StockForm.css'

interface Props {
  onSubmit: (record: Omit<StockRecord, 'id'>) => void
  initialData?: StockRecord | null
  onCancel?: () => void
  isEdit?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  isEdit: false
})

const emit = defineEmits<{
  submit: [record: Omit<StockRecord, 'id'>]
}>()

const code = ref('')
const name = ref('')
const date = ref('')
const comment = ref('')
const images = ref<string[]>([]) // 存储图片路径（用于显示）
const imageFiles = ref<File[]>([]) // 存储新上传的文件
const uploading = ref(false)
const fileInputRef = ref<HTMLInputElement | null>(null)

// 当初始数据变化时，更新表单
watch(() => props.initialData, (newData) => {
  if (newData) {
    code.value = newData.code
    name.value = newData.name
    date.value = newData.date
    comment.value = newData.comment || ''
    // 将图片路径转换为可显示的URL（如果是相对路径）
    const imageUrls = (newData.images || []).map(img => {
      if (img.startsWith('http') || img.startsWith('blob:') || img.startsWith('data:')) {
        return img
      }
      // 相对路径转换为API URL
      return `http://localhost:5000/api/stocks/images/${img}`
    })
    images.value = imageUrls
    imageFiles.value = [] // 重置新上传的文件
  } else {
    code.value = ''
    name.value = ''
    date.value = ''
    comment.value = ''
    images.value = []
    imageFiles.value = []
    // 清空文件输入框
    if (fileInputRef.value) {
      fileInputRef.value.value = ''
    }
  }
}, { immediate: true })

const handleImageUpload = (e: Event) => {
  const target = e.target as HTMLInputElement
  const files = target.files
  if (!files || files.length === 0) return

  // 将文件添加到待上传列表
  const newFiles = Array.from(files)
  imageFiles.value = [...imageFiles.value, ...newFiles]
  
  // 创建预览URL（用于显示）
  newFiles.forEach((file) => {
    const previewUrl = URL.createObjectURL(file)
    images.value = [...images.value, previewUrl]
  })

  if (fileInputRef.value) {
    fileInputRef.value.value = ''
  }
}

const handleRemoveImage = (index: number) => {
  // 移除预览
  const removedUrl = images.value[index]
  if (removedUrl.startsWith('blob:')) {
    URL.revokeObjectURL(removedUrl)
  }
  images.value = images.value.filter((_, i) => i !== index)
  
  // 如果是新上传的文件，也要从文件列表中移除
  // 计算现有图片数量（从数据库加载的）
  const existingImageCount = props.initialData?.images?.length || 0
  if (index >= existingImageCount) {
    // 这是新上传的文件
    const fileIndex = index - existingImageCount
    imageFiles.value = imageFiles.value.filter((_, i) => i !== fileIndex)
  }
}

const getImageUrl = (img: string) => {
  if (img.startsWith('blob:') || img.startsWith('data:')) {
    return img
  }
  if (img.startsWith('http')) {
    return img
  }
  return `http://localhost:5000/api/stocks/images/${img}`
}

const handleSubmit = () => {
  if (!code.value.trim() || !name.value.trim()) {
    alert('请输入股票代码和名称')
    return
  }

  // 提交时，保留现有图片路径（从images中提取，排除blob URL）
  const existingImagePaths = images.value
    .filter(img => !img.startsWith('blob:') && !img.startsWith('data:'))
    .map(img => {
      // 如果是完整URL，提取相对路径部分
      if (img.includes('/api/stocks/images/')) {
        return img.split('/api/stocks/images/')[1]
      }
      // 如果已经是相对路径，直接返回
      return img
    })
    .filter(img => img && !img.startsWith('http'))
  
  const record = {
    date: date.value || (props.initialData?.date || ''),
    code: code.value.trim(),
    name: name.value.trim(),
    comment: comment.value.trim(),
    images: existingImagePaths, // 现有图片路径（相对路径）
    imageFiles: imageFiles.value, // 新上传的文件
  } as any

  props.onSubmit(record)
  emit('submit', record)

  // 重置表单
  code.value = ''
  name.value = ''
  comment.value = ''
  images.value = []
  imageFiles.value = []
  // 清空文件输入框
  if (fileInputRef.value) {
    fileInputRef.value.value = ''
  }
}
</script>

<style scoped>
/* StockForm.css 中的样式会全局应用 */
</style>
