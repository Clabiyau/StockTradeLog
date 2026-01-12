import { useState } from 'react'
import { StockRecord } from '../utils/storage'
import StockForm from './StockForm'
import './StockList.css'

interface StockListProps {
  records: StockRecord[]
  onDelete: (id: number) => void
  onUpdate: (id: number, record: Omit<StockRecord, 'id'>) => void
}

function StockList({ records, onDelete, onUpdate }: StockListProps) {
  const [editingId, setEditingId] = useState<number | null>(null)
  if (records.length === 0) {
    return (
      <div className="empty-state">
        <p>📝 还没有选股记录，开始添加第一条吧！</p>
      </div>
    )
  }

  const handleEdit = (record: StockRecord) => {
    setEditingId(record.id)
  }

  const handleCancelEdit = () => {
    setEditingId(null)
  }

  const handleSubmitEdit = (record: StockRecord, data: Omit<StockRecord, 'id'>) => {
    onUpdate(record.id, data)
    setEditingId(null)
  }

  return (
    <div className="stock-list">
      {records.map((record) => (
        <div key={record.id} className="stock-card">
          {editingId === record.id ? (
            <div className="edit-form-container">
              <h3>编辑选股记录</h3>
              <StockForm
                initialData={record}
                isEdit={true}
                onSubmit={(data) => handleSubmitEdit(record, data)}
                onCancel={handleCancelEdit}
              />
            </div>
          ) : (
            <>
              <div className="stock-header">
                <div className="stock-info">
                  <h3 className="stock-code">{record.code}</h3>
                  <span className="stock-name">{record.name}</span>
                </div>
                <div className="stock-actions">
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

              {record.comment && (
                <div className="stock-comment">
                  <p>{record.comment}</p>
                </div>
              )}

              {record.images.length > 0 && (
                <div className="stock-images">
                  <div className="images-grid">
                    {record.images.map((img, index) => {
                      // 如果是相对路径，转换为API URL
                      const imageUrl = img.startsWith('http') || img.startsWith('blob:') || img.startsWith('data:')
                        ? img
                        : `http://localhost:5000/api/stocks/images/${img}`
                      return (
                        <div key={index} className="image-item">
                          <img src={imageUrl} alt={`图片 ${index + 1}`} />
                        </div>
                      )
                    })}
                  </div>
                </div>
              )}
            </>
          )}
        </div>
      ))}
    </div>
  )
}

export default StockList
