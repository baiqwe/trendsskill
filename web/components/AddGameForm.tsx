'use client'

import { useState } from 'react'

interface AddGameFormProps {
  gameSlug: string
  gameName: string
}

export default function AddGameForm({ gameSlug, gameName }: AddGameFormProps) {
  const [codes, setCodes] = useState('')
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState<{ type: 'success' | 'error', text: string } | null>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setMessage(null)

    try {
      const codesArray = codes
        .split(',')
        .map(c => c.trim())
        .filter(c => c.length > 0)

      const res = await fetch('/api/games/add-codes', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          slug: gameSlug,
          codes: codesArray,
        }),
      })

      const data = await res.json()

      if (data.success) {
        setMessage({ type: 'success', text: 'Codes 添加成功！' })
        setCodes('')
        // 刷新页面
        setTimeout(() => {
          window.location.reload()
        }, 1500)
      } else {
        setMessage({ type: 'error', text: data.error || '添加失败' })
      }
    } catch (error) {
      setMessage({ type: 'error', text: '网络错误，请重试' })
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="bg-gray-50 border border-gray-200 rounded-lg p-4">
      <h3 className="text-lg font-semibold mb-3">添加 Codes</h3>
      
      <div className="mb-4">
        <label htmlFor="codes" className="block text-sm font-medium text-gray-700 mb-2">
          Codes（用逗号分隔）
        </label>
        <input
          id="codes"
          type="text"
          value={codes}
          onChange={(e) => setCodes(e.target.value)}
          placeholder="CODE1, CODE2, SECRET77"
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
          disabled={loading}
        />
        <p className="text-xs text-gray-500 mt-1">
          例如: CODE1, CODE2, SECRET77
        </p>
      </div>

      <button
        type="submit"
        disabled={loading || !codes.trim()}
        className={`
          px-6 py-2 rounded-lg font-medium transition-colors
          ${loading || !codes.trim()
            ? 'bg-gray-300 cursor-not-allowed'
            : 'bg-primary-600 hover:bg-primary-700 text-white'
          }
        `}
      >
        {loading ? '添加中...' : '添加 Codes'}
      </button>

      {message && (
        <div className={`mt-3 p-3 rounded-lg ${
          message.type === 'success' ? 'bg-green-50 text-green-800' : 'bg-red-50 text-red-800'
        }`}>
          {message.text}
        </div>
      )}
    </form>
  )
}




