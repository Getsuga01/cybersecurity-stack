/** @type {import('next').NextConfig} */
const nextConfig = {
  output: 'standalone',
  experimental: {},
  async rewrites() {
    return []
  },
}

module.exports = nextConfig
