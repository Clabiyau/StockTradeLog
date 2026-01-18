<template>
  <div class="analysis-view">
    <div class="analysis-header">
      <div class="analysis-filters">
        <button
          :class="['filter-btn', { active: showStocks }]"
          @click="showStocks = !showStocks"
        >
          📝 选股 ({{ filteredData.filteredStocks.length }})
        </button>
        <button
          :class="['filter-btn', { active: showTrades }]"
          @click="showTrades = !showTrades"
        >
          💰 交易 ({{ filteredData.filteredTrades.length }})
        </button>
      </div>

      <div class="summary-stats">
        <div class="stat-card">
          <div class="stat-label">选股记录</div>
          <div class="stat-value">{{ filteredData.filteredStocks.length }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">买入记录</div>
          <div class="stat-value buy-value">{{ tradeStats.buyCount }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">卖出记录</div>
          <div class="stat-value sell-value">{{ tradeStats.sellCount }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">买入总额</div>
          <div class="stat-value buy-value">¥{{ tradeStats.totalBuyAmount.toFixed(2) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">卖出总额</div>
          <div class="stat-value sell-value">¥{{ tradeStats.totalSellAmount.toFixed(2) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">净交易额</div>
          <div :class="['stat-value', tradeStats.netAmount >= 0 ? 'buy-value' : 'sell-value']">
            {{ tradeStats.netAmount >= 0 ? '' : '-' }}¥{{ Math.abs(tradeStats.netAmount).toFixed(2) }}
          </div>
        </div>
      </div>
    </div>

    <div class="analysis-content">
      <div v-if="filteredData.filteredStocks.length === 0 && filteredData.filteredTrades.length === 0" class="empty-state">
        <p>📊 暂无记录</p>
      </div>
      <TradeTimeline
        v-else
        :stocks="filteredData.filteredStocks"
        :trades="filteredData.filteredTrades"
        :start-date="dateRange.startDate"
        :end-date="dateRange.endDate"
        :show-stocks="showStocks"
        :show-trades="showTrades"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { format, parse, min, max, subDays } from 'date-fns'
import { StockRecord, TradeRecord } from '../utils/storage'
import TradeTimeline from './TradeTimeline.vue'
import './AnalysisView.css'

interface Props {
  stockRecords: StockRecord[]
  tradeRecords: TradeRecord[]
  onUpdateStock?: (id: number, record: Omit<StockRecord, 'id'>) => void
  onDeleteStock?: (id: number) => void
}

const props = defineProps<Props>()

const showStocks = ref<boolean>(true)
const showTrades = ref<boolean>(true)

// 计算所有数据的时间范围
const dateRange = computed(() => {
  const allDates: Date[] = []
  
  props.stockRecords.forEach((record) => {
    allDates.push(parse(record.date, 'yyyy-MM-dd', new Date()))
  })
  
  props.tradeRecords.forEach((record) => {
    allDates.push(parse(record.date, 'yyyy-MM-dd', new Date()))
  })

  if (allDates.length === 0) {
    const today = new Date()
    return {
      startDate: format(subDays(today, 7), 'yyyy-MM-dd'),
      endDate: format(today, 'yyyy-MM-dd')
    }
  }

  const minDate = min(allDates)
  const maxDate = max(allDates)
  
  return {
    startDate: format(subDays(minDate, 1), 'yyyy-MM-dd'),
    endDate: format(maxDate, 'yyyy-MM-dd')
  }
})

// 直接使用所有数据，不进行日期过滤
const filteredData = computed(() => {
  return { 
    filteredStocks: props.stockRecords, 
    filteredTrades: props.tradeRecords
  }
})

const tradeStats = computed(() => {
  const buyTrades = filteredData.value.filteredTrades.filter((t) => t.type === 'buy')
  const sellTrades = filteredData.value.filteredTrades.filter((t) => t.type === 'sell')
  const totalBuyAmount = buyTrades.reduce((sum, trade) => sum + trade.amount, 0)
  const totalSellAmount = Math.abs(sellTrades.reduce((sum, trade) => sum + trade.amount, 0))
  const netAmount = filteredData.value.filteredTrades.reduce((sum, trade) => sum + trade.amount, 0)
  
  return {
    buyCount: buyTrades.length,
    sellCount: sellTrades.length,
    totalBuyAmount,
    totalSellAmount,
    netAmount,
  }
})
</script>

<style scoped>
/* AnalysisView.css 中的样式会全局应用 */
</style>
