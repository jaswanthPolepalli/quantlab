import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Enable React strict mode for better development warnings
  reactStrictMode: true,

  // TypeScript configuration
  typescript: {
    // Type checking is handled separately via `type-check` script
    ignoreBuildErrors: false,
  },

  // ESLint configuration
  eslint: {
    // Linting is handled separately via `lint` script
    ignoreDuringBuilds: false,
  },

  // Transpile workspace packages
  transpilePackages: ["@quantlab/ui", "@quantlab/types"],

  // Experimental features
  experimental: {
    // Optimize package imports
    optimizePackageImports: ["@quantlab/ui"],
  },
};

export default nextConfig;
