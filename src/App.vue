<template>
  <div class="app">
    <header class="app-header">
      <h1>📈 股票交易日志</h1>
      <div class="header-actions">
        <div class="header-left">
          <div v-if="activeTab === 'stock' || activeTab === 'trade'" class="date-selector">
            <label for="date-input">选择日期：</label>
            <input
              id="date-input"
              type="date"
              v-model="selectedDate"
              class="date-input"
            />
          </div>
        </div>
        <nav class="tab-nav">
          <button
            :class="['tab-btn', { active: activeTab === 'stock' }]"
            @click="activeTab = 'stock'"
          >
            📝 选股记录
          </button>
          <button
            :class="['tab-btn', { active: activeTab === 'trade' }]"
            @click="activeTab = 'trade'"
          >
            💰 交易记录
          </button>
          <button
            :class="['tab-btn', { active: activeTab === 'analysis' }]"
            @click="activeTab = 'analysis'"
          >
            📊 分析
          </button>
        </nav>
      </div>
    </header>

    <main class="app-main">
      <!-- 选股记录界面 -->
      <div v-if="activeTab === 'stock'" class="input-view">
        <section class="form-section">
          <h2>添加选股记录</h2>
          <StockForm @submit="handleAddRecord" />
        </section>

        <section class="list-section">
          <h2>
            {{ formatDate(selectedDate) }} 的选股记录
            <span class="record-count">({{ todayRecords.length }}条)</span>
          </h2>
          <StockList
            :records="todayRecords"
            @delete="handleDeleteRecord"
            @update="handleUpdateRecord"
          />
        </section>
      </div>

      <!-- 交易记录界面 -->
      <div v-else-if="activeTab === 'trade'" class="input-view">
        <section class="form-section">
          <h2>添加交易记录</h2>
          <TradeForm
            @submit="handleAddTrade"
            :stock-records="records"
            :trade-records="trades"
            :selected-date="selectedDate"
          />
        </section>

        <section class="list-section">
          <h2>
            {{ formatDate(selectedDate) }} 的交易记录
            <span class="record-count">({{ todayTrades.length }}条)</span>
          </h2>
          <TradeList
            :records="todayTrades"
            :stock-records="records"
            :trade-records="trades"
            :selected-date="selectedDate"
            @delete="handleDeleteTrade"
            @update="handleUpdateTrade"
          />
        </section>
      </div>

      <!-- 分析界面 -->
      <section v-else class="analysis-section">
        <AnalysisView
          :stock-records="records"
          :trade-records="trades"
          @update-stock="handleUpdateRecord"
          @delete-stock="handleDeleteRecord"
        />
      </section>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { format } from 'date-fns'
import { zhCN } from 'date-fns/locale'
import StockForm from './components/StockForm.vue'
import StockList from './components/StockList.vue'
import TradeForm from './components/TradeForm.vue'
import TradeList from './components/TradeList.vue'
import AnalysisView from './components/AnalysisView.vue'
import { StockRecord, TradeRecord, loadRecords, saveRecords, deleteRecord, loadTrades, saveTrades, deleteTrade } from './utils/storage'
import * as api from './utils/api'
import './App.css'

type TabType = 'stock' | 'trade' | 'analysis'

const activeTab = ref<TabType>('stock')
const records = ref<StockRecord[]>([])
const trades = ref<TradeRecord[]>([])
const selectedDate = ref<string>(format(new Date(), 'yyyy-MM-dd'))
const loading = ref(false)

// 加载数据
const fetchData = async () => {
  loading.value = true
  try {
    const [loadedRecords, loadedTrades] = await Promise.all([
      loadRecords(),
      loadTrades(),
    ])
    records.value = loadedRecords
    trades.value = loadedTrades
  } catch (error) {
    alert('加载数据失败，请检查后端服务是否运行')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchData()
})

// 当日期改变时重新加载当天数据（仅在录入界面）
watch([selectedDate, activeTab], async () => {
  if (activeTab.value === 'stock' || activeTab.value === 'trade') {
    try {
      const [dateRecords, dateTrades] = await Promise.all([
        loadRecords({ date: selectedDate.value }),
        loadTrades({ date: selectedDate.value }),
      ])
      // 更新当天的记录，保留其他日期的数据
      if (records.value.length === 0) {
        await fetchData()
        records.value = dateRecords
      } else {
        const otherRecords = records.value.filter((r) => r.date !== selectedDate.value)
        records.value = [...otherRecords, ...dateRecords]
      }
      
      if (trades.value.length === 0) {
        trades.value = dateTrades
      } else {
        const otherTrades = trades.value.filter((t) => t.date !== selectedDate.value)
        trades.value = [...otherTrades, ...dateTrades]
      }
    } catch (error) {
      // 静默处理错误
    }
  }
})

