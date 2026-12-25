import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  cacheComponents: true,
  partialPrefetching: true,
  reactCompiler: true,
  // Self-contained server for the container image (infrastructure/docker/web.Dockerfile)
  output: "standalone",
  poweredByHeader: false,
  redirects: async () => [{ source: "/", destination: "/overview", permanent: false }],
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
