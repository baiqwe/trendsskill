import { NextResponse } from 'next/server'
import { exec } from 'child_process'
import { promisify } from 'util'
import { readFile } from 'fs/promises'
import { join } from 'path'

const execAsync = promisify(exec)
const PROJECT_ROOT = join(process.cwd(), '..')
const DATA_FILE = join(PROJECT_ROOT, 'data', 'roblox_games.json')

async function runQuery(force: boolean = false) {
  // 检查缓存（5分钟内有效）
  if (!force) {
    try {
      const fileContent = await readFile(DATA_FILE, 'utf-8')
      const data = JSON.parse(fileContent)
      const lastUpdated = new Date(data.last_updated || 0)
      const ageMinutes = (Date.now() - lastUpdated.getTime()) / 1000 / 60
      
      if (ageMinutes < 5) {
        return { success: true, data, cached: true }
      }
    } catch (e) {
      // 文件不存在，继续执行
    }
  }
  
  // 执行 Python 脚本
  try {
    const scriptPath = join(PROJECT_ROOT, 'roblox_monitor_cli.py')
    const configPath = join(PROJECT_ROOT, 'config.yaml')
    const venvPython = join(PROJECT_ROOT, 'venv', 'bin', 'python3')
    const systemPython = 'python3'
    
    // 优先使用虚拟环境的 Python
    let pythonCmd = systemPython
    try {
      const { access } = await import('fs/promises')
      await access(venvPython)
      pythonCmd = venvPython
    } catch (e) {
      // 虚拟环境不存在，使用系统 Python
    }
    
    await execAsync(`${pythonCmd} ${scriptPath} --config ${configPath} --once`, {
      cwd: PROJECT_ROOT,
      maxBuffer: 10 * 1024 * 1024,
      env: {
        ...process.env,
        PATH: `${join(PROJECT_ROOT, 'venv', 'bin')}:${process.env.PATH}`,
      },
    })
    
    // 等待文件写入
    await new Promise(resolve => setTimeout(resolve, 2000))
    
    // 读取结果
    const fileContent = await readFile(DATA_FILE, 'utf-8')
    const data = JSON.parse(fileContent)
    return { success: true, data, cached: false }
  } catch (error: any) {
    // 如果执行失败，尝试返回缓存
    try {
      const fileContent = await readFile(DATA_FILE, 'utf-8')
      const data = JSON.parse(fileContent)
      return { success: true, data, cached: true, warning: '使用缓存数据' }
    } catch (e) {
      return { success: false, error: error.message }
    }
  }
}

export async function GET(request: Request) {
  try {
    const { searchParams } = new URL(request.url)
    const force = searchParams.get('force') === 'true'
    
    const result = await runQuery(force)
    
    if (result.success) {
      return NextResponse.json({
        success: true,
        games: result.data.games || [],
        last_updated: result.data.last_updated,
        cached: result.cached || false,
      })
    } else {
      return NextResponse.json(
        { success: false, error: result.error || '查询失败' },
        { status: 500 }
      )
    }
  } catch (error: any) {
    console.error('查询失败:', error)
    return NextResponse.json(
      { success: false, error: error.message },
      { status: 500 }
    )
  }
}


