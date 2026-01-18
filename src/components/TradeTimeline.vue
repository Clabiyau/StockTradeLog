<template>
  <div class="trade-timeline-container">
    <div class="timeline-controls">
      <button @click="handleReset" class="reset-btn">重置视图</button>
      <span class="zoom-info">时间范围: {{ formatDateRange }}</span>
      <!-- 图例 -->
      <div class="timeline-legend">
        <div class="legend-item">
          <span class="legend-dot stock-legend"></span>
          <span>选股</span>
        </div>
        <div class="legend-item">
          <span class="legend-dot buy-legend"></span>
          <span>买入</span>
        </div>
        <div class="legend-item">
          <span class="legend-dot sell-legend"></span>
          <span>卖出</span>
        </div>
      </div>
    </div>
    <div ref="timelineContainer" class="timeline-wrapper"></div>
    <!-- vis-timeline 会自动显示 tooltip，不需要手动处理 -->
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted, onUnmounted, nextTick } from 'vue'
import { Timeline } from 'vis-timeline/standalone'
import { DataSet } from 'vis-data/standalone'
import { parse, format } from 'date-fns'
import { StockRecord, TradeRecord } from '../utils/storage'
import moment from 'moment'
import 'moment/locale/zh-cn'
import 'vis-timeline/styles/vis-timeline-graph2d.min.css'
import './TradeTimeline.css'

// 设置 moment 为中文（全局设置）
moment.locale('zh-cn')

// 自定义 moment 函数，确保使用中文 locale
const momentFn = (inp?: moment.MomentInput): moment.Moment => {
  const m = moment(inp)
  m.locale('zh-cn')
  return m
}

interface Props {
  stocks: StockRecord[]
  trades: TradeRecord[]
  startDate: string
  endDate: string
  showStocks: boolean
  showTrades: boolean
}

const props = defineProps<Props>()

interface TimelineItem {
  id: string
  group?: string
  content: string
  start: Date
  type: 'point' | 'range'
  className?: string
  title?: string
  data?: StockRecord | TradeRecord
}

interface TimelineGroup {
  id: string
  content: string
  className?: string
}

const timelineContainer = ref<HTMLDivElement | null>(null)
let timeline: Timeline | null = null
let items: DataSet<TimelineItem> | null = null
let groups: DataSet<TimelineGroup> | null = null

// 格式化日期范围显示
const formatDateRange = computed(() => {
  try {
    const start = parse(props.startDate, 'yyyy-MM-dd', new Date())
    const end = parse(props.endDate, 'yyyy-MM-dd', new Date())
    return `${format(start, 'yyyy-MM-dd')} 至 ${format(end, 'yyyy-MM-dd')}`
  } catch {
    return ''
  }
})

// 创建 groups（按股票代码分组）
const createGroups = () => {
  const groupMap = new Map<string, { code: string; name: string }>()
  
  // 收集所有股票代码
  props.stocks.forEach((stock) => {
    if (!groupMap.has(stock.code)) {
      groupMap.set(stock.code, { code: stock.code, name: stock.name })
    }
  })
  
  props.trades.forEach((trade) => {
    if (!groupMap.has(trade.code)) {
      groupMap.set(trade.code, { code: trade.code, name: trade.name })
    }
  })
  
  const groupArray: TimelineGroup[] = Array.from(groupMap.values())
    .sort((a, b) => a.code.localeCompare(b.code))
    .map((stock) => ({
      id: stock.code,
      content: `<div class="group-label">${stock.code} - ${stock.name}</div>`,
      className: 'stock-group'
    }))
  
  return new DataSet<TimelineGroup>(groupArray)
}

// 创建 items（事件点）
const createItems = () => {
  const itemsArray: TimelineItem[] = []
  
  // 添加选股事件
  if (props.showStocks) {
    props.stocks.forEach((stock) => {
      const date = parse(stock.date, 'yyyy-MM-dd', new Date())
      const tooltipHtml = `
        <div class="tooltip-content">
          <div class="tooltip-header">
            <span class="tooltip-code">${stock.code}</span>
            <span class="tooltip-name">${stock.name}</span>
          </div>
          <div class="tooltip-details">
            <div>类型: 选股</div>
            <div>日期: ${stock.date}</div>
            ${stock.comment ? `<div>备注: ${stock.comment}</div>` : ''}
          </div>
        </div>
      `
      itemsArray.push({
        id: `stock-${stock.id}`,
        group: stock.code,
        content: '<div class="event-point stock-point">选</div>',
        start: date,
        type: 'point',
        className: 'stock-event',
        title: tooltipHtml,
        data: stock
      })
    })
  }
  
  // 添加交易事件
  if (props.showTrades) {
    props.trades.forEach((trade) => {
      const date = parse(trade.date, 'yyyy-MM-dd', new Date())
      const isBuy = trade.type === 'buy'
      const tooltipHtml = `
        <div class="tooltip-content">
          <div class="tooltip-header">
            <span class="tooltip-code">${trade.code}</span>
            <span class="tooltip-name">${trade.name}</span>
          </div>
          <div class="tooltip-details">
            <div>日期: ${trade.date}</div>
            <div>类型: ${trade.type === 'buy' ? '买入' : '卖出'}</div>
            <div>价格: ¥${trade.price.toFixed(3)}</div>
            <div>数量: ${trade.trade_quantity}股</div>
            <div>金额: ¥${Math.abs(trade.amount).toFixed(2)}</div>
            <div>持有: ${trade.quantity}股</div>
          </div>
        </div>
      `
      itemsArray.push({
        id: `trade-${trade.id}`,
        group: trade.code,
        content: `<div class="event-point ${isBuy ? 'buy-point' : 'sell-point'}">${isBuy ? '买' : '卖'}</div>`,
        start: date,
        type: 'point',
        className: isBuy ? 'trade-event buy-event' : 'trade-event sell-event',
        title: tooltipHtml,
        data: trade
      })
    })
  }
  
  return new DataSet<TimelineItem>(itemsArray)
}

