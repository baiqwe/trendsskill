import { NextResponse } from 'next/server'
import { readFile, writeFile } from 'fs/promises'
import { join } from 'path'
import { exec } from 'child_process'
import { promisify } from 'util'

const execAsync = promisify(exec)
const PROJECT_ROOT = join(process.cwd(), '..')
const CONFIG_PATH = join(PROJECT_ROOT, 'config.yaml')

async function getPythonCommand(): Promise<string> {
  const venvPython = join(PROJECT_ROOT, 'venv', 'bin', 'python3')
  try {
    const { access } = await import('fs/promises')
    await access(venvPython)
    return venvPython
  } catch {
    return 'python3'
  }
}

export async function GET() {
  try {
    // 从配置文件读取词根
    try {
      const yaml = require('js-yaml')
      const fileContent = await readFile(CONFIG_PATH, 'utf-8')
      const config = yaml.load(fileContent)
      const seedWords = config.niche_hunter?.seed_words || []
      
      return NextResponse.json({
        success: true,
        seed_words: seedWords,
      })
    } catch (e: any) {
      if (e.code === 'ENOENT') {
        return NextResponse.json({
          success: true,
          seed_words: [],
        })
      }
      throw e
    }
  } catch (error: any) {
    console.error('获取词根失败:', error)
    return NextResponse.json(
      { success: false, error: error.message },
      { status: 500 }
    )
  }
}

export async function POST(request: Request) {
  try {
    const body = await request.json()
    const { word, enabled } = body

    if (!word || !word.trim()) {
      return NextResponse.json(
        { success: false, error: '词根不能为空' },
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

    // 检查是否已存在
    const existingIndex = config.niche_hunter.seed_words.indexOf(word.trim())
    if (existingIndex === -1) {
      // 添加新词根
      config.niche_hunter.seed_words.push(word.trim())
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
      message: '词根添加成功',
    })
  } catch (error: any) {
    console.error('添加词根失败:', error)
    return NextResponse.json(
      { success: false, error: error.message },
      { status: 500 }
    )
  }
}

export async function PUT(request: Request) {
  try {
    const body = await request.json()
    const { word, enabled } = body

    // 读取配置并更新（这里只是示例，实际应该更新飞书表格或配置文件）
    return NextResponse.json({
      success: true,
      message: '词根状态已更新',
    })
  } catch (error: any) {
    return NextResponse.json(
      { success: false, error: error.message },
      { status: 500 }
    )
  }
}

export async function DELETE(request: Request) {
  try {
    const body = await request.json()
    const { word } = body

    // 读取配置
    const yaml = require('js-yaml')
    const fileContent = await readFile(CONFIG_PATH, 'utf-8')
    const config = yaml.load(fileContent)

    // 删除词根
    if (config.niche_hunter?.seed_words) {
      config.niche_hunter.seed_words = config.niche_hunter.seed_words.filter(
        (w: string) => w !== word
      )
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
      message: '词根已删除',
    })
  } catch (error: any) {
    return NextResponse.json(
      { success: false, error: error.message },
      { status: 500 }
    )
  }
}
