import { useState, useEffect } from 'react'
import { format } from 'date-fns'
import { zhCN } from 'date-fns/locale'
import StockForm from './components/StockForm'
import StockList from './components/StockList'
import TradeForm from './components/TradeForm'
import TradeList from './components/TradeList'
import AnalysisView from './components/AnalysisView'
import { StockRecord, TradeRecord, loadRecords, saveRecords, deleteRecord, loadTrades, saveTrades, deleteTrade } from './utils/storage'
import * as api from './utils/api'
import './App.css'

type TabType = 'input' | 'analysis'

function App() {
  const [activeTab, setActiveTab] = useState<TabType>('input')
  const [records, setRecords] = useState<StockRecord[]>([])
  const [trades, setTrades] = useState<TradeRecord[]>([])
  const [selectedDate, setSelectedDate] = useState<string>(
    format(new Date(), 'yyyy-MM-dd')
  )
  const [loading, setLoading] = useState(false)

  // 加载数据
  const fetchData = async () => {
    setLoading(true)
    try {
      const [loadedRecords, loadedTrades] = await Promise.all([
        loadRecords(),
        loadTrades(),
      ])
      setRecords(loadedRecords)
      setTrades(loadedTrades)
    } catch (error) {
      console.error('加载数据失败:', error)
      alert('加载数据失败，请检查后端服务是否运行')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchData()
  }, [])

  // 当日期改变时重新加载当天数据（仅在录入界面）
  // 注意：这里只更新当天的数据，不影响其他日期的数据
  useEffect(() => {
    if (activeTab === 'input') {
      const loadDateData = async () => {
        try {
          const [dateRecords, dateTrades] = await Promise.all([
            loadRecords({ date: selectedDate }),
            loadTrades({ date: selectedDate }),
          ])
          // 更新当天的记录，保留其他日期的数据
          setRecords((prev) => {
            // 如果 prev 为空，说明还没有加载过数据，先加载所有数据
            if (prev.length === 0) {
              // 先加载所有数据，然后再更新
              fetchData()
              return dateRecords
            }
            const otherRecords = prev.filter((r) => r.date !== selectedDate)
            return [...otherRecords, ...dateRecords]
          })
          setTrades((prev) => {
            if (prev.length === 0) {
              return dateTrades
            }
            const otherTrades = prev.filter((t) => t.date !== selectedDate)
            return [...otherTrades, ...dateTrades]
          })
        } catch (error) {
          console.error('加载日期数据失败:', error)
        }
      }
      // 延迟执行，确保 fetchData 先完成
      const timer = setTimeout(() => {
        loadDateData()
      }, 200)
      return () => clearTimeout(timer)
    }
  }, [selectedDate, activeTab])
  
  // 切换到分析界面时，重新加载所有数据
  useEffect(() => {
    if (activeTab === 'analysis') {
      fetchData()
    }
  }, [activeTab])

  const handleAddRecord = async (record: any) => {
    try {
      console.log('[DEBUG] 准备添加记录:', record, '日期:', selectedDate)
      const imageFiles = record.imageFiles || []
      const newRecord = await api.createStock({
        ...record,
        date: record.date || selectedDate,
        images: [], // 图片路径由后端返回
      }, imageFiles)
      if (newRecord) {
        console.log('[SUCCESS] 添加成功:', newRecord)
        setRecords((prev) => [newRecord, ...prev])
      } else {
        console.error('[ERROR] createStock返回null')
        alert('添加选股记录失败：服务器返回空结果')
      }
    } catch (error: any) {
      console.error('[ERROR] 添加选股记录失败:', error)
      const errorMessage = error?.response?.data?.error || error?.message || '未知错误'
      alert(`添加选股记录失败: ${errorMessage}\n\n请检查：\n1. 后端服务是否运行\n2. 浏览器控制台查看详细错误`)
    }
  }

  const handleUpdateRecord = async (id: number, record: any) => {
    try {
      console.log('[DEBUG] 准备更新记录:', id, record)
      const imageFiles = record.imageFiles || []
      const updatedRecord = await api.updateStock(id, {
        ...record,
        images: record.images || [], // 现有图片路径
      }, imageFiles)
      if (updatedRecord) {
        console.log('[SUCCESS] 更新成功:', updatedRecord)
        setRecords((prev) => prev.map((r) => (r.id === id ? updatedRecord : r)))
        // 如果日期改变了，需要重新加载数据以确保同步
        const oldRecord = records.find(r => r.id === id)
        if (oldRecord && oldRecord.date !== record.date) {
          // 重新加载数据以确保数据同步
          await fetchData()
        }
      } else {
        alert('更新选股记录失败')
      }
    } catch (error: any) {
      console.error('[ERROR] 更新选股记录失败:', error)
      const errorMessage = error?.response?.data?.error || error?.message || '未知错误'
      alert(`更新选股记录失败: ${errorMessage}`)
    }
  }

  const handleDeleteRecord = async (id: number) => {
    if (!confirm('确定要删除这条记录吗？')) return
    
    try {
      const success = await deleteRecord(id)
      if (success) {
        setRecords((prev) => prev.filter((r) => r.id !== id))
        // 删除关联的交易记录（前端也需要更新）
        setTrades((prev) => prev.filter((t) => {
          // 由于数据库中没有stock_id，需要通过code匹配
          const record = records.find((r) => r.id === id)
          return !record || t.code !== record.code
        }))
      } else {
        alert('删除失败')
      }
    } catch (error) {
      console.error('删除选股记录失败:', error)
      alert('删除失败')
    }
  }

  const handleAddTrade = async (trade: Omit<TradeRecord, 'id'>) => {
    try {
      const newTrade = await saveTrades(trade)
      if (newTrade) {
        setTrades((prev) => [newTrade, ...prev])
      } else {
        alert('添加交易记录失败')
      }
    } catch (error) {
      console.error('添加交易记录失败:', error)
      alert('添加交易记录失败')
    }
  }

  const handleUpdateTrade = async (id: number, record: Omit<TradeRecord, 'id'>) => {
    try {
      console.log('[DEBUG] 准备更新交易记录:', id, record)
      const updatedRecord = await api.updateTrade(id, record)
      if (updatedRecord) {
        console.log('[SUCCESS] 更新成功:', updatedRecord)
        setTrades((prev) => prev.map((t) => (t.id === id ? updatedRecord : t)))
        // 如果日期改变了，需要重新加载数据以确保同步
        const oldRecord = trades.find(t => t.id === id)
        if (oldRecord && oldRecord.date !== record.date) {
          // 重新加载数据以确保数据同步
          await fetchData()
        }
      } else {
        alert('更新交易记录失败')
      }
    } catch (error: any) {
      console.error('[ERROR] 更新交易记录失败:', error)
      const errorMessage = error?.response?.data?.error || error?.message || '未知错误'
      alert(`更新交易记录失败: ${errorMessage}`)
    }
  }

  const handleDeleteTrade = async (id: number) => {
    if (!confirm('确定要删除这条记录吗？')) return
    
    try {
      const success = await deleteTrade(id)
      if (success) {
        setTrades((prev) => prev.filter((t) => t.id !== id))
      } else {
        alert('删除失败')
      }
    } catch (error) {
      console.error('删除交易记录失败:', error)
      alert('删除失败')
    }
  }

  const todayRecords = records.filter((r) => r.date === selectedDate)
  const todayTrades = trades.filter((t) => t.date === selectedDate)

  return (
    <div className="app">
      <header className="app-header">
        <h1>📈 股票交易日志</h1>
        <div className="header-actions">
          <div className="header-left">
            {activeTab === 'input' && (
              <div className="date-selector">
                <label htmlFor="date-input">选择日期：</label>
                <input
                  id="date-input"
                  type="date"
                  value={selectedDate}
                  onChange={(e) => setSelectedDate(e.target.value)}
                  className="date-input"
                />
              </div>
            )}
          </div>
          <nav className="tab-nav">
            <button
              className={`tab-btn ${activeTab === 'input' ? 'active' : ''}`}
              onClick={() => setActiveTab('input')}
            >
              📝 录入
            </button>
            <button
              className={`tab-btn ${activeTab === 'analysis' ? 'active' : ''}`}
              onClick={() => setActiveTab('analysis')}
            >
              📊 分析
            </button>
          </nav>
        </div>
      </header>

      <main className="app-main">
        {activeTab === 'input' ? (
          <div className="input-view">
            <div className="input-content-wrapper">
              <section className="form-section">
                <h2>添加选股记录</h2>
                <StockForm onSubmit={handleAddRecord} />
              </section>

              <section className="form-section">
                <h2>添加交易记录</h2>
                <TradeForm
                  onSubmit={handleAddTrade}
                  stockRecords={records}
                  tradeRecords={trades}
                  selectedDate={selectedDate}
                />
              </section>
            </div>

            <div className="list-content-wrapper">
              <section className="list-section">
                <h2>
                  {format(new Date(selectedDate), 'yyyy年MM月dd日', { locale: zhCN })} 的选股记录
                  <span className="record-count">({todayRecords.length}条)</span>
                </h2>
                <StockList
                  records={todayRecords}
                  onDelete={handleDeleteRecord}
                  onUpdate={handleUpdateRecord}
                />
              </section>

              <section className="list-section">
                <h2>
                  {format(new Date(selectedDate), 'yyyy年MM月dd日', { locale: zhCN })} 的交易记录
                  <span className="record-count">({todayTrades.length}条)</span>
                </h2>
                <TradeList
                  records={todayTrades}
                  stockRecords={records}
                  tradeRecords={trades}
                  selectedDate={selectedDate}
                  onDelete={handleDeleteTrade}
                  onUpdate={handleUpdateTrade}
                />
              </section>
            </div>
          </div>
        ) : (
          <section className="analysis-section">
            <AnalysisView
              stockRecords={records}
              tradeRecords={trades}
              onUpdateStock={handleUpdateRecord}
              onDeleteStock={handleDeleteRecord}
            />
          </section>
        )}
      </main>
    </div>
  )
}

export default App
