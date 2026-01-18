<template>
  <form class="trade-form" @submit.prevent="handleSubmit">
    <div class="form-group">
      <label for="stock-select">选择股票 *</label>
      <select
        id="stock-select"
        v-model="selectedStockId"
        required
      >
        <option value="">-- 请选择股票 --</option>
        <option
          v-for="stock in availableStocks"
          :key="stock.id"
          :value="String(stock.id)"
        >
          {{ getStockLabel(stock) }}
        </option>
      </select>
      <p v-if="availableStocks.length === 0" class="hint-text">请先添加当天的选股记录或持有股票</p>
    </div>

    <div class="form-group">
      <label for="trade-type">交易类型 *</label>
      <div class="trade-type-selector">
        <button
          type="button"
          :class="['type-btn', { active: tradeType === 'buy', buy: tradeType === 'buy' }]"
          @click="tradeType = 'buy'"
        >
          📈 买入
        </button>
        <button
          type="button"
          :class="['type-btn', { active: tradeType === 'sell', sell: tradeType === 'sell' }]"
          @click="tradeType = 'sell'"
        >
          📉 卖出
        </button>
      </div>
    </div>

    <div class="form-row">
      <div class="form-group">
        <label for="price">{{ tradeType === 'buy' ? '买入' : '卖出' }}价格 (元) *</label>
        <input
          id="price"
          type="number"
          step="0.001"
          min="0"
          v-model="price"
          placeholder="例如：10.50"
          required
        />
      </div>

      <div class="form-group">
        <label for="quantity">{{ tradeType === 'buy' ? '买入' : '卖出' }}数量 (股) *</label>
        <input
          id="quantity"
          type="number"
          step="100"
          min="0"
          v-model="quantity"
          placeholder="例如：100"
          required
        />
      </div>
    </div>

    <div class="form-group">
      <label for="holding-quantity">持有数量 (股)</label>
      <input
        id="holding-quantity"
        type="number"
        step="100"
        min="0"
        v-model="holdingQuantity"
        placeholder="留空则使用交易数量"
      />
      <p class="hint-text">留空则自动使用交易数量作为持有数量</p>
    </div>

    <div class="form-group">
      <label>{{ tradeType === 'buy' ? '买入' : '卖出' }}金额 (元)</label>
      <div :class="['amount-display', { 'sell-amount': tradeType === 'sell' }]">
        {{ tradeType === 'sell' ? '-' : '' }}¥{{ amount }}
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
      <button
        type="submit"
        class="submit-btn"
        :disabled="uploading || availableStocks.length === 0 || !selectedStockId || !price || !quantity"
      >
        {{ uploading ? '提交中...' : isEdit ? '保存修改' : `添加${tradeType === 'buy' ? '买入' : '卖出'}记录` }}
      </button>
    </div>
  </form>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { TradeRecord, StockRecord } from '../utils/storage'
import './TradeForm.css'

interface Props {
  onSubmit: (record: Omit<TradeRecord, 'id'>) => void
  stockRecords: StockRecord[]
  tradeRecords: TradeRecord[]
  selectedDate: string
  initialData?: TradeRecord | null
  isEdit?: boolean
  onCancel?: () => void
}

const props = withDefaults(defineProps<Props>(), {
  isEdit: false
})

const selectedStockId = ref<string>('')
const tradeType = ref<'buy' | 'sell'>('buy')
const price = ref<string>('')
const quantity = ref<string>('')
const holdingQuantity = ref<string>('')
const uploading = ref(false)

// 计算当前持有的股票
const heldStocks = computed(() => {
  const beforeDateTrades = props.tradeRecords.filter((t) => t.date < props.selectedDate)
  
  const latestTrades: Record<string, TradeRecord> = {}
  
  beforeDateTrades.forEach((trade) => {
    if (!latestTrades[trade.code]) {
      latestTrades[trade.code] = trade
    } else {
      const currentDate = new Date(trade.date).getTime()
      const latestDate = new Date(latestTrades[trade.code].date).getTime()
      if (currentDate > latestDate) {
        latestTrades[trade.code] = trade
      }
    }
  })
  
  return Object.values(latestTrades)
    .filter((trade) => trade.quantity > 0)
    .map((trade) => ({
      code: trade.code,
      name: trade.name,
      quantity: trade.quantity
    }))
})

// 当天的选股记录
const todayStocks = computed(() => {
  return props.stockRecords.filter((r) => r.date === props.selectedDate)
})

