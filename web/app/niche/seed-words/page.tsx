'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'

interface SeedWord {
  id?: string
  word: string
  enabled: boolean
}

export default function SeedWordsPage() {
  const [seedWords, setSeedWords] = useState<SeedWord[]>([])
  const [loading, setLoading] = useState(true)
  const [newWord, setNewWord] = useState('')
  const [batchWords, setBatchWords] = useState('')
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    fetchSeedWords()
  }, [])

  const fetchSeedWords = async () => {
    try {
      setLoading(true)
      const res = await fetch('/api/niche/seed-words')
      const data = await res.json()
      if (data.success) {
        // 转换为 SeedWord 格式
        const words = (data.seed_words || []).map((word: string) => ({
          word,
          enabled: true,
        }))
        setSeedWords(words)
      }
      setLoading(false)
    } catch (error) {
      console.error('获取词根失败:', error)
      setLoading(false)
    }
  }

  const addSeedWord = async () => {
    if (!newWord.trim()) return

    try {
      setSaving(true)
      const res = await fetch('/api/niche/seed-words', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          word: newWord.trim(),
          enabled: true,
        }),
      })

      const data = await res.json()
      if (data.success) {
        setNewWord('')
        await fetchSeedWords()
      } else {
        alert(`添加失败: ${data.error || '未知错误'}`)
      }
    } catch (error) {
      console.error('添加词根失败:', error)
      alert('添加词根失败')
    } finally {
      setSaving(false)
    }
  }

  const toggleSeedWord = async (word: string, enabled: boolean) => {
    try {
      const res = await fetch('/api/niche/seed-words', {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          word,
          enabled: !enabled,
        }),
      })

      const data = await res.json()
      if (data.success) {
        await fetchSeedWords()
      }
    } catch (error) {
      console.error('更新词根失败:', error)
    }
  }

  const deleteSeedWord = async (word: string) => {
    if (!confirm(`确定要删除词根 "${word}" 吗？`)) return

    try {
      const res = await fetch('/api/niche/seed-words', {
        method: 'DELETE',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ word }),
      })

      const data = await res.json()
      if (data.success) {
        await fetchSeedWords()
      }
    } catch (error) {
      console.error('删除词根失败:', error)
    }
  }

  const addBatchWords = async () => {
    if (!batchWords.trim()) return

    try {
      setSaving(true)
      // 解析批量词根（每行一个，去除空行和前后空格）
      const words = batchWords
        .split('\n')
        .map(w => w.trim())
        .filter(w => w.length > 0)
        .filter((w, i, arr) => arr.indexOf(w) === i) // 去重

      if (words.length === 0) {
        alert('没有有效的词根')
        setSaving(false)
        return
      }

      // 批量添加
      const res = await fetch('/api/niche/seed-words/batch', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ words }),
      })

      const data = await res.json()
      if (data.success) {
        setBatchWords('')
        await fetchSeedWords()
        alert(`成功添加 ${data.added_count || words.length} 个词根`)
      } else {
        alert(`添加失败: ${data.error || '未知错误'}`)
      }
    } catch (error) {
      console.error('批量添加词根失败:', error)
      alert('批量添加词根失败')
    } finally {
      setSaving(false)
    }
  }

  if (loading) {
    return (
      <main className="min-h-screen p-8 bg-gray-50">
        <div className="max-w-4xl mx-auto">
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
      <div className="max-w-4xl mx-auto">
        <div className="mb-6">
          <Link
            href="/niche"
            className="text-primary-600 hover:text-primary-700 mb-4 inline-block"
          >
            ← 返回选品页面
          </Link>
          <h1 className="text-3xl font-bold">词根配置管理</h1>
          <p className="text-gray-600 mt-2">管理用于选品的词根列表</p>
        </div>

        {/* Add New Word */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <h2 className="text-xl font-semibold mb-4">添加新词根</h2>
          
          {/* 单个添加 */}
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">单个添加</label>
            <div className="flex gap-4">
              <input
                type="text"
                value={newWord}
                onChange={(e) => setNewWord(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && addSeedWord()}
                placeholder="例如: AI Generator"
                className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
              <button
                onClick={addSeedWord}
                disabled={saving || !newWord.trim()}
                className={`
                  px-6 py-2 rounded-lg font-medium transition-colors
                  ${saving || !newWord.trim()
                    ? 'bg-gray-300 cursor-not-allowed'
                    : 'bg-primary-600 hover:bg-primary-700 text-white'
                  }
                `}
              >
                {saving ? '添加中...' : '添加'}
              </button>
            </div>
          </div>

          {/* 批量添加 */}
          <div className="border-t pt-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              批量添加（每行一个词根，支持粘贴）
            </label>
            <textarea
              value={batchWords}
              onChange={(e) => setBatchWords(e.target.value)}
              placeholder="例如：&#10;AI Generator&#10;Image Converter&#10;Text Formatter&#10;Video Converter"
              rows={6}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 font-mono text-sm"
            />
            <div className="mt-2 flex items-center justify-between">
              <p className="text-sm text-gray-500">
                已输入 {batchWords.split('\n').filter(w => w.trim()).length} 个词根
              </p>
              <button
                onClick={addBatchWords}
                disabled={saving || !batchWords.trim()}
                className={`
                  px-6 py-2 rounded-lg font-medium transition-colors
                  ${saving || !batchWords.trim()
                    ? 'bg-gray-300 cursor-not-allowed'
                    : 'bg-green-600 hover:bg-green-700 text-white'
                  }
                `}
              >
                {saving ? '添加中...' : '批量添加'}
              </button>
            </div>
          </div>
        </div>

        {/* Seed Words List */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-xl font-semibold mb-4">词根列表 ({seedWords.length})</h2>
          
          {seedWords.length === 0 ? (
            <div className="text-center py-12 text-gray-500">
              <p>暂无词根，请添加</p>
            </div>
          ) : (
            <div className="space-y-2">
              {seedWords.map((item, index) => (
                <div
                  key={index}
                  className="flex items-center justify-between p-4 border border-gray-200 rounded-lg hover:bg-gray-50"
                >
                  <div className="flex items-center gap-4">
                    <span className="text-gray-400">#{index + 1}</span>
                    <span className="font-medium text-gray-900">{item.word}</span>
                    <span className={`px-2 py-1 text-xs rounded ${
                      item.enabled
                        ? 'bg-green-100 text-green-700'
                        : 'bg-gray-100 text-gray-700'
                    }`}>
                      {item.enabled ? '启用' : '停用'}
                    </span>
                  </div>
                  
                  <div className="flex gap-2">
                    <button
                      onClick={() => toggleSeedWord(item.word, item.enabled)}
                      className={`px-4 py-2 rounded-lg text-sm transition-colors ${
                        item.enabled
                          ? 'bg-yellow-100 text-yellow-700 hover:bg-yellow-200'
                          : 'bg-green-100 text-green-700 hover:bg-green-200'
                      }`}
                    >
                      {item.enabled ? '停用' : '启用'}
                    </button>
                    <button
                      onClick={() => deleteSeedWord(item.word)}
                      className="px-4 py-2 bg-red-100 text-red-700 rounded-lg text-sm hover:bg-red-200 transition-colors"
                    >
                      删除
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </main>
  )
}


