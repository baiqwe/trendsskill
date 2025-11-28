/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  // 允许访问父目录的文件（用于读取 config.yaml）
  serverRuntimeConfig: {
    PROJECT_ROOT: process.cwd() + '/..',
  },
  publicRuntimeConfig: {
    PROJECT_ROOT: process.cwd() + '/..',
  },
}

module.exports = nextConfig
