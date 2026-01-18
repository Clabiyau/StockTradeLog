<template>
  <div v-if="records.length === 0" class="empty-state">
    <p>📝 还没有选股记录，开始添加第一条吧！</p>
  </div>
  <div v-else class="stock-list">
    <div v-for="record in records" :key="record.id" class="stock-card">
      <div v-if="editingId === record.id" class="edit-form-container">
        <h3>编辑选股记录</h3>
        <StockForm
          :initial-data="record"
          :is-edit="true"
          @submit="(data) => handleSubmitEdit(record, data)"
          @cancel="handleCancelEdit"
        />
      </div>
      <template v-else>
        <div class="stock-header">
          <div class="stock-info">
            <h3 class="stock-code">{{ record.code }}</h3>
            <span class="stock-name">{{ record.name }}</span>
          </div>
          <div class="stock-actions">
            <button class="edit-btn" @click="handleEdit(record)">
              修改
            </button>
            <button
              class="delete-btn"
              @click="handleDelete(record.id)"
            >
              删除
            </button>
          </div>
        </div>

        <div v-if="record.comment" class="stock-comment">
          <p>{{ record.comment }}</p>
        </div>

        <div v-if="record.images.length > 0" class="stock-images">
          <div class="images-grid">
            <div v-for="(img, index) in record.images" :key="index" class="image-item">
              <img :src="getImageUrl(img)" :alt="`图片 ${index + 1}`" />
            </div>
          </div>
        </div>
      </template>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { StockRecord } from '../utils/storage'
import StockForm from './StockForm.vue'
import './StockList.css'

interface Props {
  records: StockRecord[]
  onDelete: (id: number) => void
  onUpdate: (id: number, record: Omit<StockRecord, 'id'>) => void
}

const props = defineProps<Props>()

const editingId = ref<number | null>(null)

const handleEdit = (record: StockRecord) => {
  editingId.value = record.id
}

const handleCancelEdit = () => {
  editingId.value = null
}

const handleSubmitEdit = (record: StockRecord, data: Omit<StockRecord, 'id'>) => {
  props.onUpdate(record.id, data)
  editingId.value = null
}

const handleDelete = (id: number) => {
  if (confirm('确定要删除这条记录吗？')) {
    props.onDelete(id)
  }
}

const getImageUrl = (img: string) => {
  if (img.startsWith('http') || img.startsWith('blob:') || img.startsWith('data:')) {
    return img
  }
  return `http://localhost:5000/api/stocks/images/${img}`
}
</script>

<style scoped>
/* StockList.css 中的样式会全局应用 */
</style>
