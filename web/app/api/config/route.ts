import { NextResponse } from 'next/server'
import { exec } from 'child_process'
import { promisify } from 'util'
import { join } from 'path'
import { readFile } from 'fs/promises'

const execAsync = promisify(exec)
const CONFIG_PATH = join(process.cwd(), '..', 'config.yaml')
const PROJECT_ROOT = join(process.cwd(), '..')

// 使用 Python 脚本读取配置
async function getConfigViaPython(): Promise<any> {
  try {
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
    
    const { stdout } = await execAsync(
      `${pythonCmd} src/config_manager.py`,
      { 
        cwd: PROJECT_ROOT,
        env: {
          ...process.env,
          PATH: `${join(PROJECT_ROOT, 'venv', 'bin')}:${process.env.PATH}`,
        },
      }
    )
    return JSON.parse(stdout.trim())
  } catch (error: any) {
    console.error('Python 脚本执行失败:', error)
    throw error
  }
}

// 使用 Python 脚本更新配置
async function updateConfigViaPython(config: any): Promise<boolean> {
  const { writeFile, unlink } = await import('fs/promises')
  const tmpFile = join(PROJECT_ROOT, '.config_tmp.json')
  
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
  
  try {
    const configJson = JSON.stringify(config)
    
    // 写入临时文件
    await writeFile(tmpFile, configJson, 'utf-8')
    
    // 使用 cat 和管道传递给 Python 脚本
    const { stdout, stderr } = await execAsync(
      `cat ${tmpFile} | ${pythonCmd} src/update_config.py`,
      { 
        cwd: PROJECT_ROOT, 
        shell: true,
        env: {
          ...process.env,
          PATH: `${join(PROJECT_ROOT, 'venv', 'bin')}:${process.env.PATH}`,
        },
      }
    )
    
    if (stderr && !stderr.includes('OK') && !stderr.includes('INFO')) {
      console.error('Python 脚本错误:', stderr)
    }
    
    const success = stdout.trim() === 'OK'
    
    if (!success && stderr) {
      console.error('配置保存失败，错误信息:', stderr)
    }
    
    return success
  } catch (error: any) {
    console.error('更新配置失败:', error)
    if (error.stderr) {
      console.error('错误详情:', error.stderr)
    }
    if (error.stdout) {
      console.error('输出:', error.stdout)
    }
    return false
  } finally {
    // 清理临时文件
    try {
      await unlink(tmpFile)
    } catch (e) {
      // 忽略删除失败
    }
  }
}

export async function GET() {
  try {
    const config = await getConfigViaPython()
    return NextResponse.json({
      success: true,
      config,
    })
  } catch (error: any) {
    console.error('读取配置失败:', error)
    
    // 返回默认配置
    return NextResponse.json({
      success: true,
      config: {
        rolimons: {
          enabled: false,
          keywords: ['brainrot', 'rng', 'tycoon', 'find the', 'obtain', 'simulator'],
          min_growth_rate: 2.0,  // 200% 增长率（更容易匹配）
          min_players: 50,  // 降低到 50 人
        },
        tiktok_roblox: {
          enabled: false,
          search_keywords: ['roblox codes', 'roblox new game'],
          game_keywords: ['brainrot', 'rng', 'tycoon'],
        },
        google_trends: {
          enabled: false,
          base_keywords: ['roblox codes', 'roblox new game'],
        },
      },
    })
  }
}

export async function POST(request: Request) {
  try {
    const body = await request.json()
    const { rolimons, tiktok_roblox, google_trends } = body

    // 验证必需字段
    if (!rolimons || !tiktok_roblox || !google_trends) {
      return NextResponse.json(
        { success: false, error: '配置数据不完整' },
        { status: 400 }
      )
    }

    // 清理空字符串
    const config = {
      rolimons: {
        enabled: rolimons.enabled ?? false,
        keywords: (rolimons.keywords || []).filter((k: string) => k && k.trim()),
        min_growth_rate: rolimons.min_growth_rate ?? 2.0,
        min_players: rolimons.min_players ?? 50,
      },
      tiktok_roblox: {
        enabled: tiktok_roblox.enabled ?? false,
        search_keywords: (tiktok_roblox.search_keywords || []).filter((k: string) => k && k.trim()),
        game_keywords: (tiktok_roblox.game_keywords || []).filter((k: string) => k && k.trim()),
      },
      google_trends: {
        enabled: google_trends.enabled ?? false,
        base_keywords: (google_trends.base_keywords || []).filter((k: string) => k && k.trim()),
      },
    }

    console.log('准备保存配置:', JSON.stringify(config, null, 2))

    const success = await updateConfigViaPython(config)

    if (success) {
      return NextResponse.json({
        success: true,
        message: '配置保存成功',
      })
    } else {
      return NextResponse.json(
        { success: false, error: '保存配置失败，请查看服务器日志' },
        { status: 500 }
      )
    }
  } catch (error: any) {
    console.error('保存配置失败:', error)
    return NextResponse.json(
      { success: false, error: error.message || '保存配置时发生错误' },
      { status: 500 }
    )
  }
}
