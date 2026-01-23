
# BannerGen

A modern, production-ready banner generator built with React 19, TypeScript 5.9, and Tailwind CSS 4.

[![CI](https://github.com/yourusername/bannergen/workflows/CI/badge.svg)](https://github.com/yourusername/bannergen/actions)
[![Security Audit](https://github.com/yourusername/bannergen/workflows/Security%20Audit/badge.svg)](https://github.com/yourusername/bannergen/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![React](https://img.shields.io/badge/React-19.0.0-blue.svg)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.9.3-blue.svg)](https://www.typescriptlang.org/)
[![Tailwind](https://img.shields.io/badge/Tailwind-4.1.18-38bdf8.svg)](https://tailwindcss.com/)
[![Vite](https://img.shields.io/badge/Vite-7.3.1-646cff.svg)](https://vitejs.dev/)

## ✨ Features

- 🎨 **Professional Banner Editor** - Real-time preview with advanced controls
- 🤖 **AI-Powered Generation** - Backend API integration
- ⚛️ **React 19** - Latest React with improved performance
- 🎨 **Tailwind CSS 4** - Next-generation CSS framework
- ⚡ **Vite 7** - Lightning-fast builds
- 🧪 **Vitest 4** - Modern testing framework
- 🔧 **Biome 2** - Ultra-fast linter and formatter
- 📝 **TypeScript 5.9** - Latest TypeScript features
- ✅ **>80% Test Coverage** - Comprehensive testing
- 🔒 **Secure** - Latest dependencies, regular audits

## 🚀 Quick Start

### Prerequisites

- [Bun](https://bun.sh) >= 1.3.0 (recommended)
- Node.js >= 19.0.0 (alternative)

### Installation

\`\`\`bash
# Clone and install
git clone https://github.com/yourusername/bannergen.git
cd bannergen
bun install

# Setup environment
cp .env.example .env

# Start development
bun run dev
\`\`\`

## 📦 Scripts

### Development
\`\`\`bash
bun run dev              # Start dev server
bun run build            # Build for production
bun run preview          # Preview production build
\`\`\`

### Testing
\`\`\`bash
bun run test             # Run tests in watch mode
bun run test:run         # Run tests once
bun run test:ui          # Run tests with UI
bun run test:coverage    # Generate coverage report
\`\`\`

### Code Quality
\`\`\`bash
bun run typecheck        # Type check TypeScript
bun run lint             # Lint code
bun run lint:fix         # Lint and fix issues
bun run format           # Format code
bun run format:check     # Check formatting
bun run check            # Run all checks (lint + format)
\`\`\`

### Automated Checks
\`\`\`bash
bun run checks           # Run ALL checks (typecheck + lint + format + tests)
bun run fix              # Fix all auto-fixable issues
bun run verify           # Run verification suite
\`\`\`

### Maintenance
\`\`\`bash
bun run update           # Update all dependencies
bun run clean            # Clean build artifacts
bun audit                # Security audit
\`\`\`

## 🛠️ Tech Stack

| Category | Technology | Version |
|----------|-----------|---------|
| Framework | React | 19.0.0 |
| Language | TypeScript | 5.9.3 |
| Styling | Tailwind CSS | 4.1.18 |
| Build Tool | Vite | 7.3.1 |
| Compiler | SWC | 4.2.2 |
| Testing | Vitest | 4.0.17 |
| Linting | Biome | 2.3.11 |
| Package Manager | Bun | 1.3.0+ |

## 🔍 Code Quality

This project maintains high code quality standards:

- ✅ **TypeScript Strict Mode** - Full type safety
- ✅ **Biome Linting** - Fast, modern linting
- ✅ **Automated Formatting** - Consistent code style
- ✅ **>80% Test Coverage** - Comprehensive testing
- ✅ **Automated Checks** - CI/CD integration

### Running All Checks

\`\`\`bash
# Run everything at once
bun run checks

# Or run individually
bun run typecheck
bun run lint
bun run format:check
bun run test:coverage
\`\`\`

### Auto-Fix Issues

\`\`\`bash
# Fix all auto-fixable issues
bun run fix

# This runs:
# - Code formatting
# - Linting fixes
# - Type checking verification
\`\`\`

## 🧪 Testing

Comprehensive testing with Vitest 4:

\`\`\`bash
# Watch mode
bun run test

# Run once
bun run test:run

# With UI
bun run test:ui

# Coverage report
bun run test:coverage
\`\`\`

Test categories:
- **Unit Tests** - Component and hook testing
- **Integration Tests** - Feature workflow testing
- **Accessibility Tests** - A11y compliance
- **Layout Tests** - Visual regression prevention

## 📚 Documentation

- [Architecture](./ARCHITECTURE.md) - Design decisions
- [Contributing](./CONTRIBUTING.md) - Development guidelines
- [API Documentation](./docs/API.md) - API integration
- [Security Policy](./SECURITY.md) - Security guidelines
- [Changelog](./CHANGELOG.md) - Version history
- [Tailwind v4 Migration](./MIGRATION_TAILWIND_V4.md) - Tailwind upgrade guide

## 🔒 Security

- ✅ Latest dependencies (updated 2024-12-20)
- ✅ Automated security audits
- ✅ Dependabot integration
- ✅ TypeScript strict mode
- ✅ Regular vulnerability scanning

See [SECURITY.md](./SECURITY.md) for details.

## 🤝 Contributing

Contributions welcome! See [CONTRIBUTING.md](./CONTRIBUTING.md).

## 📄 License

MIT License - see [LICENSE](./LICENSE)

---

Made with ❤️ by the BannerGen team
