'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { format } from 'date-fns'

interface Opportunity {
  record_id?: string
  keyword: string
  seed_word: string
  growth_rate: number
  tool_score: string
  intent: string
  mvp_idea: string
  discovered_at: string
  status: string
}

export default function NichePage() {
  const [opportunities, setOpportunities] = useState<Opportunity[]>([])
  const [loading, setLoading] = useState(true)
  const [scanning, setScanning] = useState(false)
  const [seedWords, setSeedWords] = useState<string[]>([])
  const [filterStatus, setFilterStatus] = useState<string>('all')

  useEffect(() => {
    fetchOpportunities()
    fetchSeedWords()
  }, [])

  const fetchOpportunities = async () => {
    try {
      setLoading(true)
      const res = await fetch('/api/niche/opportunities')
      const data = await res.json()
      if (data.success) {
        setOpportunities(data.opportunities || [])
      }
      setLoading(false)
    } catch (error) {
      console.error('获取选品机会失败:', error)
      setLoading(false)
    }
  }

  const fetchSeedWords = async () => {
    try {
      const res = await fetch('/api/niche/seed-words')
      const data = await res.json()
      if (data.success) {
        setSeedWords(data.seed_words || [])
      }
    } catch (error) {
      console.error('获取词根失败:', error)
    }
  }

  const triggerScan = async () => {
    try {
      setScanning(true)
      setLoading(true)
      const res = await fetch('/api/niche/scan', { method: 'POST' })
      const data = await res.json()
      if (data.success) {
        // 等待一下让脚本完成
        await new Promise(resolve => setTimeout(resolve, 5000))
        // 刷新数据
        await fetchOpportunities()
        alert('扫描完成！')
      } else {
        alert(`扫描失败: ${data.error || '未知错误'}`)
      }
    } catch (error) {
      console.error('触发扫描失败:', error)
      alert('触发扫描失败，请检查后端服务')
    } finally {
      setScanning(false)
      setLoading(false)
    }
  }

  const exportResults = () => {
    if (filteredOpportunities.length === 0) {
      alert('没有可导出的数据')
      return
    }

    // 导出为 CSV
    const exportToCSV = () => {
      const headers = ['关键词', '来源词根', '飙升幅度', '工具属性', '用户意图', 'MVP建议', '发现日期', '状态']
      const rows = filteredOpportunities.map(opp => [
        opp.keyword,
        opp.seed_word,
        opp.growth_rate,
        opp.tool_score,
        opp.intent || '',
        opp.mvp_idea || '',
        opp.discovered_at ? new Date(opp.discovered_at).toLocaleDateString('zh-CN') : '',
        opp.status || '',
      ])

      const csvContent = [
        headers.join(','),
        ...rows.map(row => row.map(cell => `"${String(cell).replace(/"/g, '""')}"`).join(','))
      ].join('\n')

      const blob = new Blob(['\uFEFF' + csvContent], { type: 'text/csv;charset=utf-8;' })
      const link = document.createElement('a')
      const url = URL.createObjectURL(blob)
      link.setAttribute('href', url)
      link.setAttribute('download', `选品机会_${new Date().toISOString().split('T')[0]}.csv`)
      link.style.visibility = 'hidden'
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
    }

    // 导出为 JSON
    const exportToJSON = () => {
      const dataStr = JSON.stringify(filteredOpportunities, null, 2)
      const blob = new Blob([dataStr], { type: 'application/json' })
      const link = document.createElement('a')
      const url = URL.createObjectURL(blob)
      link.setAttribute('href', url)
      link.setAttribute('download', `选品机会_${new Date().toISOString().split('T')[0]}.json`)
      link.style.visibility = 'hidden'
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
    }

    // 显示导出选项
    const format = confirm('选择导出格式：\n确定 = CSV（Excel可打开）\n取消 = JSON（程序可读取）') ? 'csv' : 'json'
    
    if (format === 'csv') {
      exportToCSV()
    } else {
      exportToJSON()
    }
  }

  const filteredOpportunities = opportunities.filter(opp => 
    filterStatus === 'all' || opp.status === filterStatus
  )

  const statusOptions = Array.from(new Set(opportunities.map(o => o.status))).filter(Boolean)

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
            🎯 Google Trends 选品机器人
          </h1>
          <p className="text-gray-600">
            基于词根自动抓取飙升关键词，AI 分析后推送到飞书多维表格
          </p>
        </div>

        {/* Control Panel */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <div className="flex flex-wrap gap-4 items-center justify-between">
            <div className="flex items-center gap-4">
              <button
                onClick={triggerScan}
                disabled={scanning}
                className={`
                  px-6 py-3 rounded-lg font-medium transition-colors
                  ${scanning
                    ? 'bg-gray-300 cursor-not-allowed'
                    : 'bg-primary-600 hover:bg-primary-700 text-white'
                  }
                `}
              >
                {scanning ? '扫描中...' : '🔍 立即扫描'}
              </button>

              <div className="flex items-center gap-2">
                <label className="text-sm font-medium text-gray-700">状态筛选:</label>
                <select
                  value={filterStatus}
                  onChange={(e) => setFilterStatus(e.target.value)}
                  className="px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                >
                  <option value="all">全部</option>
                  {statusOptions.map(status => (
                    <option key={status} value={status}>{status}</option>
                  ))}
                </select>
              </div>

              {filteredOpportunities.length > 0 && (
                <button
                  onClick={exportResults}
                  className="px-6 py-3 rounded-lg font-medium transition-colors bg-green-600 hover:bg-green-700 text-white"
                >
                  📥 导出结果
                </button>
              )}
            </div>

            <div className="text-sm text-gray-600">
              <div>词根数量: {seedWords.length}</div>
              <div>机会总数: {filteredOpportunities.length}</div>
            </div>
          </div>

          {/* Seed Words */}
          <div className="mt-4 pt-4 border-t border-gray-200">
            <div className="flex items-center justify-between mb-2">
              <p className="text-sm font-medium text-gray-700">启用的词根 ({seedWords.length}):</p>
              <Link
                href="/niche/seed-words"
                className="text-primary-600 hover:text-primary-700 text-sm underline"
              >
                管理词根 →
              </Link>
            </div>
            {seedWords.length > 0 ? (
              <div className="flex flex-wrap gap-2">
                {seedWords.map((word, index) => (
                  <span
                    key={index}
                    className="px-3 py-1 bg-blue-100 text-blue-700 text-sm rounded-full"
                  >
                    {word}
                  </span>
                ))}
              </div>
            ) : (
              <p className="text-sm text-gray-500">暂无词根，请先添加</p>
            )}
          </div>
        </div>

        {/* Opportunities List */}
        <div className="grid gap-4">
          {filteredOpportunities.length === 0 ? (
            <div className="bg-white rounded-lg shadow-md p-12 text-center text-gray-500">
              <p className="text-lg mb-2">暂无选品机会</p>
              <p className="text-sm">点击"立即扫描"开始选品</p>
            </div>
          ) : (
            filteredOpportunities.map((opp, index) => (
              <div
                key={opp.record_id || index}
                className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow"
              >
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-3">
                      <span className="text-2xl font-bold text-gray-400">#{index + 1}</span>
                      <h2 className="text-2xl font-bold text-primary-600">{opp.keyword}</h2>
                      <span className="px-3 py-1 bg-gray-100 text-gray-700 text-sm rounded">
                        {opp.status}
                      </span>
                    </div>

                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
                      <div>
                        <p className="text-sm text-gray-600 mb-1">来源词根</p>
                        <p className="text-lg font-semibold text-gray-700">{opp.seed_word}</p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-600 mb-1">飙升幅度</p>
                        <p className="text-lg font-bold text-green-600">
                          {opp.growth_rate > 0 ? '+' : ''}{opp.growth_rate}%
                        </p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-600 mb-1">工具属性</p>
                        <p className="text-lg font-semibold text-purple-600">{opp.tool_score}</p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-600 mb-1">发现日期</p>
                        <p className="text-sm text-gray-700">
                          {opp.discovered_at ? format(new Date(opp.discovered_at), 'yyyy-MM-dd') : '-'}
                        </p>
                      </div>
                    </div>

                    {opp.intent && (
                      <div className="mb-3">
                        <p className="text-sm font-medium text-gray-700 mb-1">用户意图:</p>
                        <p className="text-gray-600">{opp.intent}</p>
                      </div>
                    )}

                    {opp.mvp_idea && (
                      <div className="mb-3">
                        <p className="text-sm font-medium text-gray-700 mb-1">MVP 建议:</p>
                        <p className="text-gray-600 bg-yellow-50 p-3 rounded-lg">{opp.mvp_idea}</p>
                      </div>
                    )}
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

