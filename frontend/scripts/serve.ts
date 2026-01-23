import path from "node:path"
import { stat } from "node:fs/promises"

const port = Number(process.env.PORT) || 4173
const rootDir = path.resolve(process.cwd(), "dist")

const hasExtension = (pathname: string): boolean => path.extname(pathname).length > 0

const server = Bun.serve({
  port,
  fetch: async (request) => {
    const url = new URL(request.url)
    const pathname = url.pathname === "/" ? "/index.html" : url.pathname
    const filePath = path.join(rootDir, pathname)

    try {
      const info = await stat(filePath)
      if (info.isFile()) {
        return new Response(Bun.file(filePath))
      }
    } catch (error) {
      if ((error as NodeJS.ErrnoException).code !== "ENOENT") {
        return new Response("Server error", { status: 500 })
      }
    }

    if (!hasExtension(pathname)) {
      return new Response(Bun.file(path.join(rootDir, "index.html")))
    }

    return new Response("Not found", { status: 404 })
  },
})

console.log(`Preview server running at http://localhost:${server.port}/`)

process.on("SIGINT", () => server.stop())
process.on("SIGTERM", () => server.stop())