// 初始化时间轴
const initTimeline = () => {
  if (!timelineContainer.value) return
  
  // 如果 timeline 已存在，先销毁
  if (timeline) {
    timeline.destroy()
    timeline = null
  }
  
  // 清理旧的数据
  if (items) {
    items.clear()
    items = null
  }
  if (groups) {
    groups.clear()
    groups = null
  }
  
  // 创建 groups 和 items
  groups = createGroups()
  items = createItems()
  
  // 计算时间范围
  const start = parse(props.startDate, 'yyyy-MM-dd', new Date())
  const end = parse(props.endDate, 'yyyy-MM-dd', new Date())
  
  // 配置选项
  const options = {
    start: start,
    end: end,
    editable: false,
    selectable: false, // 禁用点击选择
    zoomable: true,
    moveable: true,
    orientation: 'top',
    stack: false,
    showCurrentTime: false,
    // 设置中文 locale
    locale: 'zh-cn',
    // 自定义 locales（如果内置不支持中文，使用自定义）
    locales: {
      'zh-cn': {
        current: '当前',
        time: '时间',
        deleteSelected: '删除所选',
        zoomIn: '放大',
        zoomOut: '缩小',
        moveLeft: '左移',
        moveRight: '右移',
        move: '移动',
        week: '周',
        day: '日',
        month: '月',
        year: '年'
      }
    },
    // 自定义 moment 函数，确保使用中文
    moment: momentFn,
    // 使用 moment.js 格式字符串（vis-timeline 内部使用 moment.js）
    // 注意：vis-timeline 使用传入的 moment 函数进行格式化，应该会自动使用中文 locale
    format: {
      minorLabels: {
        millisecond: 'SSS',
        second: 's',
        minute: 'HH:mm',
        hour: 'HH:mm',
        weekday: 'ddd D日',
        day: 'D日',
        week: 'w周',
        month: 'M月',  // 使用数字月份格式，避免英文月份
        year: 'YYYY年'
      },
      majorLabels: {
        millisecond: 'HH:mm:ss',
        second: 'D日 M月 HH:mm',  // 使用数字月份格式
        minute: 'ddd D日 M月 HH:mm',
        hour: 'ddd D日 M月',
        weekday: 'YYYY年 M月',  // 使用数字月份格式
        day: 'YYYY年 M月',
        week: 'YYYY年 M月',
        month: 'YYYY年',
        year: 'YYYY年'
      }
    },
    tooltip: {
      followMouse: true,
      overflowMethod: 'cap' as const
    },
    groupOrder: 'id',
    groupHeightMode: 'fixed' as const,
    groupTemplate: (group: TimelineGroup | null) => {
      if (!group) return ''
      return group.content || ''
    },
    template: (item: TimelineItem | null) => {
      if (!item) return ''
      return item.content || ''
    }
  }
  
  // 确保 moment 使用中文 locale（在创建 timeline 之前）
  moment.locale('zh-cn')
  
  // 创建时间轴
  timeline = new Timeline(timelineContainer.value, items, groups, options)
  
  // 创建后再次确保 locale 设置（某些情况下可能需要）
  if (timeline) {
    try {
      // 尝试通过 setOptions 更新 locale
      timeline.setOptions({ locale: 'zh-cn', moment: momentFn } as any)
    } catch (e) {
      // 如果 setOptions 不支持这些选项，忽略错误
    }
    
    // 替换时间轴标签中的英文月份为中文
    nextTick(() => {
      replaceEnglishMonths()
      // 确保节点可见 - 强制重绘
      if (timeline) {
        timeline.redraw()
      }
    })
    
    // 监听时间轴重绘事件，确保每次重绘后都替换月份
    timeline.on('changed', () => {
      nextTick(() => {
        replaceEnglishMonths()
      })
    })
  }
  
  // 不再需要手动处理悬停事件，vis-timeline 会自动显示 title 作为 tooltip
}

