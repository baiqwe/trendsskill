import { NextResponse } from 'next/server'
import { exec } from 'child_process'
import { promisify } from 'util'
import { readFile, access } from 'fs/promises'
import { join } from 'path'

const execAsync = promisify(exec)
const PROJECT_ROOT = join(process.cwd(), '..')
const DATA_FILE = join(PROJECT_ROOT, 'data', 'niche_opportunities.json')

async function getPythonCommand(): Promise<string> {
  const venvPython = join(PROJECT_ROOT, 'venv', 'bin', 'python3')
  try {
    await access(venvPython)
    return venvPython
  } catch {
    return 'python3'
  }
}

export async function POST() {
  try {
    const pythonCmd = await getPythonCommand()
    const scriptPath = join(PROJECT_ROOT, 'niche_hunter_cli.py')
    const configPath = join(PROJECT_ROOT, 'config.yaml')
    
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
    await new Promise(resolve => setTimeout(resolve, 3000))
    
    // 读取结果
    try {
      const fileContent = await readFile(DATA_FILE, 'utf-8')
      const data = JSON.parse(fileContent)
      
      return NextResponse.json({
        success: true,
        message: '扫描完成',
        data,
      })
    } catch (e) {
      // 如果文件不存在，可能数据写入了飞书，返回成功
      return NextResponse.json({
        success: true,
        message: '扫描完成（数据已写入飞书多维表格）',
      })
    }
  } catch (error: any) {
    console.error('触发扫描失败:', error)
    return NextResponse.json(
      { success: false, error: error.message },
      { status: 500 }
    )
  }
}


