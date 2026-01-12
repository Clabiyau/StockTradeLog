import { useState, useRef, useEffect } from 'react'
import { StockRecord } from '../utils/storage'
import './StockForm.css'

interface StockFormProps {
  onSubmit: (record: Omit<StockRecord, 'id'>) => void
  initialData?: StockRecord | null
  onCancel?: () => void
  isEdit?: boolean
}

function StockForm({ onSubmit, initialData, onCancel, isEdit = false }: StockFormProps) {
  const [code, setCode] = useState('')
  const [name, setName] = useState('')
  const [date, setDate] = useState('')
  const [comment, setComment] = useState('')
  const [images, setImages] = useState<string[]>([]) // 存储图片路径（用于显示）
  const [imageFiles, setImageFiles] = useState<File[]>([]) // 存储新上传的文件
  const [uploading, setUploading] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)

  // 当初始数据变化时，更新表单
  useEffect(() => {
    if (initialData) {
      setCode(initialData.code)
      setName(initialData.name)
      setDate(initialData.date)
      setComment(initialData.comment || '')
      // 将图片路径转换为可显示的URL（如果是相对路径）
      const imageUrls = (initialData.images || []).map(img => {
        if (img.startsWith('http') || img.startsWith('blob:') || img.startsWith('data:')) {
          return img
        }
        // 相对路径转换为API URL
        return `http://localhost:5000/api/stocks/images/${img}`
      })
      setImages(imageUrls)
      setImageFiles([]) // 重置新上传的文件
    } else {
      setCode('')
      setName('')
      setDate('')
      setComment('')
      setImages([])
      setImageFiles([])
      // 清空文件输入框
      if (fileInputRef.current) {
        fileInputRef.current.value = ''
      }
    }
  }, [initialData])

  const handleImageUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files
    if (!files || files.length === 0) return

    // 将文件添加到待上传列表
    const newFiles = Array.from(files)
    setImageFiles((prev) => [...prev, ...newFiles])
    
    // 创建预览URL（用于显示）
    newFiles.forEach((file) => {
      const previewUrl = URL.createObjectURL(file)
      setImages((prev) => [...prev, previewUrl])
    })

    if (fileInputRef.current) {
      fileInputRef.current.value = ''
    }
  }

  const handleRemoveImage = (index: number) => {
    // 移除预览
    const removedUrl = images[index]
    if (removedUrl.startsWith('blob:')) {
      URL.revokeObjectURL(removedUrl)
    }
    setImages(images.filter((_, i) => i !== index))
    
    // 如果是新上传的文件，也要从文件列表中移除
    // 计算现有图片数量（从数据库加载的）
    const existingImageCount = initialData?.images?.length || 0
    if (index >= existingImageCount) {
      // 这是新上传的文件
      const fileIndex = index - existingImageCount
      setImageFiles((prev) => prev.filter((_, i) => i !== fileIndex))
    }
    // 如果是现有图片，在提交时会通过images数组处理（前端不传该路径即可）
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!code.trim() || !name.trim()) {
      alert('请输入股票代码和名称')
      return
    }

    // 提交时，保留现有图片路径（从images中提取，排除blob URL）
    // 现有图片路径是那些不是blob:开头的URL，需要提取出相对路径
    const existingImagePaths = images
      .filter(img => !img.startsWith('blob:') && !img.startsWith('data:'))
      .map(img => {
        // 如果是完整URL，提取相对路径部分
        if (img.includes('/api/stocks/images/')) {
          return img.split('/api/stocks/images/')[1]
        }
        // 如果已经是相对路径，直接返回
        return img
      })
      .filter(img => img && !img.startsWith('http'))
    
    onSubmit({
      date: date || (initialData?.date || ''),
      code: code.trim(),
      name: name.trim(),
      comment: comment.trim(),
      images: existingImagePaths, // 现有图片路径（相对路径）
      imageFiles: imageFiles, // 新上传的文件
    } as any)

    // 重置表单
    setCode('')
    setName('')
    setComment('')
    setImages([])
    setImageFiles([])
    // 清空文件输入框
    if (fileInputRef.current) {
      fileInputRef.current.value = ''
    }
  }

  return (
    <form className="stock-form" onSubmit={handleSubmit}>
      {isEdit && (
        <div className="form-group">
          <label htmlFor="stock-date">日期 *</label>
          <input
            id="stock-date"
            type="date"
            value={date}
            onChange={(e) => setDate(e.target.value)}
            required
          />
        </div>
      )}
      <div className="form-group">
        <label htmlFor="stock-code">股票代码 *</label>
        <input
          id="stock-code"
          type="text"
          value={code}
          onChange={(e) => setCode(e.target.value)}
          placeholder="例如：000001"
          required
        />
      </div>

      <div className="form-group">
        <label htmlFor="stock-name">股票名称 *</label>
        <input
          id="stock-name"
          type="text"
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="例如：平安银行"
          required
        />
      </div>

      <div className="form-group">
        <label htmlFor="comment">评价/备注</label>
        <textarea
          id="comment"
          value={comment}
          onChange={(e) => setComment(e.target.value)}
          placeholder="记录你的选股理由、分析或评价..."
          rows={4}
        />
      </div>

      <div className="form-group">
        <label htmlFor="images">上传图片</label>
        <input
          ref={fileInputRef}
          id="images"
          type="file"
          accept="image/*"
          multiple
          onChange={handleImageUpload}
          disabled={uploading}
        />
        {uploading && <p className="upload-status">上传中...</p>}
      </div>

      {images.length > 0 && (
        <div className="image-preview-container">
          <p className="preview-label">已上传的图片：</p>
          <div className="image-preview-grid">
            {images.map((img, index) => {
              // 如果是blob URL（新上传的预览）或data URL，直接使用
              // 如果是相对路径，转换为API URL
              const imageUrl = img.startsWith('blob:') || img.startsWith('data:')
                ? img
                : img.startsWith('http')
                ? img
                : `http://localhost:5000/api/stocks/images/${img}`
              return (
                <div key={index} className="image-preview-item">
                  <img src={imageUrl} alt={`预览 ${index + 1}`} />
                  <button
                    type="button"
                    className="remove-image-btn"
                    onClick={() => handleRemoveImage(index)}
                  >
                    ×
                  </button>
                </div>
              )
            })}
          </div>
        </div>
      )}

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
        <button type="submit" className="submit-btn" disabled={uploading}>
          {uploading ? '上传中...' : isEdit ? '保存修改' : '添加记录'}
        </button>
      </div>
    </form>
  )
}

export default StockForm