// 切换到分析界面时，重新加载所有数据
watch(activeTab, () => {
  if (activeTab.value === 'analysis') {
    fetchData()
  }
})

const handleAddRecord = async (record: any) => {
  try {
    const imageFiles = record.imageFiles || []
    const newRecord = await api.createStock({
      ...record,
      date: record.date || selectedDate.value,
      images: [], // 图片路径由后端返回
    }, imageFiles)
    if (newRecord) {
      records.value = [newRecord, ...records.value]
    } else {
      alert('添加选股记录失败：服务器返回空结果')
    }
  } catch (error: any) {
    const errorMessage = error?.response?.data?.error || error?.message || '未知错误'
    alert(`添加选股记录失败: ${errorMessage}`)
  }
}

const handleUpdateRecord = async (id: number, record: any) => {
  try {
    const imageFiles = record.imageFiles || []
    const updatedRecord = await api.updateStock(id, {
      ...record,
      images: record.images || [], // 现有图片路径
    }, imageFiles)
    if (updatedRecord) {
      records.value = records.value.map((r) => (r.id === id ? updatedRecord : r))
      // 如果日期改变了，需要重新加载数据以确保同步
      const oldRecord = records.value.find(r => r.id === id)
      if (oldRecord && oldRecord.date !== record.date) {
        await fetchData()
      }
    } else {
      alert('更新选股记录失败')
    }
  } catch (error: any) {
    const errorMessage = error?.response?.data?.error || error?.message || '未知错误'
    alert(`更新选股记录失败: ${errorMessage}`)
  }
}

const handleDeleteRecord = async (id: number) => {
  if (!confirm('确定要删除这条记录吗？')) return
  
  try {
    const success = await deleteRecord(id)
    if (success) {
      records.value = records.value.filter((r) => r.id !== id)
      // 删除关联的交易记录（前端也需要更新）
      const record = records.value.find((r) => r.id === id)
      trades.value = trades.value.filter((t) => {
        return !record || t.code !== record.code
      })
    } else {
      alert('删除失败')
    }
  } catch (error) {
    alert('删除失败')
  }
}

const handleAddTrade = async (trade: Omit<TradeRecord, 'id'>) => {
  try {
    const newTrade = await saveTrades(trade)
    if (newTrade) {
      trades.value = [newTrade, ...trades.value]
    } else {
      alert('添加交易记录失败')
    }
  } catch (error) {
    alert('添加交易记录失败')
  }
}

const handleUpdateTrade = async (id: number, record: Omit<TradeRecord, 'id'>) => {
  try {
    const updatedRecord = await api.updateTrade(id, record)
    if (updatedRecord) {
      trades.value = trades.value.map((t) => (t.id === id ? updatedRecord : t))
      // 如果日期改变了，需要重新加载数据以确保同步
      const oldRecord = trades.value.find(t => t.id === id)
      if (oldRecord && oldRecord.date !== record.date) {
        await fetchData()
      }
    } else {
      alert('更新交易记录失败')
    }
  } catch (error: any) {
    const errorMessage = error?.response?.data?.error || error?.message || '未知错误'
    alert(`更新交易记录失败: ${errorMessage}`)
  }
}

const handleDeleteTrade = async (id: number) => {
  if (!confirm('确定要删除这条记录吗？')) return
  
  try {
    const success = await deleteTrade(id)
    if (success) {
      trades.value = trades.value.filter((t) => t.id !== id)
    } else {
      alert('删除失败')
    }
  } catch (error) {
    alert('删除失败')
  }
}

const todayRecords = computed(() => {
  return records.value.filter((r) => r.date === selectedDate.value)
})

const todayTrades = computed(() => {
  return trades.value.filter((t) => t.date === selectedDate.value)
})

const formatDate = (dateStr: string) => {
  return format(new Date(dateStr), 'yyyy年MM月dd日', { locale: zhCN })
}
</script>

<style scoped>
/* App.css 中的样式会全局应用，这里不需要重复 */
</style>
