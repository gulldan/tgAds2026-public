
# API Integration Guide

This document describes how to integrate with the BannerGen backend API.

## Overview

The BannerGen frontend communicates with a FastAPI backend for AI-powered banner generation. The API client is fully typed using TypeScript and provides React hooks for easy integration.

## Configuration

### Environment Variables

Create a \`.env\` file in the project root:

\`\`\`bash
VITE_API_URL=http://localhost:8000
\`\`\`

### API Base URL

The API client automatically uses the \`VITE_API_URL\` environment variable. If not set, it defaults to \`http://localhost:8000\`.

## API Client

### Basic Usage

\`\`\`typescript
import { apiClient } from '@/api'

// Health check
const health = await apiClient.healthCheck()
console.log(health.data.status) // "healthy"

// List styles
const styles = await apiClient.listStyles()
console.log(styles.data) // Array of ApiStyle

// Generate banners
const result = await apiClient.generateBanners({
  prompt: "Tech conference 2025",
  style: "minimalist",
  language: "ru",
  variants_count: 3,
  width: 1200,
  height: 600
})
console.log(result.data.banners) // Array of GeneratedBanner
\`\`\`

### Error Handling

\`\`\`typescript
import { ApiError } from '@/api'

try {
  await apiClient.generateBanners(request)
} catch (error) {
  if (error instanceof ApiError) {
    console.error('API Error:', error.message)
    console.error('Status:', error.status)
    console.error('Data:', error.data)
  }
}
\`\`\`

## React Hooks

### useGenerateBanners

Hook for generating banners with loading and error states.

\`\`\`typescript
import { useGenerateBanners } from '@/api/hooks'

function GeneratorForm() {
  const { generateBanners, data, isLoading, error, reset } = useGenerateBanners()

  const handleSubmit = async () => {
    const result = await generateBanners({
      prompt: "My banner",
      style: "bold",
      language: "ru",
      variants_count: 3
    })
    
    if (result) {
      console.log('Generated:', result.banners)
    }
  }

  return (
    <div>
      {isLoading && <p>Generating...</p>}
      {error && <p>Error: {error.message}</p>}
      {data && <p>Generated {data.total_generated} banners</p>}
    </div>
  )
}
\`\`\`

### useStyles

Hook for fetching available styles.

\`\`\`typescript
import { useStyles } from '@/api/hooks'

function StyleSelector() {
  const { styles, isLoading, error, refetch } = useStyles()

  if (isLoading) return <p>Loading styles...</p>
  if (error) return <p>Error loading styles</p>

  return (
    <select>
      {styles.map(style => (
        <option key={style.id} value={style.name}>
          {style.display_name}
        </option>
      ))}
    </select>
  )
}
\`\`\`

### useBanners

Hook for fetching banners list with pagination.

\`\`\`typescript
import { useBanners } from '@/api/hooks'

function BannersList() {
  const { banners, total, page, setPage, isLoading } = useBanners({
    page: 1,
    page_size: 20
  })

  return (
    <div>
      {banners.map(banner => (
        <div key={banner.id}>
          <img src={banner.image_url} alt={banner.text} />
        </div>
      ))}
      <button onClick={() => setPage(page + 1)}>Next Page</button>
    </div>
  )
}
\`\`\`

## API Types

All API types are auto-generated from the OpenAPI specification.

### Key Types

\`\`\`typescript
// Banner styles
type BannerStyle = 
  | "minimalist" 
  | "bold" 
  | "elegant" 
  | "modern" 
  | "vibrant"
  | "corporate" 
  | "promo" 
  | "retro" 
  | "tech" 
  | "flat"

// Languages
type BannerLanguage = "ru" | "en"

// Generate request
interface GenerateBannerRequest {
  prompt: string
  style: BannerStyle
  language: BannerLanguage
  variants_count: number
  width?: number | null
  height?: number | null
}

// Generated banner
interface GeneratedBanner {
  id: string
  image_url: string
  text: string
  style: BannerStyle
  language: BannerLanguage
}

// API response wrapper
interface ApiResponse<T> {
  data: T
  message?: string | null
  timestamp: string
}
\`\`\`

## Endpoints

### Health Check

\`\`\`typescript
GET /api/health

Response: ApiResponse<HealthCheckResponse>
{
  data: {
    status: "healthy" | "degraded" | "unhealthy",
    version: "0.1.0",
    timestamp: "2024-01-01T00:00:00Z"
  },
  timestamp: "2024-01-01T00:00:00Z"
}
\`\`\`

### List Styles

\`\`\`typescript
GET /api/v1/styles

Response: ApiResponse<ApiStyle[]>
{
  data: [
    {
      id: "1",
      name: "minimalist",
      display_name: "Минималистичный",
      description: "Clean and simple design",
      preview_url: "https://..."
    }
  ]
}
\`\`\`

### Generate Banners

\`\`\`typescript
POST /api/v1/banners/generate

Request: GenerateBannerRequest
{
  prompt: "Tech conference 2025",
  style: "minimalist",
  language: "ru",
  variants_count: 3
}

Response: ApiResponse<GenerateBannerResponse>
{
  data: {
    banners: [...],
    total_generated: 3,
    generation_time: 2.5
  }
}
\`\`\`

### List Banners

\`\`\`typescript
GET /api/v1/banners?page=1&page_size=20&style=minimalist&language=ru

Response: ApiResponse<ListBannersResponse>
{
  data: {
    banners: [...],
    total: 100,
    page: 1,
    page_size: 20
  }
}
\`\`\`

## Testing

### Mocking API Calls

\`\`\`typescript
import { vi } from 'vitest'
import { apiClient } from '@/api'

vi.mock('@/api/client')

test('generates banners', async () => {
  vi.mocked(apiClient.generateBanners).mockResolvedValue({
    data: {
      banners: [...],
      total_generated: 3,
      generation_time: 1.5
    },
    timestamp: '2024-01-01T00:00:00Z'
  })

  // Test your component...
})
\`\`\`

## Best Practices

1. **Always handle errors** - Use try/catch or check error state
2. **Show loading states** - Use isLoading from hooks
3. **Type everything** - Use provided TypeScript types
4. **Cache when possible** - Use React Query or similar for caching
5. **Handle network failures** - Show user-friendly error messages

## Troubleshooting

### CORS Issues

If you encounter CORS errors, ensure your backend allows requests from your frontend origin:

\`\`\`python
# FastAPI backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
\`\`\`

### Connection Refused

Ensure the backend is running and \`VITE_API_URL\` is correct:

\`\`\`bash
# Check backend is running
curl http://localhost:8000/api/health
\`\`\`

### Type Errors

If types don't match the API, regenerate types from the latest OpenAPI spec.
