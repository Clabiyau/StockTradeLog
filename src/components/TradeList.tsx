import { useState } from 'react'
import { TradeRecord, StockRecord } from '../utils/storage'
import TradeForm from './TradeForm'
import './TradeList.css'

interface TradeListProps {
  records: TradeRecord[]
  stockRecords: StockRecord[]
  selectedDate: string
  onDelete: (id: number) => void
  onUpdate: (id: number, record: Omit<TradeRecord, 'id'>) => void
}

function TradeList({ records, stockRecords, tradeRecords, selectedDate, onDelete, onUpdate }: TradeListProps) {
  const [editingId, setEditingId] = useState<number | null>(null)
  if (records.length === 0) {
    return (
      <div className="empty-state">
        <p>💰 还没有交易记录，开始添加第一条吧！</p>
      </div>
    )
  }

  const handleEdit = (record: TradeRecord) => {
    setEditingId(record.id)
  }

  const handleCancelEdit = () => {
    setEditingId(null)
  }

  const handleSubmitEdit = (record: TradeRecord, data: Omit<TradeRecord, 'id'>) => {
    onUpdate(record.id, data)
    setEditingId(null)
  }

  return (
    <div className="trade-list">
      {records.map((record) => (
        <div key={record.id} className={`trade-card ${record.type === 'sell' ? 'sell-card' : 'buy-card'}`}>
          {editingId === record.id ? (
            <div className="edit-form-container">
              <h3>编辑交易记录</h3>
              <TradeForm
                initialData={record}
                isEdit={true}
                stockRecords={stockRecords}
                tradeRecords={tradeRecords}
                selectedDate={selectedDate}
                onSubmit={(data) => handleSubmitEdit(record, data)}
                onCancel={handleCancelEdit}
              />
            </div>
          ) : (
            <>
              <div className="trade-header">
                <div className="trade-info">
                  <div className="trade-type-badge">
                    {record.type === 'buy' ? '📈 买入' : '📉 卖出'}
                  </div>
                  <h3 className="trade-code">{record.code}</h3>
                  <span className="trade-name">{record.name}</span>
                </div>
                <div className="trade-actions">
                  <button
                    className="edit-btn"
                    onClick={() => handleEdit(record)}
                  >
                    修改
                  </button>
                  <button
                    className="delete-btn"
                    onClick={() => {
                      if (confirm('确定要删除这条记录吗？')) {
                        onDelete(record.id)
                      }
                    }}
                  >
                    删除
                  </button>
                </div>
              </div>

              <div className="trade-details">
                <div className="detail-item">
                  <span className="detail-label">{record.type === 'buy' ? '买入' : '卖出'}价格：</span>
                  <span className="detail-value">¥{record.price.toFixed(2)}</span>
                </div>
                <div className="detail-item">
                  <span className="detail-label">交易数量：</span>
                  <span className="detail-value">{record.trade_quantity}股</span>
                </div>
                <div className="detail-item">
                  <span className="detail-label">持有数量：</span>
                  <span className="detail-value">{record.quantity}股</span>
                </div>
                <div className={`detail-item highlight ${record.type === 'sell' ? 'sell-highlight' : ''}`}>
                  <span className="detail-label">{record.type === 'buy' ? '买入' : '卖出'}金额：</span>
                  <span className={`detail-value ${record.type === 'sell' ? 'sell-amount' : ''}`}>
                    {record.amount >= 0 ? '' : '-'}¥{Math.abs(record.amount).toFixed(2)}
                  </span>
                </div>
              </div>
            </>
          )}
        </div>
      ))}
    </div>
  )
}

export default TradeList
