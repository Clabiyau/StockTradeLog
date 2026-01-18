<template>
  <div v-if="records.length === 0" class="empty-state">
    <p>💰 还没有交易记录，开始添加第一条吧！</p>
  </div>
  <div v-else class="trade-list">
    <div
      v-for="record in records"
      :key="record.id"
      :class="['trade-card', record.type === 'sell' ? 'sell-card' : 'buy-card']"
    >
      <div v-if="editingId === record.id" class="edit-form-container">
        <h3>编辑交易记录</h3>
        <TradeForm
          :initial-data="record"
          :is-edit="true"
          :stock-records="stockRecords"
          :trade-records="tradeRecords"
          :selected-date="selectedDate"
          @submit="(data) => handleSubmitEdit(record, data)"
          @cancel="handleCancelEdit"
        />
      </div>
      <template v-else>
        <div class="trade-header">
          <div class="trade-info">
            <div class="trade-type-badge">
              {{ record.type === 'buy' ? '📈 买入' : '📉 卖出' }}
            </div>
            <h3 class="trade-code">{{ record.code }}</h3>
            <span class="trade-name">{{ record.name }}</span>
          </div>
          <div class="trade-actions">
            <button class="edit-btn" @click="handleEdit(record)">
              修改
            </button>
            <button class="delete-btn" @click="handleDelete(record.id)">
              删除
            </button>
          </div>
        </div>

        <div class="trade-details">
          <div class="detail-item">
            <span class="detail-label">{{ record.type === 'buy' ? '买入' : '卖出' }}价格：</span>
            <span class="detail-value">¥{{ record.price.toFixed(2) }}</span>
          </div>
          <div class="detail-item">
            <span class="detail-label">交易数量：</span>
            <span class="detail-value">{{ record.trade_quantity }}股</span>
          </div>
          <div class="detail-item">
            <span class="detail-label">持有数量：</span>
            <span class="detail-value">{{ record.quantity }}股</span>
          </div>
          <div :class="['detail-item', 'highlight', { 'sell-highlight': record.type === 'sell' }]">
            <span class="detail-label">{{ record.type === 'buy' ? '买入' : '卖出' }}金额：</span>
            <span :class="['detail-value', { 'sell-amount': record.type === 'sell' }]">
              {{ record.amount >= 0 ? '' : '-' }}¥{{ Math.abs(record.amount).toFixed(2) }}
            </span>
          </div>
        </div>
      </template>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { TradeRecord, StockRecord } from '../utils/storage'
import TradeForm from './TradeForm.vue'
import './TradeList.css'

interface Props {
  records: TradeRecord[]
  stockRecords: StockRecord[]
  tradeRecords: TradeRecord[]
  selectedDate: string
  onDelete: (id: number) => void
  onUpdate: (id: number, record: Omit<TradeRecord, 'id'>) => void
}

const props = defineProps<Props>()

const editingId = ref<number | null>(null)

const handleEdit = (record: TradeRecord) => {
  editingId.value = record.id
}

const handleCancelEdit = () => {
  editingId.value = null
}

const handleSubmitEdit = (record: TradeRecord, data: Omit<TradeRecord, 'id'>) => {
  props.onUpdate(record.id, data)
  editingId.value = null
}

const handleDelete = (id: number) => {
  if (confirm('确定要删除这条记录吗？')) {
    props.onDelete(id)
  }
}
</script>

<style scoped>
/* TradeList.css 中的样式会全局应用 */
</style>
