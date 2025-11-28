import { NextResponse } from 'next/server'
import { exec } from 'child_process'
import { promisify } from 'util'
import { join } from 'path'
import { readFile } from 'fs/promises'

const execAsync = promisify(exec)
const PROJECT_ROOT = join(process.cwd(), '..')

// 运行 Python 脚本并返回结果
async function runPythonScript(scriptName: string, args: string[] = []): Promise<any> {
  try {
    const scriptPath = join(PROJECT_ROOT, scriptName)
    const configPath = join(PROJECT_ROOT, 'config.yaml')
    
    const command = `python3 ${scriptPath} --config ${configPath} ${args.join(' ')}`
    
    const { stdout, stderr } = await execAsync(command, {
      cwd: PROJECT_ROOT,
      maxBuffer: 10 * 1024 * 1024, // 10MB
    })
    
    if (stderr && !stderr.includes('INFO')) {
      console.error('Python 脚本错误:', stderr)
    }
    
    return { success: true, output: stdout }
  } catch (error: any) {
    console.error('执行 Python 脚本失败:', error)
    return { success: false, error: error.message, stderr: error.stderr }
  }
}

// 解析 Python 脚本的输出（JSON 格式）
async function getScriptResult(scriptName: string, outputParser?: (output: string) => any): Promise<any> {
  try {
    // 先尝试读取数据文件（缓存）
    const dataFile = scriptName.includes('roblox') 
      ? join(PROJECT_ROOT, 'data', 'roblox_games.json')
      : join(PROJECT_ROOT, 'data', 'meme_radar.json')
    
    try {
      const fileContent = await readFile(dataFile, 'utf-8')
      const data = JSON.parse(fileContent)
      const lastUpdated = new Date(data.last_updated || 0)
      const now = new Date()
      const ageMinutes = (now.getTime() - lastUpdated.getTime()) / 1000 / 60
      
      // 如果数据在 5 分钟内，直接返回缓存
      if (ageMinutes < 5) {
        return { success: true, data, cached: true }
      }
    } catch (e) {
      // 文件不存在或读取失败，继续执行脚本
    }
    
    // 执行脚本获取最新数据
    const result = await runPythonScript(scriptName, ['--once'])
    
    if (!result.success) {
      // 如果执行失败，尝试返回缓存数据
      try {
        const fileContent = await readFile(dataFile, 'utf-8')
        const data = JSON.parse(fileContent)
        return { success: true, data, cached: true, warning: '使用缓存数据' }
      } catch (e) {
        return { success: false, error: result.error || '执行失败' }
      }
    }
    
    // 解析输出或读取生成的文件
    if (outputParser) {
      const parsed = outputParser(result.output)
      return { success: true, data: parsed }
    } else {
      // 读取生成的数据文件
      try {
        const fileContent = await readFile(dataFile, 'utf-8')
        const data = JSON.parse(fileContent)
        return { success: true, data, cached: false }
      } catch (e) {
        return { success: false, error: '无法读取生成的数据文件' }
      }
    }
  } catch (error: any) {
    console.error('获取结果失败:', error)
    return { success: false, error: error.message }
  }
}

export async function GET(request: Request) {
  try {
    const { searchParams } = new URL(request.url)
    const type = searchParams.get('type') || 'games' // games, memes, trends
    
    let scriptName = ''
    let dataFile = ''
    
    if (type === 'games' || type === 'roblox') {
      scriptName = 'roblox_monitor_cli.py'
      dataFile = join(PROJECT_ROOT, 'data', 'roblox_games.json')
    } else if (type === 'memes' || type === 'meme') {
      scriptName = 'meme_radar_cli.py'
      dataFile = join(PROJECT_ROOT, 'data', 'meme_radar.json')
    } else {
      scriptName = 'main.py'
      dataFile = join(PROJECT_ROOT, 'data', 'trends.json')
    }
    
    // 检查是否有缓存数据
    try {
      const fileContent = await readFile(dataFile, 'utf-8')
      const data = JSON.parse(fileContent)
      const lastUpdated = new Date(data.last_updated || 0)
      const now = new Date()
      const ageMinutes = (now.getTime() - lastUpdated.getTime()) / 1000 / 60
      
      // 如果数据在 5 分钟内，直接返回
      if (ageMinutes < 5) {
        return NextResponse.json({
          success: true,
          data,
          cached: true,
          age_minutes: Math.round(ageMinutes),
        })
      }
    } catch (e) {
      // 文件不存在，继续执行
    }
    
    // 执行脚本获取最新数据
    const result = await runPythonScript(scriptName, ['--once'])
    
    if (!result.success) {
      // 如果执行失败，尝试返回缓存数据
      try {
        const fileContent = await readFile(dataFile, 'utf-8')
        const data = JSON.parse(fileContent)
        return NextResponse.json({
          success: true,
          data,
          cached: true,
          warning: '使用缓存数据，最新查询失败',
        })
      } catch (e) {
        return NextResponse.json(
          { success: false, error: result.error || '查询失败' },
          { status: 500 }
        )
      }
    }
    
    // 读取生成的数据文件
    try {
      const fileContent = await readFile(dataFile, 'utf-8')
      const data = JSON.parse(fileContent)
      return NextResponse.json({
        success: true,
        data,
        cached: false,
      })
    } catch (e) {
      return NextResponse.json(
        { success: false, error: '无法读取生成的数据文件' },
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

export async function POST(request: Request) {
  try {
    const body = await request.json()
    const { type, force } = body
    
    let scriptName = ''
    let dataFile = ''
    
    if (type === 'games' || type === 'roblox') {
      scriptName = 'roblox_monitor_cli.py'
      dataFile = join(PROJECT_ROOT, 'data', 'roblox_games.json')
    } else if (type === 'memes' || type === 'meme') {
      scriptName = 'meme_radar_cli.py'
      dataFile = join(PROJECT_ROOT, 'data', 'meme_radar.json')
    } else {
      scriptName = 'main.py'
      dataFile = join(PROJECT_ROOT, 'data', 'trends.json')
    }
    
    // 执行脚本
    const result = await runPythonScript(scriptName, ['--once'])
    
    if (!result.success) {
      return NextResponse.json(
        { success: false, error: result.error || '查询失败' },
        { status: 500 }
      )
    }
    
    // 等待一下让文件写入完成
    await new Promise(resolve => setTimeout(resolve, 2000))
    
    // 读取生成的数据文件
    try {
      const fileContent = await readFile(dataFile, 'utf-8')
      const data = JSON.parse(fileContent)
      return NextResponse.json({
        success: true,
        data,
        message: '查询完成',
      })
    } catch (e) {
      return NextResponse.json(
        { success: false, error: '无法读取生成的数据文件' },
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



