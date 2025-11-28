'use client'

import { useState } from 'react'
import Link from 'next/link'
import { format } from 'date-fns'

interface Game {
  name: string
  slug: string
  trend_score: number
  players?: number
  change_24h?: number
  sources: string[]
  urls?: string[]
  detected_at?: string
  last_updated?: string
}

interface GamesListProps {
  games: Game[]
  loading: boolean
  onRefresh: () => void
}

export default function GamesList({ games, loading, onRefresh }: GamesListProps) {
  const [sortBy, setSortBy] = useState<'trend_score' | 'players' | 'change_24h'>('trend_score')

  const sortedGames = [...games].sort((a, b) => {
    if (sortBy === 'trend_score') {
      return (b.trend_score || 0) - (a.trend_score || 0)
    } else if (sortBy === 'players') {
      return (b.players || 0) - (a.players || 0)
    } else {
      return (b.change_24h || 0) - (a.change_24h || 0)
    }
  })

  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow-md p-8 text-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
        <p className="mt-4 text-gray-600">加载中...</p>
      </div>
    )
  }

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-semibold">发现的游戏 ({games.length})</h2>
        
        <div className="flex gap-4">
          <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value as any)}
            className="px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option value="trend_score">按趋势分数</option>
            <option value="players">按在线人数</option>
            <option value="change_24h">按增长率</option>
          </select>
          
          <button
            onClick={onRefresh}
            className="px-4 py-2 bg-gray-100 hover:bg-gray-200 rounded-lg transition-colors"
          >
            刷新
          </button>
        </div>
      </div>

      {sortedGames.length === 0 ? (
        <div className="text-center py-12 text-gray-500">
          <p>暂无游戏数据</p>
          <p className="text-sm mt-2">点击"立即监控"开始监控</p>
        </div>
      ) : (
        <div className="grid gap-4">
          {sortedGames.map((game, index) => (
            <div
              key={game.slug}
              className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow"
            >
              <div className="flex justify-between items-start">
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-2">
                    <span className="text-2xl font-bold text-gray-400">#{index + 1}</span>
                    <Link
                      href={`/games/${game.slug}`}
                      className="text-xl font-semibold text-primary-600 hover:text-primary-700"
                    >
                      {game.name}
                    </Link>
                  </div>
                  
                  <div className="flex flex-wrap gap-4 text-sm text-gray-600">
                    {game.trend_score > 0 && (
                      <div>
                        <span className="font-medium">趋势分数:</span>{' '}
                        <span className="text-primary-600 font-semibold">
                          {game.trend_score.toFixed(2)}
                        </span>
                      </div>
                    )}
                    
                    {game.players && (
                      <div>
                        <span className="font-medium">在线人数:</span>{' '}
                        <span className="text-green-600 font-semibold">
                          {game.players.toLocaleString()}
                        </span>
                      </div>
                    )}
                    
                    {game.change_24h && (
                      <div>
                        <span className="font-medium">24h变化:</span>{' '}
                        <span className={`font-semibold ${
                          game.change_24h > 0 ? 'text-green-600' : 'text-red-600'
                        }`}>
                          {game.change_24h > 0 ? '+' : ''}
                          {(game.change_24h * 100).toFixed(1)}%
                        </span>
                      </div>
                    )}
                  </div>
                  
                  <div className="mt-2 flex items-center gap-2">
                    <span className="text-xs text-gray-500">来源:</span>
                    {game.sources.map((source) => (
                      <span
                        key={source}
                        className="px-2 py-1 bg-gray-100 text-gray-700 text-xs rounded"
                      >
                        {source}
                      </span>
                    ))}
                  </div>
                  
                  {game.detected_at && (
                    <p className="text-xs text-gray-400 mt-2">
                      检测时间: {format(new Date(game.detected_at), 'yyyy-MM-dd HH:mm:ss')}
                    </p>
                  )}
                </div>
                
                <div className="ml-4">
                  <Link
                    href={`/games/${game.slug}`}
                    className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
                  >
                    查看详情
                  </Link>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}




