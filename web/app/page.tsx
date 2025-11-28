'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { format } from 'date-fns'
import MonitorDashboard from '@/components/MonitorDashboard'
import GamesList from '@/components/GamesList'

export default function Home() {
  const [games, setGames] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null)

  useEffect(() => {
    // 首次加载时尝试获取缓存数据（如果有）
    fetchGames()
  }, [])

  const fetchGames = async (showLoading: boolean = true) => {
    try {
      if (showLoading) setLoading(true)
      const res = await fetch('/api/games')
      const data = await res.json()
      if (data.success) {
        setGames(data.games || [])
        if (data.last_updated) {
          setLastUpdated(new Date(data.last_updated))
        }
      } else {
        console.error('获取游戏数据失败:', data.error)
      }
      setLoading(false)
    } catch (error) {
      console.error('获取游戏数据失败:', error)
      setLoading(false)
    }
  }

  const triggerMonitor = async () => {
    try {
      setLoading(true)
      const res = await fetch('/api/monitor/trigger', { 
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ type: 'games' }),
      })
      const data = await res.json()
      if (data.success) {
        // 直接刷新数据
        await fetchGames()
        alert('查询完成！')
      } else {
        alert(`查询失败: ${data.error || '未知错误'}`)
      }
    } catch (error) {
      console.error('触发监控失败:', error)
      alert('触发监控失败，请检查后端服务')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="min-h-screen p-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">
            Roblox Trends Monitor
          </h1>
          <p className="text-gray-600">
            监控 Roblox 游戏趋势，快于大站，敏捷于同行
          </p>
          {lastUpdated && (
            <p className="text-sm text-gray-500 mt-2">
              最后更新: {format(lastUpdated, 'yyyy-MM-dd HH:mm:ss')}
            </p>
          )}
        </div>

        {/* Monitor Dashboard */}
        <MonitorDashboard onTrigger={triggerMonitor} />

        {/* Settings Link */}
        <div className="mt-4 flex justify-between flex-wrap gap-4">
          <div className="flex gap-4">
            <Link
              href="/memes"
              className="text-primary-600 hover:text-primary-700 underline font-medium"
            >
              🎯 查看每日新梗榜单 →
            </Link>
            <Link
              href="/niche"
              className="text-primary-600 hover:text-primary-700 underline font-medium"
            >
              💡 Google Trends 选品机器人 →
            </Link>
          </div>
          <Link
            href="/settings"
            className="text-primary-600 hover:text-primary-700 underline"
          >
            配置监控条件 →
          </Link>
        </div>

        {/* Games List */}
        <div className="mt-8">
          <GamesList games={games} loading={loading} onRefresh={fetchGames} />
        </div>
      </div>
    </main>
  )
}

