import { NextResponse } from 'next/server'
import { readFile } from 'fs/promises'
import { join } from 'path'

const PROJECT_ROOT = join(process.cwd(), '..')
const DATA_FILE = join(PROJECT_ROOT, 'data', 'niche_opportunities.json')

export async function GET() {
  try {
    // 从本地数据文件读取（选品机会会保存到这里）
    try {
      const fileContent = await readFile(DATA_FILE, 'utf-8')
      const data = JSON.parse(fileContent)
      return NextResponse.json({
        success: true,
        opportunities: data.opportunities || [],
        last_updated: data.last_updated,
      })
    } catch (e: any) {
      // 文件不存在，返回空列表
      if (e.code === 'ENOENT') {
        return NextResponse.json({
          success: true,
          opportunities: [],
          last_updated: null,
        })
      }
      throw e
    }
  } catch (error: any) {
    console.error('获取选品机会失败:', error)
    return NextResponse.json(
      { success: false, error: error.message },
      { status: 500 }
    )
  }
}

