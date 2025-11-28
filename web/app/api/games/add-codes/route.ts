import { NextResponse } from 'next/server'
import { readFile, writeFile } from 'fs/promises'
import { join } from 'path'

export async function POST(request: Request) {
  try {
    const { slug, codes } = await request.json()

    if (!slug || !Array.isArray(codes) || codes.length === 0) {
      return NextResponse.json(
        { success: false, error: '参数错误' },
        { status: 400 }
      )
    }

    // 读取游戏数据
    const dataPath = join(process.cwd(), '..', 'data', 'roblox_games.json')
    
    let data: any = { games: [] }
    try {
      const fileContent = await readFile(dataPath, 'utf-8')
      data = JSON.parse(fileContent)
    } catch (error: any) {
      if (error.code !== 'ENOENT') {
        throw error
      }
    }

    // 查找游戏
    const gameIndex = data.games.findIndex((g: any) => g.slug === slug)
    
    if (gameIndex === -1) {
      return NextResponse.json(
        { success: false, error: '游戏不存在' },
        { status: 404 }
      )
    }

    // 添加 Codes
    const game = data.games[gameIndex]
    if (!game.codes) {
      game.codes = []
    }
    
    // 合并 Codes（去重）
    const existingCodes = new Set(game.codes)
    codes.forEach((code: string) => {
      if (code && !existingCodes.has(code)) {
        game.codes.push(code)
        existingCodes.add(code)
      }
    })

    game.last_updated = new Date().toISOString()

    // 保存文件
    await writeFile(dataPath, JSON.stringify(data, null, 2), 'utf-8')

    return NextResponse.json({
      success: true,
      message: 'Codes 添加成功',
    })
  } catch (error: any) {
    console.error('添加 Codes 失败:', error)
    return NextResponse.json(
      { success: false, error: error.message },
      { status: 500 }
    )
  }
}




