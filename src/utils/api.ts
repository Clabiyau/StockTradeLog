/**
 * API客户端
 * 用于与后端API通信
 */

const API_BASE_URL = 'http://localhost:5000/api'

export interface StockRecord {
  id: number
  date: string
  code: string
  name: string
  comment: string
  images: string[]
}

export type TradeType = 'buy' | 'sell'

export interface TradeRecord {
  id: number
  date: string
  code: string
  name: string
  type: TradeType
  price: number
  trade_quantity: number // 当次交易数量
  quantity: number // 持有数量
  amount: number // 交易金额
}

// API请求封装
async function apiRequest<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`
  console.log(`[API] ${options.method || 'GET'} ${url}`, options.body ? JSON.parse(options.body as string) : '')
  
  try {
    const response = await fetch(url, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
    })

    console.log(`[API] Response status: ${response.status} ${response.statusText}`)

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({ error: `HTTP ${response.status} ${response.statusText}` }))
      console.error('[API] Error response:', errorData)
      const error: any = new Error(errorData.error || `HTTP ${response.status}`)
      error.response = { data: errorData, status: response.status }
      throw error
    }

    const data = await response.json()
    console.log('[API] Response data:', data)
    return data
  } catch (error: any) {
    if (error.name === 'TypeError' && error.message.includes('fetch')) {
      console.error('[API] 网络错误，可能是后端服务未启动:', error)
      throw new Error('无法连接到后端服务，请确保后端服务正在运行在 http://localhost:5000')
    }
    throw error
  }
}

// ========== 选股记录API ==========

export async function getStocks(params?: {
  date?: string
  start_date?: string
  end_date?: string
  code?: string
}): Promise<StockRecord[]> {
  const queryParams = new URLSearchParams()
  if (params?.date) queryParams.append('date', params.date)
  if (params?.start_date) queryParams.append('start_date', params.start_date)
  if (params?.end_date) queryParams.append('end_date', params.end_date)
  if (params?.code) queryParams.append('code', params.code)

  const query = queryParams.toString()
  return apiRequest<StockRecord[]>(`/stocks${query ? `?${query}` : ''}`)
}

export async function getStock(stockId: number): Promise<StockRecord> {
  return apiRequest<StockRecord>(`/stocks/${stockId}`)
}

export async function createStock(
  data: Omit<StockRecord, 'id'>,
  imageFiles?: File[]
): Promise<StockRecord> {
  // 如果有图片文件，使用FormData上传
  if (imageFiles && imageFiles.length > 0) {
    const formData = new FormData()
    formData.append('date', data.date)
    formData.append('code', data.code)
    formData.append('name', data.name)
    formData.append('comment', data.comment || '')
    
    imageFiles.forEach((file) => {
      formData.append('images', file)
    })
    
    const response = await fetch(`${API_BASE_URL}/stocks`, {
      method: 'POST',
      body: formData,
    })
    
    if (!response.ok) {
      const error = await response.json().catch(() => ({ error: '请求失败' }))
      throw new Error(error.error || `HTTP ${response.status}`)
    }
    
    return response.json()
  } else {
    // 没有图片文件，使用JSON
    return apiRequest<StockRecord>('/stocks', {
      method: 'POST',
      body: JSON.stringify(data),
    })
  }
}

export async function updateStock(
  stockId: number,
  data: Partial<StockRecord>,
  imageFiles?: File[]
): Promise<StockRecord> {
  // 如果有图片文件，使用FormData上传
  if (imageFiles && imageFiles.length > 0) {
    const formData = new FormData()
    if (data.date) formData.append('date', data.date)
    if (data.code) formData.append('code', data.code)
    if (data.name) formData.append('name', data.name)
    if (data.comment !== undefined) formData.append('comment', data.comment || '')
    
    imageFiles.forEach((file) => {
      formData.append('images', file)
    })
    
    const response = await fetch(`${API_BASE_URL}/stocks/${stockId}`, {
      method: 'PUT',
      body: formData,
    })
    
    if (!response.ok) {
      const error = await response.json().catch(() => ({ error: '请求失败' }))
      throw new Error(error.error || `HTTP ${response.status}`)
    }
    
    return response.json()
  } else {
    // 没有图片文件，使用JSON
    return apiRequest<StockRecord>(`/stocks/${stockId}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    })
  }
}

export async function deleteStock(stockId: number): Promise<void> {
  await apiRequest(`/stocks/${stockId}`, {
    method: 'DELETE',
  })
}

// ========== 交易记录API ==========

export async function getTrades(params?: {
  date?: string
  start_date?: string
  end_date?: string
  type?: TradeType
  code?: string
}): Promise<TradeRecord[]> {
  const queryParams = new URLSearchParams()
  if (params?.date) queryParams.append('date', params.date)
  if (params?.start_date) queryParams.append('start_date', params.start_date)
  if (params?.end_date) queryParams.append('end_date', params.end_date)
  if (params?.type) queryParams.append('type', params.type)
  if (params?.code) queryParams.append('code', params.code)

  const query = queryParams.toString()
  return apiRequest<TradeRecord[]>(`/trades${query ? `?${query}` : ''}`)
}

export async function getTrade(tradeId: number): Promise<TradeRecord> {
  return apiRequest<TradeRecord>(`/trades/${tradeId}`)
}

export async function createTrade(
  data: Omit<TradeRecord, 'id'>
): Promise<TradeRecord> {
  return apiRequest<TradeRecord>('/trades', {
    method: 'POST',
    body: JSON.stringify(data),
  })
}

export async function updateTrade(
  tradeId: number,
  data: Partial<TradeRecord>
): Promise<TradeRecord> {
  return apiRequest<TradeRecord>(`/trades/${tradeId}`, {
    method: 'PUT',
    body: JSON.stringify(data),
  })
}

export async function deleteTrade(tradeId: number): Promise<void> {
  await apiRequest(`/trades/${tradeId}`, {
    method: 'DELETE',
  })
}
