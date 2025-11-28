import { notFound } from 'next/navigation'
import Link from 'next/link'
import { readFile } from 'fs/promises'
import { join } from 'path'
import { format } from 'date-fns'
import AddGameForm from '@/components/AddGameForm'

// ISR: 每60秒重新验证
export const revalidate = 60

interface Game {
  name: string
  slug: string
  trend_score: number
  players?: number
  change_24h?: number
  sources: string[]
  urls?: string[]
  codes?: string[]
  detected_at?: string
  last_updated?: string
}

async function getGame(slug: string): Promise<Game | null> {
  try {
    const dataPath = join(process.cwd(), '..', 'data', 'roblox_games.json')
    const fileContent = await readFile(dataPath, 'utf-8')
    const data = JSON.parse(fileContent)
    const game = data.games?.find((g: Game) => g.slug === slug)
    return game || null
  } catch (error) {
    return null
  }
}

export async function generateStaticParams() {
  try {
    const dataPath = join(process.cwd(), '..', 'data', 'roblox_games.json')
    const fileContent = await readFile(dataPath, 'utf-8')
    const data = JSON.parse(fileContent)
    return (data.games || []).map((game: Game) => ({
      slug: game.slug,
    }))
  } catch (error) {
    return []
  }
}

export default async function GamePage({
  params,
}: {
  params: { slug: string }
}) {
  const game = await getGame(params.slug)

  if (!game) {
    notFound()
  }

  return (
    <main className="min-h-screen p-8 bg-gray-50">
      <div className="max-w-4xl mx-auto">
        <Link
          href="/"
          className="text-primary-600 hover:text-primary-700 mb-4 inline-block"
        >
          ← 返回列表
        </Link>

        <div className="bg-white rounded-lg shadow-md p-8">
          <h1 className="text-3xl font-bold mb-6">{game.name}</h1>

          {/* 游戏信息 */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
            {game.trend_score > 0 && (
              <div className="bg-blue-50 p-4 rounded-lg">
                <p className="text-sm text-gray-600 mb-1">趋势分数</p>
                <p className="text-2xl font-bold text-blue-600">
                  {game.trend_score.toFixed(2)}
                </p>
              </div>
            )}

            {game.players && (
              <div className="bg-green-50 p-4 rounded-lg">
                <p className="text-sm text-gray-600 mb-1">在线人数</p>
                <p className="text-2xl font-bold text-green-600">
                  {game.players.toLocaleString()}
                </p>
              </div>
            )}

            {game.change_24h && (
              <div className="bg-purple-50 p-4 rounded-lg">
                <p className="text-sm text-gray-600 mb-1">24h变化</p>
                <p className={`text-2xl font-bold ${
                  game.change_24h > 0 ? 'text-green-600' : 'text-red-600'
                }`}>
                  {game.change_24h > 0 ? '+' : ''}
                  {(game.change_24h * 100).toFixed(1)}%
                </p>
              </div>
            )}

            <div className="bg-gray-50 p-4 rounded-lg">
              <p className="text-sm text-gray-600 mb-1">来源</p>
              <p className="text-lg font-semibold text-gray-700">
                {game.sources.length}
              </p>
            </div>
          </div>

          {/* Codes 部分 */}
          <div className="mb-8">
            <h2 className="text-2xl font-semibold mb-4">游戏 Codes</h2>
            
            {game.codes && game.codes.length > 0 ? (
              <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
                {game.codes.map((code, index) => (
                  <div
                    key={index}
                    className="bg-gray-50 border border-gray-200 rounded-lg p-4 text-center"
                  >
                    <code className="text-lg font-mono font-bold text-primary-600">
                      {code}
                    </code>
                  </div>
                ))}
              </div>
            ) : (
              <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
                <p className="text-yellow-800">暂无 Codes，请添加</p>
              </div>
            )}

            {/* 添加 Codes 表单 */}
            <div className="mt-6">
              <AddGameForm gameSlug={game.slug} gameName={game.name} />
            </div>
          </div>

          {/* 链接 */}
          {game.urls && game.urls.length > 0 && (
            <div className="mb-8">
              <h2 className="text-2xl font-semibold mb-4">相关链接</h2>
              <div className="space-y-2">
                {game.urls.map((url, index) => (
                  <a
                    key={index}
                    href={url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="block text-primary-600 hover:text-primary-700 hover:underline"
                  >
                    {url}
                  </a>
                ))}
              </div>
            </div>
          )}

          {/* 元数据 */}
          <div className="border-t border-gray-200 pt-4 mt-8">
            <div className="flex flex-wrap gap-4 text-sm text-gray-600">
              {game.detected_at && (
                <div>
                  <span className="font-medium">检测时间:</span>{' '}
                  {format(new Date(game.detected_at), 'yyyy-MM-dd HH:mm:ss')}
                </div>
              )}
              {game.last_updated && (
                <div>
                  <span className="font-medium">最后更新:</span>{' '}
                  {format(new Date(game.last_updated), 'yyyy-MM-dd HH:mm:ss')}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </main>
  )
}

