import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  /* config options here */
  experimental: {
    turbo: {
      root: process.cwd(), // Explicitly set workspace root to current directory
    },
  },
};

export default nextConfig;
