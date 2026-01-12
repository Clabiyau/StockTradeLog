import { useState, useMemo } from 'react'
import { format, parse, subDays, isWithinInterval } from 'date-fns'
import { zhCN } from 'date-fns/locale'
import { StockRecord, TradeRecord } from '../utils/storage'
import StockForm from './StockForm'
import './AnalysisView.css'

interface AnalysisViewProps {
  stockRecords: StockRecord[]
  tradeRecords: TradeRecord[]
  onUpdateStock?: (id: number, record: Omit<StockRecord, 'id'>) => void
  onDeleteStock?: (id: number) => void
}

type AnalysisTab = 'stocks' | 'trades'

function AnalysisView({ stockRecords, tradeRecords, onUpdateStock, onDeleteStock }: AnalysisViewProps) {
  const [activeTab, setActiveTab] = useState<AnalysisTab>('stocks')
  const [editingStockId, setEditingStockId] = useState<number | null>(null)
  const [startDate, setStartDate] = useState<string>(
    format(subDays(new Date(), 7), 'yyyy-MM-dd')
  )
  const [endDate, setEndDate] = useState<string>(
    format(new Date(), 'yyyy-MM-dd')
  )

  const filteredData = useMemo(() => {
    const start = parse(startDate, 'yyyy-MM-dd', new Date())
    const end = parse(endDate, 'yyyy-MM-dd', new Date())

    const filteredStocks = stockRecords.filter((record) => {
      const recordDate = parse(record.date, 'yyyy-MM-dd', new Date())
      return isWithinInterval(recordDate, { start, end })
    })

    const filteredTrades = tradeRecords.filter((record) => {
      const recordDate = parse(record.date, 'yyyy-MM-dd', new Date())
      return isWithinInterval(recordDate, { start, end })
    })

    // 选股：按日期分组（用于时间轴）
    const stocksByDate: Record<string, StockRecord[]> = {}
    filteredStocks.forEach((stock) => {
      if (!stocksByDate[stock.date]) {
        stocksByDate[stock.date] = []
      }
      stocksByDate[stock.date].push(stock)
    })
    const sortedStockDates = Object.keys(stocksByDate).sort((a, b) => {
      return parse(a, 'yyyy-MM-dd', new Date()).getTime() - parse(b, 'yyyy-MM-dd', new Date()).getTime()
    })

    // 交易：按股票代码聚类
    const tradesByCode: Record<string, TradeRecord[]> = {}
    filteredTrades.forEach((trade) => {
      if (!tradesByCode[trade.code]) {
        tradesByCode[trade.code] = []
      }
      tradesByCode[trade.code].push(trade)
    })
    // 按股票代码排序
    const sortedCodes = Object.keys(tradesByCode).sort()

    return { 
      filteredStocks, 
      filteredTrades,
      stocksByDate,
      sortedStockDates,
      tradesByCode,
      sortedCodes
    }
  }, [startDate, endDate, stockRecords, tradeRecords])

  const tradeStats = useMemo(() => {
    const buyTrades = filteredData.filteredTrades.filter((t) => t.type === 'buy')
    const sellTrades = filteredData.filteredTrades.filter((t) => t.type === 'sell')
    const totalBuyAmount = buyTrades.reduce((sum, trade) => sum + trade.amount, 0)
    const totalSellAmount = Math.abs(sellTrades.reduce((sum, trade) => sum + trade.amount, 0))
    const netAmount = filteredData.filteredTrades.reduce((sum, trade) => sum + trade.amount, 0)
    
    return {
      buyCount: buyTrades.length,
      sellCount: sellTrades.length,
      totalBuyAmount,
      totalSellAmount,
      netAmount,
    }
  }, [filteredData.filteredTrades])

  // 计算交易统计（按股票聚类）
  const tradeStatsByCode = useMemo(() => {
    const stats: Record<string, {
      code: string
      name: string
      buyCount: number
      sellCount: number
      totalBuyAmount: number
      totalSellAmount: number
      netAmount: number
      trades: TradeRecord[]
    }> = {}

    filteredData.filteredTrades.forEach((trade) => {
      if (!stats[trade.code]) {
        stats[trade.code] = {
          code: trade.code,
          name: trade.name,
          buyCount: 0,
          sellCount: 0,
          totalBuyAmount: 0,
          totalSellAmount: 0,
          netAmount: 0,
          trades: []
        }
      }
      stats[trade.code].trades.push(trade)
      if (trade.type === 'buy') {
        stats[trade.code].buyCount++
        stats[trade.code].totalBuyAmount += trade.amount
      } else {
        stats[trade.code].sellCount++
        stats[trade.code].totalSellAmount += Math.abs(trade.amount)
      }
      stats[trade.code].netAmount += trade.amount
    })

    return stats
  }, [filteredData.filteredTrades])

  return (
    <div className="analysis-view">
      <div className="analysis-header">
        <div className="date-range-selector">
          <div className="date-input-group">
            <label htmlFor="start-date">开始日期：</label>
            <input
              id="start-date"
              type="date"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
              className="date-input"
            />
          </div>
          <div className="date-input-group">
            <label htmlFor="end-date">结束日期：</label>
            <input
              id="end-date"
              type="date"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
              className="date-input"
            />
          </div>
        </div>

        <div className="analysis-tabs">
          <button
            className={`tab-btn ${activeTab === 'stocks' ? 'active' : ''}`}
            onClick={() => setActiveTab('stocks')}
          >
            📝 选股分析 ({filteredData.filteredStocks.length})
          </button>
          <button
            className={`tab-btn ${activeTab === 'trades' ? 'active' : ''}`}
            onClick={() => setActiveTab('trades')}
          >
            💰 交易分析 ({filteredData.filteredTrades.length})
          </button>
        </div>

        <div className="summary-stats">
          {activeTab === 'stocks' ? (
            <>
              <div className="stat-card">
                <div className="stat-label">选股记录</div>
                <div className="stat-value">{filteredData.filteredStocks.length}</div>
              </div>
              <div className="stat-card">
                <div className="stat-label">涉及股票</div>
                <div className="stat-value">
                  {new Set(filteredData.filteredStocks.map(s => s.code)).size}
                </div>
              </div>
            </>
          ) : (
            <>
              <div className="stat-card">
                <div className="stat-label">买入记录</div>
                <div className="stat-value buy-value">{tradeStats.buyCount}</div>
              </div>
              <div className="stat-card">
                <div className="stat-label">卖出记录</div>
                <div className="stat-value sell-value">{tradeStats.sellCount}</div>
              </div>
              <div className="stat-card">
                <div className="stat-label">买入总额</div>
                <div className="stat-value buy-value">¥{tradeStats.totalBuyAmount.toFixed(2)}</div>
              </div>
              <div className="stat-card">
                <div className="stat-label">卖出总额</div>
                <div className="stat-value sell-value">¥{tradeStats.totalSellAmount.toFixed(2)}</div>
              </div>
              <div className="stat-card">
                <div className="stat-label">净交易额</div>
                <div className={`stat-value ${tradeStats.netAmount >= 0 ? 'buy-value' : 'sell-value'}`}>
                  {tradeStats.netAmount >= 0 ? '' : '-'}¥{Math.abs(tradeStats.netAmount).toFixed(2)}
                </div>
              </div>
            </>
          )}
        </div>
      </div>

      <div className="analysis-content">
        {activeTab === 'stocks' ? (
          // 选股分析界面
          filteredData.sortedStockDates.length === 0 ? (
            <div className="empty-state">
              <p>📊 所选时间段内没有选股记录</p>
            </div>
          ) : (
            <>
              {/* 时间轴 */}
              <div className="timeline-container">
                <div className="timeline">
                  {filteredData.sortedStockDates.map((date, index) => {
                    const stocks = filteredData.stocksByDate[date]
                    return (
                      <div key={date} className="timeline-item">
                        <div className="timeline-marker">
                          <div className="timeline-dot"></div>
                          {index < filteredData.sortedStockDates.length - 1 && (
                            <div className="timeline-line"></div>
                          )}
                        </div>
                        <div className="timeline-content">
                          <div className="timeline-date">
                            {format(parse(date, 'yyyy-MM-dd', new Date()), 'yyyy年MM月dd日', { locale: zhCN })}
                          </div>
                          <div className="timeline-stocks">
                            {stocks.map((stock) => (
                              <div key={stock.id} className="timeline-stock-badge">
                                {stock.code} - {stock.name}
                              </div>
                            ))}
                          </div>
                        </div>
                      </div>
                    )
                  })}
                </div>
              </div>

              {/* 详细信息 */}
              <div className="stocks-detail-section">
                <h3 className="section-title-main">📝 选股详情</h3>
                {filteredData.sortedStockDates.map((date) => {
                  const stocks = filteredData.stocksByDate[date]
                  return (
                    <div key={date} className="date-group">
                      <h3 className="date-title">
                        {format(parse(date, 'yyyy-MM-dd', new Date()), 'yyyy年MM月dd日 EEEE', { locale: zhCN })}
                      </h3>
                      <div className="records-list">
                        {stocks.map((stock) => (
                          <div key={stock.id} className="record-item stock-item">
                            {editingStockId === stock.id && onUpdateStock ? (
                              <div className="edit-form-container">
                                <h4>编辑选股记录</h4>
                                <StockForm
                                  initialData={stock}
                                  isEdit={true}
                                  onSubmit={(data) => {
                                    onUpdateStock(stock.id, data)
                                    setEditingStockId(null)
                                  }}
                                  onCancel={() => setEditingStockId(null)}
                                />
                              </div>
                            ) : (
                              <>
                                <div className="item-header">
                                  <span className="item-code">{stock.code}</span>
                                  <span className="item-name">{stock.name}</span>
                                  {(onUpdateStock || onDeleteStock) && (
                                    <div className="item-actions">
                                      {onUpdateStock && (
                                        <button
                                          className="edit-btn-small"
                                          onClick={() => setEditingStockId(stock.id)}
                                        >
                                          修改
                                        </button>
                                      )}
                                      {onDeleteStock && (
                                        <button
                                          className="delete-btn-small"
                                          onClick={() => {
                                            if (confirm('确定要删除这条记录吗？')) {
                                              onDeleteStock(stock.id)
                                            }
                                          }}
                                        >
                                          删除
                                        </button>
                                      )}
                                    </div>
                                  )}
                                </div>
                                {stock.comment && (
                                  <div className="item-comment">{stock.comment}</div>
                                )}
                                {stock.images.length > 0 && (
                                  <div className="item-images">
                                    {stock.images.map((img, idx) => {
                                      const imageUrl = img.startsWith('http') || img.startsWith('blob:') || img.startsWith('data:')
                                        ? img
                                        : `http://localhost:5000/api/stocks/images/${img}`
                                      return (
                                        <img key={idx} src={imageUrl} alt={`图片 ${idx + 1}`} />
                                      )
                                    })}
                                  </div>
                                )}
                              </>
                            )}
                          </div>
                        ))}
                      </div>
                    </div>
                  )
                })}
              </div>
            </>
          )
        ) : (
          // 交易分析界面 - 按股票聚类
          filteredData.sortedCodes.length === 0 ? (
            <div className="empty-state">
              <p>💰 所选时间段内没有交易记录</p>
            </div>
          ) : (
            <div className="trades-by-stock">
              {filteredData.sortedCodes.map((code) => {
                const stats = tradeStatsByCode[code]
                const trades = filteredData.tradesByCode[code]
                return (
                  <div key={code} className="stock-trade-group">
                    <div className="stock-trade-header">
                      <div className="stock-trade-info">
                        <span className="stock-code-large">{code}</span>
                        <span className="stock-name-large">{stats.name}</span>
                      </div>
                      <div className="stock-trade-stats">
                        <div className="mini-stat">
                          <span className="mini-stat-label">买入:</span>
                          <span className="mini-stat-value buy-value">{stats.buyCount}次</span>
                        </div>
                        <div className="mini-stat">
                          <span className="mini-stat-label">卖出:</span>
                          <span className="mini-stat-value sell-value">{stats.sellCount}次</span>
                        </div>
                        <div className="mini-stat">
                          <span className="mini-stat-label">净额:</span>
                          <span className={`mini-stat-value ${stats.netAmount >= 0 ? 'buy-value' : 'sell-value'}`}>
                            {stats.netAmount >= 0 ? '' : '-'}¥{Math.abs(stats.netAmount).toFixed(2)}
                          </span>
                        </div>
                      </div>
                    </div>
                    <div className="trades-list">
                      {trades.sort((a, b) => {
                        // 按日期排序，最新的在前
                        return parse(b.date, 'yyyy-MM-dd', new Date()).getTime() - parse(a.date, 'yyyy-MM-dd', new Date()).getTime()
                      }).map((trade) => (
                        <div key={trade.id} className={`record-item trade-item ${trade.type === 'sell' ? 'sell-item' : 'buy-item'}`}>
                          <div className="item-header">
                            <span className="trade-type-badge">
                              {trade.type === 'buy' ? '📈 买入' : '📉 卖出'}
                            </span>
                            <span className="trade-date">
                              {format(parse(trade.date, 'yyyy-MM-dd', new Date()), 'yyyy-MM-dd', { locale: zhCN })}
                            </span>
                          </div>
                          <div className="trade-details">
                            <span>价格: ¥{trade.price.toFixed(2)}</span>
                            <span>交易数量: {trade.trade_quantity}股</span>
                            <span>持有数量: {trade.quantity}股</span>
                            <span className={`trade-amount ${trade.type === 'sell' ? 'sell-amount' : ''}`}>
                              金额: {trade.amount >= 0 ? '' : '-'}¥{Math.abs(trade.amount).toFixed(2)}
                            </span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )
              })}
            </div>
          )
        )}
      </div>
    </div>
  )
}

export default AnalysisView
