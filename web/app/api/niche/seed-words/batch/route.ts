import { NextResponse } from 'next/server'
import { readFile, writeFile } from 'fs/promises'
import { join } from 'path'

const PROJECT_ROOT = join(process.cwd(), '..')
const CONFIG_PATH = join(PROJECT_ROOT, 'config.yaml')

export async function POST(request: Request) {
  try {
    const body = await request.json()
    const { words } = body

    if (!words || !Array.isArray(words) || words.length === 0) {
      return NextResponse.json(
        { success: false, error: '词根列表不能为空' },
        { status: 400 }
      )
    }

    // 读取现有配置
    const yaml = require('js-yaml')
    let config: any = {}
    try {
      const fileContent = await readFile(CONFIG_PATH, 'utf-8')
      config = yaml.load(fileContent)
    } catch (e: any) {
      if (e.code !== 'ENOENT') {
        throw e
      }
    }

    // 确保 niche_hunter 配置存在
    if (!config.niche_hunter) {
      config.niche_hunter = {}
    }
    if (!config.niche_hunter.seed_words) {
      config.niche_hunter.seed_words = []
    }

    // 去重并添加新词根
    const existingWords = new Set(config.niche_hunter.seed_words.map((w: string) => w.toLowerCase()))
    let addedCount = 0

    for (const word of words) {
      const wordTrimmed = word.trim()
      if (wordTrimmed && !existingWords.has(wordTrimmed.toLowerCase())) {
        config.niche_hunter.seed_words.push(wordTrimmed)
        existingWords.add(wordTrimmed.toLowerCase())
        addedCount++
      }
    }

    // 保存配置
    const yamlContent = yaml.dump(config, {
      indent: 2,
      lineWidth: -1,
      allowUnicode: true,
    })
    await writeFile(CONFIG_PATH, yamlContent, 'utf-8')

    return NextResponse.json({
      success: true,
      message: '批量添加成功',
      added_count: addedCount,
      total_count: config.niche_hunter.seed_words.length,
    })
  } catch (error: any) {
    console.error('批量添加词根失败:', error)
    return NextResponse.json(
      { success: false, error: error.message },
      { status: 500 }
    )
  }
}

