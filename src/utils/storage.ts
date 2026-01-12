// 重新导出API类型，保持向后兼容
export type { StockRecord, TradeRecord, TradeType } from './api'

// 使用API替代localStorage
import * as api from './api'

export const loadRecords = async (params?: {
  date?: string
  start_date?: string
  end_date?: string
}): Promise<api.StockRecord[]> => {
  try {
    return await api.getStocks(params)
  } catch (error) {
    return []
  }
}

export const saveRecords = async (record: Omit<api.StockRecord, 'id'>): Promise<api.StockRecord | null> => {
  try {
    const result = await api.createStock(record)
    return result
  } catch (error: any) {
    // 抛出错误，让调用者可以显示具体错误信息
    throw error
  }
}

export const deleteRecord = async (id: number): Promise<boolean> => {
  try {
    await api.deleteStock(id)
    return true
  } catch (error) {
    return false
  }
}

export const loadTrades = async (params?: {
  date?: string
  start_date?: string
  end_date?: string
  type?: api.TradeType
}): Promise<api.TradeRecord[]> => {
  try {
    return await api.getTrades(params)
  } catch (error) {
    return []
  }
}

export const saveTrades = async (trade: Omit<api.TradeRecord, 'id'>): Promise<api.TradeRecord | null> => {
  try {
    return await api.createTrade(trade)
  } catch (error) {
    return null
  }
}

export const deleteTrade = async (id: number): Promise<boolean> => {
  try {
    await api.deleteTrade(id)
    return true
  } catch (error) {
    return false
  }
}

export const saveImage = async (file: File): Promise<string> => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = (e) => {
      const result = e.target?.result
      if (typeof result === 'string') {
        resolve(result)
      } else {
        reject(new Error('Failed to read file'))
      }
    }
    reader.onerror = reject
    reader.readAsDataURL(file)
  })
}
