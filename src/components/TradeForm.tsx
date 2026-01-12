import { useState, useEffect } from 'react'
import { TradeRecord, StockRecord } from '../utils/storage'
import './TradeForm.css'

interface TradeFormProps {
  onSubmit: (record: Omit<TradeRecord, 'id'>) => void
  stockRecords: StockRecord[]
  tradeRecords: TradeRecord[]
  selectedDate: string
  initialData?: TradeRecord | null
  isEdit?: boolean
  onCancel?: () => void
}

function TradeForm({ onSubmit, stockRecords, tradeRecords, selectedDate, initialData, isEdit = false, onCancel }: TradeFormProps) {
  const [selectedStockId, setSelectedStockId] = useState<string>('')
  const [tradeType, setTradeType] = useState<'buy' | 'sell'>('buy')
  const [price, setPrice] = useState<string>('')
  const [quantity, setQuantity] = useState<string>('')
  const [holdingQuantity, setHoldingQuantity] = useState<string>('')
  const [uploading, setUploading] = useState(false)

  // 计算当前持有的股票（在当前日期之前，持有数量大于0的股票）
  const heldStocks = (() => {
    // 获取当前日期之前的所有交易记录
    const beforeDateTrades = tradeRecords.filter((t) => t.date < selectedDate)
    
    // 按股票代码分组，找到每个股票的最新交易记录
    const latestTrades: Record<string, TradeRecord> = {}
    
    beforeDateTrades.forEach((trade) => {
      if (!latestTrades[trade.code]) {
        latestTrades[trade.code] = trade
      } else {
        // 如果当前交易记录的日期更新，则更新
        const currentDate = new Date(trade.date).getTime()
        const latestDate = new Date(latestTrades[trade.code].date).getTime()
        if (currentDate > latestDate) {
          latestTrades[trade.code] = trade
        }
      }
    })
    
    // 过滤出持有数量大于0的股票
    return Object.values(latestTrades)
      .filter((trade) => trade.quantity > 0)
      .map((trade) => ({
        code: trade.code,
        name: trade.name,
        quantity: trade.quantity
      }))
  })()

  // 当天的选股记录
  const todayStocks = stockRecords.filter((r) => r.date === selectedDate)
  
  // 合并当天的选股记录和当前持有的股票
  // 对于持有的股票，需要在 stockRecords 中找到对应的记录，如果没有则创建一个虚拟记录
  const availableStocks = (() => {
    const stockMap = new Map<number, StockRecord>()
    
    // 添加当天的选股记录
    todayStocks.forEach((stock) => {
      stockMap.set(stock.id, stock)
    })
    
    // 添加当前持有的股票（如果不在当天选股记录中）
    heldStocks.forEach((heldStock) => {
      // 检查是否已经在 stockMap 中（通过 code 匹配）
      const existingStock = Array.from(stockMap.values()).find((s) => s.code === heldStock.code)
      if (!existingStock) {
        // 在 stockRecords 中查找该股票的最新记录
        const stockRecord = stockRecords
          .filter((s) => s.code === heldStock.code)
          .sort((a, b) => new Date(b.date).getTime() - new Date(a.date).getTime())[0]
        
        if (stockRecord) {
          stockMap.set(stockRecord.id, stockRecord)
        } else {
          // 如果没有找到选股记录，创建一个虚拟记录（使用负数ID避免冲突）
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
  })()
  
  // 将 selectedStockId 转换为数字进行比较（因为 stock.id 是 number 类型）
  const selectedStock = availableStocks.find((r) => r.id === Number(selectedStockId))

  // 当初始数据变化时，更新表单
  useEffect(() => {
    if (initialData) {
      // 找到对应的股票ID（使用 stockRecords 而不是 todayStocks，避免依赖问题）
      const stock = stockRecords.find((s) => s.code === initialData.code && s.date === selectedDate)
      if (stock) {
        setSelectedStockId(String(stock.id))
      }
      setTradeType(initialData.type)
      setPrice(initialData.price.toString())
      setQuantity(initialData.trade_quantity.toString())
      setHoldingQuantity(initialData.quantity.toString())
    } else if (initialData === null) {
      // 只有在明确传入 null 时才重置（编辑模式取消时）
      setSelectedStockId('')
      setTradeType('buy')
      setPrice('')
      setQuantity('')
      setHoldingQuantity('')
    }
  }, [initialData, stockRecords, selectedDate])

  // 当日期改变时，清空选中的股票（仅在非编辑模式下）
  useEffect(() => {
    if (!isEdit) {
      setSelectedStockId('')
    }
  }, [selectedDate, isEdit])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!selectedStockId) {
      alert('请选择股票')
      return
    }
    
    // 确保能找到选中的股票
    const stockIdNum = Number(selectedStockId)
    const foundStock = availableStocks.find((r) => r.id === stockIdNum)
    if (!foundStock) {
      alert('请选择有效的股票')
      return
    }
    
    if (!price || !quantity) {
      alert(`请输入${tradeType === 'buy' ? '买入' : '卖出'}价格和数量`)
      return
    }

    const priceNum = parseFloat(price)
    const tradeQuantityNum = parseFloat(quantity) // 当次交易数量
    // 买入金额为正，卖出金额为负
    const amount = tradeType === 'buy' 
      ? priceNum * tradeQuantityNum 
      : -(priceNum * tradeQuantityNum)

    if (isNaN(priceNum) || isNaN(tradeQuantityNum) || priceNum <= 0 || tradeQuantityNum <= 0) {
      alert('请输入有效的价格和数量')
      return
    }

    // 持有数量：如果用户输入了，使用用户输入的值；否则使用交易数量
    let currentQuantity = tradeQuantityNum
    if (holdingQuantity) {
      const holdingNum = parseFloat(holdingQuantity)
      if (!isNaN(holdingNum) && holdingNum >= 0) {
        currentQuantity = holdingNum
      }
    }

    setUploading(true)
    try {
      onSubmit({
        date: selectedDate,
        code: foundStock.code,
        name: foundStock.name,
        type: tradeType,
        price: priceNum,
        trade_quantity: tradeQuantityNum,
        quantity: currentQuantity,
        amount,
      })

      // 重置表单（仅在非编辑模式下）
      if (!isEdit) {
        setSelectedStockId('')
        setTradeType('buy')
        setPrice('')
        setQuantity('')
        setHoldingQuantity('')
      }
    } catch (error) {
      console.error('提交失败:', error)
      alert('提交失败，请重试')
    } finally {
      setUploading(false)
    }
  }

  // 实时计算交易金额
  const calculateAmount = () => {
    if (price && quantity) {
      const priceNum = parseFloat(price)
      const quantityNum = parseFloat(quantity)
      if (!isNaN(priceNum) && !isNaN(quantityNum) && priceNum > 0 && quantityNum > 0) {
        return (priceNum * quantityNum).toFixed(2)
      }
    }
    return '0.00'
  }

  const amount = calculateAmount()

  return (
    <form className="trade-form" onSubmit={handleSubmit}>
      <div className="form-group">
        <label htmlFor="stock-select">选择股票 *</label>
        <select
          id="stock-select"
          value={selectedStockId}
          onChange={(e) => setSelectedStockId(e.target.value)}
          required
        >
          <option value="">-- 请选择股票 --</option>
          {availableStocks.map((stock) => {
            const isTodayStock = todayStocks.some((s) => s.id === stock.id)
            const heldStock = heldStocks.find((h) => h.code === stock.code)
            const label = isTodayStock 
              ? `${stock.code} - ${stock.name} (当天选股)`
              : heldStock
              ? `${stock.code} - ${stock.name} (持有 ${heldStock.quantity}股)`
              : `${stock.code} - ${stock.name}`
            return (
              <option key={stock.id} value={String(stock.id)}>
                {label}
              </option>
            )
          })}
        </select>
        {availableStocks.length === 0 && (
          <p className="hint-text">请先添加当天的选股记录或持有股票</p>
        )}
      </div>

      <div className="form-group">
        <label htmlFor="trade-type">交易类型 *</label>
        <div className="trade-type-selector">
          <button
            type="button"
            className={`type-btn ${tradeType === 'buy' ? 'active buy' : ''}`}
            onClick={() => setTradeType('buy')}
          >
            📈 买入
          </button>
          <button
            type="button"
            className={`type-btn ${tradeType === 'sell' ? 'active sell' : ''}`}
            onClick={() => setTradeType('sell')}
          >
            📉 卖出
          </button>
        </div>
      </div>

      <div className="form-row">
        <div className="form-group">
          <label htmlFor="price">{tradeType === 'buy' ? '买入' : '卖出'}价格 (元) *</label>
          <input
            id="price"
            type="number"
            step="0.001"
            min="0"
            value={price}
            onChange={(e) => setPrice(e.target.value)}
            placeholder="例如：10.50"
            required
          />
        </div>

        <div className="form-group">
          <label htmlFor="quantity">{tradeType === 'buy' ? '买入' : '卖出'}数量 (股) *</label>
          <input
            id="quantity"
            type="number"
            step="100"
            min="0"
            value={quantity}
            onChange={(e) => setQuantity(e.target.value)}
            placeholder="例如：100"
            required
          />
        </div>
      </div>

      <div className="form-group">
        <label htmlFor="holding-quantity">持有数量 (股)</label>
        <input
          id="holding-quantity"
          type="number"
          step="100"
          min="0"
          value={holdingQuantity}
          onChange={(e) => setHoldingQuantity(e.target.value)}
          placeholder="留空则使用交易数量"
        />
        <p className="hint-text">留空则自动使用交易数量作为持有数量</p>
      </div>

      <div className="form-group">
        <label>{tradeType === 'buy' ? '买入' : '卖出'}金额 (元)</label>
        <div className={`amount-display ${tradeType === 'sell' ? 'sell-amount' : ''}`}>
          {tradeType === 'sell' ? '-' : ''}¥{amount}
        </div>
      </div>

      <div className="form-actions">
        {onCancel && (
          <button
            type="button"
            className="cancel-btn"
            onClick={onCancel}
            disabled={uploading}
          >
            取消
          </button>
        )}
        <button
          type="submit"
          className="submit-btn"
          disabled={uploading || availableStocks.length === 0 || !selectedStockId || !price || !quantity}
        >
          {uploading ? '提交中...' : isEdit ? '保存修改' : `添加${tradeType === 'buy' ? '买入' : '卖出'}记录`}
        </button>
      </div>
    </form>
  )
}

export default TradeForm