// 合并当天的选股记录和当前持有的股票
const availableStocks = computed(() => {
  const stockMap = new Map<number, StockRecord>()
  
  todayStocks.value.forEach((stock) => {
    stockMap.set(stock.id, stock)
  })
  
  heldStocks.value.forEach((heldStock) => {
    const existingStock = Array.from(stockMap.values()).find((s) => s.code === heldStock.code)
    if (!existingStock) {
      const stockRecord = props.stockRecords
        .filter((s) => s.code === heldStock.code)
        .sort((a, b) => new Date(b.date).getTime() - new Date(a.date).getTime())[0]
      
      if (stockRecord) {
        stockMap.set(stockRecord.id, stockRecord)
      } else {
        const virtualId = -Math.abs(heldStock.code.charCodeAt(0))
        stockMap.set(virtualId, {
          id: virtualId,
          date: '',
          code: heldStock.code,
          name: heldStock.name,
          comment: '',
          images: []
        } as StockRecord)
      }
    }
  })
  
  return Array.from(stockMap.values())
})

const getStockLabel = (stock: StockRecord) => {
  const isTodayStock = todayStocks.value.some((s) => s.id === stock.id)
  const heldStock = heldStocks.value.find((h) => h.code === stock.code)
  if (isTodayStock) {
    return `${stock.code} - ${stock.name} (当天选股)`
  } else if (heldStock) {
    return `${stock.code} - ${stock.name} (持有 ${heldStock.quantity}股)`
  }
  return `${stock.code} - ${stock.name}`
}

// 当初始数据变化时，更新表单
watch(() => props.initialData, (newData) => {
  if (newData) {
    const stock = props.stockRecords.find((s) => s.code === newData.code && s.date === props.selectedDate)
    if (stock) {
      selectedStockId.value = String(stock.id)
    }
    tradeType.value = newData.type
    price.value = newData.price.toString()
    quantity.value = newData.trade_quantity.toString()
    holdingQuantity.value = newData.quantity.toString()
  } else if (newData === null) {
    selectedStockId.value = ''
    tradeType.value = 'buy'
    price.value = ''
    quantity.value = ''
    holdingQuantity.value = ''
  }
}, { immediate: true })

// 当日期改变时，清空选中的股票（仅在非编辑模式下）
watch(() => props.selectedDate, () => {
  if (!props.isEdit) {
    selectedStockId.value = ''
  }
})

// 实时计算交易金额
const amount = computed(() => {
  if (price.value && quantity.value) {
    const priceNum = parseFloat(price.value)
    const quantityNum = parseFloat(quantity.value)
    if (!isNaN(priceNum) && !isNaN(quantityNum) && priceNum > 0 && quantityNum > 0) {
      return (priceNum * quantityNum).toFixed(2)
    }
  }
  return '0.00'
})

const handleSubmit = async () => {
  if (!selectedStockId.value) {
    alert('请选择股票')
    return
  }
  
  const stockIdNum = Number(selectedStockId.value)
  const foundStock = availableStocks.value.find((r) => r.id === stockIdNum)
  if (!foundStock) {
    alert('请选择有效的股票')
    return
  }
  
  if (!price.value || !quantity.value) {
    alert(`请输入${tradeType.value === 'buy' ? '买入' : '卖出'}价格和数量`)
    return
  }

  const priceNum = parseFloat(price.value)
  const tradeQuantityNum = parseFloat(quantity.value)
  const amountValue = tradeType.value === 'buy' 
    ? priceNum * tradeQuantityNum 
    : -(priceNum * tradeQuantityNum)

  if (isNaN(priceNum) || isNaN(tradeQuantityNum) || priceNum <= 0 || tradeQuantityNum <= 0) {
    alert('请输入有效的价格和数量')
    return
  }

  let currentQuantity = tradeQuantityNum
  if (holdingQuantity.value) {
    const holdingNum = parseFloat(holdingQuantity.value)
    if (!isNaN(holdingNum) && holdingNum >= 0) {
      currentQuantity = holdingNum
    }
  }

  uploading.value = true
  try {
    props.onSubmit({
      date: props.selectedDate,
      code: foundStock.code,
      name: foundStock.name,
      type: tradeType.value,
      price: priceNum,
      trade_quantity: tradeQuantityNum,
      quantity: currentQuantity,
      amount: amountValue,
    })

    if (!props.isEdit) {
      selectedStockId.value = ''
      tradeType.value = 'buy'
      price.value = ''
      quantity.value = ''
      holdingQuantity.value = ''
    }
  } catch (error) {
    alert('提交失败，请重试')
  } finally {
    uploading.value = false
  }
}
</script>

<style scoped>
/* TradeForm.css 中的样式会全局应用 */
</style>
