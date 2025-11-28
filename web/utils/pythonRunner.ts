/**
 * Python 脚本运行工具
 * 自动检测并使用虚拟环境
 */
import { exec } from 'child_process'
import { promisify } from 'util'
import { join } from 'path'
import { access } from 'fs/promises'

const execAsync = promisify(exec)

export async function getPythonCommand(projectRoot: string): Promise<string> {
  const venvPython = join(projectRoot, 'venv', 'bin', 'python3')
  
  try {
    await access(venvPython)
    return venvPython
  } catch (e) {
    // 虚拟环境不存在，使用系统 Python
    return 'python3'
  }
}

export async function runPythonScript(
  scriptName: string,
  args: string[] = [],
  projectRoot: string
): Promise<{ success: boolean; stdout?: string; stderr?: string; error?: string }> {
  try {
    const pythonCmd = await getPythonCommand(projectRoot)
    const scriptPath = join(projectRoot, scriptName)
    const configPath = join(projectRoot, 'config.yaml')
    
    const fullArgs = ['--config', configPath, ...args]
    const command = `${pythonCmd} ${scriptPath} ${fullArgs.join(' ')}`
    
    const { stdout, stderr } = await execAsync(command, {
      cwd: projectRoot,
      maxBuffer: 10 * 1024 * 1024,
      env: {
        ...process.env,
        PATH: `${join(projectRoot, 'venv', 'bin')}:${process.env.PATH}`,
      },
    })
    
    return {
      success: true,
      stdout,
      stderr: stderr && !stderr.includes('INFO') ? stderr : undefined,
    }
  } catch (error: any) {
    return {
      success: false,
      error: error.message,
      stderr: error.stderr,
    }
  }
}



