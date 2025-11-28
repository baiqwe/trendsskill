'use client'

import { useState } from 'react'

interface MonitorDashboardProps {
  onTrigger: () => void
}

export default function MonitorDashboard({ onTrigger }: MonitorDashboardProps) {
  const [isRunning, setIsRunning] = useState(false)
  const [status, setStatus] = useState<'idle' | 'running' | 'success' | 'error'>('idle')

  const handleTrigger = async () => {
    setIsRunning(true)
    setStatus('running')
    
    try {
      await onTrigger()
      setStatus('success')
      setTimeout(() => setStatus('idle'), 3000)
    } catch (error) {
      setStatus('error')
      setTimeout(() => setStatus('idle'), 3000)
    } finally {
      setIsRunning(false)
    }
  }

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h2 className="text-2xl font-semibold mb-4">监控控制面板</h2>
      
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        <div className="bg-blue-50 p-4 rounded-lg">
          <h3 className="text-sm font-medium text-blue-900 mb-1">Rolimons</h3>
          <p className="text-2xl font-bold text-blue-600">在线</p>
        </div>
        
        <div className="bg-pink-50 p-4 rounded-lg">
          <h3 className="text-sm font-medium text-pink-900 mb-1">TikTok</h3>
          <p className="text-2xl font-bold text-pink-600">监控中</p>
        </div>
        
        <div className="bg-green-50 p-4 rounded-lg">
          <h3 className="text-sm font-medium text-green-900 mb-1">Google Trends</h3>
          <p className="text-2xl font-bold text-green-600">活跃</p>
        </div>
      </div>

      <div className="flex gap-4">
        <button
          onClick={handleTrigger}
          disabled={isRunning}
          className={`
            px-6 py-3 rounded-lg font-medium transition-colors
            ${isRunning 
              ? 'bg-gray-300 cursor-not-allowed' 
              : 'bg-primary-600 hover:bg-primary-700 text-white'
            }
          `}
        >
          {isRunning ? '运行中...' : '立即监控'}
        </button>

        {status === 'success' && (
          <div className="flex items-center text-green-600">
            <span className="mr-2">✓</span>
            <span>监控任务已启动</span>
          </div>
        )}

        {status === 'error' && (
          <div className="flex items-center text-red-600">
            <span className="mr-2">✗</span>
            <span>监控任务失败</span>
          </div>
        )}
      </div>

      <div className="mt-4 text-sm text-gray-600">
        <p>• 监控 Rolimons 游戏在线人数和增长率</p>
        <p>• 监控 TikTok 上的 Roblox 相关内容</p>
        <p>• 监控 Google Trends 的搜索趋势</p>
        <p>• 自动识别潜在的热门游戏</p>
      </div>
    </div>
  )
}




