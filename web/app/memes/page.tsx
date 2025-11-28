'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { format } from 'date-fns'

interface Meme {
  term: string
  type: string
  occurrences: number
  virality_score: number
  category: string
  is_meme: boolean
  confidence: number
  description: string
  language_breakout: boolean
  virality_potential: string
  platforms: string[]
  detected_at: string
  last_updated?: string
}

export default function MemesPage() {
  const [memes, setMemes] = useState<Meme[]>([])
  const [loading, setLoading] = useState(true)
  const [sortBy, setSortBy] = useState<'virality_score' | 'occurrences' | 'detected_at'>('virality_score')
  const [filterCategory, setFilterCategory] = useState<string>('all')

  useEffect(() => {
    // 首次加载时尝试获取缓存数据（如果有）
    fetchMemes()
  }, [])

  const fetchMemes = async (showLoading: boolean = true) => {
    try {
      if (showLoading) setLoading(true)
      const res = await fetch('/api/memes')
      const data = await res.json()
      if (data.success) {
        setMemes(data.memes || [])
      } else {
        console.error('获取 meme 数据失败:', data.error)
      }
      setLoading(false)
    } catch (error) {
      console.error('获取 meme 数据失败:', error)
      setLoading(false)
    }
  }

  const triggerScan = async () => {
    try {
      setLoading(true)
      const res = await fetch('/api/memes/scan', { method: 'POST' })
      const data = await res.json()
      if (data.success) {
        // 直接刷新数据
        await fetchMemes()
        alert('扫描完成！')
      } else {
        alert(`扫描失败: ${data.error || '未知错误'}`)
      }
    } catch (error) {
      console.error('触发扫描失败:', error)
      alert('触发扫描失败，请检查后端服务')
    } finally {
      setLoading(false)
    }
  }

  // 过滤和排序
  const filteredMemes = memes
    .filter(meme => filterCategory === 'all' || meme.category === filterCategory)
    .sort((a, b) => {
      if (sortBy === 'virality_score') {
        return (b.virality_score || 0) - (a.virality_score || 0)
      } else if (sortBy === 'occurrences') {
        return (b.occurrences || 0) - (a.occurrences || 0)
      } else {
        return new Date(b.detected_at).getTime() - new Date(a.detected_at).getTime()
      }
    })

  const categories = Array.from(new Set(memes.map(m => m.category))).filter(Boolean)

  if (loading) {
    return (
      <main className="min-h-screen p-8 bg-gray-50">
        <div className="max-w-7xl mx-auto">
          <div className="bg-white rounded-lg shadow-md p-8 text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
            <p className="mt-4 text-gray-600">加载中...</p>
          </div>
        </div>
      </main>
    )
  }

  return (
    <main className="min-h-screen p-8 bg-gray-50">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <Link
            href="/"
            className="text-primary-600 hover:text-primary-700 mb-4 inline-block"
          >
            ← 返回首页
          </Link>
          <h1 className="text-4xl font-bold text-gray-900 mb-2">
            🎯 每日新梗榜单
          </h1>
          <p className="text-gray-600">
            自动捕捉网络新梗，快人一步发现流行趋势
          </p>
        </div>

        {/* Controls */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <div className="flex flex-wrap gap-4 items-center">
            <button
              onClick={triggerScan}
              className="px-6 py-3 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
            >
              🔍 立即扫描
            </button>

            <div className="flex items-center gap-2">
              <label className="text-sm font-medium text-gray-700">排序:</label>
              <select
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value as any)}
                className="px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option value="virality_score">病毒传播分数</option>
                <option value="occurrences">出现次数</option>
                <option value="detected_at">检测时间</option>
              </select>
            </div>

            <div className="flex items-center gap-2">
              <label className="text-sm font-medium text-gray-700">分类:</label>
              <select
                value={filterCategory}
                onChange={(e) => setFilterCategory(e.target.value)}
                className="px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option value="all">全部</option>
                {categories.map(cat => (
                  <option key={cat} value={cat}>{cat}</option>
                ))}
              </select>
            </div>

            <div className="ml-auto text-sm text-gray-600">
              共 {filteredMemes.length} 个新梗
            </div>
          </div>
        </div>

        {/* Memes List */}
        <div className="grid gap-4">
          {filteredMemes.length === 0 ? (
            <div className="bg-white rounded-lg shadow-md p-12 text-center text-gray-500">
              <p className="text-lg mb-2">暂无新梗数据</p>
              <p className="text-sm">点击"立即扫描"开始检测</p>
            </div>
          ) : (
            filteredMemes.map((meme, index) => (
              <div
                key={meme.term}
                className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow"
              >
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-3">
                      <span className="text-2xl font-bold text-gray-400">#{index + 1}</span>
                      <h2 className="text-2xl font-bold text-primary-600">{meme.term}</h2>
                      <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                        meme.virality_potential === 'high' ? 'bg-red-100 text-red-800' :
                        meme.virality_potential === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                        'bg-gray-100 text-gray-800'
                      }`}>
                        {meme.virality_potential} potential
                      </span>
                    </div>

                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
                      <div>
                        <p className="text-sm text-gray-600 mb-1">病毒传播分数</p>
                        <p className="text-xl font-bold text-primary-600">
                          {(meme.virality_score * 100).toFixed(0)}%
                        </p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-600 mb-1">出现次数</p>
                        <p className="text-xl font-bold text-green-600">
                          {meme.occurrences}
                        </p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-600 mb-1">类别</p>
                        <p className="text-lg font-semibold text-gray-700 capitalize">
                          {meme.category}
                        </p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-600 mb-1">置信度</p>
                        <p className="text-lg font-semibold text-purple-600">
                          {(meme.confidence * 100).toFixed(0)}%
                        </p>
                      </div>
                    </div>

                    {meme.description && (
                      <p className="text-gray-700 mb-3">{meme.description}</p>
                    )}

                    <div className="flex flex-wrap items-center gap-3">
                      <span className="text-xs text-gray-500">来源平台:</span>
                      {meme.platforms.map(platform => (
                        <span
                          key={platform}
                          className="px-2 py-1 bg-blue-100 text-blue-700 text-xs rounded"
                        >
                          {platform}
                        </span>
                      ))}
                      {meme.language_breakout && (
                        <span className="px-2 py-1 bg-orange-100 text-orange-700 text-xs rounded">
                          🚀 语言爆发点
                        </span>
                      )}
                    </div>

                    <p className="text-xs text-gray-400 mt-3">
                      检测时间: {format(new Date(meme.detected_at), 'yyyy-MM-dd HH:mm:ss')}
                    </p>
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </main>
  )
}

