import { NextResponse } from 'next/server'
import { exec } from 'child_process'
import { promisify } from 'util'
import { readFile } from 'fs/promises'
import { join } from 'path'

const execAsync = promisify(exec)
const PROJECT_ROOT = join(process.cwd(), '..')

export async function POST(request: Request) {
  try {
    const body = await request.json()
    const type = body.type || 'games' // games, memes
    
    let scriptPath = ''
    let dataFile = ''
    
    if (type === 'games' || type === 'roblox') {
      scriptPath = join(PROJECT_ROOT, 'roblox_monitor_cli.py')
      dataFile = join(PROJECT_ROOT, 'data', 'roblox_games.json')
    } else if (type === 'memes' || type === 'meme') {
      scriptPath = join(PROJECT_ROOT, 'meme_radar_cli.py')
      dataFile = join(PROJECT_ROOT, 'data', 'meme_radar.json')
    } else {
      scriptPath = join(PROJECT_ROOT, 'main.py')
      dataFile = join(PROJECT_ROOT, 'data', 'trends.json')
    }
    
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
    
    // 执行 Python 脚本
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
    try {
      const fileContent = await readFile(dataFile, 'utf-8')
      const data = JSON.parse(fileContent)
      
      return NextResponse.json({
        success: true,
        message: '查询完成',
        data,
      })
    } catch (e) {
      return NextResponse.json(
        { success: false, error: '无法读取生成的数据文件' },
        { status: 500 }
      )
    }
  } catch (error: any) {
    console.error('触发监控失败:', error)
    return NextResponse.json(
      { success: false, error: error.message },
      { status: 500 }
    )
  }
}