// 替换时间轴标签中的英文月份为中文
const replaceEnglishMonths = () => {
  if (!timelineContainer.value) return
  
  // 英文月份到中文的映射
  const monthMap: { [key: string]: string } = {
    'Jan': '1月', 'Feb': '2月', 'Mar': '3月', 'Apr': '4月',
    'May': '5月', 'Jun': '6月', 'Jul': '7月', 'Aug': '8月',
    'Sep': '9月', 'Oct': '10月', 'Nov': '11月', 'Dec': '12月',
    'January': '一月', 'February': '二月', 'March': '三月', 'April': '四月',
    'June': '六月', 'July': '七月', 'August': '八月',
    'September': '九月', 'October': '十月', 'November': '十一月', 'December': '十二月'
  }
  
  // 查找所有时间轴标签
  const labels = timelineContainer.value.querySelectorAll('.vis-text, .vis-time-axis .vis-text')
  
  labels.forEach((label) => {
    let text = label.textContent || ''
    // 替换英文月份
    Object.keys(monthMap).forEach((engMonth) => {
      const regex = new RegExp(engMonth, 'gi')
      if (regex.test(text)) {
        text = text.replace(regex, monthMap[engMonth])
        label.textContent = text
      }
    })
  })
}

// 重置视图
const handleReset = () => {
  if (timeline) {
    const start = parse(props.startDate, 'yyyy-MM-dd', new Date())
    const end = parse(props.endDate, 'yyyy-MM-dd', new Date())
    timeline.setWindow(start, end)
  }
}

// 监听数据变化，更新时间轴
watch(
  () => [props.stocks, props.trades, props.showStocks, props.showTrades],
  () => {
    if (!timeline || !items || !groups) {
      // 如果 timeline 不存在，重新初始化
      if (timelineContainer.value) {
        nextTick(() => {
          initTimeline()
        })
      }
      return
    }
    
    // 更新 groups
    groups.clear()
    const newGroups = createGroups()
    groups.add(newGroups.get())
    
    // 更新 items
    items.clear()
    const newItems = createItems()
    items.add(newItems.get())
  },
  { deep: true }
)

// 监听时间范围变化
watch(
  () => [props.startDate, props.endDate],
  () => {
    if (timeline) {
      const start = parse(props.startDate, 'yyyy-MM-dd', new Date())
      const end = parse(props.endDate, 'yyyy-MM-dd', new Date())
      timeline.setWindow(start, end)
    }
  }
)

onMounted(() => {
  nextTick(() => {
    if (timelineContainer.value) {
      initTimeline()
    }
  })
})

onUnmounted(() => {
  // 销毁 timeline
  if (timeline) {
    try {
      timeline.destroy()
    } catch (e) {
      // 忽略销毁时的错误
    }
    timeline = null
  }
  
  // 清理数据
  if (items) {
    try {
      items.clear()
    } catch (e) {
      // 忽略清理时的错误
    }
    items = null
  }
  if (groups) {
    try {
      groups.clear()
    } catch (e) {
      // 忽略清理时的错误
    }
    groups = null
  }
})
</script>

<style scoped>
.trade-timeline-container {
  width: 100%;
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  margin-bottom: 24px;
  position: relative;
}

.timeline-controls {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 2px solid #e0e0e0;
}

.reset-btn {
  padding: 8px 16px;
  background: #667eea;
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.3s;
}

.reset-btn:hover {
  background: #5568d3;
}

.zoom-info {
  font-size: 14px;
  color: #666;
  font-weight: 500;
}

.timeline-wrapper {
  width: 100%;
  min-height: 400px;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  overflow: hidden;
}

/* vis-timeline 样式覆盖 */
:deep(.vis-timeline) {
  border: none;
  font-family: inherit;
}

:deep(.vis-item) {
  border-radius: 50%;
  border: 2px solid white;
  font-weight: 600;
  cursor: pointer;
}

:deep(.vis-item.stock-event) {
  background-color: #2196f3;
  border-color: white;
}

:deep(.vis-item.buy-event) {
  background-color: #4caf50;
  border-color: white;
}

:deep(.vis-item.sell-event) {
  background-color: #ff5722;
  border-color: white;
}

:deep(.vis-item.vis-selected) {
  border-color: #667eea;
  border-width: 3px;
}

:deep(.vis-group) {
  border-bottom: 1px dashed #ccc;
}

:deep(.vis-label) {
  padding: 8px;
  font-weight: 600;
  color: #333;
}

.event-point {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  font-size: 11px;
  color: white;
}

.stock-point {
  background-color: #2196f3;
}

.buy-point {
  background-color: #4caf50;
}

.sell-point {
  background-color: #ff5722;
}

.group-label {
  font-size: 14px;
  font-weight: 600;
  color: #333;
  padding: 4px 0;
}

.trade-tooltip {
  position: absolute;
  background: white;
  border: 2px solid #667eea;
  border-radius: 8px;
  padding: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  z-index: 1000;
  pointer-events: none;
  min-width: 200px;
}

.tooltip-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  padding-bottom: 8px;
  border-bottom: 1px solid #e0e0e0;
}

.tooltip-code {
  font-size: 16px;
  font-weight: 700;
  color: #667eea;
}

.tooltip-name {
  font-size: 14px;
  color: #333;
}

.tooltip-details {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 13px;
  color: #666;
}

.tooltip-details div {
  line-height: 1.6;
}
</style>
