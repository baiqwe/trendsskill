/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  // Vercel 部署配置
  output: 'standalone',
  // 允许访问父目录的文件（用于读取 config.yaml）
  // 注意：在 Vercel 上，Python 脚本无法运行，需要调整 API 路由
  serverRuntimeConfig: {
    PROJECT_ROOT: process.cwd() + (process.env.VERCEL ? '' : '/..'),
  },
  publicRuntimeConfig: {
    PROJECT_ROOT: process.cwd() + (process.env.VERCEL ? '' : '/..'),
  },
}

module.exports = nextConfig
