import React from 'react';
import { BannerCard } from '../components/BannerCard';
const EXAMPLES = [{
  title: 'Organic skincare launch',
  style: 'Смелый' as const,
  color: 'bg-orange-600',
  size: 'large' as const
}, {
  title: 'Tech conference 2025',
  style: 'Минималистичный' as const,
  color: 'bg-blue-600'
}, {
  title: 'Summer Sale',
  style: 'Смелый' as const,
  color: 'bg-emerald-600'
}, {
  title: 'Modern Architecture',
  style: 'Минималистичный' as const,
  color: 'bg-zinc-700'
}, {
  title: 'Digital Course',
  style: 'Смелый' as const,
  color: 'bg-indigo-600'
}, {
  title: 'Design Studio',
  style: 'Минималистичный' as const,
  color: 'bg-purple-600',
  size: 'large' as const
}, {
  title: 'New Collection',
  style: 'Смелый' as const,
  color: 'bg-rose-600'
}];
interface GalleryPageProps {
  onEditBanner: (title: string, color: string) => void;
}
export function GalleryPage({
  onEditBanner
}: GalleryPageProps) {
  return <div className="min-h-screen pt-20 pb-24">
      <main className="mx-auto max-w-[1400px] px-6 lg:px-12">
        <div className="mb-24 pt-12 border-b border-white/10 pb-12">
          <h1 className="text-6xl font-black tracking-tighter text-white sm:text-8xl mb-6">
            ГАЛЕРЕЯ
          </h1>
          <p className="text-xl text-zinc-400 max-w-2xl font-light">
            Готовые дизайны для вдохновения. Выберите любой и начните
            редактирование.
          </p>
        </div>

        <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3 auto-rows-min">
          {EXAMPLES.map((example, index) => <BannerCard key={index} title={example.title} style={example.style} color={example.color} size={example.size} onEdit={() => onEditBanner(example.title, example.color)} />)}
        </div>
      </main>
    </div>;
}