'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'

interface MonitorConfig {
  rolimons: {
    enabled: boolean
    keywords: string[]
    min_growth_rate: number
    min_players: number
  }
  tiktok_roblox: {
    enabled: boolean
    search_keywords: string[]
    game_keywords: string[]
  }
  google_trends: {
    enabled: boolean
    base_keywords: string[]
  }
}

export default function SettingsPage() {
  const router = useRouter()
  const [config, setConfig] = useState<MonitorConfig | null>(null)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState<{ type: 'success' | 'error', text: string } | null>(null)

  useEffect(() => {
    fetchConfig()
  }, [])

  const fetchConfig = async () => {
    try {
      const res = await fetch('/api/config')
      const data = await res.json()
      if (data.success) {
        setConfig(data.config)
      }
    } catch (error) {
      console.error('获取配置失败:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleSave = async () => {
    if (!config) return

    setSaving(true)
    setMessage(null)

    try {
      const res = await fetch('/api/config', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(config),
      })

      const data = await res.json()

      if (data.success) {
        setMessage({ type: 'success', text: '配置保存成功！' })
        setTimeout(() => {
          router.push('/')
        }, 1500)
      } else {
        setMessage({ type: 'error', text: data.error || '保存失败' })
      }
    } catch (error) {
      setMessage({ type: 'error', text: '网络错误，请重试' })
    } finally {
      setSaving(false)
    }
  }

  const updateConfig = (path: string[], value: any) => {
    if (!config) return

    const newConfig = { ...config }
    let current: any = newConfig

    for (let i = 0; i < path.length - 1; i++) {
      current = current[path[i]]
    }

    current[path[path.length - 1]] = value
    setConfig(newConfig)
  }

  const addKeyword = (section: 'rolimons' | 'tiktok_roblox' | 'google_trends', field: string) => {
    if (!config) return

    const newConfig = { ...config }
    const keywords = [...(newConfig[section] as any)[field]]
    keywords.push('')
    ;(newConfig[section] as any)[field] = keywords
    setConfig(newConfig)
  }

  const updateKeyword = (section: 'rolimons' | 'tiktok_roblox' | 'google_trends', field: string, index: number, value: string) => {
    if (!config) return

    const newConfig = { ...config }
    const keywords = [...(newConfig[section] as any)[field]]
    keywords[index] = value
    ;(newConfig[section] as any)[field] = keywords
    setConfig(newConfig)
  }

  const removeKeyword = (section: 'rolimons' | 'tiktok_roblox' | 'google_trends', field: string, index: number) => {
    if (!config) return

    const newConfig = { ...config }
    const keywords = [...(newConfig[section] as any)[field]]
    keywords.splice(index, 1)
    ;(newConfig[section] as any)[field] = keywords
    setConfig(newConfig)
  }

  if (loading) {
    return (
      <main className="min-h-screen p-8 bg-gray-50">
        <div className="max-w-4xl mx-auto">
          <div className="bg-white rounded-lg shadow-md p-8 text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
            <p className="mt-4 text-gray-600">加载配置中...</p>
          </div>
        </div>
      </main>
    )
  }

  if (!config) {
    return (
      <main className="min-h-screen p-8 bg-gray-50">
        <div className="max-w-4xl mx-auto">
          <div className="bg-white rounded-lg shadow-md p-8 text-center">
            <p className="text-red-600">加载配置失败</p>
          </div>
        </div>
      </main>
    )
  }

  return (
    <main className="min-h-screen p-8 bg-gray-50">
      <div className="max-w-4xl mx-auto">
        <div className="mb-6">
          <button
            onClick={() => router.push('/')}
            className="text-primary-600 hover:text-primary-700 mb-4 inline-block"
          >
            ← 返回首页
          </button>
          <h1 className="text-3xl font-bold">监控配置</h1>
          <p className="text-gray-600 mt-2">自定义监控条件和参数</p>
        </div>

        {/* Rolimons 配置 */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-semibold">Rolimons 监控</h2>
            <label className="flex items-center">
              <input
                type="checkbox"
                checked={config.rolimons.enabled}
                onChange={(e) => updateConfig(['rolimons', 'enabled'], e.target.checked)}
                className="mr-2 w-5 h-5"
              />
              <span>启用</span>
            </label>
          </div>

          {config.rolimons.enabled && (
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  监控关键词（游戏类型）
                </label>
                {config.rolimons.keywords.map((keyword, index) => (
                  <div key={index} className="flex gap-2 mb-2">
                    <input
                      type="text"
                      value={keyword}
                      onChange={(e) => updateKeyword('rolimons', 'keywords', index, e.target.value)}
                      className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                      placeholder="例如: brainrot"
                    />
                    <button
                      onClick={() => removeKeyword('rolimons', 'keywords', index)}
                      className="px-4 py-2 bg-red-100 text-red-700 rounded-lg hover:bg-red-200"
                    >
                      删除
                    </button>
                  </div>
                ))}
                <button
                  onClick={() => addKeyword('rolimons', 'keywords')}
                  className="mt-2 px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200"
                >
                  + 添加关键词
                </button>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    最小增长率（倍数）
                  </label>
                  <input
                    type="number"
                    step="0.1"
                    value={config.rolimons.min_growth_rate}
                    onChange={(e) => updateConfig(['rolimons', 'min_growth_rate'], parseFloat(e.target.value) || 0)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                  />
                  <p className="text-xs text-gray-500 mt-1">
                    例如: 2.0 = 200%, 5.0 = 500%
                  </p>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    最小在线人数
                  </label>
                  <input
                    type="number"
                    value={config.rolimons.min_players}
                    onChange={(e) => updateConfig(['rolimons', 'min_players'], parseInt(e.target.value) || 0)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                  />
                </div>
              </div>
            </div>
          )}
        </div>

        {/* TikTok Roblox 配置 */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-semibold">TikTok Roblox 监控</h2>
            <label className="flex items-center">
              <input
                type="checkbox"
                checked={config.tiktok_roblox.enabled}
                onChange={(e) => updateConfig(['tiktok_roblox', 'enabled'], e.target.checked)}
                className="mr-2 w-5 h-5"
              />
              <span>启用</span>
            </label>
          </div>

          {config.tiktok_roblox.enabled && (
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  搜索关键词
                </label>
                {config.tiktok_roblox.search_keywords.map((keyword, index) => (
                  <div key={index} className="flex gap-2 mb-2">
                    <input
                      type="text"
                      value={keyword}
                      onChange={(e) => updateKeyword('tiktok_roblox', 'search_keywords', index, e.target.value)}
                      className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                      placeholder="例如: roblox codes"
                    />
                    <button
                      onClick={() => removeKeyword('tiktok_roblox', 'search_keywords', index)}
                      className="px-4 py-2 bg-red-100 text-red-700 rounded-lg hover:bg-red-200"
                    >
                      删除
                    </button>
                  </div>
                ))}
                <button
                  onClick={() => addKeyword('tiktok_roblox', 'search_keywords')}
                  className="mt-2 px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200"
                >
                  + 添加搜索关键词
                </button>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  游戏关键词过滤
                </label>
                {config.tiktok_roblox.game_keywords.map((keyword, index) => (
                  <div key={index} className="flex gap-2 mb-2">
                    <input
                      type="text"
                      value={keyword}
                      onChange={(e) => updateKeyword('tiktok_roblox', 'game_keywords', index, e.target.value)}
                      className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                      placeholder="例如: brainrot"
                    />
                    <button
                      onClick={() => removeKeyword('tiktok_roblox', 'game_keywords', index)}
                      className="px-4 py-2 bg-red-100 text-red-700 rounded-lg hover:bg-red-200"
                    >
                      删除
                    </button>
                  </div>
                ))}
                <button
                  onClick={() => addKeyword('tiktok_roblox', 'game_keywords')}
                  className="mt-2 px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200"
                >
                  + 添加游戏关键词
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Google Trends 配置 */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-semibold">Google Trends 监控</h2>
            <label className="flex items-center">
              <input
                type="checkbox"
                checked={config.google_trends.enabled}
                onChange={(e) => updateConfig(['google_trends', 'enabled'], e.target.checked)}
                className="mr-2 w-5 h-5"
              />
              <span>启用</span>
            </label>
          </div>

          {config.google_trends.enabled && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                基础关键词
              </label>
              {config.google_trends.base_keywords.map((keyword, index) => (
                <div key={index} className="flex gap-2 mb-2">
                  <input
                    type="text"
                    value={keyword}
                    onChange={(e) => updateKeyword('google_trends', 'base_keywords', index, e.target.value)}
                    className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                    placeholder="例如: roblox codes"
                  />
                  <button
                    onClick={() => removeKeyword('google_trends', 'base_keywords', index)}
                    className="px-4 py-2 bg-red-100 text-red-700 rounded-lg hover:bg-red-200"
                  >
                    删除
                  </button>
                </div>
              ))}
              <button
                onClick={() => addKeyword('google_trends', 'base_keywords')}
                className="mt-2 px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200"
              >
                + 添加基础关键词
              </button>
            </div>
          )}
        </div>

        {/* 保存按钮 */}
        <div className="flex justify-end gap-4">
          <button
            onClick={() => router.push('/')}
            className="px-6 py-3 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200"
          >
            取消
          </button>
          <button
            onClick={handleSave}
            disabled={saving}
            className={`
              px-6 py-3 rounded-lg font-medium transition-colors
              ${saving
                ? 'bg-gray-300 cursor-not-allowed'
                : 'bg-primary-600 hover:bg-primary-700 text-white'
              }
            `}
          >
            {saving ? '保存中...' : '保存配置'}
          </button>
        </div>

        {message && (
          <div className={`mt-4 p-4 rounded-lg ${
            message.type === 'success' ? 'bg-green-50 text-green-800' : 'bg-red-50 text-red-800'
          }`}>
            {message.text}
          </div>
        )}
      </div>
    </main>
  )
}




